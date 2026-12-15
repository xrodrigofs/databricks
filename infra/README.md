# Infraestrutura

Scripts para recriar o ambiente do projeto do zero. Execute na ordem.

| Ordem | Onde executar | Arquivo / ação | O que cria |
|---|---|---|---|
| 1 | Azure Cloud Shell (Bash) | `azure/01_recursos_dev.sh` | Resource group, storage ADLS Gen2 (`landing`, `lakehouse`), Access Connector e permissão de dados |
| 2 | Portal da Azure | Manual | Budget do resource group (R$ 100/mês, alertas de 50%, 80%, 100% e previsão de 100%) |
| 3 | Portal da Azure | Manual | Workspace `dbw-fundoscvm-dev`: Azure Databricks > Create, **Workspace type: Serverless**, **Premium**, região **East US**, com as tags do projeto |
| 4 | Workspace Databricks | Manual | SQL warehouse `wh-fundoscvm-dev`: Serverless, 2X-Small, scaling 1–1, auto stop no menor valor |
| 5 | Workspace Databricks | Manual | Storage credential `cred_fundoscvm_dev` (Azure Managed Identity, resource ID do Access Connector) |
| 6 | SQL Editor do workspace | `unity_catalog/01_setup_fundos_dev.sql` | External locations, catálogo `fundos_dev`, schemas e volume da landing |

## Padrões

- **Região:** East US, a mesma do metastore `metastore_azure_eastus`. O workspace se liga a ele automaticamente.
- **Nomes:** convenção do Microsoft Cloud Adoption Framework (`rg-`, `st`, `ac-`, `dbw-`).
- **Tags em todos os recursos Azure:** `projeto=fundos-cvm`, `ambiente=dev`, `responsavel=rodrigo`.
- **Segurança:** nenhum segredo nos scripts. O acesso ao storage usa managed identity, sem chaves.

## Arquitetura de storage

```
stfundoscvmdevrf (ADLS Gen2)
 ├─ landing/    → volume fundos_dev.landing.raw (arquivos brutos)
 └─ lakehouse/  → managed location do catálogo fundos_dev (tabelas Delta)
```
