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
6. Job cluster no início, depois comparação com serverless.
7. Declarative Automation Bundles + GitHub Actions.
8. Nenhum dado nem credencial no repositório.

## Ambiente
- Windows; VS Code 1.140.0; Python 3.13.3 (provavelmente instalar 3.12 para o Databricks Connect); Git 2.55.0.
- Repositório local: `C:\Users\xrodr\projetos\fundos-cvm-lakehouse`.
- GitHub: `github.com/xrodrigofs/databricks` (público), autenticação pelo Git Credential Manager.
- Fluxo de trabalho: GitHub Flow (branch `tipo/descricao` → pull request → squash and merge). Commits no padrão Conventional Commits.

## Onde paramos
- Semana 1, sessão 1 concluída: fonte de dados definida, documento de visão escrito, repositório publicado, primeiro pull request feito.
- Próximo passo (Semana 2): preparar a Azure — budget e alertas de custo, resource group, ADLS Gen2, Access Connector — e estudar os tipos de compute do Databricks.
