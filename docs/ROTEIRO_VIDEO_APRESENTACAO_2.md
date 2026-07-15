# Roteiro curto do vídeo — Apresentação 2

**Duração prevista:** aproximadamente 4min40s a 4min55s  
**Apresentador:** Raphael Nasser Capistrano Reis — RM 373863

Use este texto como guia. Não é necessário decorar palavra por palavra: mantenha
as ideias principais e fale olhando para a câmera sempre que possível.

## Slide 1 — Abertura · 0:00–0:15

> Olá, eu sou Raphael Nasser. Neste projeto, eu parti de uma
> pergunta: como transformar dados públicos de alfabetização, que chegam
> separados e desestruturados, em uma avaliação confiável?

## Slide 2 — Problema de gestão · 0:15–0:45

> O problema começa antes da tecnologia. Resultados, metas, territórios e dados
> dos alunos estão em fontes diferentes. Para a gestão, o importante é saber onde
> houve avanço, onde a meta não foi atingida e onde agir primeiro. A referência do
> compromisso é a alfabetização no segundo ano, considerando o ponto de corte de
> 743 pontos na escala Saeb.

## Slide 3 — Conceitos aprendidos · 0:45–1:15

> Eu usei as quatro disciplinas da Fase 2 para orientar as decisões do projeto.
> Arquitetura definiu onde os dados seriam armazenados. Banco relacional trouxe
> estrutura e integridade. NoSQL ajudou na representação dos eventos em JSON. E
> ETL e ELT organizaram a ingestão, as transformações, a operação e o controle de
> custo. O principal aprendizado foi entender o problema antes de escolher as
> ferramentas.

## Slide 4 — Dados utilizados · 1:15–1:40

> Eu integrei sete entidades oficiais: unidades federativas, municípios, indicador
> municipal, metas do Brasil, dos estados e dos municípios, além dos alunos. Eu
> organizei essas entidades em quatro grupos: território, compromisso, resultado
> e contexto. O cuidado principal foi respeitar o nível de detalhe de cada tabela
> para evitar duplicidades e comparações incorretas.

## Slide 5 — Funcionamento da pipeline · 1:40–2:15

> O histórico entra em processamento batch, enquanto as atualizações são
> representadas por eventos. Na Bronze, eu preservo os dados brutos e os
> metadados de ingestão. Na Silver, eu padronizo tipos, valido chaves e integro
> indicadores e metas. Depois, a pipeline executa doze verificações automáticas.
> A Gold só é publicada quando todas passam, impedindo que dados inconsistentes
> cheguem aos relatórios.

## Slide 6 — Decisões e limites · 2:15–2:50

> Eu procurei deixar claro o que foi realmente implementado. A solução combina
> Parquet local com uma arquitetura analítica no BigQuery. Neste volume, usei
> Pandas e SQL de forma reproduzível; Spark e Databricks são possibilidades de
> escala, mas não foram implantados. Os eventos utilizam documentos JSON, com
> Kafka ou uma alternativa local em arquivo. Data Mesh e banco vetorial aparecem
> como conceitos estudados e possíveis evoluções, não como entregas atuais.

## Slide 7 — Qualidade e integridade · 2:50–3:20

> A confiabilidade foi construída em duas frentes. No modelo relacional, as
> chaves primárias evitam duplicidade, as chaves estrangeiras preservam os
> relacionamentos e os índices apoiam as consultas. Na pipeline, as regras
> verificam schema, tipos, nulos, duplicidades, faixas válidas, cobertura
> territorial e coerência entre indicador e meta. Nesta execução, as doze regras
> foram aprovadas.

## Slide 8 — Resultado nacional · 3:20–3:55

> Na visão nacional, a taxa média municipal passou de 60,47 por cento em 2023
> para 63,17 por cento em 2024, um avanço de 2,7 pontos percentuais. A análise
> cobre 5.516 municípios, mas somente 53,3 por cento atingiram a meta. Isso mostra
> que houve evolução, mas quase metade dos municípios ainda precisa de atenção.

## Slide 9 — Desigualdade territorial · 3:55–4:25

> Quando eu separo os resultados por estado, percebo que a média nacional não
> conta toda a história. Entre os estados mostrados, existe uma diferença de 53,7
> pontos percentuais. Portanto, embora a política seja nacional, as prioridades e
> as ações precisam considerar as diferentes realidades territoriais.

## Slide 10 — Encerramento · 4:25–4:55

> O principal aprendizado desta fase é que preparar os dados faz parte do
> trabalho central da ciência de dados. Qualidade, integridade, escala e custo
> precisam ser considerados desde o início. A solução entrega dados integrados,
> evidências confiáveis e informações que podem apoiar ações educacionais. No
> futuro, a Gold também pode apoiar aplicações de inteligência artificial, sempre
> com governança e preferência por dados agregados. Obrigado.

## Lembretes para a gravação

- Fale com calma e faça uma pequena pausa ao trocar de slide.
- Não leia todos os textos exibidos; explique apenas a mensagem central.
- Destaque os números dos slides 8 e 9 sem acelerar a fala.
- Mantenha sua câmera em um canto que não cubra títulos ou gráficos.
- Faça um teste e confirme que o vídeo não ultrapassa cinco minutos.
