# Fluxo Git (exigência do Tech Challenge)

Este repositório usa branches por funcionalidade e integração via merge/PR na `main`.

## Branches criadas no desenvolvimento

| Branch | Escopo |
|--------|--------|
| `feat/scaffold` | Estrutura, requirements, mapa das aulas |
| `feat/bronze-ingest` | Amostras + carga Bronze + streaming producer |
| `feat/silver-quality` | Silver + validações |
| `feat/gold-analytics` | Camada Gold + previews |
| `feat/docs-entrega` | README, arquitetura, FinOps, roteiro do vídeo |

## Publicar no GitHub do aluno

Crie primeiro um repositório público vazio, sem README, licença ou `.gitignore`.
Depois configure a URL informada pelo aluno:

```bash
git remote add origin https://github.com/USUARIO/REPOSITORIO.git

# A base precisa existir no remoto antes da abertura do PR.
git push -u origin main
git push -u origin feat/conformidade-tech-challenge-2

gh pr create --base main --head feat/conformidade-tech-challenge-2 \
  --title "feat: concluir Tech Challenge Fase 2" --body "## Resumo
- pipeline híbrida Bronze, Silver e Gold
- qualidade, FinOps e documentação técnica
- apresentação e roteiro executivo

## Test plan
- [x] python -m pipelines.run_pipeline --fonte sample --with-streaming
- [x] python -m pipelines.monitor_health"
```

Não use `--force` e não faça push no remote anterior. Após confirmar o novo
`origin`, o remote anterior pode ser removido para evitar publicação acidental.
A `main` deve ser configurada como branch padrão no GitHub antes da abertura do
PR. O merge deve acontecer pelo Pull Request público, preservando a evidência
exigida pelo desafio.
