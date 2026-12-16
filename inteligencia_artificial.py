
"""Recomendacoes do Conecta Raizes usando o algoritmo KNN."""

import json
from pathlib import Path

from sklearn.neighbors import KNeighborsClassifier


# Localiza o arquivo com os exemplos usados no treinamento.
ARQUIVO_TREINAMENTO = Path(__file__).resolve().parent / "dados" / "treinamento.json"


def normalizar(texto):
    """Deixa o texto em minusculas e remove espacos extras."""
    return str(texto).strip().lower()


def carregar_treinamento():
    """Le os exemplos sinteticos salvos no arquivo JSON."""
    with open(ARQUIVO_TREINAMENTO, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    caracteristicas = []
    classes = []

    for exemplo in dados["exemplos"]:
        item = exemplo["caracteristicas"]

        # A ordem das quatro informacoes deve ser sempre a mesma.
        linha = [
            item["produto_compativel"],
            item["quantidade_compativel"],
            item["preco_compativel"],
            item["mesmo_municipio"]
        ]

        caracteristicas.append(linha)
        classes.append(exemplo["classe"])

    return caracteristicas, classes


def preparar_caracteristicas(oferta, demanda):
    """Transforma uma oferta e uma demanda em quatro valores 0 ou 1."""

    # Produto: nesta versao, os nomes precisam ser iguais.
    produto = int(
        normalizar(oferta["produto"]) == normalizar(demanda["produto"])
    )

    # Quantidade: verifica se a oferta atende ao que foi solicitado.
    quantidade = int(float(oferta["quantidade"]) >= float(demanda["quantidade"]))

    # Preco: se o comprador nao informou limite, nao bloqueamos por preco.
    preco_maximo = demanda.get("preco_maximo")
    if preco_maximo is None or float(preco_maximo) <= 0:
        preco = 1
    else:
        preco = int(float(oferta["preco"]) <= float(preco_maximo))

    # Municipio: registra se os dois usuarios estao no mesmo municipio.
    municipio = int(
        normalizar(oferta.get("municipio", ""))
        == normalizar(demanda.get("municipio", ""))
    )

    return [produto, quantidade, preco, municipio]


def classificar(oferta, demanda):
    """Treina o KNN com os exemplos e classifica a nova combinacao."""
    dados_treinamento, classes_treinamento = carregar_treinamento()

    # K=3: o algoritmo considera os tres exemplos mais proximos.
    # weights='distance' da mais influencia aos exemplos mais proximos.
    modelo = KNeighborsClassifier(
        n_neighbors=3,
        weights="distance",
        metric="euclidean"
    )

    modelo.fit(dados_treinamento, classes_treinamento)

    nova_combinacao = preparar_caracteristicas(oferta, demanda)
    resultado = modelo.predict([nova_combinacao])[0]

    return int(resultado)


def recomendar(ofertas, demandas, usuario_id=None, limite=20):
    """Retorna somente as combinacoes classificadas como compativeis."""
    resultados = []

    for demanda in demandas:
        # Mostra as demandas do usuario que esta usando a plataforma.
        if usuario_id is not None and demanda["usuario_id"] != usuario_id:
            continue

        for oferta in ofertas:
            # Nao recomenda a oferta do proprio usuario da demanda.
            if oferta["usuario_id"] == demanda["usuario_id"]:
                continue

            classe = classificar(oferta, demanda)

            if classe == 1:
                resultados.append({
                    "oferta": oferta,
                    "demanda": demanda,
                    "compatibilidade": "Compativel"
                })

    return resultados[:limite]
