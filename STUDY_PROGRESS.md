# STUDY_PROGRESS — Diário de estudo

Registro cumulativo das sessões de estudo do projeto **Fundos CVM Lakehouse** e da preparação para a certificação **Databricks Certified Data Engineer Associate** (guia de maio de 2026).

## Resumo

| Item | Situação |
|---|---|
| Semana atual | 1 de 12 |
| Sessões concluídas | 6 |
| Simulados | simulado01: 29/46 (63%) |
| Questões das sessões | 14/15 (93%) |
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

---

## Sessão 3 — 14/12/2026

**Assuntos estudados**
- Control plane × compute plane (clássico e serverless)
- Rede do workspace Classic: Secure Cluster Connectivity, NAT Gateway e seu custo fixo
- Workspaces Serverless × Classic (Serverless disponível para uso geral no Azure desde 2026)
- Nível de conta × nível de workspace; account admin; Account Console
- Microsoft Entra ID: diretório, Global Administrator, usuário administrativo dedicado, menor privilégio
- Convenção de nomes do Microsoft Cloud Adoption Framework (CAF); tags para divisão de custos
- ADLS Gen1 (aposentado em 2024) × ADLS Gen2 (Blob Storage + hierarchical namespace); endpoints Blob e DFS; `abfss://`
- Autenticação no storage: shared key, SAS, Entra ID (RBAC); RBAC × ACLs; control plane × data plane
- Camadas de acesso (Hot, Cool, Cold, Archive), lifecycle policies e redundância (LRS, ZRS, GRS, GZRS)
- Storage para a prova: managed × external tables, `SET MANAGED`/`UNSET MANAGED`, volumes, `_delta_log`, time travel, `VACUUM`, clones, `COPY INTO` × Auto Loader, modos de schema evolution, file notification e file events, Liquid Clustering, predictive optimization, Delta Sharing × Lakehouse Federation

**Decisões registradas**
- Nº 7 revisada (serverless por padrão), nº 10 (Serverless + laboratório Classic), nº 11 (dados no ADLS próprio), nº 12 (usuário administrador dedicado) e nº 13 (tags)

**O que foi feito**
- Usuário `adm-databricks` criado no Entra ID (Global Administrator, MFA); acesso ao Account Console resolvido; usuário confirmado como account admin
- Verificação no Account Console: metastore `metastore_azure_eastus` vazio, com atribuição automática de workspaces em East US; nenhum workspace
- Metastore vazio de East US 2 apagado
- Criados com tags (`projeto`, `ambiente`, `responsavel`): resource group `rg-fundoscvm-dev`; budget `budget-rg-fundoscvm-dev` (R$ 100/mês); storage ADLS Gen2 `stfundoscvmdevrf` (LRS, Hot, TLS 1.2, sem acesso público) com os containers `landing` e `lakehouse`; Access Connector `ac-fundoscvm-dev` (managed identity) com o papel Storage Blob Data Contributor no storage

**Comandos utilizados**
- Azure CLI: `az group create` · `az group show` · `az storage account check-name` · `az storage account create` · `az storage container create` · `az storage container list` · `az databricks access-connector create` · `az databricks access-connector show` · `az role assignment create` · `az role assignment list` · `az resource list`
- Bash: variáveis e substituição de comando `$( … )`
- Git: PR nº 3 (relatório da sessão 2) e PR nº 4 (decisões de arquitetura)

**Testes e evidências**
- `isHnsEnabled = True` e `minimumTlsVersion = TLS1_2` no storage
- Containers `landing` e `lakehouse` listados
- Papel Storage Blob Data Contributor atribuído ao service principal do Access Connector
- Budget do resource group criado; tags confirmadas no resource group

**Questões (estilo da prova)**
| Bloco | Acertos |
|---|---|
| ADLS Gen2 (hierarchical namespace, autenticação, control × data plane) | 3/3 |
| Storage para a prova (external `DROP`, `VACUUM` × time travel, `SET MANAGED`, Lakehouse Federation) | 4/4 |

Destaque: Lakehouse Federation, erro do simulado01 (Q2), agora acertado.

**Dificuldades**
- Localizar "Roles and administrators" (dentro do grupo "Manage" no Entra ID)
- Aviso da CLI sobre shared key ao listar containers: explicado pela diferença entre control plane e data plane

