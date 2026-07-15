# Roteiro do vídeo executivo — até 5 minutos

Este roteiro acompanha os nove slides da apresentação. A duração estimada é
**4 minutos e 55 segundos**. Fale com calma e use os slides como apoio visual;
não leia códigos nem nomes de arquivos durante a gravação.

## Slide 1 — Abertura · 0:00–0:15

> Olá. Eu sou Raphael Reis e vou apresentar uma pipeline híbrida de dados para
> transformar informações públicas de alfabetização em evidências úteis para a
> gestão educacional.

## Slide 2 — Problema · 0:15–0:50

> O ponto de partida é o Compromisso Nacional Criança Alfabetizada. A
> referência é 743 pontos na escala Saeb e o foco é o segundo ano do ensino
> fundamental. O problema de engenharia aparece porque resultados, metas,
> território e registros de alunos estão fragmentados. Sem integrá-los, a
> liderança não consegue priorizar ações com segurança.

## Slide 3 — Fontes · 0:50–1:20

> A solução integra as sete entidades pedidas no desafio, todas vindas de
> tabelas oficiais: UF, municípios, três níveis de meta, alunos e o indicador.
> Para desenvolvimento local eu uso uma amostra determinística dos alunos
> oficiais. No BigQuery, a arquitetura trabalha com a tabela completa.

## Slide 4 — Fluxo · 1:20–2:10

> O fluxo começa com ingestão híbrida: batch para o histórico e eventos para
> atualizações. A Bronze preserva o dado bruto e cada execução. A Silver
> padroniza tipos, remove duplicidades e integra chaves e metas. Em seguida
> entram doze controles automáticos. Só quando todos passam a Gold é publicada.
> Essa barreira evita que dados inconsistentes cheguem aos relatórios.

## Slide 5 — Camadas · 2:10–2:40

> A lógica da medalhão é simples. A Bronze prioriza rastreabilidade. A Silver
> transforma o bruto em informação confiável e integrada. A Gold organiza
> produtos diretamente consumíveis: indicador municipal, comparação entre meta
> e resultado e evolução temporal em diferentes níveis territoriais.

## Slide 6 — Resultado nacional · 2:40–3:20

> Na visão nacional, a média municipal passou de 60,47 por cento em 2023 para
> 63,17 por cento em 2024, um avanço de 2,7 pontos percentuais. Em 2024 a base
> cobre 5.516 municípios e 53,3 por cento deles atingiram sua meta de
> referência. A Gold transforma milhares de linhas em uma leitura executiva
> imediata.

## Slide 7 — Desigualdade territorial · 3:20–3:55

> A dimensão territorial revela o ponto mais importante para a política
> pública: os resultados são muito desiguais. Entre os estados exibidos, a
> amplitude chega a 53,7 pontos percentuais. Assim, a Gold ajuda a identificar
> onde a intervenção precisa ser priorizada, em vez de olhar apenas para uma
> média nacional.

## Slide 8 — Confiabilidade e custo · 3:55–4:25

> A solução também foi desenhada para ser confiável e econômica. As doze
> validações passaram. Na nuvem, a arquitetura está separada em três datasets
> BigQuery. O dry-run estimou cerca de 272 megabytes de leitura.
> Particionamento, clustering e limite de bytes por job ajudam a controlar
> desempenho e custo.

## Slide 9 — Valor e encerramento · 4:25–4:55

> Em resumo, a pipeline transforma dados públicos fragmentados em uma base
> confiável para gestão e análise. Ela permite priorizar territórios, acompanhar
> metas e estudar desigualdades. A mesma Gold também pode sustentar modelos
> preditivos e análises de vulnerabilidade. O objetivo final é simples:
> transformar dados integrados em ação educacional. Obrigado.

## Checklist de gravação

- [ ] Usar modo apresentação e gravar em 16:9.
- [ ] Manter a câmera na altura dos olhos e o áudio sem eco.
- [ ] Não ultrapassar cinco minutos.
- [ ] Não abrir código durante o vídeo.
- [ ] Pausar brevemente na troca dos slides 4, 6 e 7.
- [ ] Conferir se percentuais e gráficos permanecem legíveis no vídeo final.
- [ ] Publicar o vídeo e inserir o link no README.
