# TO-DO final — Tech Challenge FIAP Fase 2

Lista consolidada para fechar a entrega sem reescrever a pipeline. Os itens estão
ordenados por prioridade e distinguem trabalho no repositório de ações que
dependem do aluno.

## Estado já validado

- [x] Pipeline híbrida batch + streaming implementada.
- [x] Arquitetura medalhão Bronze, Silver e Gold implementada localmente.
- [x] Sete entidades analíticas documentadas: UF, município, indicador
  municipal, metas Brasil/UF/município e alunos.
- [x] Gate de qualidade executado antes da publicação da Gold.
- [x] Producer Kafka com alternativa file-sink e eventos JSON documentais.
- [x] Modelo SQL dimensional com dimensões, fatos, PKs, FKs, índices e view
  analítica `vw_meta_vs_resultado_municipio`.
- [x] Templates Glue já relacionam SOR = Bronze, SOT = Silver e SPEC = Gold.
- [x] Deploy BigQuery possui modo seguro, limite de bytes e `--apply` explícito.
- [x] Dry-run BigQuery registrado para o projeto
  `alfabetiza-fiap-t-challenge-2`: 21 operações e 271.787.772 bytes estimados.
- [x] README, roteiro executivo e apresentação de nove slides existentes.
- [x] `.env`, credenciais, dados brutos, Bronze/Silver locais e logs protegidos
  pelo `.gitignore`.
- [x] Branch de entrega: `feat/conformidade-tech-challenge-2`.

## P0 — Identificação da entrega

- [x] Nome informado: **Raphael Nasser Capistrano Reis**.
- [x] RM informado: **373863**.
- [ ] Confirmar a turma.
- [ ] Confirmar se o trabalho é individual; se não for, informar os integrantes.
- [x] Aplicar nome completo e RM no README, capa dos slides e roteiro.
- [ ] Aplicar turma e condição individual/grupo após a confirmação do aluno.

## P0 — Conformidade didática da Fase 2

- [ ] **Opcional, não bloqueante:** disponibilizar o PDF consolidado
  `Fase 2 Completa - Arquitetura, BD Relac, NoSQL, ETL.pdf` ou confirmar seu
  caminho. O arquivo não está no repositório nem entre os PDFs localizados; ele
  permitiria conferir literalmente os títulos das aulas; o mapa dos 15 tópicos
  já foi concluído a partir do material informado no prompt.
- [x] Expandir `references/MAPA_AULAS.md` de quatro linhas gerais para as 15
  aulas informadas: Arquitetura 01–04, Relacional 01–03, NoSQL 01–04 e ETL
  01–04.
- [x] Para cada aula, registrar **conceito → arquivo do projeto → evidência
  verificável**, sem afirmar que uma tecnologia foi implantada quando ela é
  apenas referência didática.
- [x] Adicionar ao README uma seção curta **Aderência à Fase 2 — Data Prepare /
  CRISP-DM**, ligando as quatro disciplinas aos componentes existentes.
- [x] Padronizar README, arquitetura, slides e roteiro para mencionar sempre as
  **sete entidades**, evitando divergência entre “seis” e “sete”.

### Arquitetura de Big Data

- [x] Explicar em `docs/ARQUITETURA.md` a decisão entre Data Lake local,
  analítico/warehouse BigQuery e a abordagem lakehouse pragmática.
- [x] Relacionar dimensões UF/município e fatos de indicador/metas ao modelo
  dimensional de Kimball; deixar claro que isso é uma aplicação conceitual, não
  uma implementação completa de todas as metodologias de DW.
- [x] Registrar Spark/Databricks apenas como extensão didática possível. Manter
  Pandas/Parquet como motor local funcional.
- [x] Adicionar, com baixa prioridade, um parágrafo sobre o produto de dados
  educacional, ownership e contrato de qualidade. Não implementar Data Mesh.

### Banco de dados relacionais

- [x] O arquivo `sql/01_dimensoes_mysql.sql` já possui star schema educacional,
  integridade referencial, índices e uma view meta × resultado.
- [x] Corrigir a view `vw_meta_vs_resultado_municipio`: `sigla_uf` deve ser
  selecionada de `dim_municipio` (`m.sigla_uf`), pois a tabela
  `fato_indicador_municipio` não possui `i.sigla_uf`; depois validar o script em
  MySQL 8 ou por revisão sintática equivalente.
- [x] Documentar no próprio SQL ou em `docs/ARQUITETURA.md` por que PKs, FKs e
  índices foram escolhidos e como apoiam integridade e desempenho.
- [x] Avaliar uma segunda query curta de evolução temporal. Adicionar somente se
  melhorar a demonstração; não é bloqueante porque já existe uma query
  analítica completa.

### NoSQL e streaming

- [x] Explicar no README/arquitetura que os eventos de atualização usam modelo
  documental JSON e exemplificam persistência poliglota.
- [x] Documentar o trade-off entre Kafka autogerenciado e serviço gerenciado,
  mantendo o file-sink como alternativa reproduzível para a demonstração.
- [x] Relacionar monitoramento do streaming a volume, latência, falhas e
  `consumer lag` como conceito operacional.
- [x] Não implementar banco vetorial. Se for útil ao texto acadêmico, incluir no
  máximo uma frase em “Potencial de IA” sobre RAG de políticas públicas com
  dados agregados e documentos governados.

### ETL/ELT, cloud e FinOps

- [x] Nomear o desenho como ETL/ELT híbrido e refletir em README/arquitetura o
  mapeamento já existente: SOR = Bronze, SOT = Silver e SPEC = Gold.
- [x] Reorganizar `docs/FINOPS_E_MONITORAMENTO.md` pelos pilares **Informar,
  Otimizar e Operar**.
