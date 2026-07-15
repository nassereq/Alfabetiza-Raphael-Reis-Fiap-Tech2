# Arquitetura da solução

## Visão geral

```mermaid
flowchart LR
  BD[(Base dos Dados / BigQuery)] --> B[Batch]
  E[Eventos JSON] --> K[Kafka ou file-sink]
  B --> BR[Bronze append-only]
  K --> BR
  BR --> SI[Silver tratada]
  SI --> Q{Qualidade OK?}
  Q -->|sim| GO[Gold analítica]
  Q -->|não| X[Interrompe publicação]
  GO --> BI[BI / Estatística / IA]
```

## Implementações equivalentes

| Ambiente | Armazenamento/processamento | Objetivo |
|---|---|---|
| Local | CSV → Parquet/Pandas | desenvolvimento reproduzível e barato |
| GCP | BigQuery Bronze/Silver/Gold | implementação cloud escalável |

## Bronze

- local: `dt=YYYY-MM-DD/run_id=<timestamp>/part-000.parquet`;
- cloud: cópias das sete entidades oficiais com `_data_ingestao` e `_fonte`;
- nenhuma execução local remove a partição anterior.

## Silver

- dimensões UF e município com nomes oficiais;
- indicador municipal da rede pública, 2º ano;
- metas 2024–2030 normalizadas do formato largo para o longo;
- hierarquia de cobertura: município → UF → Brasil, sempre marcada em
  `nivel_meta`;
- alunos tipados e relacionados ao município;
- integração indicador × meta.

## Gold

1. indicador de alfabetização por município;
2. comparação meta × resultado por município, UF e Brasil;
3. evolução temporal municipal, estadual e nacional.

## Trade-offs

| Tema | Decisão |
|---|---|
| Batch × streaming | histórico em batch; atualizações como eventos |
| Local × cloud | Parquet para desenvolvimento; BigQuery para escala |
| Custo × completude | alunos amostrados localmente e completos no cloud |
| Meta ausente × cobertura | fallback oficial hierárquico com proveniência explícita |
| Frescor × simplicidade | execução periódica; streaming pode ser ativado quando necessário |

## Segurança e governança

- datasets separados por camada;
- IAM de menor privilégio;
- sem credenciais no Git;
- Job IDs e bytes processados como evidência;
- dados de alunos restritos; consumo público preferencialmente agregado.
