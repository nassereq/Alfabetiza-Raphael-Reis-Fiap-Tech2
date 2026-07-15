"""Mapeia as entidades oficiais da Base dos Dados para o contrato da pipeline."""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import pandas as pd

from pipelines.config import PONTO_CORTE_ALFABETIZACAO, RAW

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("map_bd")

META_YEARS = range(2024, 2031)


def _read(raw_dir: Path, name: str, dtype=None) -> pd.DataFrame:
    path = raw_dir / f"bd_{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Ausente: {path}. Rode pipelines.batch.fetch_basedosdados")
    return pd.read_csv(path, dtype=dtype)


def build_dimensions(directory: pd.DataFrame, bd_mun: pd.DataFrame):
    directory = directory.copy()
    directory["id_municipio"] = directory["id_municipio"].astype(str).str.zfill(7)
    directory["id_uf"] = directory["id_uf"].astype(str).str.zfill(2)
    directory["sigla_uf"] = directory["sigla_uf"].astype(str).str.upper()
    ids = set(bd_mun["id_municipio"].astype(str).str.zfill(7))
    municipio = directory[directory["id_municipio"].isin(ids)][
        ["id_municipio", "id_uf", "sigla_uf", "nome_municipio"]
    ].drop_duplicates("id_municipio")
    uf = directory[["id_uf", "sigla_uf", "nome_uf"]].drop_duplicates("id_uf")
    return uf.sort_values("id_uf"), municipio.sort_values("id_municipio")


def build_indicador(bd_mun: pd.DataFrame, municipio: pd.DataFrame) -> pd.DataFrame:
    ind = bd_mun.copy()
    ind["id_municipio"] = ind["id_municipio"].astype(str).str.zfill(7)
    ind = ind.merge(municipio, on="id_municipio", how="inner")
    ind["pct_alfabetizados"] = pd.to_numeric(ind["taxa_alfabetizacao"], errors="coerce")
    ind["ponto_corte"] = PONTO_CORTE_ALFABETIZACAO
    ind["n_avaliados"] = pd.NA
    columns = [
        "ano", "id_municipio", "id_uf", "sigla_uf", "nome_municipio",
        "pct_alfabetizados", "ponto_corte", "n_avaliados", "serie", "rede",
        "media_portugues",
    ]
    return ind[columns].dropna(subset=["pct_alfabetizados"]).drop_duplicates(
        ["ano", "id_municipio"]
    )


def _unpivot_meta(df: pd.DataFrame, id_columns: list[str]) -> pd.DataFrame:
    rows = []
    for row in df.to_dict(orient="records"):
        for ano in META_YEARS:
            value = row.get(f"meta_alfabetizacao_{ano}")
            if pd.isna(value):
                continue
            item = {c: row[c] for c in id_columns}
            item.update(
                {
                    "ano": ano,
                    "meta_pct": float(value),
                    "ano_referencia_trajetoria": int(row["ano"]),
                    "fonte_meta": "Base dos Dados / CNCA",
                }
            )
            rows.append(item)
    return pd.DataFrame(rows)


