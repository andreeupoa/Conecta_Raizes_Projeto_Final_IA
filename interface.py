import base64
from datetime import date
from html import escape as proteger_texto
from pathlib import Path

import streamlit as st

from servicos import (
    cadastrar_usuario, cadastrar_oferta, cadastrar_demanda,
    solicitar_contato, atualizar_solicitacao, buscar_usuario,
    excluir_oferta, excluir_demanda
)
from inteligencia_artificial import recomendar


# =====================================================================
# IMAGENS DA IDENTIDADE VISUAL
# O caminho é montado a partir da pasta deste arquivo, então funciona
# no computador e no Streamlit Cloud. Se a imagem não existir, o app
# continua funcionando (só não mostra a figura).
# =====================================================================
PASTA_IMAGENS = Path(__file__).resolve().parent / "imagens"
LOGO = PASTA_IMAGENS / "logo.png"
FOTO_AGRICULTOR = PASTA_IMAGENS / "agricultor.jpg"
FOTO_TOMATES = PASTA_IMAGENS / "tomates.jpg"


@st.cache_data
def imagem_base64(caminho):
    """Lê a imagem e converte em texto, para poder usar dentro do HTML."""
    arquivo = Path(caminho)
    if not arquivo.exists():
        return None
    return base64.b64encode(arquivo.read_bytes()).decode()


def mostrar_imagem(caminho, classe):
    """Mostra a imagem com uma classe de estilo. Não faz nada se o arquivo não existir."""
    conteudo = imagem_base64(str(caminho))
    if conteudo:
        tipo = "png" if caminho.suffix.lower() == ".png" else "jpeg"
        st.markdown(
            f'<img class="{classe}" src="data:image/{tipo};base64,{conteudo}" alt="">',
            unsafe_allow_html=True
        )


# =====================================================================
# FUNÇÕES DE APOIO (formatação, cartões e busca)
# =====================================================================
def formatar_quantidade(valor):
    return f"{float(valor):g}"


def formatar_preco(valor):
    return f"R$ {float(valor):.2f}".replace(".", ",")


def buscar_por_id(lista, item_id):
    for item in lista:
        if item["id"] == item_id:
            return item
    return None


def montar_cartao(etiqueta, titulo, linhas, classe_etiqueta=""):
    """Monta o HTML de um cartão. Cada linha pode ser texto simples ou (rótulo, valor)."""
    corpo = []
    for linha in linhas:
        if isinstance(linha, tuple):
            corpo.append(f"<b>{proteger_texto(str(linha[0]))}:</b> {proteger_texto(str(linha[1]))}")
        else:
            corpo.append(proteger_texto(str(linha)))
    return (
        '<div class="bloco-conteudo">'
        f'<div class="etiqueta {classe_etiqueta}">{proteger_texto(str(etiqueta))}</div>'
        f'<div class="bloco-titulo">{proteger_texto(str(titulo))}</div>'
        f'<div class="bloco-detalhe">{"<br>".join(corpo)}</div>'
        '</div>'
    )


def montar_contato(usuario):
    """Cartão verde com o telefone e o e-mail liberados."""
    telefone = usuario.get("telefone") or "Telefone não informado"
    email = usuario.get("email") or "E-mail não informado"
    return (
        '<div class="contato-liberado">'
        f'<b>{proteger_texto(str(usuario["nome"]))}</b><br>'
        f'📞 {proteger_texto(str(telefone))}<br>'
        f'✉️ {proteger_texto(str(email))}'
        '</div>'
    )


def linhas_do_item(tipo, item):
    """Linhas de detalhe de uma oferta ou de uma demanda."""
    if tipo == "oferta":
        return [
            ("Quantidade", formatar_quantidade(item["quantidade"])),
            ("Preço", formatar_preco(item["preco"])),
            ("Município", item["municipio"]),
            ("Disponibilidade", item["disponibilidade"]),
        ]
    limite = formatar_preco(item["preco_maximo"]) if item["preco_maximo"] else "Sem limite definido"
    return [
        ("Quantidade necessária", formatar_quantidade(item["quantidade"])),
        ("Preço máximo", limite),
        ("Município", item["municipio"]),
        ("Prazo", item["prazo"]),
    ]


