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

## Onde paramos
- Semana 1, sessão 1: projeto e fonte de dados definidos; documento de visão escrito.
- Próximo passo: verificar ferramentas instaladas (VS Code, Python, Git), criar o repositório no GitHub e fazer o primeiro commit.
