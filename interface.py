import streamlit as st
from datetime import date
from armazenamento import salvar_dados
from servicos import (
    cadastrar_usuario, cadastrar_oferta, cadastrar_demanda,
    solicitar_contato, atualizar_solicitacao, buscar_usuario
)
from inteligencia_artificial import recomendar

def carregar_usuario_ativo(dados):
    if not dados["usuarios"]:
        return None
    opcoes = {f"{u['nome']} ({u['tipo']}) - #{u['id']}": u["id"]
              for u in dados["usuarios"]}
    escolha = st.sidebar.selectbox("Usuário de demonstração", list(opcoes.keys()))
    usuario_id = opcoes[escolha]
    return buscar_usuario(dados, usuario_id)

def exigir_usuario(usuario):
    if usuario is None:
        st.warning("Cadastre um usuário primeiro, na opção 'Cadastrar usuário'.")
        return False
    return True

def tela_inicio(dados, usuario):
    st.title("🌱 Conecta Raízes")
    st.subheader("Juntos pela agricultura familiar")
    st.write("Uma plataforma para aproximar quem produz de quem precisa comprar.")
    if usuario:
        ofertas = len([x for x in dados["ofertas"] if x["usuario_id"] == usuario["id"]])
        demandas = len([x for x in dados["demandas"] if x["usuario_id"] == usuario["id"]])
        solicitacoes = len([x for x in dados["solicitacoes"]
                            if x["destinatario_id"] == usuario["id"]
                            or x["solicitante_id"] == usuario["id"]])
        c1, c2, c3 = st.columns(3)
        c1.metric("Minhas ofertas", ofertas)
        c2.metric("Minhas demandas", demandas)
        c3.metric("Solicitações", solicitacoes)
        st.success(f"Olá, {usuario['nome']}! Confira as oportunidades disponíveis.")
    else:
        st.info("Para começar, cadastre um usuário no menu ao lado.")
    st.markdown("### Como funciona")
    st.markdown("1. Cadastre seu perfil.  2. Publique ofertas ou demandas.  "
                "3. Confira as oportunidades sugeridas.  4. Envie ou responda solicitações de contato.")

def tela_cadastro(dados):
    st.title("Cadastrar usuário")
    with st.form("form_usuario"):
        nome = st.text_input("Nome ou nome da organização")
        tipo = st.selectbox("Perfil", ["Agricultor", "Comprador"])
        municipio = st.text_input("Município")
        telefone = st.text_input("Telefone")
        email = st.text_input("E-mail")
        enviado = st.form_submit_button("Cadastrar")
    if enviado:
        if not nome.strip() or not municipio.strip():
            st.error("Preencha pelo menos o nome e o município.")
        else:
            usuario = cadastrar_usuario(dados, nome, tipo, municipio, telefone, email)
            st.success(f"Cadastro realizado! Código do usuário: {usuario['id']}")
            st.info("Selecione seu usuário no menu lateral para continuar.")

def tela_ofertas(dados, usuario):
    st.title("Minhas ofertas")
    if not exigir_usuario(usuario):
        return
    st.write("Cadastre os produtos que você tem disponíveis.")
    with st.form("form_oferta"):
        produto = st.text_input("Produto")
        c1, c2 = st.columns(2)
        quantidade = c1.number_input("Quantidade (kg/unidades)", min_value=0.1, value=10.0)
        preco = c2.number_input("Preço por kg/unidade (R$)", min_value=0.0, value=1.0)
        municipio = st.text_input("Município", value=usuario["municipio"])
        disponibilidade = st.date_input("Disponível a partir de", value=date.today())
        enviado = st.form_submit_button("Cadastrar oferta")
    if enviado:
        if not produto.strip() or not municipio.strip():
            st.error("Informe o produto e o município.")
        else:
            cadastrar_oferta(dados, usuario["id"], produto, quantidade, preco,
                             municipio, disponibilidade.isoformat())
            st.success("Oferta cadastrada.")
            st.rerun()

    minhas = [x for x in dados["ofertas"] if x["usuario_id"] == usuario["id"]]
    st.markdown("### Ofertas cadastradas")
    if not minhas:
        st.caption("Você ainda não cadastrou ofertas.")
    for item in minhas:
        st.write(f"**{item['produto']}** — {item['quantidade']:g} | R$ {item['preco']:.2f} "
                 f"— {item['municipio']} — disponível em {item['disponibilidade']}")

