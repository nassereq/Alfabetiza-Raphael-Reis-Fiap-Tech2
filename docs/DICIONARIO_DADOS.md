# Dicionário de dados e proveniência

## Origem

- dataset: `basedosdados.br_inep_avaliacao_alfabetizacao`;
- diretório territorial: `basedosdados.br_bd_diretorios_brasil.municipio`;
- série: 2º ano do Ensino Fundamental;
- indicador municipal: rede `5` — pública estadual e municipal;
- alunos: redes estadual (`2`) e municipal (`3`).

## Entidades

| Entidade local | Tabela oficial | Transformação principal |
|---|---|---|
| `uf` | diretório + `uf` | dimensão territorial |
| `municipio` | diretório + `municipio` | nomes e códigos IBGE |
| `indicador_municipio` | `municipio` | `taxa_alfabetizacao` → `pct_alfabetizados` |
| `meta_brasil` | `meta_alfabetizacao_brasil` | UNPIVOT 2024–2030 |
| `meta_uf` | `meta_alfabetizacao_uf` | UNPIVOT e fallback Brasil |
| `meta_municipio` | `meta_alfabetizacao_municipio` | UNPIVOT e fallback UF |
| `alunos` | `alunos` | `proficiencia` → `proficiencia_saeb` |

## Chaves

| Chave | Tipo | Relação |
|---|---|---|
| `id_uf` | string de 2 dígitos | município → UF |
| `id_municipio` | string IBGE de 7 dígitos | fatos → município |
| `ano` | inteiro | indicador → meta |
| `id_aluno` | string | aluno por ano |

## Campos analíticos

| Campo | Significado |
|---|---|
| `pct_alfabetizados` | taxa oficial do indicador |
| `meta_pct` | meta operacional oficial para o ano |
| `nivel_meta` | `municipio`, `uf_fallback` ou `brasil_fallback` |
| `gap_meta_pct` | resultado menos meta, em pontos percentuais |
| `atingiu_meta` | verdadeiro quando o gap é não negativo |
| `ponto_corte` | referência 743 da escala Saeb |
| `proficiencia_saeb` | proficiência registrada para o aluno |

## Metadados técnicos

| Campo | Camada | Uso |
|---|---|---|
| `_data_ingestao` | Bronze | rastreabilidade da carga |
| `_fonte` | Bronze | origem do registro |
| `_modo` | Bronze local | batch ou streaming |
| `_data_processamento` | Silver | timestamp da transformação |

No modo local real, `alunos` é uma amostra determinística de linhas oficiais.
Ela não é sintética. No modo `sample`, todas as entidades são explicitamente
sintéticas e servem apenas para execução offline.
