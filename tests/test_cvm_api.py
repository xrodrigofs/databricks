"""Testes das funções de seleção de arquivos da API da CVM (sem acesso à internet)."""

from datetime import date

from fundos_cvm.cvm_api import meses_recentes, nome_arquivo, selecionar_arquivos


def test_meses_recentes_no_mesmo_ano():
    assert meses_recentes(date(2026, 12, 19), 2) == ["202612", "202611"]


def test_meses_recentes_na_virada_do_ano():
    assert meses_recentes(date(2026, 1, 5), 2) == ["202601", "202512"]


def test_nome_arquivo_pega_o_fim_da_url():
    url = "https://dados.cvm.gov.br/dados/FI/CAD/DADOS/registro_fundo_classe.zip"
    assert nome_arquivo(url) == "registro_fundo_classe.zip"


def test_selecionar_arquivos_nao_confunde_dicionario_com_dado():
    # Arrange: recursos parecidos com os da API, incluindo o dicionário "meta_" (bug da Sessão 5)
    nomes = [
        "meta_registro_fundo_classe.zip",
        "registro_fundo_classe.zip",
        "inf_diario_fi_202612.zip",
        "inf_diario_fi_202611.zip",
        "inf_diario_fi_202610.zip",
    ]
    recursos = [{"nome_arquivo": n, "url": f"https://exemplo/{n}"} for n in nomes]

    # Act
    selecionados = selecionar_arquivos(recursos, date(2026, 12, 21))

    # Assert
    assert {r["nome_arquivo"] for r in selecionados} == {
        "registro_fundo_classe.zip",
        "inf_diario_fi_202612.zip",
        "inf_diario_fi_202611.zip",
    }