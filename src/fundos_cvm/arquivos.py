"""Funções de arquivo: caminhos da landing, download, hash e extração de ZIP."""

import hashlib
import logging
import os
import re
import shutil
import zipfile
from datetime import date

import requests

from fundos_cvm import config

logger = logging.getLogger(__name__)

TAMANHO_BLOCO = 1024 * 1024  # 1 MB


def pasta_zip(conjunto: str, data_coleta: date, pasta_base: str = config.PASTA_CVM_ZIP) -> str:
    """Pasta onde fica o ZIP original: <base>/<conjunto>/data_coleta=AAAA-MM-DD."""
    return f"{pasta_base}/{conjunto}/data_coleta={data_coleta.isoformat()}"


def pasta_csv(tabela: str, data_coleta: date, pasta_base: str = config.PASTA_CVM_CSV) -> str:
    """Pasta onde fica o CSV extraído: <base>/<tabela>/data_coleta=AAAA-MM-DD."""
    return f"{pasta_base}/{tabela}/data_coleta={data_coleta.isoformat()}"


def tabela_destino(nome_csv: str) -> str | None:
    """Diz para qual tabela vai um CSV, pelo nome. Devolve None se o nome não for reconhecido."""
    for padrao, tabela in config.TABELA_POR_PADRAO_CSV.items():
        if re.match(padrao, nome_csv):
            return tabela
    return None


def baixar_arquivo(url: str, caminho_destino: str) -> int:
    """Baixa um arquivo em blocos, com gravação atômica. Devolve o tamanho em bytes."""
    os.makedirs(os.path.dirname(caminho_destino), exist_ok=True)
    temporario = f"{caminho_destino}.tmp"
    bytes_baixados = 0
    try:
        with requests.get(url, stream=True, timeout=config.TIMEOUT_DOWNLOAD_SEGUNDOS) as resposta:
            resposta.raise_for_status()
            with open(temporario, "wb") as arquivo:
                for bloco in resposta.iter_content(chunk_size=TAMANHO_BLOCO):
                    arquivo.write(bloco)
                    bytes_baixados += len(bloco)
        os.replace(temporario, caminho_destino)  # só aqui o arquivo final "aparece"
    except Exception:
        if os.path.exists(temporario):
            os.remove(temporario)  # não deixa lixo pela metade
        raise
    logger.info("Baixado: %s (%d bytes)", caminho_destino, bytes_baixados)
    return bytes_baixados


def calcular_sha256(caminho: str) -> str:
    """Calcula a impressão digital (hash SHA-256) de um arquivo, lendo em blocos."""
    sha = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(TAMANHO_BLOCO), b""):
            sha.update(bloco)
    return sha.hexdigest()


def extrair_zip(
    caminho_zip: str, data_coleta: date, pasta_base: str = config.PASTA_CVM_CSV
) -> list[dict]:
    """Extrai os CSVs de um ZIP, cada um para a pasta da sua tabela, com gravação atômica."""
    extraidos = []
    with zipfile.ZipFile(caminho_zip) as pacote:
        for nome in pacote.namelist():
            if nome.endswith("/"):  # entrada de pasta dentro do ZIP: não há o que extrair
                continue
            if nome.startswith("/") or ".." in nome:  # proteção contra zip slip
                raise ValueError(f"Caminho suspeito dentro do ZIP: {nome}")

            nome_csv = os.path.basename(nome)
            tabela = tabela_destino(nome_csv)
            if tabela is None:
                logger.warning("Ignorado (sem tabela de destino): %s em %s", nome, caminho_zip)
                continue

            pasta = pasta_csv(tabela, data_coleta, pasta_base)
            os.makedirs(pasta, exist_ok=True)
            destino = f"{pasta}/{nome_csv}"
            temporario = f"{destino}.tmp"
            with pacote.open(nome) as origem, open(temporario, "wb") as saida:
                shutil.copyfileobj(origem, saida, length=TAMANHO_BLOCO)
            os.replace(temporario, destino)

            extraidos.append({"tabela": tabela, "caminho": destino})
            logger.info("Extraído: %s -> tabela %s", nome_csv, tabela)
    return extraidos