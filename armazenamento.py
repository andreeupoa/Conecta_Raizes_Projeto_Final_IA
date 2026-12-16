import json
import os
import sys
from pathlib import Path

def pasta_dados():
    """Mantém os dados fora do executável, para que continuem salvos."""
    if getattr(sys, "frozen", False):
        pasta = Path(sys.executable).resolve().parent / "dados"
    else:
        pasta = Path(__file__).resolve().parent / "dados"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta

ARQUIVO_DADOS = pasta_dados() / "dados.json"

DADOS_INICIAIS = {
    "usuarios": [],
    "ofertas": [],
    "demandas": [],
    "solicitacoes": []
}

def carregar_dados():
    if not ARQUIVO_DADOS.exists():
        salvar_dados(DADOS_INICIAIS)
    try:
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        for chave in DADOS_INICIAIS:
            dados.setdefault(chave, [])
        return dados
    except (json.JSONDecodeError, OSError):
        return {chave: [] for chave in DADOS_INICIAIS}

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=4)

