"""Testes das funções de arquivo, usando pastas temporárias no lugar do volume do Databricks."""

import os
import zipfile
from datetime import date

import pytest

from fundos_cvm.arquivos import calcular_sha256, extrair_zip, tabela_destino

DATA_COLETA = date(2026, 12, 21)


def criar_zip(pasta, arquivos: dict[str, str]) -> str:
    """Cria um ZIP de teste com os arquivos informados ({nome: conteúdo}) e devolve o caminho."""
    caminho = os.path.join(pasta, "teste.zip")
    with zipfile.ZipFile(caminho, "w") as pacote:
        for nome, conteudo in arquivos.items():
            pacote.writestr(nome, conteudo)
    return caminho


@pytest.mark.parametrize(
    "nome_csv, tabela_esperada",
    [
        ("inf_diario_fi_202612.csv", "inf_diario"),
        ("registro_fundo.csv", "registro_fundo"),
        ("registro_classe.csv", "registro_classe"),
        ("registro_subclasse.csv", "registro_subclasse"),
        ("meta_registro_classe.txt", None),
        ("inf_diario_fi_2026.csv", None),
        ("registro_fundo.csv.tmp", None),
    ],
)
def test_tabela_destino(nome_csv, tabela_esperada):
    assert tabela_destino(nome_csv) == tabela_esperada


def test_extrair_zip_separa_cada_csv_na_pasta_da_sua_tabela(tmp_path):
    # Arrange
    caminho_zip = criar_zip(
        tmp_path,
        {
            "registro_fundo.csv": "ID_Registro_Fundo;CNPJ_Fundo\n1;00000000000191\n",
            "registro_classe.csv": "ID_Registro_Classe;ID_Registro_Fundo\n10;1\n",
            "registro_subclasse.csv": "ID_Subclasse;ID_Registro_Classe\nA;10\n",
        },
    )
    pasta_base = str(tmp_path / "csv")

    # Act
    extraidos = extrair_zip(caminho_zip, DATA_COLETA, pasta_base)

    # Assert
    assert {e["tabela"] for e in extraidos} == {"registro_fundo", "registro_classe", "registro_subclasse"}
    esperado = tmp_path / "csv" / "registro_fundo" / "data_coleta=2026-12-21" / "registro_fundo.csv"
    assert esperado.exists()
    assert esperado.read_text() == "ID_Registro_Fundo;CNPJ_Fundo\n1;00000000000191\n"
    assert list(tmp_path.rglob("*.tmp")) == []  # a gravação atômica não deixa temporários


def test_extrair_zip_ignora_arquivo_desconhecido(tmp_path):
    caminho_zip = criar_zip(
        tmp_path,
        {"leia-me.txt": "arquivo que não é tabela", "registro_fundo.csv": "a;b\n1;2\n"},
    )

    extraidos = extrair_zip(caminho_zip, DATA_COLETA, str(tmp_path / "csv"))

    assert [e["tabela"] for e in extraidos] == ["registro_fundo"]


def test_extrair_zip_recusa_caminho_malicioso(tmp_path):
    caminho_zip = criar_zip(tmp_path, {"../registro_fundo.csv": "a;b\n1;2\n"})

    with pytest.raises(ValueError, match="Caminho suspeito"):
        extrair_zip(caminho_zip, DATA_COLETA, str(tmp_path / "csv"))


def test_calcular_sha256_de_conteudo_conhecido(tmp_path):
    arquivo = tmp_path / "abc.txt"
    arquivo.write_bytes(b"abc")

    assert calcular_sha256(str(arquivo)) == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )