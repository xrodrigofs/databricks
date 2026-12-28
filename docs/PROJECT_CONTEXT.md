# PROJECT_CONTEXT — cole este arquivo no início de cada conversa com o tutor

## Quem sou
- Iniciante em Databricks, estudando cerca de 1 hora por dia durante 12 semanas.
- Objetivos: certificação Databricks Certified Data Engineer Associate (guia de maio de 2026) e portfólio no GitHub.
- Preferência de ensino: começar do zero em todos os assuntos, com reforço extra nos pontos fracos.

## Pontos fracos (simulado01: 29/46 = 63%)
- Governança: 50% (Delta Sharing, Lakehouse Federation, permissões)
- Transformações: 57% (deduplicação, agregações, Liquid Clustering)
- Escolha de compute: serverless job, spot instances, limitações do serverless
- Auto Loader, CDC em Declarative Pipelines, Bundles, modo triggered vs continuous

## Projeto atual: Fundos CVM Lakehouse
- Dados: fundos de investimento da CVM (cadastro, informe diário, carteiras, companhias abertas, FCA) + Banco Central (CDI, Selic, IPCA).
- Plataforma: Azure Databricks (pago) + Unity Catalog + ADLS Gen2.
- Cenário: time de dados de uma plataforma de investimentos (Produtos, Risco, Compliance, BI).
- Documento de visão: `docs/01-visao-do-projeto.md`.
- Projetos anteriores (Mobilidade Rio, curso Bikes, infraestrutura `stvitoriadataeastus`) foram descartados: tudo será criado do zero.

## Decisões já tomadas
1. Fonte: fundos da CVM.
2. Um catálogo por ambiente (`fundos_dev`, `fundos_prd`) e um schema por camada.
3. Landing em Volume do Unity Catalog sobre ADLS Gen2.
4. Auto Loader para arquivos recorrentes; COPY INTO para cargas pontuais.
5. AUTO CDC a partir de snapshots para o cadastro (SCD2).
6. (Revisada) Serverless por padrão; compute clássico só no workspace de laboratório.
7. Declarative Automation Bundles + GitHub Actions.
8. Nenhum dado nem credencial no repositório.
9. Workspace Serverless como ambiente principal + workspace Classic temporário (laboratório), apagado depois do uso.
10. Dados do projeto no ADLS Gen2 próprio (external location), não no storage padrão do Serverless.
11. Usuário `adm-databricks` (Entra ID, Global Administrator, MFA) só para administração; é account admin no Account Console.
12. Tags em todos os recursos Azure: `projeto`, `ambiente`, `responsavel`.
13. Landing em duas etapas: ZIP original guardado + CSVs extraídos (o Spark não lê `.zip`).
14. Silver: CNPJ padronizado (só dígitos, 14 posições, `STRING`); chave do informe diário com `<=>` (`ID_SUBCLASSE` nulo em 96%).
15. Ligação do informe diário: CNPJ da classe; sem par, CNPJ do fundo; registrar o nível da ligação.
16. A lógica fica em `src/fundos_cvm` (com testes pytest); os notebooks só orquestram e importam o `src/` via `sys.path`. Empacotar como wheel na semana de Bundles.
17. Onde editar: `src/`, `tests/`, `infra/`, `docs/` no VS Code; `notebooks/` no Databricks. Ao trocar de ferramenta: commit + push numa, pull na outra.
18. Notebooks no formato `.ipynb` (padrão atual do Databricks); outputs não são versionados.
19. Commits de notebooks pelo Web Terminal até a credencial Git virar PAT com e-mail `noreply` (o botão Commit & Push com GitHub App usa o e-mail pessoal e o GitHub recusa com GH007).

## Ambiente
- Windows; VS Code 1.140.0; Python 3.13.3 (provavelmente instalar 3.12 para o Databricks Connect); Git 2.55.0.
- Repositório local: `C:\Users\xrodr\projetos\fundos-cvm-lakehouse`.
- GitHub: `github.com/xrodrigofs/databricks` (público), autenticação pelo Git Credential Manager.
- Fluxo de trabalho: GitHub Flow (branch `tipo/descricao` → pull request → squash and merge). Commits no padrão Conventional Commits.

