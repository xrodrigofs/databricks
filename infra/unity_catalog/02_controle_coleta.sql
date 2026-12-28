-- =============================================================================
-- Fundos CVM Lakehouse — tabela de controle da coleta (ambiente dev)
--
-- Executar no SQL Editor do workspace dbw-fundoscvm-dev, com o warehouse
-- wh-fundoscvm-dev. Usa IF NOT EXISTS: seguro para reexecutar.
--
-- Para que serve:
--   Cada arquivo baixado da CVM vira uma linha aqui. Antes de baixar, o
--   notebook de coleta consulta esta tabela: se a mesma url com o mesmo
--   atualizado_em já tem status SUCESSO, o download é pulado (idempotência).
--
-- Tabela MANAGED (sem LOCATION): os dados ficam na managed location do
-- catálogo fundos_dev, e o Unity Catalog cuida do ciclo de vida dos arquivos.
-- =============================================================================

CREATE TABLE IF NOT EXISTS fundos_dev.landing.controle_coleta (
  conjunto       STRING    NOT NULL COMMENT 'Conjunto de dados da API da CVM (ex.: fi-cad, fi-doc-inf_diario)',
  nome_arquivo   STRING    NOT NULL COMMENT 'Nome do arquivo no fim da URL (ex.: inf_diario_fi_202612.zip)',
  url            STRING    NOT NULL COMMENT 'URL de download do arquivo',
  atualizado_em  TIMESTAMP          COMMENT 'last_modified informado pela API da CVM',
  data_coleta    DATE      NOT NULL COMMENT 'Data em que a coleta rodou (partição das pastas na landing)',
  caminho_zip    STRING             COMMENT 'Caminho do ZIP salvo no volume raw',
  tamanho_bytes  BIGINT             COMMENT 'Tamanho do ZIP baixado',
  sha256         STRING             COMMENT 'Impressão digital do ZIP, para detectar arquivos iguais',
  qtd_csv        INT                COMMENT 'Quantidade de CSVs extraídos do ZIP',
  status         STRING    NOT NULL COMMENT 'SUCESSO ou FALHA',
  mensagem_erro  STRING             COMMENT 'Mensagem da exceção quando status = FALHA',
  registrado_em  TIMESTAMP NOT NULL COMMENT 'Momento em que a linha foi gravada'
)
COMMENT 'Controle da coleta de arquivos da CVM: uma linha por arquivo por execução';