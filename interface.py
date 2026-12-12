import streamlit as st
from datetime import date
from html import escape as proteger_texto
from armazenamento import salvar_dados
from servicos import (
    cadastrar_usuario, cadastrar_oferta, cadastrar_demanda,
    solicitar_contato, atualizar_solicitacao, buscar_usuario
)
from inteligencia_artificial import recomendar


def aplicar_identidade_visual():
    """Aplica a identidade visual do Conecta Raízes em todas as telas."""
    st.markdown(
        """
        <style>
        :root {
            --verde-principal: #245B38;
            --verde-apoio: #4D8B50;
            --verde-claro: #E8F1E5;
            --fundo-quente: #FAF8F1;
            --texto-principal: #20352A;
        }
        .stApp { background: #FAF8F1; color: #20352A; }
        [data-testid="stHeader"] { background: rgba(250,248,241,0.92); }
        [data-testid="stSidebar"] { background: #F2F4EA; border-right: 1px solid #DCE5D8; }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] p { color: #245B38; }
        h1, h2, h3 { color: #245B38 !important; letter-spacing: -0.4px; }
        p, label, [data-testid="stMarkdownContainer"] { color: #304238; }
        [data-testid="stMetric"] {
            background: #FFFFFF; border: 1px solid #E2E9DE;
            border-radius: 15px; padding: 18px 20px;
            box-shadow: 0 2px 8px rgba(36,91,56,0.06);
        }
        [data-testid="stMetricLabel"] { color: #55715D; }
        [data-testid="stMetricValue"] { color: #245B38; }
        div.stButton > button, div.stFormSubmitButton > button {
            background: #245B38; color: #FFFFFF; border: 1px solid #245B38;
            border-radius: 10px; min-height: 42px; font-weight: 600;
            transition: background 0.2s ease, border-color 0.2s ease;
        }
        div.stButton > button:hover, div.stFormSubmitButton > button:hover {
            background: #4D8B50; border-color: #4D8B50; color: #FFFFFF;
        }
        div.stButton > button:focus, div.stFormSubmitButton > button:focus {
            box-shadow: 0 0 0 2px #BBD5B8;
        }
        [data-testid="stForm"] {
            background: #FFFFFF; border: 1px solid #E2E9DE;
            border-radius: 16px; padding: 22px;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stSelectbox"] div[data-baseweb="select"],
        [data-testid="stDateInput"] input {
            border-radius: 9px;
        }
        [data-testid="stAlert"] { border-radius: 12px; }
        .marca-conecta { display:flex; align-items:center; gap:10px; margin: 2px 0 22px; }
        .marca-simbolo {
            width:43px; height:43px; border-radius:13px; background:#E1EEDB;
            display:flex; align-items:center; justify-content:center; font-size:25px;
        }
        .marca-nome { color:#245B38; font-size:21px; line-height:1.05; font-weight:800; }
        .marca-frase { color:#637467; font-size:12px; margin-top:4px; }
        .apresentacao {
            background: linear-gradient(115deg,#F0F5E9 0%,#FFFFFF 72%);
            border:1px solid #E1E9DC; border-radius:18px;
            padding:27px 28px; margin: 4px 0 22px;
        }
        .apresentacao-selo { color:#4D8B50; font-size:13px; font-weight:700; text-transform:uppercase; letter-spacing:1px; }
        .apresentacao-titulo { color:#245B38; font-size:32px; line-height:1.15; font-weight:800; margin:9px 0; }
        .apresentacao-texto { color:#526457; font-size:16px; max-width:700px; }
        .bloco-conteudo {
            background:#FFFFFF; border:1px solid #E2E9DE; border-radius:15px;
            padding:17px 19px; margin:9px 0; box-shadow:0 2px 8px rgba(36,91,56,0.045);
        }
        .bloco-titulo { color:#245B38; font-size:18px; font-weight:750; margin-bottom:7px; }
        .bloco-detalhe { color:#46584B; font-size:14px; line-height:1.65; }
        .etiqueta { display:inline-block; background:#E8F1E5; color:#245B38; border-radius:20px; padding:4px 10px; font-size:12px; font-weight:700; margin-bottom:8px; }
        .etiqueta-pendente { background:#FFF2D9; color:#805A16; }
        .etiqueta-aceita { background:#E1F1E4; color:#245B38; }
        .etiqueta-recusada { background:#FBE8E5; color:#A33D35; }
        .faixa-oportunidades { background:#E8F1E5; border:1px solid #D7E7D2; border-radius:15px; padding:18px 20px; margin-top:18px; }
        .passo { background:#FFFFFF; border:1px solid #E2E9DE; border-radius:13px; padding:15px; min-height:105px; }
        .passo-numero { color:#4D8B50; font-size:12px; font-weight:800; }
        .passo-titulo { color:#245B38; font-weight:700; margin:5px 0; }
        .passo-texto { color:#647267; font-size:13px; }
        hr { border-color:#E2E9DE !important; }
        @media (max-width: 700px) {
            .apresentacao { padding:20px; }
            .apresentacao-titulo { font-size:25px; }
            [data-testid="stForm"] { padding:15px; }
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def mostrar_marca():
    st.markdown(
        """
        <div class="marca-conecta">
            <div class="marca-simbolo">🌱</div>
            <div>
                <div class="marca-nome">Conecta Raízes</div>
                <div class="marca-frase">Juntos pela agricultura familiar</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def mostrar_titulo(titulo, descricao=None, simbolo=None):
    if simbolo:
        st.markdown(f"## {simbolo} {titulo}")
    else:
        st.title(titulo)
    if descricao:
        st.caption(descricao)


def carregar_usuario_ativo(dados):
    if not dados["usuarios"]:
        return None
    opcoes = {
        f"{u['nome']} ({u['tipo']}) - #{u['id']}": u["id"]
        for u in dados["usuarios"]
    }
    escolha = st.sidebar.selectbox("Usuário de demonstração", list(opcoes.keys()))
    usuario_id = opcoes[escolha]
    return buscar_usuario(dados, usuario_id)


def exigir_usuario(usuario):
    if usuario is None:
        st.warning("Cadastre um usuário primeiro, na opção 'Cadastrar usuário'.")
        return False
    return True


def tela_inicio(dados, usuario):
    aplicar_identidade_visual()
    mostrar_marca()
    nome = proteger_texto(usuario["nome"]) if usuario else "à comunidade"
    st.markdown(
        f"""
        <section class="apresentacao">
            <div class="apresentacao-selo">Agricultura familiar e conexão</div>
            <div class="apresentacao-titulo">Olá, {nome}!</div>
            <div class="apresentacao-texto">Conectando quem produz com quem precisa comprar. Um espaço para aproximar agricultores familiares e compradores.</div>
        </section>
        """,
        unsafe_allow_html=True
    )
    if usuario:
        ofertas = len([x for x in dados["ofertas"] if x["usuario_id"] == usuario["id"]])
        demandas = len([x for x in dados["demandas"] if x["usuario_id"] == usuario["id"]])
        solicitacoes = len([
            x for x in dados["solicitacoes"]
            if x["destinatario_id"] == usuario["id"]
            or x["solicitante_id"] == usuario["id"]
        ])
        c1, c2, c3 = st.columns(3)
        c1.metric("Minhas ofertas", ofertas, help="Produtos disponibilizados por você")
        c2.metric("Minhas demandas", demandas, help="Produtos que você procura")
        c3.metric("Solicitações", solicitacoes, help="Solicitações recebidas ou enviadas")
        st.markdown(
            """
            <div class="faixa-oportunidades">
                <div class="bloco-titulo">🌿 Boas oportunidades por aqui!</div>
                <div class="bloco-detalhe">Confira as combinações encontradas pelo sistema e veja quem pode atender às suas necessidades.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("Para começar, cadastre um usuário no menu ao lado.")

    st.markdown("### Como funciona")
    colunas = st.columns(4)
    passos = [
        ("01", "Cadastre seu perfil", "Informe seus dados e seu tipo de participação."),
        ("02", "Publique", "Cadastre produtos disponíveis ou procurados."),
        ("03", "Encontre", "Confira as oportunidades sugeridas pelo sistema."),
        ("04", "Converse", "Envie ou responda solicitações de contato."),
    ]
    for coluna, passo in zip(colunas, passos):
        coluna.markdown(
            f"""
            <div class="passo">
                <div class="passo-numero">ETAPA {passo[0]}</div>
                <div class="passo-titulo">{passo[1]}</div>
                <div class="passo-texto">{passo[2]}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


def tela_cadastro(dados):
    aplicar_identidade_visual()
    mostrar_titulo("Cadastrar usuário", "Crie seu perfil para participar do Conecta Raízes.", "🌱")
    with st.form("form_usuario"):
        st.markdown("**Dados de identificação**")
        nome = st.text_input("Nome ou nome da organização")
        tipo = st.selectbox("Perfil", ["Agricultor", "Comprador"])
        municipio = st.text_input("Município")
        st.markdown("**Informações para contato**")
        telefone = st.text_input("Telefone")
        email = st.text_input("E-mail")
        enviado = st.form_submit_button("Cadastrar usuário", use_container_width=True)
    if enviado:
        if not nome.strip() or not municipio.strip():
            st.error("Preencha pelo menos o nome e o município.")
        else:
            usuario = cadastrar_usuario(dados, nome, tipo, municipio, telefone, email)
            st.success(f"Cadastro realizado! Código do usuário: {usuario['id']}")
            st.info("Selecione seu usuário no menu lateral para continuar.")



def mostrar_oferta_cadastrada(oferta):
    """Mostra uma confirmação em janela flutuante após o cadastro."""
    @st.dialog("Oferta cadastrada com sucesso!")
    def janela_confirmacao():
        st.success("Sua oferta foi publicada no Conecta Raízes!")
        st.markdown(
            f"""
            <div class="bloco-conteudo">
                <div class="etiqueta">Produto disponível</div>
                <div class="bloco-titulo">{proteger_texto(str(oferta['produto']))}</div>
                <div class="bloco-detalhe">
                    <b>Quantidade:</b> {oferta['quantidade']:g}<br>
                    <b>Preço:</b> R$ {oferta['preco']:.2f}<br>
                    <b>Município:</b> {proteger_texto(str(oferta['municipio']))}<br>
                    <b>Disponibilidade:</b> {proteger_texto(str(oferta['disponibilidade']))}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.caption("Sua oferta já aparece na lista de ofertas cadastradas.")
        if st.button("Fechar", use_container_width=True):
            st.rerun()

    janela_confirmacao()

def tela_ofertas(dados, usuario):
    aplicar_identidade_visual()
    mostrar_titulo("Minhas ofertas", "Compartilhe os produtos que você tem disponíveis.", "🌿")
    if not exigir_usuario(usuario):
        return
    with st.form("form_oferta"):
        st.markdown("**Informações do produto**")
        produto = st.text_input("Produto")
        c1, c2 = st.columns(2)
        quantidade = c1.number_input("Quantidade (kg/unidades)", min_value=0.1, value=10.0)
        preco = c2.number_input("Preço por kg/unidade (R$)", min_value=0.0, value=1.0)
        municipio = st.text_input("Município", value=usuario["municipio"])
        disponibilidade = st.date_input("Disponível a partir de", value=date.today())
        enviado = st.form_submit_button("Cadastrar oferta", use_container_width=True)
    if enviado:
        if not produto.strip() or not municipio.strip():
            st.error("Informe o produto e o município.")
        else:
            cadastrar_oferta(dados, usuario["id"], produto, quantidade, preco,
                             municipio, disponibilidade.isoformat())
            oferta_nova = dados["ofertas"][-1]
            mostrar_oferta_cadastrada(oferta_nova)

    minhas = [x for x in dados["ofertas"] if x["usuario_id"] == usuario["id"]]
    st.markdown("### Ofertas cadastradas")
    if not minhas:
        st.caption("Você ainda não cadastrou ofertas.")
    for item in minhas:
        st.markdown(
            f"""
            <div class="bloco-conteudo">
                <div class="etiqueta">Produto disponível</div>
                <div class="bloco-titulo">{proteger_texto(str(item['produto']))}</div>
                <div class="bloco-detalhe">
                    <b>Quantidade:</b> {item['quantidade']:g} &nbsp; | &nbsp;
                    <b>Preço:</b> R$ {item['preco']:.2f}<br>
                    <b>Município:</b> {proteger_texto(str(item['municipio']))}<br>
                    <b>Disponibilidade:</b> {proteger_texto(str(item['disponibilidade']))}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


def tela_demandas(dados, usuario):
    aplicar_identidade_visual()
    mostrar_titulo("Minhas demandas", "Informe os produtos que você procura.", "🔎")
    if not exigir_usuario(usuario):
        return
    with st.form("form_demanda"):
        st.markdown("**Produto procurado**")
        produto = st.text_input("Produto desejado")
        c1, c2 = st.columns(2)
        quantidade = c1.number_input("Quantidade necessária", min_value=0.1, value=10.0)
        preco_maximo = c2.number_input("Preço máximo por kg/unidade (R$)", min_value=0.0, value=0.0)
        municipio = st.text_input("Município", value=usuario["municipio"])
        prazo = st.date_input("Precisa a partir de", value=date.today())
        enviado = st.form_submit_button("Cadastrar demanda", use_container_width=True)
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
        st.markdown(
            f"""
            <div class="bloco-conteudo">
                <div class="etiqueta">Produto procurado</div>
                <div class="bloco-titulo">{proteger_texto(str(item['produto']))}</div>
                <div class="bloco-detalhe">
                    <b>Quantidade necessária:</b> {item['quantidade']:g}<br>
                    <b>Preço máximo:</b> {proteger_texto(limite)}<br>
                    <b>Município:</b> {proteger_texto(str(item['municipio']))}<br>
                    <b>Prazo:</b> {proteger_texto(str(item['prazo']))}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


def tela_oportunidades(dados, usuario):
    aplicar_identidade_visual()
    mostrar_titulo("Oportunidades encontradas", "Combinações identificadas pela classificação do sistema.", "🔎")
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
        nome_produtor = produtor["nome"] if produtor else "Usuário"
        st.markdown(
            f"""
            <div class="bloco-conteudo">
                <div class="etiqueta">Oportunidade encontrada</div>
                <div class="bloco-titulo">{proteger_texto(str(oferta['produto']))}</div>
                <div class="bloco-detalhe">
                    <b>Oferta de:</b> {proteger_texto(str(nome_produtor))}<br>
                    <b>Quantidade disponível:</b> {oferta['quantidade']:g}<br>
                    <b>Preço:</b> R$ {oferta['preco']:.2f}<br>
                    <b>Município:</b> {proteger_texto(str(oferta['municipio']))}<br>
                    <b>Disponibilidade:</b> {proteger_texto(str(oferta['disponibilidade']))}<br>
                    <b>Demanda relacionada:</b> {proteger_texto(str(demanda['produto']))} ({demanda['quantidade']:g})
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**Classificação do sistema:** {proteger_texto(str(item['compatibilidade']))}")
        with col2:
            chave = f"solicitar_{oferta['id']}_{demanda['id']}"
            if st.button("Solicitar contato", key=chave, use_container_width=True):
                ok, mensagem = solicitar_contato(dados, oferta, demanda, usuario["id"])
                if ok:
                    st.success(mensagem)
                else:
                    st.warning(mensagem)
                st.rerun()


def mostrar_situacao(status):
    classe = {
        "Pendente": "etiqueta-pendente",
        "Aceita": "etiqueta-aceita",
        "Recusada": "etiqueta-recusada",
    }.get(status, "")
    st.markdown(
        f'<span class="etiqueta {classe}">{proteger_texto(str(status))}</span>',
        unsafe_allow_html=True
    )


def tela_solicitacoes(dados, usuario):
    aplicar_identidade_visual()
    mostrar_titulo("Solicitações de contato", "Acompanhe os pedidos de contato enviados e recebidos.", "🤝")
    if not exigir_usuario(usuario):
        return
    recebidas = [x for x in dados["solicitacoes"] if x["destinatario_id"] == usuario["id"]]
    enviadas = [x for x in dados["solicitacoes"] if x["solicitante_id"] == usuario["id"]]

    st.subheader("Recebidas")
    if not recebidas:
        st.caption("Você não recebeu solicitações.")
    for item in recebidas:
        solicitante = buscar_usuario(dados, item["solicitante_id"])
        nome_solicitante = solicitante["nome"] if solicitante else "Usuário"
        st.markdown(
            f'<div class="bloco-conteudo"><div class="bloco-titulo">{proteger_texto(str(nome_solicitante))}</div><div class="bloco-detalhe">Solicitou seu contato.</div></div>',
            unsafe_allow_html=True
        )
        mostrar_situacao(item["status"])
        if item["status"] == "Pendente":
            c1, c2 = st.columns(2)
            if c1.button("Aceitar", key=f"aceitar_{item['id']}", use_container_width=True):
                atualizar_solicitacao(dados, item["id"], "Aceita")
                st.rerun()
            if c2.button("Recusar", key=f"recusar_{item['id']}", use_container_width=True):
                atualizar_solicitacao(dados, item["id"], "Recusada")
                st.rerun()
        elif item["status"] == "Aceita" and solicitante:
            st.success(f"Contato liberado: {solicitante.get('telefone') or 'Telefone não informado'} | {solicitante.get('email') or 'E-mail não informado'}")

    st.divider()
    st.subheader("Enviadas")
    if not enviadas:
        st.caption("Você ainda não enviou solicitações.")
    for item in enviadas:
        destinatario = buscar_usuario(dados, item["destinatario_id"])
        nome_destinatario = destinatario["nome"] if destinatario else "Usuário"
        st.markdown(
            f'<div class="bloco-conteudo"><div class="bloco-titulo">{proteger_texto(str(nome_destinatario))}</div><div class="bloco-detalhe">Solicitação enviada por você.</div></div>',
            unsafe_allow_html=True
        )
        mostrar_situacao(item["status"])
        if item["status"] == "Aceita" and destinatario:
            st.success(f"Contato liberado: {destinatario.get('telefone') or 'Telefone não informado'} | {destinatario.get('email') or 'E-mail não informado'}")
