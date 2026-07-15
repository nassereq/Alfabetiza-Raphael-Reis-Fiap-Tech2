# FinOps e monitoramento

## FinOps: Informar, Otimizar e Operar

### Informar

- cada dry-run registra projeto, operação, bytes estimados e horário;
- execuções aplicadas registram Job IDs e estados sem armazenar credenciais;
- relatórios locais registram duração, volume e resultado da qualidade;
- o custo deve ser atribuído pelos labels de projeto e camada no BigQuery.

### Otimizar

- Parquet reduz armazenamento e leitura no ambiente local;
- partições por execução/ano evitam varreduras desnecessárias;
- clustering por município e UF aproxima os dados dos filtros mais frequentes;
- filtros de `serie=2` e rede pública são aplicados já na origem;
- a amostra determinística de alunos limita custo e memória somente no local;
- BigQuery serverless evita cluster provisionado e ocioso.

### Operar

- `maximum_bytes_billed` impõe teto por job;
- o modo padrão é dry-run e a materialização exige `--apply` explícito;
- o gate de qualidade interrompe a publicação antes de produzir uma Gold ruim;
- monitoramento acompanha falhas, latência, volume e qualidade;
- budgets e alertas GCP são recomendados antes de uma rotina agendada.

## Riscos de custo e mitigação

| Risco | Mitigação adotada |
|---|---|
| consulta sem filtro | filtros na origem, particionamento e clustering |
| leitura integral acidental | dry-run e `maximum_bytes_billed` |
| over-provisioning | BigQuery serverless e processamento local sob demanda |
| egress entre provedores/regiões | processamento próximo à Base dos Dados no BigQuery e mesma localização dos datasets |
| microdados volumosos | amostra determinística local; acesso completo somente no desenho cloud autorizado |
| reprocessamento desnecessário | Bronze particionada e evidências por execução |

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

A consulta agregada de evidência já registrada processou menos de 1 MB. O
dry-run completo mais recente avaliou 21 operações e estimou 271.787.772 bytes.
O maior componente potencial é a tabela `alunos`; a estimativa deve ser revisada
novamente se o projeto, o SQL ou o prefixo forem alterados.

## Observabilidade

| Sinal | Evidência |
|---|---|
| falhas | exit code e estado dos jobs |
| latência | `logs/pipeline_summary.json` |
| volume | relatórios Bronze/Silver e contagem de linhas |
| qualidade | `logs/quality_report.json` |
| streaming | relatório do producer/consumer, volume e latência |
| cloud | `reports/cloud_evidence/bigquery_medallion_*.json` |

Alertas recomendados para produção: falha de job, reprovação de qualidade,
queda de volume superior ao limite acordado, aumento de latência, consumer lag
no Kafka e budget GCP próximo do teto. Consumer lag é uma recomendação
operacional para Kafka real; o file-sink local não simula essa métrica.
