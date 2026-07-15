# Infraestrutura cloud — GCP BigQuery

## Recursos

O deploy cria três datasets no projeto informado:

| Dataset | Função |
|---|---|
| `<prefix>_bronze` | cópia bruta, metadados e histórico de origem |
| `<prefix>_silver` | dimensões, limpeza, metas normalizadas e integração |
| `<prefix>_gold` | indicador, comparativos e evolução temporal |

As tabelas de grande volume são particionadas por ano e clusterizadas por
município, UF ou rede. Todos os recursos recebem labels de projeto e camada.

## Deploy seguro

```powershell
$env:BD_BILLING_PROJECT_ID="seu-projeto-gcp"

# Valida e estima somente leituras das fontes; não cria recursos.
python -m pipelines.cloud.deploy_bigquery_medallion --prefix alfabetiza_tech2

# Materializa após revisão.
python -m pipelines.cloud.deploy_bigquery_medallion `
  --prefix alfabetiza_tech2 `
  --max-bytes-billed 5000000000 `
  --apply
```

O resultado fica em `reports/cloud_evidence/bigquery_medallion_*.json`, com
modo, bytes processados, SQL e Job ID de cada etapa.

## Permissões mínimas

- BigQuery Job User no projeto de billing;
- BigQuery Data Editor apenas nos três datasets da solução;
- leitura nos datasets públicos da Base dos Dados.

Não grave chaves JSON no repositório. Prefira credenciais de usuário ou service
account com menor privilégio.

## Operação e alertas

- agendar batch diário/semanal com BigQuery Scheduled Queries ou Cloud Scheduler;
- alertar falhas dos jobs no Cloud Logging;
- comparar volume atual com execução anterior;
- bloquear Gold quando a qualidade reprovar;
- configurar budget e alerta de custo no projeto GCP.