- [x] Documentar riscos e mitigações: egress, consultas sem filtro,
  over-provisioning, Parquet, particionamento, clustering,
  `maximum_bytes_billed`, dry-run e BigQuery serverless.
- [x] Não migrar a solução para Spark, Databricks, AWS ou Azure apenas para
  reproduzir os laboratórios das aulas.

## P0 — Vídeo executivo apresentado pelo aluno

- [x] Apresentação com nove slides, notas do apresentador e duração estimada de
  4min55s.
- [x] Conteúdo obrigatório coberto: problema de negócio, arquitetura, valor para
  análises educacionais e potencial de IA.
- [x] README contém placeholder para o link do vídeo.
- [x] Refinar `docs/ROTEIRO_VIDEO.md` para reforçar a primeira pessoa, por
  exemplo: “eu construí”, “eu integrei” e “eu implementei”.
- [x] Incluir checklist por bloco com tempo, slide e elemento exato a mostrar na
  tela; manter o checklist técnico curto ao final.
- [x] Atualizar o gerador e gerar uma cópia validada com notas idênticas ao
  roteiro.
- [x] Gerar a apresentação final revisada como
  `Apresentacao_Tech_Challenge_Fase2_Alfabetiza_2.pptx`.
- [x] Validar legibilidade, coerência e duração máxima de cinco minutos.
- [x] Raphael gravar e apresentar pessoalmente, sem TTS, avatar ou vídeo gerado.
- [ ] Publicar o vídeo em local acessível e testar o link fora da conta do aluno.
- [ ] Substituir o placeholder do README pelo link final.

## P0 — GitHub do aluno e Pull Request

- [ ] Criar um repositório público **vazio** no GitHub do aluno, sem inicializar
  README, licença ou `.gitignore`.
- [ ] Informar a URL do novo repositório.
- [ ] Autorizar a alteração local de remotes; não alterar configuração global,
  identidade dos autores ou histórico.
- [ ] Configurar `origin` com a URL do aluno.
- [ ] Atualizar o README com a URL pública e concluir os ajustes documentais.
- [ ] Revisar o diff e, após autorização do aluno, criar o commit final.
- [ ] Publicar primeiro `main` no `origin`, sem force push.
- [ ] Publicar depois `feat/conformidade-tech-challenge-2`, sem force push.
- [ ] Confirmar `main` como branch padrão no GitHub.
- [ ] Abrir PR de `feat/conformidade-tech-challenge-2` para `main`, com resumo,
  decisões arquiteturais e test plan.
- [ ] Após validar o `origin`, pedir confirmação e remover o remote `upstream`.
  Isso elimina a referência local remanescente ao nome antigo e o risco de push
  no repositório de origem.
- [ ] Não fazer push no `upstream` em nenhuma circunstância.

## P1 — Materialização opcional no GCP

- [x] Evidência de dry-run existente em
  `reports/cloud_evidence/bigquery_medallion_dry_run.json`.
- [ ] Confirmar se `alfabetiza-fiap-t-challenge-2` é o Project ID/billing project
  autorizado e se o BigQuery está habilitado.
- [x] Confirmar que projeto, prefixo e SQL cloud não mudaram; não foi necessário
  repetir o dry-run.
- [x] Revisar a estimativa e o limite de bytes antes de qualquer materialização.
- [ ] Executar com `--apply` somente após autorização explícita do aluno.
- [ ] Confirmar os datasets `alfabetiza_tech2_bronze`,
  `alfabetiza_tech2_silver` e `alfabetiza_tech2_gold`.
- [ ] Salvar Job IDs, bytes, estados e nomes dos recursos em
  `reports/cloud_evidence/`, sem tokens, chaves ou credenciais.
- [x] Se o deploy não for autorizado, declarar na entrega que o cloud está
  implementado e validado por dry-run, mas não materializado.

## P0 — Validação final e ausência de regressões

- [x] Executar a pipeline local em modo sample com streaming.
- [x] Confirmar que todos os controles de `quality/validate.py` passam e que a
  Gold continua bloqueada em caso de falha.
- [x] Executar `python -m pipelines.monitor_health` (`HEALTH: OK`).
- [x] Conferir relatórios Gold, resumo executivo e evidências cloud.
- [x] Verificar novamente que `.env`, secrets, credenciais e dados brutos não
  estão rastreados pelo Git.
- [x] Validar que PPTX, PDFs e arquivos textuais não citam ferramentas usadas na
  construção do projeto; manter apenas o potencial acadêmico de IA.
- [x] Conferir que todos os links locais do README e documentos apontam para
  arquivos existentes.
- [ ] Conferir acesso público ao repositório, PR e vídeo depois da publicação.
- [ ] Confirmar `git status` limpo antes da entrega.
- [x] Atualizar este documento marcando cada item efetivamente concluído.

## Fora de escopo mantido

- Reescrever os pipelines batch, Silver ou Gold.
- Implementar Data Mesh completo, banco vetorial, Kafka Connect ou alertas
  avançados de produção.
- Enriquecer obrigatoriamente com Censo, CadÚnico, FUNDEB ou novas fontes.
- Migrar o motor local funcional apenas para demonstrar outra tecnologia.
- Gerar, simular ou apresentar o vídeo no lugar de Raphael.
- Fazer force push ou publicar alterações no repositório anterior.

## Definição de pronto

A entrega está pronta quando a documentação didática estiver rastreável, os
testes locais passarem, a identificação estiver completa, a branch estiver em
um repositório público do aluno com PR aberto, o vídeo real tiver link acessível
e o README apontar para todos os artefatos. A materialização no GCP permanece
condicionada à autorização de billing; na ausência dela, o dry-run deve estar
claramente identificado como evidência, não como deploy realizado.