**Próxima atividade**
- Sessão 4: criar o workspace Serverless pelo Account Console e ligar o storage ao Unity Catalog (storage credential, external locations, catálogo `fundos_dev`, schemas e volume da landing)

---

## Sessão 4 — 14 e 15/12/2026

**Assuntos estudados**
- Workspace Serverless × Classic ("Hybrid" no portal da Azure); tipo de workspace × tipo de compute
- Opções de criação do workspace: acesso público × privado, chaves gerenciadas pelo cliente (CMK), Enhanced Security and Compliance add-on
- Portal da Azure × Account Console
- SQL warehouses: tipos (Serverless, Pro, Classic), tamanho, scaling e auto stop
- Workspace catalog e default storage
- Storage credential × service credential
- External locations e Test connection; file events (permissões necessárias e decisão de desligar por enquanto)
- `MANAGED LOCATION` do catálogo; Storage Root × Storage Location (`__unitystorage`, organização por IDs)
- Volume external × managed; predictive optimization herdada do metastore
- Managed × external tables: por que a recomendação mudou com o Unity Catalog
- Papel de cada container: `landing` (arquivos brutos, via volume) × `lakehouse` (tabelas Delta)

**O que foi feito**
- Workspace `dbw-fundoscvm-dev` criado: Serverless, Premium, East US, com tags; sem resource group gerenciado (sem NAT Gateway)
- Workspace ligado automaticamente ao `metastore_azure_eastus` (confirmado no Account Console e com `current_metastore()`)
- SQL warehouse `wh-fundoscvm-dev` (Serverless, 2X-Small, scaling 1–1)
- Storage credential `cred_fundoscvm_dev` (managed identity do `ac-fundoscvm-dev`)
- External locations `extloc_fundoscvm_dev_landing` e `extloc_fundoscvm_dev_lakehouse`, com Test connection 100% verde (file events desligados)
- Catálogo `fundos_dev` com managed location no container `lakehouse`; schemas `landing`, `bronze`, `silver` e `gold`; volume external `fundos_dev.landing.raw`
- Tabela de teste criada e apagada, comprovando que a tabela managed é gravada no nosso storage
- Scripts de infraestrutura versionados em `infra/` (Azure CLI e SQL do Unity Catalog)

**Comandos utilizados**
- SQL: `current_metastore()` · `current_user()` · `SHOW CATALOGS` · `CREATE EXTERNAL LOCATION` · `SHOW EXTERNAL LOCATIONS` · `CREATE CATALOG ... MANAGED LOCATION` · `USE CATALOG` · `CREATE SCHEMA` · `CREATE EXTERNAL VOLUME` · `DESCRIBE CATALOG EXTENDED` · `SHOW SCHEMAS` · `SHOW VOLUMES` · `LIST` · `CREATE TABLE AS SELECT` · `DESCRIBE DETAIL` · `DROP TABLE`
- Azure CLI: `az databricks access-connector show --query id`

**Testes e evidências**
- Account Console: workspace `Running`, metastore `metastore_azure_eastus`
- `az group list`: nenhum resource group gerenciado novo
- Test connection: Read, List, Write, Delete, Path Exists e Hierarchical Namespace com sucesso nas duas external locations
- `DESCRIBE CATALOG EXTENDED`: Storage Root `abfss://lakehouse@stfundoscvmdevrf.../fundos_dev`; predictive optimization habilitada (herdada)
- `DESCRIBE DETAIL` da tabela de teste: location no container `lakehouse`

**Questões (estilo da prova)**
| Questão | Resultado |
|---|---|
| Tipo de tabela para dados usados só pelo Databricks, com otimização automática e `UNDROP` | ✅ Managed |
| Compute para testar `spark.sql.shuffle.partitions` e `spark.executor.memory` | ✅ Compute clássico |

**Dificuldades**
- Confusão entre portal da Azure e Account Console
- SQL Editor sem warehouse disponível no workspace novo (resolvido criando o `wh-fundoscvm-dev`)
- Falha em "File Events Read" no Test connection: faltavam papéis Azure para criar fila e assinatura de eventos; file events desligados até a semana de ingestão
- Inversão inicial do papel dos containers `landing` e `lakehouse` (corrigida)

**Pendências**
- Semana 4: ativar file events nas external locations, com os papéis Storage Account Contributor, EventGrid EventSubscription Contributor e Storage Queue Data Contributor para o Access Connector

