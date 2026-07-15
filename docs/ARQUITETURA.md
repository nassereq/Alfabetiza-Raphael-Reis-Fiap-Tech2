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

## Lake, warehouse e lakehouse pragmático

No ambiente local, Bronze e Silver funcionam como um **Data Lake**: arquivos
Parquet preservam histórico, aceitam evolução do dado e evitam o custo de um
servidor dedicado. A Gold tem comportamento de **Data Warehouse analítico**:
estrutura estável, regras de negócio e produtos orientados a consultas.

No GCP, o BigQuery reúne armazenamento e processamento serverless nas três
camadas. O projeto chama essa combinação de **lakehouse pragmático** porque une
rastreabilidade de lake e consumo governado de warehouse, sem afirmar que usa
Delta Lake, Databricks ou todos os recursos de uma plataforma lakehouse
comercial.

## ETL/ELT híbrido

- local: ETL em Python/Pandas, com extração, transformação e carga em Parquet;
- cloud: ELT no BigQuery, carregando e transformando próximo ao armazenamento;
- streaming: eventos documentais entram na Bronze e seguem as mesmas regras de
  qualidade antes da Gold.

Nos templates Glue usados como ponte didática, **SOR = Bronze**, **SOT =
Silver** e **SPEC = Gold**. Esses templates demonstram portabilidade conceitual;
a implantação principal de cloud deste repositório é BigQuery.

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

## Modelo dimensional

A leitura relacional segue uma estrela educacional inspirada em Kimball:

- `dim_uf` e `dim_municipio` descrevem o território;
- `fato_indicador_municipio` registra o resultado observado por ano;
- fatos de meta Brasil, UF e município registram as referências anuais;
- a Gold materializa comparações e evolução para reduzir trabalho do consumidor.

As chaves primárias evitam duplicidade no grão anual e as chaves estrangeiras
protegem a relação município → UF. Índices nas chaves de junção aceleram filtros
territoriais e comparações entre meta e resultado. O modelo completo e exemplos
SQL estão em `sql/01_dimensoes_mysql.sql`.

## Persistência poliglota e streaming

Atualizações do indicador são documentos JSON com metadados de evento, modelo
adequado para transporte e evolução de schema. Histórico e produtos analíticos
ficam em Parquet ou BigQuery, mais adequados a varreduras colunares e agregações.
Essa combinação caracteriza **persistência poliglota**.

Kafka desacopla produtores e consumidores e permite escala, mas exige brokers,
retenção e acompanhamento de consumer lag. O file-sink implementa o mesmo
contrato de evento para uma demonstração offline simples; ele não é apresentado
como substituto de um broker em produção.

## Produto de dados e ownership

O domínio educacional publica o produto **Indicador Criança Alfabetizada** com
grão, proveniência, dicionário e contrato de qualidade explícitos. Essa noção de
produto e ownership aproveita princípios de Data Mesh sem implementar uma malha
organizacional completa, que estaria fora do escopo do desafio.

## Trade-offs

| Tema | Decisão |
|---|---|
| Batch × streaming | histórico em batch; atualizações como eventos |
| Local × cloud | Parquet para desenvolvimento; BigQuery para escala |
| Custo × completude | alunos amostrados localmente e completos no cloud |
| Meta ausente × cobertura | fallback oficial hierárquico com proveniência explícita |
| Frescor × simplicidade | execução periódica; streaming pode ser ativado quando necessário |
| Kafka × file-sink | broker para escala; arquivo para demonstração reproduzível |
| Pandas × Spark | Pandas atende ao volume local; Spark permanece extensão para maior escala |

## Segurança e governança

- datasets separados por camada;
- IAM de menor privilégio;
- sem credenciais no Git;
- Job IDs e bytes processados como evidência;
- dados de alunos restritos; consumo público preferencialmente agregado.
