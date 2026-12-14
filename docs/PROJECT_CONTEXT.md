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
- Semana 2, sessão 3 concluída: decisões de arquitetura tomadas (Serverless + laboratório Classic); acesso ao Account Console resolvido; infraestrutura de storage criada.
- Infraestrutura atual (East US, com tags `projeto=fundos-cvm`, `ambiente=dev`, `responsavel=rodrigo`):
  - Resource group `rg-fundoscvm-dev`, com budget `budget-rg-fundoscvm-dev` (R$ 100/mês)
  - Storage ADLS Gen2 `stfundoscvmdevrf`, containers `landing` e `lakehouse`
  - Access Connector `ac-fundoscvm-dev`, com Storage Blob Data Contributor no storage
- Próximo passo (Sessão 4): criar o workspace Serverless pelo Account Console; no Unity Catalog, criar storage credential, external locations, catálogo `fundos_dev`, schemas e volume da landing.
