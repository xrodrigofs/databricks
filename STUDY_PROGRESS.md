# STUDY_PROGRESS — Diário de estudo

Registro cumulativo das sessões de estudo do projeto **Fundos CVM Lakehouse** e da preparação para a certificação **Databricks Certified Data Engineer Associate** (guia de maio de 2026).

## Resumo

| Item | Situação |
|---|---|
| Semana atual | 1 de 12 |
| Sessões concluídas | 2 |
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

---

## Sessão 2 — 13/12/2026

**Assuntos estudados**
- Hierarquia da Azure: tenant, assinatura, resource group, recursos
- Modelo de custo do Azure Databricks: DBU (varia por tipo de workload), VMs, storage, rede; diferença do serverless
- Budgets na Azure: alertas reais e de previsão; budget não bloqueia gastos
- Custo escondido do workspace: NAT Gateway do resource group gerenciado (Secure Cluster Connectivity)
- Azure CLI no Cloud Shell; auditoria com Activity Log (limite de 90 dias)
- Arquitetura do Unity Catalog: metastore (1 por região, nível de conta), storage credential, external location, catálogo, schema, tabela
- `information_schema`; `DROP ... CASCADE`; `IF EXISTS` (idempotência)
- Managed tables: período de recuperação de 7 dias e `UNDROP`; quando usar (e quando não usar) `FORCE`
- Resource group gerenciado e deny assignment

**O que foi feito**
- Budget `budget-estudos-databricks` criado (R$ 200/mês; alertas reais de 50%, 80% e 100% e de previsão de 100%); budget antigo duplicado apagado
- Inventário completo da assinatura compartilhada, com identificação do dono de cada recurso
- Causa do gasto de R$ 86,94 em dezembro encontrada: NAT Gateway (90%) e IP público do workspace parado
- Limpeza do Unity Catalog: 2 catálogos, 3 external locations e 2 storage credentials removidos; metastore `metastore_azure_eastus` mantido e vazio
- Exclusão do resource group do projeto antigo e do resource group gerenciado

**Comandos utilizados**
- Azure CLI: `az account show` · `az group list` · `az resource list` · `az databricks workspace list` · `az monitor activity-log list` · `az group show` · `az group delete`
- SQL: `SHOW CATALOGS` · `SHOW EXTERNAL LOCATIONS` · `SHOW STORAGE CREDENTIALS` · `USE CATALOG` · `DROP CATALOG ... CASCADE` · `DROP EXTERNAL LOCATION [FORCE]` · `DROP STORAGE CREDENTIAL` · consulta em `system.information_schema.catalogs`

**Testes e evidências**
- `SHOW CATALOGS` retornou apenas `samples` e `system`
- `SHOW EXTERNAL LOCATIONS` e `SHOW STORAGE CREDENTIALS` vazios
- `az group list` final: apenas `NetworkWatcherRG` e o resource group de terceiro

**Questões (estilo da prova)**
| Questão | Resposta | Resultado |
|---|---|---|
| Q1 — Recuperar managed table apagada (`UNDROP`) | B | ✅ |
| Q2 — Quantidade mínima de metastores para 2 regiões | A | ❌ (correta: C — um metastore por região) |
| Q3 — Reduzir custo de job horário em cluster All-Purpose | B | ✅ |

Acertos: 2/3 (67%). Revisar: arquitetura do Unity Catalog (metastore por região).

**Dificuldades**
- Login no Account Console pelo link direto não funcionou (conta pessoal Microsoft); informações do metastore obtidas pelo Catalog Explorer
- Erro `UC_EXTERNAL_LOCATION_OP_NOT_ALLOWED`: managed tables apagadas ainda dependiam da external location durante o período de recuperação
- O resource group gerenciado não foi apagado automaticamente; exigiu verificação e exclusão manual

**Próxima atividade**
- Decisão nº 10: rede do workspace (Secure Cluster Connectivity com NAT Gateway × sem NAT), segurança × custo
- Criar o ambiente novo: resource group com budget próprio, ADLS Gen2, Access Connector, workspace Premium e ligação com o metastore
