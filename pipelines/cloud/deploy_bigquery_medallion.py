"""Materializa a arquitetura Bronze/Silver/Gold no BigQuery.

Por segurança, o modo padrão é dry-run. Use ``--apply`` somente depois de
revisar o projeto, prefixo e estimativa; cada job executado gera evidência JSON.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from google.cloud import bigquery

from pipelines.cloud.evidence_bigquery import _bq_client

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "reports" / "cloud_evidence"
SOURCE = "basedosdados.br_inep_avaliacao_alfabetizacao"
DIRECTORY = "basedosdados.br_bd_diretorios_brasil.municipio"
DEFAULT_PROJECT = os.environ.get("BD_BILLING_PROJECT_ID")
DEFAULT_PREFIX = os.environ.get("ALFABETIZA_BQ_PREFIX", "alfabetiza_tech2")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)-8s | %(message)s")
log = logging.getLogger("bq_medallion")


def _validate_prefix(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,100}", value):
        raise ValueError("Prefixo inválido para dataset BigQuery")
    return value


def build_plan(project: str, prefix: str) -> list[tuple[str, str]]:
    b, s, g = (f"`{project}.{prefix}_{layer}`" for layer in ("bronze", "silver", "gold"))
    plan = [
        ("bronze_municipio_resultado", f"""CREATE OR REPLACE TABLE {b}.municipio_resultado PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020, 2035, 1)) CLUSTER BY id_municipio AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.municipio` WHERE CAST(serie AS INT64)=2 AND CAST(rede AS INT64)=5"""),
        ("bronze_uf_resultado", f"""CREATE OR REPLACE TABLE {b}.uf_resultado PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020, 2035, 1)) CLUSTER BY sigla_uf AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.uf` WHERE CAST(serie AS INT64)=2 AND CAST(rede AS INT64)=5"""),
        ("bronze_meta_brasil", f"""CREATE OR REPLACE TABLE {b}.meta_brasil AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.meta_alfabetizacao_brasil` WHERE ano=2023 AND rede='Pública'"""),
        ("bronze_meta_uf", f"""CREATE OR REPLACE TABLE {b}.meta_uf CLUSTER BY sigla_uf AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.meta_alfabetizacao_uf` WHERE ano=2023 AND rede='Pública'"""),
        ("bronze_meta_municipio", f"""CREATE OR REPLACE TABLE {b}.meta_municipio CLUSTER BY id_municipio AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.meta_alfabetizacao_municipio` WHERE ano=2023 AND rede='Municipal'"""),
        ("bronze_alunos", f"""CREATE OR REPLACE TABLE {b}.alunos PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020, 2035, 1)) CLUSTER BY id_municipio, rede AS SELECT *, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{SOURCE}.alunos` WHERE serie='2'"""),
        ("bronze_diretorio_municipio", f"""CREATE OR REPLACE TABLE {b}.diretorio_municipio CLUSTER BY id_municipio AS SELECT id_municipio, nome AS nome_municipio, id_uf, sigla_uf, nome_uf, CURRENT_TIMESTAMP() AS _data_ingestao, 'Base dos Dados' AS _fonte FROM `{DIRECTORY}`"""),
        ("silver_dim_uf", f"""CREATE OR REPLACE TABLE {s}.dim_uf CLUSTER BY id_uf AS SELECT DISTINCT LPAD(CAST(id_uf AS STRING),2,'0') id_uf, UPPER(sigla_uf) sigla_uf, TRIM(nome_uf) nome_uf, CURRENT_TIMESTAMP() _data_processamento FROM {b}.diretorio_municipio"""),
        ("silver_dim_municipio", f"""CREATE OR REPLACE TABLE {s}.dim_municipio CLUSTER BY id_municipio AS SELECT DISTINCT CAST(d.id_municipio AS STRING) id_municipio, LPAD(CAST(d.id_uf AS STRING),2,'0') id_uf, UPPER(d.sigla_uf) sigla_uf, TRIM(d.nome_municipio) nome_municipio, CURRENT_TIMESTAMP() _data_processamento FROM {b}.diretorio_municipio d JOIN (SELECT DISTINCT id_municipio FROM {b}.municipio_resultado) r USING(id_municipio)"""),
        ("silver_indicador_municipio", f"""CREATE OR REPLACE TABLE {s}.indicador_municipio PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_municipio AS SELECT SAFE_CAST(r.ano AS INT64) ano, CAST(r.id_municipio AS STRING) id_municipio, d.id_uf, d.sigla_uf, d.nome_municipio, SAFE_CAST(r.taxa_alfabetizacao AS FLOAT64) pct_alfabetizados, SAFE_CAST(r.media_portugues AS FLOAT64) media_portugues, 743 ponto_corte, SAFE_CAST(r.serie AS INT64) serie, SAFE_CAST(r.rede AS INT64) rede, CURRENT_TIMESTAMP() _data_processamento FROM {b}.municipio_resultado r JOIN {s}.dim_municipio d USING(id_municipio) WHERE r.taxa_alfabetizacao IS NOT NULL QUALIFY ROW_NUMBER() OVER(PARTITION BY r.ano,r.id_municipio ORDER BY r._data_ingestao DESC)=1"""),
        ("silver_meta_brasil", f"""CREATE OR REPLACE TABLE {s}.meta_brasil PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2024,2031,1)) AS SELECT SAFE_CAST(REPLACE(meta_coluna,'meta_alfabetizacao_','') AS INT64) ano, meta_pct, ano ano_referencia_trajetoria, 'Base dos Dados / CNCA' fonte_meta, CURRENT_TIMESTAMP() _data_processamento FROM {b}.meta_brasil UNPIVOT(meta_pct FOR meta_coluna IN (meta_alfabetizacao_2024,meta_alfabetizacao_2025,meta_alfabetizacao_2026,meta_alfabetizacao_2027,meta_alfabetizacao_2028,meta_alfabetizacao_2029,meta_alfabetizacao_2030))"""),
        ("silver_meta_uf", f"""CREATE OR REPLACE TABLE {s}.meta_uf PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2024,2031,1)) CLUSTER BY id_uf AS WITH oficial AS (SELECT SAFE_CAST(REPLACE(meta_coluna,'meta_alfabetizacao_','') AS INT64) ano, UPPER(sigla_uf) sigla_uf, meta_pct FROM {b}.meta_uf UNPIVOT(meta_pct FOR meta_coluna IN (meta_alfabetizacao_2024,meta_alfabetizacao_2025,meta_alfabetizacao_2026,meta_alfabetizacao_2027,meta_alfabetizacao_2028,meta_alfabetizacao_2029,meta_alfabetizacao_2030))), grade AS (SELECT b.ano,d.id_uf,d.sigla_uf,b.meta_pct meta_pct_brasil FROM {s}.meta_brasil b CROSS JOIN {s}.dim_uf d) SELECT g.ano,g.id_uf,g.sigla_uf,COALESCE(o.meta_pct,g.meta_pct_brasil) meta_pct,IF(o.meta_pct IS NULL,'brasil_fallback','uf') nivel_meta,2023 ano_referencia_trajetoria,'Base dos Dados / CNCA' fonte_meta,CURRENT_TIMESTAMP() _data_processamento FROM grade g LEFT JOIN oficial o USING(ano,sigla_uf)"""),
        ("silver_meta_municipio", f"""CREATE OR REPLACE TABLE {s}.meta_municipio PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2024,2031,1)) CLUSTER BY id_municipio AS WITH oficial AS (SELECT SAFE_CAST(REPLACE(meta_coluna,'meta_alfabetizacao_','') AS INT64) ano,CAST(id_municipio AS STRING) id_municipio,meta_pct FROM {b}.meta_municipio UNPIVOT(meta_pct FOR meta_coluna IN (meta_alfabetizacao_2024,meta_alfabetizacao_2025,meta_alfabetizacao_2026,meta_alfabetizacao_2027,meta_alfabetizacao_2028,meta_alfabetizacao_2029,meta_alfabetizacao_2030))), grade AS (SELECT u.ano,d.id_municipio,d.id_uf,d.sigla_uf,u.meta_pct meta_pct_uf FROM {s}.dim_municipio d JOIN {s}.meta_uf u USING(id_uf,sigla_uf)) SELECT g.ano,g.id_municipio,g.id_uf,g.sigla_uf,COALESCE(o.meta_pct,g.meta_pct_uf) meta_pct,IF(o.meta_pct IS NULL,'uf_fallback','municipio') nivel_meta,2023 ano_referencia_trajetoria,'Base dos Dados / CNCA' fonte_meta,CURRENT_TIMESTAMP() _data_processamento FROM grade g LEFT JOIN oficial o USING(ano,id_municipio)"""),
        ("silver_alunos", f"""CREATE OR REPLACE TABLE {s}.alunos PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_municipio AS SELECT CAST(a.id_aluno AS STRING) id_aluno, CAST(a.id_escola AS STRING) id_escola, SAFE_CAST(a.ano AS INT64) ano, CAST(a.id_municipio AS STRING) id_municipio, d.id_uf, d.sigla_uf, SAFE_CAST(a.proficiencia AS FLOAT64) proficiencia_saeb, SAFE_CAST(a.alfabetizado AS INT64) alfabetizado, SAFE_CAST(a.presenca AS INT64) presenca, SAFE_CAST(a.peso_aluno AS FLOAT64) peso_aluno, CURRENT_TIMESTAMP() _data_processamento FROM {b}.alunos a JOIN {s}.dim_municipio d USING(id_municipio) QUALIFY ROW_NUMBER() OVER(PARTITION BY a.ano,a.id_aluno ORDER BY a._data_ingestao DESC)=1"""),
        ("silver_integrado", f"""CREATE OR REPLACE TABLE {s}.indicador_meta_integrado PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_municipio AS SELECT i.*, m.meta_pct,m.nivel_meta,m.fonte_meta, m.meta_pct IS NOT NULL meta_disponivel, i.pct_alfabetizados-m.meta_pct gap_meta_pct, IF(m.meta_pct IS NULL,NULL,i.pct_alfabetizados>=m.meta_pct) atingiu_meta, CURRENT_TIMESTAMP() _data_integracao FROM {s}.indicador_municipio i LEFT JOIN {s}.meta_municipio m USING(ano,id_municipio)"""),
        ("gold_indicador_municipio", f"""CREATE OR REPLACE TABLE {g}.indicador_alfabetizacao_municipio PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_municipio AS SELECT * FROM {s}.indicador_meta_integrado"""),
        ("gold_comparativo_uf", f"""CREATE OR REPLACE TABLE {g}.comparativo_meta_resultado_uf PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_uf AS SELECT i.ano,i.id_uf,i.sigla_uf,ROUND(AVG(i.pct_alfabetizados),2) pct_alfabetizados,ANY_VALUE(m.meta_pct) meta_pct_uf,ROUND(AVG(i.pct_alfabetizados)-ANY_VALUE(m.meta_pct),2) gap_meta_uf,COUNT(DISTINCT i.id_municipio) n_municipios,COUNTIF(i.atingiu_meta) n_atingiram_meta FROM {s}.indicador_meta_integrado i LEFT JOIN {s}.meta_uf m USING(ano,id_uf,sigla_uf) GROUP BY i.ano,i.id_uf,i.sigla_uf"""),
        ("gold_comparativo_brasil", f"""CREATE OR REPLACE TABLE {g}.comparativo_meta_resultado_brasil PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) AS SELECT i.ano,ROUND(AVG(i.pct_alfabetizados),2) pct_alfabetizados,ANY_VALUE(m.meta_pct) meta_pct_brasil,ROUND(AVG(i.pct_alfabetizados)-ANY_VALUE(m.meta_pct),2) gap_meta_brasil,COUNT(DISTINCT i.id_municipio) n_municipios,COUNTIF(i.atingiu_meta) n_atingiram_meta FROM {s}.indicador_meta_integrado i LEFT JOIN {s}.meta_brasil m USING(ano) GROUP BY i.ano"""),
        ("gold_evolucao_municipio", f"""CREATE OR REPLACE TABLE {g}.evolucao_temporal_municipio PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_municipio AS SELECT *, pct_alfabetizados-LAG(pct_alfabetizados) OVER(PARTITION BY id_municipio ORDER BY ano) delta_pp_ano_anterior FROM {g}.indicador_alfabetizacao_municipio"""),
        ("gold_evolucao_uf", f"""CREATE OR REPLACE TABLE {g}.evolucao_temporal_uf PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) CLUSTER BY id_uf AS SELECT *, pct_alfabetizados-LAG(pct_alfabetizados) OVER(PARTITION BY id_uf ORDER BY ano) delta_pp_ano_anterior FROM {g}.comparativo_meta_resultado_uf"""),
        ("gold_evolucao_brasil", f"""CREATE OR REPLACE TABLE {g}.evolucao_temporal_brasil PARTITION BY RANGE_BUCKET(ano, GENERATE_ARRAY(2020,2035,1)) AS SELECT *, pct_alfabetizados-LAG(pct_alfabetizados) OVER(ORDER BY ano) delta_pp_ano_anterior FROM {g}.comparativo_meta_resultado_brasil"""),
    ]
    return plan


def _create_datasets(client: bigquery.Client, project: str, prefix: str, location: str) -> None:
    for layer in ("bronze", "silver", "gold"):
        dataset = bigquery.Dataset(f"{project}.{prefix}_{layer}")
        dataset.location = location
        dataset.labels = {"projeto": "alfabetiza-tech2", "camada": layer}
        client.create_dataset(dataset, exists_ok=True)


def run(project: str, prefix: str, location: str, apply: bool, max_bytes: int | None) -> dict:
    prefix = _validate_prefix(prefix)
    client = _bq_client(project)
    plan = build_plan(project, prefix)
    if apply:
        _create_datasets(client, project, prefix, location)

    jobs = []
    for index, (name, sql) in enumerate(plan):
        if not apply and index >= 7:
            jobs.append(
                {"name": name, "job_id": None, "state": "PLANNED", "bytes_processed": 0, "sql": sql}
            )
            continue
        config = bigquery.QueryJobConfig(use_legacy_sql=False)
        config.dry_run = not apply
        config.use_query_cache = False
        if max_bytes:
            config.maximum_bytes_billed = max_bytes
        log.info("%s %s", "APPLY" if apply else "DRY-RUN", name)
        # No dry-run validamos e estimamos as sete leituras de origem. As
        # transformações dependem das tabelas que só existirão após --apply.
        query_sql = sql if apply else sql.split(" AS ", 1)[1]
        job = client.query(query_sql, job_config=config, location=location)
        if apply:
            job.result()
        jobs.append(
            {
                "name": name,
                "job_id": job.job_id,
                "state": job.state,
                "bytes_processed": int(job.total_bytes_processed or 0),
                "sql": sql,
            }
        )

    result = {
        "provider": "gcp",
        "project": project,
        "prefix": prefix,
        "location": location,
        "mode": "apply" if apply else "dry-run",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_bytes_processed": sum(j["bytes_processed"] for j in jobs),
        "jobs": jobs,
    }
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    name = "bigquery_medallion_deploy.json" if apply else "bigquery_medallion_dry_run.json"
    (EVIDENCE / name).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Deploy GCP BigQuery Bronze/Silver/Gold")
    parser.add_argument("--project-id", default=DEFAULT_PROJECT)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX)
    parser.add_argument("--location", default="US")
    parser.add_argument("--apply", action="store_true", help="Cria/atualiza datasets e tabelas")
    parser.add_argument("--max-bytes-billed", type=int)
    args = parser.parse_args()
    if not args.project_id:
        parser.error("Informe --project-id ou BD_BILLING_PROJECT_ID")
    result = run(args.project_id, args.prefix, args.location, args.apply, args.max_bytes_billed)
    print(json.dumps({k: v for k, v in result.items() if k != "jobs"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
