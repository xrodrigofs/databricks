"""Configurações centrais da coleta: nomes, caminhos e regras de seleção de arquivos.

Por enquanto, os valores apontam para o ambiente de desenvolvimento (fundos_dev).
Na fase de CI/CD, eles passarão a vir de parâmetros por ambiente (dev e prd).
"""

# Unity Catalog
CATALOGO = "fundos_dev"
TABELA_CONTROLE = f"{CATALOGO}.landing.controle_coleta"

# Landing (volume do Unity Catalog)
VOLUME_RAW = f"/Volumes/{CATALOGO}/landing/raw"
PASTA_CVM_ZIP = f"{VOLUME_RAW}/cvm/zip"
PASTA_CVM_CSV = f"{VOLUME_RAW}/cvm/csv"

# API do portal Dados Abertos CVM (CKAN)
CVM_API_URL = "https://dados.cvm.gov.br/api/3/action/package_show"
TIMEOUT_API_SEGUNDOS = 30
TIMEOUT_DOWNLOAD_SEGUNDOS = 300

# Formato dos arquivos da CVM
ENCODING_CVM = "ISO-8859-1"

# Conjuntos e arquivos coletados nesta fase
CONJUNTO_CADASTRO = "fi-cad"
CONJUNTO_INFORME_DIARIO = "fi-doc-inf_diario"
ARQUIVO_CADASTRO = "registro_fundo_classe.zip"
MESES_INFORME_DIARIO = 2  # mês atual e anterior: os que a CVM atualiza todo dia

# Para qual tabela (pasta da landing) vai cada CSV extraído
TABELA_POR_PADRAO_CSV = {
    r"^inf_diario_fi_\d{6}\.csv$": "inf_diario",
    r"^registro_fundo\.csv$": "registro_fundo",
    r"^registro_classe\.csv$": "registro_classe",
    r"^registro_subclasse\.csv$": "registro_subclasse",
}