# =====================================================================
# JANELA FLUTUANTE GENÉRICA (sucesso / aviso)
# A janela é pedida com guardar_aviso() e aparece na próxima atualização
# da tela, quando mostrar_aviso_pendente() é chamado.
# =====================================================================
def abrir_janela_sucesso(titulo, mensagem, detalhes_html="", icone="🤝",
                         texto_botao="Voltar para o painel"):
    @st.dialog(titulo)
    def _janela():
        st.markdown(
            f'<div class="janela-centro">'
            f'<div class="janela-icone">{icone}</div>'
            f'<div class="janela-texto">{proteger_texto(mensagem)}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        if detalhes_html:
            st.markdown(detalhes_html, unsafe_allow_html=True)
        if st.button(texto_botao, key="fechar_aviso", use_container_width=True):
            st.rerun()

    _janela()


def guardar_aviso(**dados_do_aviso):
    st.session_state["aviso"] = dados_do_aviso


def mostrar_aviso_pendente():
    aviso = st.session_state.pop("aviso", None)
    if aviso:
        abrir_janela_sucesso(**aviso)


# =====================================================================
# JANELAS FLUTUANTES DE CONFIRMAÇÃO
# =====================================================================
def abrir_janela_solicitar(dados, usuario, oferta, demanda, nome_dono):
    """Mostra os dados da oferta e pede a confirmação antes de enviar o pedido de contato."""
    @st.dialog("Solicitar contato")
    def _janela():
        st.markdown("Confira os dados da oferta antes de enviar o pedido:")
        st.markdown(
            montar_cartao(
                "Oferta selecionada", oferta["produto"],
                [("Oferta de", nome_dono),
                 ("Quantidade disponível", formatar_quantidade(oferta["quantidade"])),
                 ("Preço", formatar_preco(oferta["preco"])),
                 ("Município", oferta["municipio"]),
                 ("Disponibilidade", oferta["disponibilidade"]),
                 ("Sua demanda", f"{demanda['produto']} ({formatar_quantidade(demanda['quantidade'])})")]
            ),
            unsafe_allow_html=True
        )
        st.caption("O pedido vai para a outra pessoa. Os contatos só são liberados quando ela aceitar.")
        c1, c2 = st.columns(2)
        if c1.button("Enviar pedido", key=f"confirma_envio_{oferta['id']}_{demanda['id']}",
                     use_container_width=True):
            ok, mensagem = solicitar_contato(dados, oferta, demanda, usuario["id"])
            if ok:
                guardar_aviso(
                    titulo="Solicitação enviada!",
                    mensagem="Sua solicitação de contato foi enviada com sucesso. "
                             "Aguarde a resposta do outro usuário.",
                    icone="🤝"
                )
            else:
                guardar_aviso(titulo="Não foi possível enviar", mensagem=mensagem,
                              icone="⚠️", texto_botao="Entendi")
            st.rerun()
        if c2.button("Cancelar", key=f"cancela_envio_{oferta['id']}_{demanda['id']}",
                     use_container_width=True):
            st.rerun()

    _janela()


def abrir_janela_aceitar(dados, item, solicitante, produto, quantidade, preco):
    """Mostra os dados do pedido e pede a confirmação antes de liberar o contato."""
    @st.dialog("Aceitar pedido de contato?")
    def _janela():
        nome = solicitante["nome"] if solicitante else "Usuário"
        linhas = []
        if solicitante:
            linhas.append(("Município", solicitante["municipio"]))
        linhas.append(("Produto", produto or "Oferta removida"))
        if quantidade is not None:
            linhas.append(("Quantidade", formatar_quantidade(quantidade)))
        if preco is not None:
            linhas.append(("Preço", formatar_preco(preco)))
        st.markdown(
            montar_cartao("Pedido pendente", nome, linhas, "etiqueta-pendente"),
            unsafe_allow_html=True
        )
        st.caption("Ao aceitar, vocês dois passam a ver o telefone e o e-mail um do outro.")
        c1, c2 = st.columns(2)
        if c1.button("Sim, aceitar", key=f"confirma_aceite_{item['id']}", use_container_width=True):
            atualizar_solicitacao(dados, item["id"], "Aceita")
            guardar_aviso(
                titulo="Contato liberado!",
                mensagem="Pedido aceito. Estes são os dados de contato:",
                detalhes_html=montar_contato(solicitante) if solicitante else "",
                icone="🤝",
                texto_botao="Fechar"
            )
            st.rerun()
        if c2.button("Cancelar", key=f"cancela_aceite_{item['id']}", use_container_width=True):
            st.rerun()

    _janela()


def abrir_janela_excluir(tipo, dados, item, usuario_id):
    """Pede a confirmação antes de excluir uma oferta ou uma demanda (tipo = 'oferta' ou 'demanda')."""
    @st.dialog(f"Excluir {tipo}?")
    def _janela():
        etiqueta = "Produto disponível" if tipo == "oferta" else "Produto procurado"
        st.markdown(
            montar_cartao(etiqueta, item["produto"], linhas_do_item(tipo, item)),
            unsafe_allow_html=True
        )
        st.caption(f"Essa ação não pode ser desfeita. Pedidos de contato ainda pendentes "
                   f"desta {tipo} também serão cancelados.")
        c1, c2 = st.columns(2)
        if c1.button("Sim, excluir", key=f"excluir_confirma_{tipo}_{item['id']}",
                     use_container_width=True):
            if tipo == "oferta":
                excluir_oferta(dados, item["id"], usuario_id)
            else:
                excluir_demanda(dados, item["id"], usuario_id)
            guardar_aviso(
                titulo=f"{tipo.capitalize()} excluída",
                mensagem=f"A {tipo} de {item['produto']} foi removida.",
                icone="🗑️",
                texto_botao="Fechar"
            )
            st.rerun()
        if c2.button("Cancelar", key=f"cancela_exclusao_{tipo}_{item['id']}",
                     use_container_width=True):
            st.rerun()

    _janela()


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
        /* ===== Texto dos botões sempre branco (o <p> de dentro herdava o verde-escuro) ===== */
        div.stButton > button *,
        div.stFormSubmitButton > button * { color: #FFFFFF !important; }
        /* Botão claro: Cancelar */
        [class*="st-key-cancela_"] div.stButton > button { background:#FFFFFF; border:1px solid #245B38; }
        [class*="st-key-cancela_"] div.stButton > button * { color:#245B38 !important; }
        [class*="st-key-cancela_"] div.stButton > button:hover { background:#E8F1E5; border-color:#245B38; }
        /* Botão vermelho: Recusar e confirmar exclusão */
        [class*="st-key-recusar_"] div.stButton > button,
        [class*="st-key-excluir_"] div.stButton > button { background:#B3433A; border-color:#B3433A; }
        [class*="st-key-recusar_"] div.stButton > button:hover,
        [class*="st-key-excluir_"] div.stButton > button:hover { background:#96352D; border-color:#96352D; }
        /* Botão vermelho vazado: Excluir (na lista) */
        [class*="st-key-lixeira_"] div.stButton > button { background:#FFFFFF; border:1px solid #B3433A; min-height:36px; }
        [class*="st-key-lixeira_"] div.stButton > button * { color:#B3433A !important; }
        [class*="st-key-lixeira_"] div.stButton > button:hover { background:#FBE8E5; border-color:#B3433A; }
        /* ===== Imagens ===== */
        .marca-logo { width:190px; max-width:100%; display:block; }
        .foto-lateral { width:100%; height:215px; object-fit:cover; object-position:center 30%; border-radius:18px; display:block; margin-top:4px; }
        .foto-vertical { width:100%; height:330px; object-fit:cover; border-radius:16px; display:block; }
        /* ===== Janelas flutuantes ===== */
        .janela-centro { text-align:center; padding:2px 0 10px; }
        .janela-icone { font-size:52px; line-height:1.15; }
        .janela-texto { color:#46584B; font-size:15px; margin-top:8px; }
        .contato-liberado { background:#E8F1E5; border:1px solid #D0E2CB; border-radius:14px; padding:14px 16px; margin:10px 0; color:#245B38; font-size:14px; line-height:1.8; }
        .compat-frase { color:#46584B; font-size:14px; margin-left:8px; }
        hr { border-color:#E2E9DE !important; }
        @media (max-width: 700px) {
            .apresentacao { padding:20px; }
            .apresentacao-titulo { font-size:25px; }
            [data-testid="stForm"] { padding:15px; }
            .foto-vertical { display:none; }
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def mostrar_marca():
    logo = imagem_base64(str(LOGO))
    if logo:
        st.markdown(
            f"""
            <div class="marca-conecta" style="margin-bottom:6px;">
                <img class="marca-logo" src="data:image/png;base64,{logo}" alt="Conecta Raízes">
            </div>
            <div class="marca-frase" style="margin-bottom:18px;">Juntos pela agricultura familiar</div>
            """,
            unsafe_allow_html=True
        )
        return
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
    nome = proteger_texto(usuario["nome"]) if usuario else "à comunidade"
    texto_apresentacao = f"""
        <section class="apresentacao">
            <div class="apresentacao-selo">Agricultura familiar e conexão</div>
            <div class="apresentacao-titulo">Olá, {nome}!</div>
            <div class="apresentacao-texto">Conectando quem produz com quem precisa comprar. Um espaço para aproximar agricultores familiares e compradores.</div>
        </section>
        """
    if FOTO_AGRICULTOR.exists():
        col_texto, col_foto = st.columns([3, 1.2])
        col_texto.markdown(texto_apresentacao, unsafe_allow_html=True)
        with col_foto:
            mostrar_imagem(FOTO_AGRICULTOR, "foto-lateral")
    else:
        st.markdown(texto_apresentacao, unsafe_allow_html=True)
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
                    <b>Preço:</b> {formatar_preco(oferta['preco'])}<br>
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
    mostrar_aviso_pendente()
    mostrar_titulo("Minhas ofertas", "Compartilhe os produtos que você tem disponíveis.", "🌿")
    if not exigir_usuario(usuario):
        return

    # ----- Formulário (esquerda) e foto da identidade visual (direita) -----
    col_form, col_foto = st.columns([3, 1])
    with col_form:
        with st.form("form_oferta"):
            st.markdown("**Informações do produto**")
            produto = st.text_input("Produto")
            c1, c2 = st.columns(2)
            quantidade = c1.number_input("Quantidade (kg/unidades)", min_value=0.1, value=10.0)
            preco = c2.number_input("Preço por kg/unidade (R$)", min_value=0.0, value=1.0)
            municipio = st.text_input("Município", value=usuario["municipio"])
            disponibilidade = st.date_input("Disponível a partir de", value=date.today())
            enviado = st.form_submit_button("Cadastrar oferta", use_container_width=True)
    with col_foto:
        mostrar_imagem(FOTO_TOMATES, "foto-vertical")

    if enviado:
        if not produto.strip() or not municipio.strip():
            st.error("Informe o produto e o município.")
        else:
            cadastrar_oferta(dados, usuario["id"], produto, quantidade, preco,
                             municipio, disponibilidade.isoformat())
            oferta_nova = dados["ofertas"][-1]
            mostrar_oferta_cadastrada(oferta_nova)

    # ----- Lista das minhas ofertas, cada uma com o botão de excluir -----
    minhas = [x for x in dados["ofertas"] if x["usuario_id"] == usuario["id"]]
    st.markdown("### Ofertas cadastradas")
    if not minhas:
        st.caption("Você ainda não cadastrou ofertas.")
    for item in minhas:
        st.markdown(
            montar_cartao("Produto disponível", item["produto"], linhas_do_item("oferta", item)),
            unsafe_allow_html=True
        )
        _, col_botao = st.columns([4, 1])
        if col_botao.button("Excluir", key=f"lixeira_oferta_{item['id']}", use_container_width=True):
            abrir_janela_excluir("oferta", dados, item, usuario["id"])


def tela_demandas(dados, usuario):
    aplicar_identidade_visual()
    mostrar_aviso_pendente()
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
            guardar_aviso(
                titulo="Demanda cadastrada!",
                mensagem=f"Sua demanda por {produto.strip()} foi publicada no Conecta Raízes.",
                icone="🔎",
                texto_botao="Fechar"
            )
            st.rerun()

    # ----- Lista das minhas demandas, cada uma com o botão de excluir -----
    minhas = [x for x in dados["demandas"] if x["usuario_id"] == usuario["id"]]
    st.markdown("### Demandas cadastradas")
    if not minhas:
        st.caption("Você ainda não cadastrou demandas.")
    for item in minhas:
        st.markdown(
            montar_cartao("Produto procurado", item["produto"], linhas_do_item("demanda", item)),
            unsafe_allow_html=True
        )
        _, col_botao = st.columns([4, 1])
        if col_botao.button("Excluir", key=f"lixeira_demanda_{item['id']}", use_container_width=True):
            abrir_janela_excluir("demanda", dados, item, usuario["id"])


def mostrar_compatibilidade(classificacao):
    """Mostra, em texto claro, se a combinação é compatível ou não."""
    if str(classificacao).strip().lower() in ("compativel", "compatível"):
        selo = '<span class="etiqueta etiqueta-aceita">✔ Compatível com a sua demanda</span>'
        frase = "Esta oferta atende ao produto, à quantidade e ao preço que você procura."
    else:
        selo = '<span class="etiqueta etiqueta-recusada">✖ Não compatível com a sua demanda</span>'
        frase = "Esta oferta não atende ao produto, à quantidade ou ao preço que você procura."
    st.markdown(f'{selo}<span class="compat-frase">{frase}</span>', unsafe_allow_html=True)


def tela_oportunidades(dados, usuario):
    aplicar_identidade_visual()
    mostrar_aviso_pendente()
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
        linhas = [
            ("Oferta de", nome_produtor),
            ("Quantidade disponível", formatar_quantidade(oferta["quantidade"])),
            ("Preço", formatar_preco(oferta["preco"])),
            ("Município", oferta["municipio"]),
            ("Disponibilidade", oferta["disponibilidade"]),
            ("Demanda relacionada", f"{demanda['produto']} ({formatar_quantidade(demanda['quantidade'])})"),
        ]
        st.markdown(
            montar_cartao("Oportunidade encontrada", oferta["produto"], linhas),
            unsafe_allow_html=True
        )
        col1, col2 = st.columns([3, 1])
        with col1:
            mostrar_compatibilidade(item["compatibilidade"])
        with col2:
            chave = f"solicitar_{oferta['id']}_{demanda['id']}"
            if st.button("Solicitar contato", key=chave, use_container_width=True):
                abrir_janela_solicitar(dados, usuario, oferta, demanda, nome_produtor)


CLASSE_SITUACAO = {
    "Pendente": "etiqueta-pendente",
    "Aceita": "etiqueta-aceita",
    "Recusada": "etiqueta-recusada",
}


def dados_da_solicitacao(dados, item):
    """Produto, quantidade e preço do pedido.
    Usa o que foi guardado no envio; em pedidos antigos, busca na oferta."""
    oferta = buscar_por_id(dados["ofertas"], item.get("oferta_id"))
    produto = item.get("produto") or (oferta["produto"] if oferta else None)
    quantidade = item.get("quantidade", oferta["quantidade"] if oferta else None)
    preco = item.get("preco", oferta["preco"] if oferta else None)
    return produto, quantidade, preco


def descrever_pedido(produto, quantidade):
    if not produto:
        return "Oferta removida"
    if quantidade is None:
        return produto
    return f"{produto} – {formatar_quantidade(quantidade)}"


def tela_solicitacoes(dados, usuario):
    aplicar_identidade_visual()
    mostrar_aviso_pendente()
    mostrar_titulo("Solicitações de contato", "Acompanhe os pedidos de contato enviados e recebidos.", "🤝")
    if not exigir_usuario(usuario):
        return
    recebidas = [x for x in dados["solicitacoes"] if x["destinatario_id"] == usuario["id"]]
    enviadas = [x for x in dados["solicitacoes"] if x["solicitante_id"] == usuario["id"]]

    # ----- Pedidos recebidos -----
    st.subheader("Recebidas")
    if not recebidas:
        st.caption("Você não recebeu solicitações.")
    for item in recebidas:
        solicitante = buscar_usuario(dados, item["solicitante_id"])
        nome_solicitante = solicitante["nome"] if solicitante else "Usuário"
        produto, quantidade, preco = dados_da_solicitacao(dados, item)
        st.markdown(
            montar_cartao(
                item["status"], nome_solicitante,
                [f"Solicitou seu contato para: {descrever_pedido(produto, quantidade)}"],
                CLASSE_SITUACAO.get(item["status"], "")
            ),
            unsafe_allow_html=True
        )
        if item["status"] == "Pendente":
            c1, c2 = st.columns(2)
            if c1.button("Aceitar", key=f"aceitar_{item['id']}", use_container_width=True):
                abrir_janela_aceitar(dados, item, solicitante, produto, quantidade, preco)
            if c2.button("Recusar", key=f"recusar_{item['id']}", use_container_width=True):
                atualizar_solicitacao(dados, item["id"], "Recusada")
                st.rerun()
        elif item["status"] == "Aceita" and solicitante:
            st.markdown(montar_contato(solicitante), unsafe_allow_html=True)

    st.divider()

    # ----- Pedidos enviados -----
    st.subheader("Enviadas")
    if not enviadas:
        st.caption("Você ainda não enviou solicitações.")
    for item in enviadas:
        destinatario = buscar_usuario(dados, item["destinatario_id"])
        nome_destinatario = destinatario["nome"] if destinatario else "Usuário"
        produto, quantidade, preco = dados_da_solicitacao(dados, item)
        st.markdown(
            montar_cartao(
                item["status"], nome_destinatario,
                [f"Você pediu contato para: {descrever_pedido(produto, quantidade)}"],
                CLASSE_SITUACAO.get(item["status"], "")
            ),
            unsafe_allow_html=True
        )
        if item["status"] == "Aceita" and destinatario:
            st.markdown(montar_contato(destinatario), unsafe_allow_html=True)