def build_metas(raw_dir: Path, municipio: pd.DataFrame, uf: pd.DataFrame):
    br_wide = _read(raw_dir, "meta_alfabetizacao_brasil")
    uf_wide = _read(raw_dir, "meta_alfabetizacao_uf")
    mun_wide = _read(raw_dir, "meta_alfabetizacao_municipio", dtype={"id_municipio": str})

    meta_br = _unpivot_meta(br_wide, [])
    meta_br["ponto_corte"] = PONTO_CORTE_ALFABETIZACAO

    meta_uf_oficial = _unpivot_meta(uf_wide, ["sigla_uf"])
    meta_uf_oficial["sigla_uf"] = meta_uf_oficial["sigla_uf"].str.upper()
    meta_uf_oficial = meta_uf_oficial.merge(
        uf[["id_uf", "sigla_uf"]], on="sigla_uf", how="inner"
    )
    # Cobertura hierárquica explícita: UF -> Brasil quando a fonte não publica
    # meta para uma UF/ano. A proveniência distingue o fallback.
    uf_grid = uf[["id_uf", "sigla_uf"]].merge(
        pd.DataFrame({"ano": list(META_YEARS)}), how="cross"
    )
    meta_uf = uf_grid.merge(
        meta_uf_oficial[["ano", "id_uf", "meta_pct"]],
        on=["ano", "id_uf"],
        how="left",
    ).merge(
        meta_br[["ano", "meta_pct"]].rename(columns={"meta_pct": "meta_pct_brasil"}),
        on="ano",
        how="left",
    )
    meta_uf["nivel_meta"] = "uf"
    missing_uf = meta_uf["meta_pct"].isna()
    meta_uf.loc[missing_uf, "meta_pct"] = meta_uf.loc[missing_uf, "meta_pct_brasil"]
    meta_uf.loc[missing_uf, "nivel_meta"] = "brasil_fallback"
    meta_uf["ano_referencia_trajetoria"] = 2023
    meta_uf["fonte_meta"] = "Base dos Dados / CNCA"
    meta_uf = meta_uf.drop(columns=["meta_pct_brasil"])

    mun_wide["id_municipio"] = mun_wide["id_municipio"].astype(str).str.zfill(7)
    meta_mun_oficial = _unpivot_meta(mun_wide, ["id_municipio"])
    meta_mun_oficial = meta_mun_oficial.merge(
        municipio[["id_municipio", "id_uf", "sigla_uf"]],
        on="id_municipio",
        how="inner",
    )
    mun_grid = municipio[["id_municipio", "id_uf", "sigla_uf"]].merge(
        pd.DataFrame({"ano": list(META_YEARS)}), how="cross"
    )
    meta_mun = mun_grid.merge(
        meta_mun_oficial[["ano", "id_municipio", "meta_pct"]],
        on=["ano", "id_municipio"],
        how="left",
    ).merge(
        meta_uf[["ano", "id_uf", "meta_pct"]].rename(columns={"meta_pct": "meta_pct_uf"}),
        on=["ano", "id_uf"],
        how="left",
    )
    meta_mun["nivel_meta"] = "municipio"
    missing_mun = meta_mun["meta_pct"].isna()
    meta_mun.loc[missing_mun, "meta_pct"] = meta_mun.loc[missing_mun, "meta_pct_uf"]
    meta_mun.loc[missing_mun, "nivel_meta"] = "uf_fallback"
    meta_mun["ano_referencia_trajetoria"] = 2023
    meta_mun["fonte_meta"] = "Base dos Dados / CNCA"
    meta_mun = meta_mun.drop(columns=["meta_pct_uf"])
    return meta_br, meta_uf, meta_mun


def build_alunos(raw_dir: Path, municipio: pd.DataFrame) -> pd.DataFrame:
    alunos = _read(
        raw_dir,
        "alunos",
        dtype={"id_aluno": str, "id_escola": str, "id_municipio": str},
    )
    alunos["id_municipio"] = alunos["id_municipio"].str.zfill(7)
    alunos = alunos.rename(columns={"proficiencia": "proficiencia_saeb"})
    alunos = alunos.merge(
        municipio[["id_municipio", "id_uf", "sigla_uf"]],
        on="id_municipio",
        how="inner",
    )
    columns = [
        "id_aluno", "id_escola", "ano", "id_municipio", "id_uf", "sigla_uf",
        "serie", "rede", "presenca", "alfabetizado", "proficiencia_saeb", "peso_aluno",
    ]
    return alunos[columns].drop_duplicates(["ano", "id_aluno"])


def run(raw_dir: Path | None = None) -> dict:
    raw_dir = raw_dir or RAW
    bd_mun = _read(raw_dir, "municipio", dtype={"id_municipio": str})
    directory = _read(raw_dir, "diretorio_municipio", dtype={"id_municipio": str, "id_uf": str})
    uf, municipio = build_dimensions(directory, bd_mun)
    indicador = build_indicador(bd_mun, municipio)
    meta_br, meta_uf, meta_mun = build_metas(raw_dir, municipio, uf)
    alunos = build_alunos(raw_dir, municipio)

    outputs = {
        "uf": uf,
        "municipio": municipio,
        "meta_brasil": meta_br,
        "meta_uf": meta_uf,
        "meta_municipio": meta_mun,
        "alunos": alunos,
        "indicador_municipio": indicador,
    }
    for name, df in outputs.items():
        df.to_csv(raw_dir / f"{name}.csv", index=False)
        log.info("%s: %s linhas oficiais", name, len(df))

    manifest = {
        "fonte": "basedosdados:br_inep_avaliacao_alfabetizacao",
        "entidades": {name: int(len(df)) for name, df in outputs.items()},
        "anos_indicador": sorted(map(int, indicador["ano"].unique())),
        "anos_meta": list(META_YEARS),
        "proveniencia": {
            "uf_municipio_indicador": "tabelas municipio/uf + diretório BD",
            "metas": "meta_alfabetizacao_brasil/uf/municipio",
            "alunos": "amostra determinística de registros da tabela alunos",
        },
        "dados_sinteticos": False,
    }
    (raw_dir / "manifest_basedosdados.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Mapeia dados oficiais para o contrato local")
    parser.add_argument("--raw", type=Path, default=RAW)
    args = parser.parse_args()
    print(json.dumps(run(args.raw), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
