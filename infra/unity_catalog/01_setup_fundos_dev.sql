-- =============================================================================
-- Fundos CVM Lakehouse — objetos do Unity Catalog do ambiente dev
--
-- Executar no SQL Editor do workspace dbw-fundoscvm-dev, com um SQL warehouse.
-- Todos os comandos usam IF NOT EXISTS: o script é seguro para reexecutar.
--
-- Pré-requisitos:
--   1. Recursos Azure criados (infra/azure/01_recursos_dev.sh)
--   2. Storage credential cred_fundoscvm_dev criada pela interface:
--      Catalog > External data > Credentials > Create credential
--      (Storage Credential, Azure Managed Identity, Access connector ID =
--       resource ID do ac-fundoscvm-dev, user assigned identity em branco)
--
-- Hierarquia criada:
--   cred_fundoscvm_dev
--     ├─ extloc_fundoscvm_dev_landing   → abfss://landing@stfundoscvmdevrf...
--     └─ extloc_fundoscvm_dev_lakehouse → abfss://lakehouse@stfundoscvmdevrf...
--   fundos_dev (managed location no container lakehouse)
--     ├─ landing  (volume external raw → container landing)
--     ├─ bronze
--     ├─ silver
--     └─ gold
--
-- Observação: os file events das external locations estão DESLIGADOS.
-- Serão ativados na semana de ingestão, junto com os papéis Azure necessários
-- (Storage Account Contributor, EventGrid EventSubscription Contributor e
-- Storage Queue Data Contributor para a identidade do Access Connector).
-- =============================================================================

-- External locations: credential (quem acessa) + caminho (onde)
CREATE EXTERNAL LOCATION IF NOT EXISTS extloc_fundoscvm_dev_landing
URL 'abfss://landing@stfundoscvmdevrf.dfs.core.windows.net/'
WITH (STORAGE CREDENTIAL cred_fundoscvm_dev)
COMMENT 'Arquivos originais da CVM e do Banco Central';

CREATE EXTERNAL LOCATION IF NOT EXISTS extloc_fundoscvm_dev_lakehouse
URL 'abfss://lakehouse@stfundoscvmdevrf.dfs.core.windows.net/'
WITH (STORAGE CREDENTIAL cred_fundoscvm_dev)
COMMENT 'Managed location das tabelas Delta do catálogo fundos_dev';

-- Catálogo do ambiente dev, com as tabelas managed no nosso storage
CREATE CATALOG IF NOT EXISTS fundos_dev
MANAGED LOCATION 'abfss://lakehouse@stfundoscvmdevrf.dfs.core.windows.net/fundos_dev'
COMMENT 'Projeto Fundos CVM Lakehouse - ambiente de desenvolvimento';

USE CATALOG fundos_dev;

-- Um schema por camada
CREATE SCHEMA IF NOT EXISTS landing COMMENT 'Arquivos originais recebidos das fontes (volumes)';
CREATE SCHEMA IF NOT EXISTS bronze  COMMENT 'Dados brutos em Delta, com metadados de ingestão';
CREATE SCHEMA IF NOT EXISTS silver  COMMENT 'Dados limpos, tipados, deduplicados e validados';
CREATE SCHEMA IF NOT EXISTS gold    COMMENT 'Produtos de dados para Produtos, Risco, Compliance e BI';

-- Volume external para os arquivos brutos (separado das tabelas, permite lifecycle policies)
CREATE EXTERNAL VOLUME IF NOT EXISTS fundos_dev.landing.raw
LOCATION 'abfss://landing@stfundoscvmdevrf.dfs.core.windows.net/raw'
COMMENT 'Arquivos originais da CVM e do Banco Central, organizados por fonte e data de coleta';

-- Verificações
DESCRIBE CATALOG EXTENDED fundos_dev;
SHOW SCHEMAS IN fundos_dev;
SHOW VOLUMES IN fundos_dev.landing;
LIST '/Volumes/fundos_dev/landing/raw/';
