#!/usr/bin/env bash
# =============================================================================
# Fundos CVM Lakehouse — recursos Azure do ambiente de desenvolvimento (dev)
#
# Executar no Azure Cloud Shell (Bash), logado na assinatura correta.
# O script é seguro para reexecutar: recursos que já existem são mantidos.
#
# Cria:
#   - Resource group rg-fundoscvm-dev (East US, mesma região do metastore)
#   - Storage ADLS Gen2 stfundoscvmdevrf com os containers landing e lakehouse
#   - Access Connector ac-fundoscvm-dev (managed identity system-assigned)
#   - Papel Storage Blob Data Contributor da identidade no storage
#
# Passos manuais (fora deste script):
#   - Budget do resource group (portal: Cost Management > Budgets)
#   - Workspace Serverless dbw-fundoscvm-dev (portal: Azure Databricks > Create,
#     Workspace type = Serverless, Pricing tier = Premium, tags do projeto)
# =============================================================================
set -euo pipefail

RG="rg-fundoscvm-dev"
LOC="eastus"
ST="stfundoscvmdevrf"
AC="ac-fundoscvm-dev"
TAGS=(projeto=fundos-cvm ambiente=dev responsavel=rodrigo)

echo ">> Resource group"
az group create --name "$RG" --location "$LOC" --tags "${TAGS[@]}" -o none

echo ">> Storage ADLS Gen2 (hierarchical namespace habilitado)"
if ! az storage account show --name "$ST" --resource-group "$RG" -o none 2>/dev/null; then
  az storage account create \
    --name "$ST" \
    --resource-group "$RG" \
    --location "$LOC" \
    --sku Standard_LRS \
    --kind StorageV2 \
    --hns true \
    --access-tier Hot \
    --min-tls-version TLS1_2 \
    --allow-blob-public-access false \
    --tags "${TAGS[@]}" \
    -o none
fi

echo ">> Containers"
for CONTAINER in landing lakehouse; do
  az storage container create --account-name "$ST" --name "$CONTAINER" --auth-mode key -o none
done

echo ">> Access Connector (managed identity)"
if ! az databricks access-connector show --name "$AC" --resource-group "$RG" -o none 2>/dev/null; then
  az databricks access-connector create \
    --name "$AC" \
    --resource-group "$RG" \
    --location "$LOC" \
    --identity-type SystemAssigned \
    --tags "${TAGS[@]}" \
    -o none
fi

echo ">> Permissão de dados (data plane) da identidade no storage"
PRINCIPAL_ID=$(az databricks access-connector show --name "$AC" --resource-group "$RG" --query identity.principalId -o tsv)
STORAGE_ID=$(az storage account show --name "$ST" --resource-group "$RG" --query id -o tsv)

EXISTE=$(az role assignment list --assignee "$PRINCIPAL_ID" --scope "$STORAGE_ID" \
  --role "Storage Blob Data Contributor" --query "length(@)" -o tsv)
if [ "$EXISTE" = "0" ]; then
  az role assignment create \
    --assignee-object-id "$PRINCIPAL_ID" \
    --assignee-principal-type ServicePrincipal \
    --role "Storage Blob Data Contributor" \
    --scope "$STORAGE_ID" \
    -o none
fi

echo ">> Resumo"
az resource list --resource-group "$RG" --query "[].{nome:name, tipo:type}" -o table
echo ""
echo "Resource ID do Access Connector (usar ao criar a storage credential no Unity Catalog):"
az databricks access-connector show --name "$AC" --resource-group "$RG" --query id -o tsv
