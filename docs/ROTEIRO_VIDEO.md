# Roteiro do vídeo executivo — até 5 minutos

**Apresentador:** Raphael Nasser Capistrano Reis — RM 373863

**Duração estimada:** 4 minutos e 55 segundos

**Formato:** apresentação em 16:9, com a imagem do aluno em um canto da tela.

Use os slides como apoio visual e fale para gestores e stakeholders. Não abra
código durante o vídeo. Mantenha a câmera pequena, sem cobrir títulos, números
ou gráficos; confira o enquadramento antes de iniciar a gravação.

## Slide 1 — Abertura · 0:00–0:15

**Mostrar na tela:** capa completa; sua imagem deve permanecer visível.

> Olá. Eu sou Raphael Nasser Capistrano Reis e vou apresentar a pipeline híbrida
> que construí para transformar dados públicos de alfabetização em evidências
> úteis para a gestão educacional.

## Slide 2 — Problema de negócio · 0:15–0:50

**Mostrar na tela:** destaque visualmente 743 pontos, 2º ano e 2030.

> Eu parti do Compromisso Nacional Criança Alfabetizada. A referência é 743
> pontos na escala Saeb, com foco no segundo ano do ensino fundamental. O
> problema é que resultados, metas, território e registros de alunos chegam
> separados. Eu construí a integração para que a liderança consiga enxergar
> avanço, distância da meta e prioridade de atuação com mais segurança.

## Slide 3 — Fontes e entidades · 0:50–1:20

**Mostrar na tela:** destaque visualmente os sete blocos de entidades e depois
as caixas “local” e “cloud”.

> Eu integrei sete entidades analíticas baseadas em tabelas oficiais: UF,
> municípios, indicador municipal, três níveis de meta e alunos. No ambiente
> local eu uso uma amostra determinística de alunos oficiais para controlar
> custo e memória. No desenho BigQuery, eu mantenho a tabela completa.

## Slide 4 — Arquitetura da pipeline · 1:20–2:10

**Mostrar na tela:** siga o fluxo da esquerda para a direita e pare no gate de
qualidade antes da Gold.

> Eu desenhei um fluxo ETL e ELT híbrido. O batch traz o histórico e os eventos
> representam atualizações. Na Bronze eu preservo o dado bruto e cada execução.
> Na Silver eu padronizo tipos, removo duplicidades e integro chaves e metas.
> Depois eu executo doze controles automáticos. Somente quando todos passam eu
> publico a Gold. Se a qualidade falhar, a execução é interrompida antes que um
> dado inconsistente chegue aos relatórios.

## Slide 5 — Bronze, Silver e Gold · 2:10–2:40

**Mostrar na tela:** aponte uma camada por vez e termine nos três produtos Gold.

> Eu organizei a solução na arquitetura medalhão. A Bronze prioriza
> rastreabilidade, a Silver transforma o bruto em informação confiável e a Gold
> entrega indicador municipal, comparação entre meta e resultado e evolução
> temporal. Parquet no ambiente local e BigQuery no analítico formam um
> lakehouse pragmático: histórico preservado e consumo governado.

## Slide 6 — Resultado nacional · 2:40–3:20

**Mostrar na tela:** primeiro o gráfico 2023–2024; depois os três cartões de KPI.

> A partir da Gold, eu obtive uma leitura nacional direta. A média municipal
> passou de 60,47 por cento em 2023 para 63,17 por cento em 2024, avanço de 2,7
> pontos percentuais. Em 2024 a base cobre 5.516 municípios e 53,3 por cento
> deles atingiram a meta de referência. Assim, eu transformo milhares de linhas
> em informação executiva pronta para decisão.

## Slide 7 — Desigualdade territorial · 3:20–3:55

**Mostrar na tela:** compare as barras dos estados e finalize no cartão da
amplitude territorial.

> Eu também usei a Gold para evidenciar desigualdades territoriais. Entre os
> estados exibidos, a amplitude chega a 53,7 pontos percentuais. Essa visão
> permite sair da média nacional e identificar onde a intervenção educacional
> precisa ser priorizada.

## Slide 8 — Qualidade, cloud e FinOps · 3:55–4:25

**Mostrar na tela:** destaque 12 de 12 regras, os três datasets e os 272 MB do
dry-run; depois percorra os três cartões inferiores.

> Eu incorporei qualidade e controle de custo ao desenho. As doze validações
> passaram. O BigQuery está separado em Bronze, Silver e Gold, e o dry-run
> estimou cerca de 272 megabytes sem criar recursos. No FinOps eu informo o
> consumo, otimizo com partições e clustering e opero com limite de bytes por
> job, reduzindo o risco de gastos acidentais.

## Slide 9 — Valor e potencial de IA · 4:25–4:55

**Mostrar na tela:** percorra Gestão, Análise e Potencial de IA; encerre olhando
para a câmera.

> Com isso, eu entrego uma base confiável para priorizar territórios, acompanhar
> metas e estudar desigualdades. A Gold também pode apoiar modelos preditivos e
> análises de vulnerabilidade, sempre com governança e preferência por dados
> agregados. O valor final é transformar dados integrados em ação educacional.
> Obrigado.

## Checklist de gravação

- [ ] Usar modo apresentação em 16:9 e gravar com resolução mínima de 1080p.
- [ ] Manter a imagem do aluno pequena em um canto, sem cobrir títulos ou KPIs.
- [ ] Testar microfone, iluminação, enquadramento e ausência de eco.
- [ ] Fazer uma gravação de teste e confirmar duração entre 4min30s e 5min.
- [ ] Não abrir código, terminal, dados individuais ou notificações pessoais.
- [ ] Pausar brevemente nas trocas dos slides 4, 6, 7 e 8.
- [ ] Conferir se percentuais e gráficos continuam legíveis no arquivo final.
- [ ] Publicar em YouTube não listado ou Drive com acesso por link.
- [ ] Testar o link em janela anônima e inseri-lo no README.
