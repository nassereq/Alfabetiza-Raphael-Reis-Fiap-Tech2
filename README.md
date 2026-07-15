# Tech Challenge Fase 2 — Pipeline Híbrida de Alfabetização

**Aluno:** Raphael Nasser Capistrano Reis

**RM:** 373863

**Curso:** POSTECH / FIAP — AI Scientist

**Repositório de entrega:** https://github.com/nassereq/Alfabetiza-Raphael-Reis-Fiap-Tech2

Pipeline de engenharia de dados **batch + streaming**, em arquitetura medalhão
**Bronze → Silver → Gold**, para análise do Indicador Criança Alfabetizada.

## Problema de negócio

O Compromisso Nacional Criança Alfabetizada busca garantir a alfabetização até
o final do 2º ano do ensino fundamental. A Pesquisa Alfabetiza Brasil definiu
**743 pontos na escala Saeb** como referência para considerar uma criança
alfabetizada. Integrar resultados, metas, território e dados de alunos permite
acompanhar desigualdades e orientar políticas públicas.

O enunciado apresenta a aspiração de universalização até 2030. As tabelas
oficiais atualmente publicadas na Base dos Dados trazem uma trajetória
operacional própria — inclusive `meta_alfabetizacao_2030 = 80` em várias
entidades. A pipeline preserva os valores oficiais e não substitui metas por
números sintéticos no fluxo real.

## Fontes e proveniência

Dataset principal: `basedosdados.br_inep_avaliacao_alfabetizacao`.

| Entidade exigida | Tabela oficial | Uso |
|---|---|---|
| UF | `uf` | dimensão e resultado estadual |
| Município | `br_bd_diretorios_brasil.municipio` | nomes e chaves territoriais |
| Indicador municipal | `municipio` | taxa observada de alfabetização |
| Meta Brasil | `meta_alfabetizacao_brasil` | trajetória 2024–2030 |
| Meta por UF | `meta_alfabetizacao_uf` | trajetória estadual |
| Meta por município | `meta_alfabetizacao_municipio` | trajetória municipal |
| Dados de alunos | `alunos` | proficiência, presença e alfabetização |

No processamento local, alunos são uma **amostra determinística de registros
oficiais**, com limite configurável por município. No BigQuery, a camada
medalhão usa a tabela oficial completa. Os dados sintéticos existem somente no
modo `sample`, destinado a testes offline.

## Arquitetura e fluxo de dados

```mermaid
flowchart LR
  subgraph Origens
    BD[(Base dos Dados / BigQuery)]
    EV[Eventos de atualização]
  end
  subgraph Ingestao[Ingestão híbrida]
    BATCH[Batch periódico]
    STREAM[Kafka ou file-sink]
  end
  subgraph Medalhao[Arquitetura Medalhão]
    BR[Bronze append-only]
    SI[Silver tratada e integrada]
    GO[Gold analítica]
  end
  BD --> BATCH --> BR
  EV --> STREAM --> BR
  BR --> SI --> GO
  GO --> BI[Dashboards]
  GO --> ST[Análises estatísticas]
  GO --> ML[Machine Learning]
```

1. O batch consulta as sete entidades oficiais e adiciona metadados técnicos.
2. O streaming simula atualizações quase em tempo real e grava eventos brutos.
3. A Bronze é append-only e preserva cada execução em um `run_id`.
4. A Silver tipa, limpa, deduplica, valida chaves e integra indicador × meta.
5. A qualidade bloqueia a publicação caso algum controle obrigatório falhe.
6. A Gold produz indicador municipal, meta × resultado e evolução temporal.

## Camadas

| Camada | Conteúdo |
|---|---|
| Bronze | dados brutos, `_data_ingestao`, `_fonte`, `_modo`, `dt` e `run_id` |
| Silver | tipos, nulos, deduplicação, FKs, dimensões e integração |
| Gold | produtos prontos para BI, estatística e IA |

Produtos Gold:

- `indicador_alfabetizacao_municipio`;
- `comparativo_meta_resultado_uf` e `_brasil`;
- `evolucao_temporal_municipio`, `_uf` e `_brasil`.

## Tecnologias e justificativas

| Tecnologia | Papel | Justificativa |
|---|---|---|
| Python, Pandas e PyArrow | pipeline local | reprodutibilidade e baixo custo |
| Parquet particionado | lake local | compressão e menor leitura |
| GCP BigQuery | medalhão cloud | integração direta com a Base dos Dados |
| Kafka / file-sink | streaming | desacoplamento e demonstração offline |
| JSON | eventos | formato interoperável e auditável |
| MySQL | modelo relacional complementar | exercício de dimensões e chaves |

## Aderência à Fase 2 — Data Prepare / CRISP-DM

O projeto materializa a etapa de preparação dos dados do CRISP-DM: entende a
origem, avalia qualidade, integra entidades, registra limitações e publica
produtos prontos para análise. A correspondência com as disciplinas é:

| Disciplina | Aplicação no projeto | Evidência principal |
|---|---|---|
| Arquitetura de Big Data | lake local, medalhão e analítico BigQuery em um lakehouse pragmático | `docs/ARQUITETURA.md` e `notebooks/` |
| Banco de dados relacionais | dimensões UF/município, fatos de indicador/metas, FKs, índices e SQL analítico | `sql/01_dimensoes_mysql.sql` |
| NoSQL | eventos documentais JSON e persistência poliglota com Kafka ou file-sink | `pipelines/streaming/` |
| ETL Pipelines | batch + streaming, ETL/ELT, SOR/SOT/SPEC, qualidade e FinOps | `pipelines/`, `quality/` e `docs/FINOPS_E_MONITORAMENTO.md` |

