"""Extrai as sete entidades oficiais da Base dos Dados via BigQuery.

O fluxo real não fabrica metas nem alunos. Para controlar custo e volume no
notebook/local, a tabela de alunos é uma amostra determinística de registros
oficiais por município. O deploy cloud mantém a tabela completa.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from google.cloud import bigquery

from pipelines.config import RAW
from pipelines.cloud.evidence_bigquery import _bq_client

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("fetch_bd")

DATASET = "basedosdados.br_inep_avaliacao_alfabetizacao"
DIRECTORY = "basedosdados.br_bd_diretorios_brasil.municipio"
DEFAULT_PROJECT = os.environ.get("BD_BILLING_PROJECT_ID", "alfabetiza-fiap-t-challenge-2")

QUERIES = {
    "municipio": f"""
        SELECT * FROM `{DATASET}.municipio`
        WHERE CAST(serie AS INT64) = 2 AND CAST(rede AS INT64) = 5
    """,
    "uf": f"""
        SELECT * FROM `{DATASET}.uf`
        WHERE CAST(serie AS INT64) = 2 AND CAST(rede AS INT64) = 5
    """,
    "meta_alfabetizacao_brasil": f"""
        SELECT * FROM `{DATASET}.meta_alfabetizacao_brasil`
        WHERE ano = 2023 AND rede = 'Pública'
    """,
    "meta_alfabetizacao_uf": f"""
        SELECT * FROM `{DATASET}.meta_alfabetizacao_uf`
        WHERE ano = 2023 AND rede = 'Pública'
    """,
    "meta_alfabetizacao_municipio": f"""
        SELECT * FROM `{DATASET}.meta_alfabetizacao_municipio`
        WHERE ano = 2023 AND rede = 'Municipal'
    """,
    "diretorio_municipio": f"""
        SELECT id_municipio, nome AS nome_municipio, id_uf, sigla_uf, nome_uf
        FROM `{DIRECTORY}`
    """,
}


def _query_to_csv(client: bigquery.Client, sql: str, path: Path, params=None) -> dict:
    config = bigquery.QueryJobConfig(
        query_parameters=params or [],
        use_legacy_sql=False,
    )
    job = client.query(sql, job_config=config)
    df = job.to_dataframe(create_bqstorage_client=False)
    df.to_csv(path, index=False)
    return {
        "arquivo": path.name,
        "linhas": int(len(df)),
        "job_id": job.job_id,
        "bytes_processados": int(job.total_bytes_processed or 0),
    }


def extract(out: Path, project_id: str, alunos_por_municipio: int = 5) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    client = _bq_client(project_id)
    evidence = {}

    for name, sql in QUERIES.items():
        path = out / f"bd_{name}.csv"
        log.info("Extraindo %s...", name)
        evidence[name] = _query_to_csv(client, sql, path)

    alunos_sql = f"""
        SELECT * FROM `{DATASET}.alunos`
        WHERE serie = '2'
          AND rede IN ('2', '3')
          AND presenca = '1'
          AND preenchimento_caderno = '1'
        QUALIFY ROW_NUMBER() OVER (
          PARTITION BY ano, id_municipio
          ORDER BY FARM_FINGERPRINT(id_aluno)
        ) <= @alunos_por_municipio
    """
    evidence["alunos"] = _query_to_csv(
        client,
        alunos_sql,
        out / "bd_alunos.csv",
        [bigquery.ScalarQueryParameter("alunos_por_municipio", "INT64", alunos_por_municipio)],
    )

    manifest = {
        "fonte": DATASET,
        "extraido_em": datetime.now(timezone.utc).isoformat(),
        "billing_project_id": project_id,
        "entidades_oficiais": sorted(evidence),
        "alunos": {
            "tipo": "amostra_deterministica_de_registros_oficiais",
            "por_ano_municipio": alunos_por_municipio,
            "nota": "O deploy BigQuery usa a tabela completa; a amostra reduz custo local.",
        },
        "jobs": evidence,
    }
    (out / "manifest_extracao.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Base dos Dados oficial -> data/raw")
    parser.add_argument("--out", type=Path, default=RAW)
    parser.add_argument("--project-id", default=DEFAULT_PROJECT)
    parser.add_argument("--alunos-por-municipio", type=int, default=5)
    parser.add_argument("--skip-extract", action="store_true")
    parser.add_argument("--skip-map", action="store_true")
    args = parser.parse_args()

    if args.alunos_por_municipio < 1:
        parser.error("--alunos-por-municipio deve ser >= 1")
    if not args.skip_extract:
        extract(args.out, args.project_id, args.alunos_por_municipio)
    if not args.skip_map:
        from pipelines.batch.map_basedosdados import run as map_run

        mapped = map_run(raw_dir=args.out)
        log.info("Mapeamento oficial concluído: %s", mapped)


if __name__ == "__main__":
    main()