def tela_demandas(dados, usuario):
    st.title("Minhas demandas")
    if not exigir_usuario(usuario):
        return
    st.write("Informe os produtos que você procura.")
    with st.form("form_demanda"):
        produto = st.text_input("Produto desejado")
        c1, c2 = st.columns(2)
        quantidade = c1.number_input("Quantidade necessária", min_value=0.1, value=10.0)
        preco_maximo = c2.number_input("Preço máximo por kg/unidade (R$)", min_value=0.0, value=0.0)
        municipio = st.text_input("Município", value=usuario["municipio"])
        prazo = st.date_input("Precisa a partir de", value=date.today())
        enviado = st.form_submit_button("Cadastrar demanda")
    if enviado:
        if not produto.strip() or not municipio.strip():
            st.error("Informe o produto e o município.")
        else:
            cadastrar_demanda(dados, usuario["id"], produto, quantidade,
                              preco_maximo if preco_maximo > 0 else None,
                              municipio, prazo.isoformat())
            st.success("Demanda cadastrada.")
            st.rerun()

    minhas = [x for x in dados["demandas"] if x["usuario_id"] == usuario["id"]]
    st.markdown("### Demandas cadastradas")
    if not minhas:
        st.caption("Você ainda não cadastrou demandas.")
    for item in minhas:
        limite = f"R$ {item['preco_maximo']:.2f}" if item["preco_maximo"] else "Sem limite definido"
        st.write(f"**{item['produto']}** — {item['quantidade']:g} — {limite} "
                 f"— {item['municipio']} — prazo {item['prazo']}")

def tela_oportunidades(dados, usuario):
    st.title("🔎 Oportunidades encontradas")
    if not exigir_usuario(usuario):
        return
    resultados = recomendar(dados["ofertas"], dados["demandas"], usuario_id=usuario["id"])
    if not resultados:
        st.info("Ainda não encontramos combinações. Cadastre uma oferta e uma demanda de usuários diferentes.")
        return

    for item in resultados:
        oferta = item["oferta"]
        demanda = item["demanda"]
        produtor = buscar_usuario(dados, oferta["usuario_id"])
        st.divider()
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{oferta['produto']}** — oferta de {produtor['nome'] if produtor else 'Usuário'}")
            st.write(f"Quantidade: {oferta['quantidade']:g} | Preço: R$ {oferta['preco']:.2f}")
            st.write(f"Município: {oferta['municipio']} | Disponibilidade: {oferta['disponibilidade']}")
            st.caption(f"Demanda relacionada: {demanda['produto']} ({demanda['quantidade']:g})")
        with col2:
            st.metric("Classificação", item["compatibilidade"])
            chave = f"solicitar_{oferta['id']}_{demanda['id']}"
            if st.button("Solicitar contato", key=chave):
                ok, mensagem = solicitar_contato(dados, oferta, demanda, usuario["id"])
                if ok:
                    st.success(mensagem)
                else:
                    st.warning(mensagem)
                st.rerun()

def tela_solicitacoes(dados, usuario):
    st.title("Solicitações de contato")
    if not exigir_usuario(usuario):
        return
    recebidas = [x for x in dados["solicitacoes"] if x["destinatario_id"] == usuario["id"]]
    enviadas = [x for x in dados["solicitacoes"] if x["solicitante_id"] == usuario["id"]]

    st.subheader("Recebidas")
    if not recebidas:
        st.caption("Você não recebeu solicitações.")
    for item in recebidas:
        solicitante = buscar_usuario(dados, item["solicitante_id"])
        st.write(f"**{solicitante['nome'] if solicitante else 'Usuário'}** — status: {item['status']}")
        if item["status"] == "Pendente":
            c1, c2 = st.columns(2)
            if c1.button("Aceitar", key=f"aceitar_{item['id']}"):
                atualizar_solicitacao(dados, item["id"], "Aceita")
                st.rerun()
            if c2.button("Recusar", key=f"recusar_{item['id']}"):
                atualizar_solicitacao(dados, item["id"], "Recusada")
                st.rerun()
        elif item["status"] == "Aceita" and solicitante:
            st.success(f"Contato liberado: {solicitante.get('telefone') or 'Telefone não informado'} | "
                       f"{solicitante.get('email') or 'E-mail não informado'}")

    st.divider()
    st.subheader("Enviadas")
    if not enviadas:
        st.caption("Você ainda não enviou solicitações.")
    for item in enviadas:
        destinatario = buscar_usuario(dados, item["destinatario_id"])
        st.write(f"**{destinatario['nome'] if destinatario else 'Usuário'}** — status: {item['status']}")
        if item["status"] == "Aceita" and destinatario:
            st.success(f"Contato liberado: {destinatario.get('telefone') or 'Telefone não informado'} | "
                       f"{destinatario.get('email') or 'E-mail não informado'}")
