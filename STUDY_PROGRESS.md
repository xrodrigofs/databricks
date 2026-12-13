# STUDY_PROGRESS — Diário de estudo

Registro cumulativo das sessões de estudo do projeto **Fundos CVM Lakehouse** e da preparação para a certificação **Databricks Certified Data Engineer Associate** (guia de maio de 2026).

## Resumo

| Item | Situação |
|---|---|
| Semana atual | 1 de 12 |
| Sessões concluídas | 1 |
| Simulados | simulado01: 29/46 (63%) |
| Pontos fracos | Governança (50%), Transformações (57%), escolha de compute |

## Desempenho por domínio (simulados)

| Domínio | simulado01 |
|---|---|
| Plataforma | 4/6 (67%) |
| Ingestão | 9/12 (75%) |
| Transformação | 8/14 (57%) |
| Jobs e CI/CD | 5/8 (63%) |
| Governança | 3/6 (50%) |

---

## Sessão 1 — 13/12/2026

**Assuntos estudados**
- Escolha da fonte de dados: fundos de investimento da CVM (atualização diária, mais de 20 arquivos relacionados)
- Conceitos de negócio: cota, patrimônio líquido, captação, resgate, captação líquida
- SCD Type 1 × SCD Type 2
- Idempotência: por que `append` duplica dados reenviados e como `MERGE` resolve
- Git: repositório local, staging area, commit, remote, push, branch, pull request, squash and merge
- Estratégias de branch: Git Flow × GitHub Flow (adotado: GitHub Flow)
- Fim de linha LF × CRLF e `.gitattributes`
- Autenticação no GitHub com o Git Credential Manager (sem senha)

**Arquivos criados**
- `README.md`
- `.gitignore`
- `.gitattributes`
- `docs/01-visao-do-projeto.md`
- `docs/PROJECT_CONTEXT.md`
- `STUDY_PROGRESS.md`

**Comandos Git executados**
`git init -b main` · `git status` · `git add` · `git add --renormalize` · `git commit` · `git log --oneline` · `git remote add` · `git remote -v` · `git push -u` · `git switch -c` · `git switch` · `git pull` · `git branch -d`

**Testes e evidências**
- Ferramentas verificadas: VS Code 1.140.0, Python 3.13.3, Git 2.55.0
- Primeiro commit: `d1af0a7`
- Repositório publicado em `github.com/xrodrigofs/databricks`
- Primeiro pull request concluído (`.gitattributes`)

**Questões**
| Questão | Resultado |
|---|---|
| Captação, resgate e captação líquida | Não sabia → explicado |
| SCD Type 2 no cadastro de fundos | Não sabia → explicado |
| Reenvio de dados com `append` | Parcial: identificou a duplicação; faltava a solução (chave de negócio + `MERGE`) |

**Dificuldades**
- Erro `src refspec main does not match any`: a branch só existe depois do primeiro commit
- Erro de autenticação: credencial antiga guardada no Windows; resolvido apagando a credencial e entrando pelo navegador

**Próxima atividade**
- Semana 2: preparar a Azure (budget e alertas de custo, resource group, ADLS Gen2, Access Connector) e conhecer os tipos de compute do Databricks
