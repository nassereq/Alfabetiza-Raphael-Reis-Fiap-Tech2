# FinOps e monitoramento

## Controles implementados

- Parquet e particionamento por execução no local;
- particionamento por ano e clustering por chaves no BigQuery;
- filtros aplicados na origem (`serie=2`, rede pública);
- amostra determinística de alunos somente no ambiente local;
- tabela completa de alunos mantida na implementação cloud;
- `maximum_bytes_billed` configurável no deploy;
- qualidade executada antes da Gold;
- Job IDs, bytes e estado persistidos como evidência.

## Estimativa e proteção de custo

O modo padrão de `deploy_bigquery_medallion` não cria recursos. Ele faz dry-run
das sete leituras públicas e registra a estimativa. O deploy exige `--apply`.
Use também um limite compatível com seu projeto:

```powershell
python -m pipelines.cloud.deploy_bigquery_medallion `
  --project-id seu-projeto `
  --max-bytes-billed 5000000000 `
  --apply
```

A consulta agregada de evidência já registrada processou menos de 1 MB. O maior
componente do deploy completo é a tabela `alunos`; o custo real deve ser lido no
JSON de dry-run antes da autorização.

## Observabilidade

| Sinal | Evidência |
|---|---|
| falhas | exit code e estado dos jobs |
| latência | `logs/pipeline_summary.json` |
| volume | relatórios Bronze/Silver e contagem de linhas |
| qualidade | `logs/quality_report.json` |
| streaming | relatório do producer/consumer |
| cloud | `reports/cloud_evidence/bigquery_medallion_*.json` |

Alertas recomendados para produção: falha de job, reprovação de qualidade,
queda de volume superior ao limite acordado e budget GCP próximo do teto.