**Próxima atividade**
- Sessão 5: primeiro contato com os dados da CVM pelo Databricks — testar o download a partir de um notebook serverless, ler os dicionários de dados e confirmar arquivos e colunas

---

## Sessão 5 — 15 a 17/12/2026

**Assuntos estudados**
- Git folders (antigo Repos): integração com o GitHub por OAuth (aplicativo Databricks com acesso a um único repositório), criação de branch pela interface, Web Terminal com Git CLI
- Commit e push pelo Databricks; saídas de células não versionadas
- Proteção de e-mail privado do GitHub (erro GH007); `git config` por repositório; `git commit --amend --reset-author`; `git push --force-with-lease` (só em branch de feature, antes do PR)
- Notebooks: células, `%md`, `%sql`, `display()`, `_sqldf`, compute serverless
- API REST do portal da CVM (CKAN), JSON aninhado e ingestão guiada por metadados
- Python: `requests` com `timeout` e `raise_for_status`, download em blocos (`stream=True`), `os.makedirs(exist_ok=True)`, list comprehension, pandas (`groupby`, filtros)
- Volumes como caminho de arquivos (`/Volumes/...`); `dbutils.fs.rm`
- Encoding (UTF-8 × latin-1); dicionários de dados; expressões regulares
- ZIP: leitura em memória × extração em disco; o Spark não lê `.zip`; extração em blocos; proteção contra *zip slip*
- Spark: `spark.read` de CSV (`header`, `sep`, `encoding`), `printSchema`, `count`, `F.length`, `groupBy().count()`, `isNull`, `regexp_replace`, `lpad`, joins `left_semi`
- Tipos do dicionário para o Spark (`DECIMAL` para dinheiro; CNPJ sempre `STRING`)
- *Fail fast* e conferência de resultados

**O que foi feito**
- GitHub ligado ao Databricks; Git folder `databricks` criado no workspace
- Notebook `notebooks/00_exploracao/01_explorar_fontes_cvm` na branch `feat/exploracao-cvm`
- 42 arquivos descobertos pela API em 5 conjuntos; 7 dicionários baixados e convertidos em tabela (75 campos)
- Amostra baixada: cadastro de fundos/classes/subclasses e informe diário de novembro de 2026 (486.777 linhas)
- Descobertas registradas em `docs/02-exploracao-fontes-cvm.md`; decisões nº 14 (extração de ZIP na landing) e nº 15 (padronização de CNPJ e chave segura para nulos)

**Testes e evidências**
- CNPJ do informe com 18 caracteres em 100% das linhas
- Join informe × cadastro de classes: 0 encontrados sem padronizar; 25.274 de 25.520 com padronização
- `ID_SUBCLASSE` nulo em 96% das linhas; `TP_FUNDO_CLASSE` com três valores (`CLASSES - FIF`, `CLASSE FIF/FAPI`, `FI`)
- Commit `8172c91` com autor `noreply` no GitHub

**Dificuldades**
- "Invalid authorization state" ao ligar o GitHub (resolvido repetindo o processo) e erro 500 do GitHub na instalação do aplicativo (resolvido com F5)
- Push recusado (GH007) por e-mail privado; erro de digitação em `user.mail`; commit enviado com o e-mail errado e corrigido com `--amend` e `--force-with-lease`
- Dois bugs silenciosos: regex com `\s*` capturando a linha seguinte; busca de arquivo por trecho escolhendo o dicionário em vez do dado

**Pendências**
- Investigar os 246 CNPJs de classes sem correspondência no cadastro (`left_anti`)
- Verificar se os primeiros commits da `main`, feitos pelo VS Code, têm e-mail pessoal
- Ajustar as linhas `eol=crlf` do `.gitattributes` (aviso do Git folder)

**Próxima atividade**
- Sessão 6: investigar os 246 CNPJs sem correspondência; explorar carteiras (CDA), companhias abertas e FCA; começar o desenho da Bronze

---

## Sessão 6 — 17 a 19/12/2026

