# Ações que dependem do aluno

## 1. Identificação

- [ ] Confirmar nome completo, turma, RM/matrícula e integrantes do grupo.
- [ ] Atualizar capa dos slides e documentos se necessário.

## 2. GitHub

- [ ] Criar um repositório público novo para esta entrega.
- [ ] Informar a URL para configurar `origin`.
- [ ] Publicar a branch `feat/conformidade-tech-challenge-2`.
- [ ] Abrir Pull Request para `main` e registrar justificativas/testes.
- [ ] Inserir a URL do repositório no README.

O repositório anterior está configurado somente como `upstream`, evitando push
acidental no projeto de origem.

## 3. GCP

- [ ] Confirmar qual Project ID será usado e se BigQuery está habilitado.
- [ ] Autenticar (`gcloud auth application-default login` ou fluxo Base dos Dados).
- [ ] Rodar primeiro o modo sem `--apply` e revisar a estimativa.
- [ ] Autorizar o deploy cloud com `--apply`.
- [ ] Conferir os três datasets no console e capturar evidências visuais.
- [ ] Versionar o JSON de evidência com Job IDs, sem credenciais.

## 4. Vídeo executivo

- [ ] Gravar a apresentação com duração máxima de cinco minutos.
- [ ] Mostrar problema, arquitetura, uma saída Gold e potencial de IA.
- [ ] Publicar em local acessível ao professor.
- [ ] Inserir o link no README.

## 5. Conferência final

- [ ] Executar `python -m pipelines.monitor_health`.
- [ ] Conferir se `git status` não contém dados brutos, `.env` ou credenciais.
- [ ] Validar links do README e acesso ao vídeo.
- [ ] Entregar a URL do novo repositório e do vídeo.
