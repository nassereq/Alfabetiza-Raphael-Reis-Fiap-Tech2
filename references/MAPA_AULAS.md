# Mapa das aulas POSTECH → Tech Challenge

Rastreabilidade entre os tópicos da Fase 2 — Data Prepare e evidências deste
repositório. O domínio foi adaptado para alfabetização; os cases comerciais das
aulas não foram copiados.

Repositório-base da turma: [POSTECH AI Scientist / Fase 2](https://github.com/AnaRaquelCafe/POSTECH_AI_SCIENTIST/tree/main/Fase%202).

## Arquitetura de Big Data — aulas 01–04

| Aula/tópico | Aplicação no projeto | Evidência verificável |
|---|---|---|
| 01 — Data Lake, Data Warehouse e Lakehouse | Parquet como lake local; Gold/BigQuery como consumo analítico; combinação descrita como lakehouse pragmático | `docs/ARQUITETURA.md`, `data/*/.gitkeep` e `pipelines/batch/` |
| 02 — Processamento distribuído: Hadoop, Spark e Databricks | conceitos de escala e particionamento; Spark/Databricks tratados como extensão, sem substituir o motor local | `notebooks/`, `docs/ARQUITETURA.md` e `README.md` |
| 03 — DataFrames, Spark SQL, cache e transformações | equivalência didática por DataFrames Pandas, Parquet, joins, deduplicação e agregações | `pipelines/batch/load_silver.py`, `load_gold.py` e `notebooks/` |
| 04 — Data Mesh e produtos de dados | produto “Indicador Criança Alfabetizada”, ownership do domínio e contrato de qualidade; sem mesh completo | `docs/ARQUITETURA.md`, `docs/DICIONARIO_DADOS.md` e `quality/validate.py` |

## Banco de dados relacionais — aulas 01–03

| Aula/tópico | Aplicação no projeto | Evidência verificável |
|---|---|---|
| 01 — RDBMS, MySQL e modelagem relacional | dimensões UF/município e fatos anuais de indicador/metas | `sql/01_dimensoes_mysql.sql` |
| 02 — SQL avançado, agregações e subqueries | meta × resultado, `CASE`, joins e evolução com função de janela | `sql/01_dimensoes_mysql.sql` e produtos em `reports/gold_preview/` |
| 03 — Otimização, índices, partições e EXPLAIN | PKs no grão anual, FKs de integridade, índices territoriais; partição/clustering no BigQuery | `sql/01_dimensoes_mysql.sql` e `pipelines/cloud/deploy_bigquery_medallion.py` |

## NoSQL para ciência de dados — aulas 01–04

| Aula/tópico | Aplicação no projeto | Evidência verificável |
|---|---|---|
| 01 — Modelos chave-valor, documento, colunar e grafo | escolha de documento JSON para eventos e colunar Parquet/BigQuery para análise | `docs/ARQUITETURA.md` e `pipelines/streaming/producer_eventos.py` |
| 02 — Modelagem NoSQL | envelope de evento com `eventID`, `eventName`, `eventTime` e `NewImage` | `pipelines/streaming/producer_eventos.py` |
| 03 — Consultas e integração de documentos | consumidor achata o documento, preserva metadados e publica na Bronze | `pipelines/streaming/consumer_eventos.py` e `docs/ARQUITETURA.md` |
| 04 — Banco vetorial | somente potencial acadêmico: Gold agregada e documentos governados poderiam apoiar busca semântica/RAG; nada foi implantado | seção “Aplicação em IA” do `README.md` |

## ETL Pipelines — aulas 01–04

| Aula/tópico | Aplicação no projeto | Evidência verificável |
|---|---|---|
| 01 — ETL e ELT | ETL local em Pandas/Parquet e ELT cloud em SQL BigQuery | `pipelines/run_pipeline.py`, `pipelines/batch/` e `pipelines/cloud/` |
| 02 — Kafka e processamento em tempo real | producer/consumer Kafka, contrato JSON e alternativa file-sink reproduzível | `pipelines/streaming/` e relatórios em `logs/` |
| 03 — Cloud Data: S3, BigQuery e Data Lake | SOR/SOT/SPEC nos templates Glue e medalhão executável no BigQuery | `pipelines/batch/glue_jobs_template.py`, `infra/README.md` e `pipelines/cloud/` |
| 04 — FinOps | Informar/Otimizar/Operar, dry-run, bytes, particionamento, clustering e teto por job | `docs/FINOPS_E_MONITORAMENTO.md` e `reports/cloud_evidence/` |

## Limites da aderência

- Pandas/Parquet é a implementação local; Spark e Databricks são referências de
  escalabilidade, não componentes de produção declarados.
- BigQuery é a implementação cloud principal; Glue/S3 documentam a equivalência
  SOR/SOT/SPEC ensinada nas aulas.
- Data Mesh e banco vetorial são conceitos relacionados, não funcionalidades
  implantadas.
- A evidência central do desafio continua sendo a pipeline híbrida
  Bronze → Silver → Gold, sua qualidade e os produtos analíticos educacionais.