O mapa aula por aula, com conceitos e evidências verificáveis, está em
[`references/MAPA_AULAS.md`](references/MAPA_AULAS.md). Spark, Databricks, Data
Mesh e banco vetorial são referências didáticas ou extensões futuras; não são
apresentados como componentes implantados.

## Decisões arquiteturais e trade-offs

| Decisão | Benefício | Custo/limitação |
|---|---|---|
| Batch para histórico | simples e econômico | menor frescor |
| Streaming para atualizações | baixa latência | maior complexidade operacional |
| Parquet/Data Lake local | barato e portátil | menos recursos SQL ad-hoc |
| BigQuery na cloud | serverless, escalável e próximo da fonte | custo por bytes lidos |
| Amostra oficial de alunos no local | reduz download e memória | não representa o volume integral |
| Alunos completos no cloud | fidelidade analítica | maior armazenamento/processamento |

A solução combina **ETL local** — extração, tratamento e gravação em Parquet —
com **ELT no BigQuery**, onde os dados são carregados e transformados próximos
ao armazenamento analítico. Nos templates AWS da disciplina, a equivalência é
SOR = Bronze, SOT = Silver e SPEC = Gold.

Os eventos de atualização usam documentos JSON, enquanto os históricos e
produtos analíticos usam Parquet/BigQuery. Essa persistência poliglota escolhe o
modelo adequado para cada acesso. Kafka oferece desacoplamento e escala, mas
exige operação de brokers; o file-sink preserva o contrato do evento e torna a
demonstração local reproduzível sem infraestrutura adicional.

## Execução local

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Demonstração offline

```powershell
python -m pipelines.run_pipeline --fonte sample --with-streaming
python -m pipelines.monitor_health
```

### Fluxo real — Base dos Dados

Configure um projeto GCP com BigQuery habilitado e autenticação da Base dos
Dados. O limite local de alunos pode ser aumentado conforme a memória disponível.

```powershell
$env:BD_BILLING_PROJECT_ID="seu-projeto-gcp"
python -m pipelines.batch.fetch_basedosdados --alunos-por-municipio 5
python -m pipelines.run_pipeline --fonte raw --with-streaming
python -m pipelines.monitor_health
```

## Implementação cloud — GCP BigQuery

O script abaixo cria datasets separados e materializa a pipeline completa:

- `<prefix>_bronze`;
- `<prefix>_silver`;
- `<prefix>_gold`.

O modo padrão é seguro e apenas prepara/valida o plano. `--apply` cria ou
atualiza recursos no projeto informado e registra Job IDs em
`reports/cloud_evidence/`.

```powershell
$env:BD_BILLING_PROJECT_ID="seu-projeto-gcp"
python -m pipelines.cloud.deploy_bigquery_medallion --prefix alfabetiza_tech2

# Após revisar projeto e estimativa:
python -m pipelines.cloud.deploy_bigquery_medallion `
  --prefix alfabetiza_tech2 `
  --max-bytes-billed 5000000000 `
  --apply
```

Detalhes operacionais: [`infra/README.md`](infra/README.md).

## Qualidade e governança

`python -m quality.validate` verifica:

- duplicidade em chaves naturais;
- valores ausentes em campos obrigatórios;
- município → UF, indicador → município e aluno → município;
- cobertura de meta oficial por ano e município;
- consistência da integração Silver.

Uma reprovação encerra a execução antes da Gold. O dicionário e a proveniência
estão em [`docs/DICIONARIO_DADOS.md`](docs/DICIONARIO_DADOS.md).

## Monitoramento e FinOps

O health check lê latência, volume, qualidade e presença das tabelas Gold.
Relatórios de execução ficam em `logs/`.

Práticas de redução de custo:

- Parquet e particionamento por data/ano;
- clustering BigQuery por município/UF;
- filtros de série e rede na origem;
- amostra determinística de alunos somente no ambiente local;
- BigQuery serverless, sem cluster ocioso;
- `maximum_bytes_billed` antes do deploy;
- validação antes de materializar a Gold.

Estimativa: a consulta agregada já executada processou menos de 1 MB. O plano
completo mais recente avaliou 21 operações e estimou **271.787.772 bytes** de
leitura, sem materializar recursos. O dry-run e o limite de bytes reduzem o
risco de gastos acidentais. Mais detalhes em
[`docs/FINOPS_E_MONITORAMENTO.md`](docs/FINOPS_E_MONITORAMENTO.md).

## Aplicação em IA

A Gold pode alimentar:

- modelos de predição da taxa de alfabetização municipal;
- clusters de vulnerabilidade e análise de desigualdade territorial;
- priorização de municípios abaixo da meta;
- avaliação de políticas públicas baseada em evidências.

Dados individuais devem ser usados com minimização, controle de acesso e
finalidade educacional compatível; modelos públicos devem preferir agregações.

## Git e entrega

O histórico preserva commits descritivos e branches por funcionalidade. As
mudanças desta versão devem ser publicadas em uma nova branch e integradas por
Pull Request ao novo repositório do aluno. Consulte
[`docs/GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md) e
[`docs/ACOES_PENDENTES_USUARIO.md`](docs/ACOES_PENDENTES_USUARIO.md).

## Vídeo executivo

O roteiro de até cinco minutos está em [`docs/ROTEIRO_VIDEO.md`](docs/ROTEIRO_VIDEO.md)
e os slides em
[`docs/Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx`](docs/Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx).
O link do vídeo deve ser inserido aqui após a gravação.

**Link do vídeo:** aguardando gravação do aluno.
