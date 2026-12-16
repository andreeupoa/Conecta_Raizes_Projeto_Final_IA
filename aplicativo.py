import streamlit as st
from interface import (
    tela_inicio, tela_cadastro, tela_ofertas, tela_demandas,
    tela_oportunidades, tela_solicitacoes, carregar_usuario_ativo,
    aplicar_identidade_visual, mostrar_marca
)
from armazenamento import carregar_dados

st.set_page_config(
    page_title="Conecta Raízes",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

dados = carregar_dados()

# Aplica o visual antes de montar o menu lateral e mostra a logo no topo dele
aplicar_identidade_visual()
with st.sidebar:
    mostrar_marca()
st.sidebar.divider()

usuario = carregar_usuario_ativo(dados)

if usuario:
    st.sidebar.success(f"Conectado como **{usuario['nome']}**")
    st.sidebar.caption(usuario["tipo"].capitalize())
else:
    st.sidebar.info("Cadastre um usuário para começar.")

pagina = st.sidebar.radio(
    "Navegação",
    ["Início", "Cadastrar usuário", "Minhas ofertas", "Minhas demandas",
     "Oportunidades", "Solicitações"],
    label_visibility="visible"
)

st.sidebar.divider()
st.sidebar.caption("Projeto acadêmico | ODS 2")

if pagina == "Início":
    tela_inicio(dados, usuario)
elif pagina == "Cadastrar usuário":
    tela_cadastro(dados)
elif pagina == "Minhas ofertas":
    tela_ofertas(dados, usuario)
elif pagina == "Minhas demandas":
    tela_demandas(dados, usuario)
elif pagina == "Oportunidades":
    tela_oportunidades(dados, usuario)
elif pagina == "Solicitações":
    tela_solicitacoes(dados, usuario)