## Situação da Azure (após a limpeza de 13/12/2026)
- Assinatura **compartilhada** com outra pessoa: não alterar `rg-meus-alertas` (de terceiro) nem `NetworkWatcherRG` (da Azure).
- Região usada: East US.
- Budget: `budget-estudos-databricks`, R$ 200/mês, no nível de cobrança. Criar também um budget por resource group do projeto.
- Unity Catalog: metastore `metastore_azure_eastus` (criado automaticamente, sem storage root) mantido e vazio. O workspace novo em East US será ligado a ele.
- Account Console: acessar com o usuário `adm-databricks` em janela anônima. Metastore único: `metastore_azure_eastus` (vazio, atribuição automática de workspaces em East US). O metastore de East US 2 foi apagado.
- Diretório (Entra ID) com dois Global Administrators: o usuário e o amigo que divide a assinatura e os custos.
- Atenção: o workspace com Secure Cluster Connectivity cria um NAT Gateway que custa cerca de R$ 190/mês mesmo sem uso.

## Onde paramos
- Semana 1, sessão 1 concluída: fonte de dados definida, documento de visão escrito, repositório publicado, primeiro pull request feito.
- Semana 2, sessão 2 concluída: budget criado, inventário feito, ambiente antigo apagado (Unity Catalog e Azure).
- Semana 2, sessão 4 concluída: workspace Serverless criado e Unity Catalog configurado. Scripts de recriação em `infra/`.
- Infraestrutura atual (East US, com tags `projeto=fundos-cvm`, `ambiente=dev`, `responsavel=rodrigo`):
  - Azure: resource group `rg-fundoscvm-dev` (budget `budget-rg-fundoscvm-dev`, R$ 100/mês); storage ADLS Gen2 `stfundoscvmdevrf` com containers `landing` e `lakehouse`; Access Connector `ac-fundoscvm-dev` (Storage Blob Data Contributor no storage); workspace Serverless `dbw-fundoscvm-dev` (Premium, sem NAT Gateway)
  - Databricks: SQL warehouse `wh-fundoscvm-dev` (Serverless, 2X-Small); workspace catalog `dbw_fundoscvm_dev` (default storage, só para rascunhos)
  - Unity Catalog: storage credential `cred_fundoscvm_dev`; external locations `extloc_fundoscvm_dev_landing` e `extloc_fundoscvm_dev_lakehouse` (file events desligados); catálogo `fundos_dev` (managed location `abfss://lakehouse@stfundoscvmdevrf.dfs.core.windows.net/fundos_dev`); schemas `landing`, `bronze`, `silver`, `gold`; volume external `fundos_dev.landing.raw` (`/Volumes/fundos_dev/landing/raw/`)
- Uso das contas: `@hotmail.com` para o dia a dia no workspace (workspace admin); `adm-databricks` só para o Account Console.
- Semana 3, sessão 5 concluída: GitHub ligado ao workspace (Git folder `databricks`, aplicativo com acesso só a este repositório); notebook de exploração na branch `feat/exploracao-cvm`; descobertas em `docs/02-exploracao-fontes-cvm.md`.
- Git no workspace: Web Terminal com Git CLI; identidade configurada no repositório com o e-mail `noreply` do GitHub.
- Amostra de exploração em `/Volumes/fundos_dev/landing/raw/_exploracao/cvm/` (dicionários, cadastro e informe diário de nov/2026).
- Semana 3, sessão 6 concluída: exploração encerrada (CNPJs órfãos explicados; regra de ligação definida). **Nenhum dado entrou ainda no pipeline oficial**: tudo está em `_exploracao`.
- Semana 4, sessão 7 concluída (21 a 28/12): módulos de coleta com 15 testes; tabela `fundos_dev.landing.controle_coleta` (managed, vazia) criada por `infra/unity_catalog/02_controle_coleta.sql`; notebook `notebooks/01_coleta/01_coletar_cvm.ipynb` importando o `src/` no Databricks (células 1 a 3). Branch `feat/coleta-cvm`, último commit `5701a53`, ainda sem PR.
- Pendências: trocar a credencial Git por PAT com e-mail `noreply`; ativar file events na semana 4; verificar e-mail dos commits antigos da `main`; proteção da `main` na semana de CI/CD; explorar CDA, companhias e FCA quando entrarem no pipeline.
- Próximo passo (Sessão 8): PAT no Databricks; parte 7.4.3 (notebook de coleta: tabela de controle, download, extração, registro); parte 7.5 (executar, validar a landing, abrir o PR).