**Assuntos estudados (pausa de dúvidas)**
- Bronze com colunas em texto × staging tradicional com `varchar`; Bronze histórica (*append-only*) × staging recarregada
- Carga incremental e idempotente × recomeçar do zero (*full refresh*)
- PySpark e SQL no mesmo motor; pandas e Python puro rodam só no *driver*
- `cloudFiles.inferColumnTypes`, `cloudFiles.schemaHints`, `_rescued_data`, `try_cast`
- SCD Types 0, 1, 2 e 3; consultas *point-in-time*; `AUTO CDC ... STORED AS SCD TYPE 2` e `SEQUENCE BY`; time travel não é SCD2
- Reprocessamento: correções da origem (deduplicação com `ROW_NUMBER` + `MERGE`), bug no próprio código (`REPLACE WHERE`, `RESTORE`), origem que não corrige (tabela de ajustes)
- Retenção: data skipping, `DELETE` × `VACUUM`, `skipChangeCommits`, retenção em camadas, LGPD e exigências legais

**Assuntos estudados (prática)**
- Joins `left_semi` × `left_anti`; investigação orientada por hipóteses
- Reprodutibilidade: o mesmo código com resultados diferentes porque os dados mudaram

**O que foi feito**
- Branch `feat/exploracao-cvm-parte2`; notebook reexecutado (variáveis perdidas após o fim da sessão do serverless)
- Investigação dos CNPJs sem correspondência: 273 órfãos (eram 246 dois dias antes), todos `CLASSES - FIF` e todos encontrados no cadastro de fundos; FAPI descartado como causa
- Registros `FI`: 6 fundos, 6 encontrados no cadastro de fundos
- Exploração encerrada; decisão nº 16 (regra de ligação do informe diário) registrada

**Questões (estilo da prova)**
| Questão | Resultado |
|---|---|
| Inferência de tipos no Auto Loader (`cloudFiles.inferColumnTypes`) | ✅ |
| SCD Type 2 para histórico de endereços | ✅ |
| `DELETE` não libera espaço até o `VACUUM` | ✅ |

**Dificuldades**
- Entender a diferença entre a fase de exploração e o início do pipeline (esclarecido)

**Próxima atividade**
- Sessão 7: começar o pipeline de verdade — estrutura de código de produção, coleta da CVM para a landing (estrutura de pastas por fonte e data, tabela de controle de arquivos coletados) e preparação da Bronze

---

## Sessão 7 — 21 a 28/12/2026

**Assuntos estudados**
- Código de produção em Python: *src layout*, `pyproject.toml`, `requirements-dev.txt`, separação entre lógica pura e I/O, `logging`, gravação atômica (`.tmp` + `os.replace`), SHA-256
- Bibliotecas: `requests`, `zipfile`, `shutil`, `re` (regex × `LIKE`), `os`, `hashlib`, `logging`
- pytest: descoberta de testes, `assert`, Arrange-Act-Assert, fixture `tmp_path`, `@pytest.mark.parametrize`, `pytest.raises`, teste quebrado de propósito para provar que o teste protege
- Tabela de controle e idempotência da coleta (`url` + `atualizado_em`)
- Unity Catalog: tabela **managed** × external (quem decide é o `LOCATION`), `COMMENT` em tabela e colunas, `NOT NULL`, `information_schema.tables`, `DESCRIBE DETAIL`
- Delta: `VACUUM` × `DROP` + `UNDROP` (janela de 7 dias em cada caso tem significado diferente)
- Escolha de compute: SQL warehouse (só SQL) × serverless de notebooks/jobs (Python, SQL, PySpark) × clusters clássicos
- Databricks: notebook em Git folder importando módulos do `src/` via `sys.path`; formato `.ipynb`; outputs não versionados
- Git: `git fetch` antes do `status`; `git log --stat` para conferir o tamanho dos commits; `git ls-files --eol`; `git status` × `git diff` (a "ficha" do índice desatualizada); quebras de linha CRLF × LF

**Arquivos criados ou modificados**
- `pyproject.toml`, `requirements-dev.txt`
- `src/fundos_cvm/__init__.py`, `config.py`, `cvm_api.py`, `arquivos.py`
- `tests/test_cvm_api.py`, `tests/test_arquivos.py`
- `.gitattributes` (removidas as regras `eol=crlf`)
- `infra/unity_catalog/02_controle_coleta.sql`
- `notebooks/01_coleta/01_coletar_cvm.ipynb` (células 1 a 3)
- `STUDY_PROGRESS.md`, `docs/PROJECT_CONTEXT.md`

**Commits na branch `feat/coleta-cvm`**
| Commit | Mensagem |
|---|---|
| `5347ed8` | chore: remove regras eol=crlf do .gitattributes |
| `575b501` | feat: módulos de coleta da CVM com testes automatizados |
| `f359de5` | chore: ambiente de desenvolvimento e configuração do pytest |
| `29d1d16` | feat: tabela de controle da coleta no Unity Catalog (arquivo vazio, por engano) |
| `ea35753` | fix: conteúdo do script da tabela de controle |
| `5701a53` | feat: notebook de coleta com import dos módulos do src (feito pelo Web Terminal) |

**Comandos Git executados**
- VS Code: `switch -c`, `status`, `add`, `commit`, `push`, `pull`, `fetch`, `log --oneline --stat`, `diff --stat`, `ls-files --eol`
- Web Terminal do Databricks: `cd`, `status`, `log -1 --format`, `config user.email`, `add`, `commit`, `push` (mais `grep -c` para checar privacidade)

**Testes e evidências**
- pytest no computador local: **15 passed**, com `configfile: pyproject.toml`
- Teste quebrado de propósito (`mes == -1`): falhou com `'202600'`; revertido para 15 passed
- Seleção real na API da CVM: 3 arquivos (cadastro + 2 meses de informe diário)
- `CREATE TABLE IF NOT EXISTS` reexecutado a partir do arquivo do Git: `OK`, sem erro
- `information_schema.tables`: `controle_coleta` **MANAGED**, com comentário; `COUNT(*) = 0`
- Notebook no Databricks: `src/` encontrado (`['fundos_cvm']`) e as funções testadas rodando (`['202612', '202611']`, `registro_fundo`)
- Commit `5701a53` com autor `noreply`; `git pull` no VS Code por fast-forward (três cópias iguais)

**Questões (checkpoints)**
| Questão | Resultado |
|---|---|
| Por que pular por `url` + `atualizado_em` e não por nome | Parcial (faltou: o mesmo arquivo é republicado com conteúdo novo) |
| Tipo esperado da tabela (MANAGED) | ✅ |
| `DROP TABLE` em managed × external | Parcial (confundiu `VACUUM` com `UNDROP`) |
| Por que o notebook não roda no SQL warehouse | ❌ (confundiu "serverless" com tipo de compute) |
| O que acontece sem o `sys.path.insert` | ✅ |

Resultado: 2 corretas, 2 parciais, 1 incorreta (60% contando parciais como meio ponto).

**Dificuldades**
- `pyproject.toml` não tinha sido criado na raiz; os testes só passavam por causa de `$env:PYTHONPATH` (corrigido)
- Commit de arquivo vazio: o conteúdo foi colado mas não salvo antes do `git add` (lição: conferir `N insertions` no resumo do commit)
- `launch.json` criado por engano ao procurar as configurações (apagado; era *untracked*)
- `git status` mostrando `modified` com `git diff` vazio após converter CRLF → LF (resolvido com `git add`)
- GH007 de novo pelo botão **Commit & Push**: com o GitHub App, o Databricks usa o e-mail da conta, não o `git config` do repositório. Commit refeito pelo Web Terminal
- Web Terminal abre na pasta do usuário, não no repositório (`cd databricks`)

**Lições de Git (complemento da Sessão 6)**
- Nunca reutilizar uma branch depois do *squash merge*: o PR nº 8 entrou em conflito; resolvido com nova branch a partir da `main` e `git restore --source`
- Um `git switch` que falha deixa você na branch atual: o commit `1d3da43` foi direto para a `main`. Ler sempre a saída dos comandos
- O Web Terminal pode rodar fora do repositório ou sem permissão no `/Workspace`: conferir com `pwd` antes de qualquer comando Git

**Pontos de revisão para a prova**
- Escolha de compute pela linguagem e pelo uso (SQL warehouse × serverless × clusters)
- `VACUUM` × `DROP`/`UNDROP`
- Managed × external: o `LOCATION` decide

**Próxima atividade**
- Sessão 8: (1) trocar a credencial Git do Databricks por um *fine-grained PAT* com o e-mail `noreply` e testar um commit pelo botão; (2) parte 7.4.3, o notebook de coleta de verdade (consultar a tabela de controle, baixar, extrair e registrar); (3) parte 7.5, executar, validar a landing e abrir o PR
