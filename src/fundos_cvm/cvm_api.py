"""Funções para descobrir, na API da CVM, quais arquivos devem ser coletados."""

import logging
from datetime import date

import requests

from fundos_cvm import config

logger = logging.getLogger(__name__)


def listar_recursos(conjunto: str) -> list[dict]:
    """Consulta a API da CVM e devolve os arquivos (recursos) de um conjunto de dados."""
    logger.info("Consultando a API da CVM: conjunto=%s", conjunto)
    resposta = requests.get(
        config.CVM_API_URL,
        params={"id": conjunto},
        timeout=config.TIMEOUT_API_SEGUNDOS,
    )
    resposta.raise_for_status()
    corpo = resposta.json()
    if not corpo.get("success"):
        raise RuntimeError(f"A API da CVM respondeu sem sucesso para o conjunto {conjunto}")

    recursos = [
        {
            "conjunto": conjunto,
            "nome_arquivo": nome_arquivo(r["url"]),
            "url": r["url"],
            "atualizado_em": r.get("last_modified") or r.get("metadata_modified"),
            "tamanho_bytes": r.get("size"),
        }
        for r in corpo["result"]["resources"]
    ]
    logger.info("Conjunto %s: %d arquivos encontrados", conjunto, len(recursos))
    return recursos


def nome_arquivo(url: str) -> str:
    """Devolve só o nome do arquivo no fim de uma URL."""
    return url.rstrip("/").split("/")[-1]


def meses_recentes(referencia: date, quantidade: int) -> list[str]:
    """Devolve os últimos meses no formato AAAAMM, começando pelo mês da data de referência.

    Exemplo: meses_recentes(date(2026, 1, 15), 2) -> ["202601", "202512"]
    """
    meses = []
    ano, mes = referencia.year, referencia.month
    for _ in range(quantidade):
        meses.append(f"{ano}{mes:02d}")
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return meses


def selecionar_arquivos(recursos: list[dict], referencia: date) -> list[dict]:
    """Escolhe, entre todos os arquivos da API, os que entram na coleta desta fase."""
    nomes_desejados = {config.ARQUIVO_CADASTRO} | {
        f"inf_diario_fi_{mes}.zip"
        for mes in meses_recentes(referencia, config.MESES_INFORME_DIARIO)
    }
    selecionados = [r for r in recursos if r["nome_arquivo"] in nomes_desejados]

    encontrados = {r["nome_arquivo"] for r in selecionados}
    faltando = nomes_desejados - encontrados
    if faltando:
        logger.warning("Arquivos esperados que não estão na API: %s", sorted(faltando))
    return selecionados