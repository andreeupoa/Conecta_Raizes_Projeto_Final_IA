from armazenamento import salvar_dados

def proximo_id(lista):
    if not lista:
        return 1
    return max(item.get("id", 0) for item in lista) + 1

def cadastrar_usuario(dados, nome, tipo, municipio, telefone, email):
    usuario = {
        "id": proximo_id(dados["usuarios"]),
        "nome": nome.strip(),
        "tipo": tipo,
        "municipio": municipio.strip(),
        "telefone": telefone.strip(),
        "email": email.strip()
    }
    dados["usuarios"].append(usuario)
    salvar_dados(dados)
    return usuario

def cadastrar_oferta(dados, usuario_id, produto, quantidade, preco, municipio, disponibilidade):
    oferta = {
        "id": proximo_id(dados["ofertas"]),
        "usuario_id": usuario_id,
        "produto": produto.strip(),
        "quantidade": float(quantidade),
        "preco": float(preco),
        "municipio": municipio.strip(),
        "disponibilidade": str(disponibilidade)
    }
    dados["ofertas"].append(oferta)
    salvar_dados(dados)
    return oferta

def cadastrar_demanda(dados, usuario_id, produto, quantidade, preco_maximo, municipio, prazo):
    demanda = {
        "id": proximo_id(dados["demandas"]),
        "usuario_id": usuario_id,
        "produto": produto.strip(),
        "quantidade": float(quantidade),
        "preco_maximo": float(preco_maximo) if preco_maximo is not None else None,
        "municipio": municipio.strip(),
        "prazo": str(prazo)
    }
    dados["demandas"].append(demanda)
    salvar_dados(dados)
    return demanda

def solicitar_contato(dados, oferta, demanda, solicitante_id):
    destinatario_id = oferta["usuario_id"]
    if solicitante_id == destinatario_id:
        return False, "Você não pode solicitar contato com sua própria oferta."

    for item in dados["solicitacoes"]:
        if (item["oferta_id"] == oferta["id"]
            and item["demanda_id"] == demanda["id"]
            and item["solicitante_id"] == solicitante_id):
            return False, "Essa solicitação já foi enviada."

    solicitacao = {
        "id": proximo_id(dados["solicitacoes"]),
        "oferta_id": oferta["id"],
        "demanda_id": demanda["id"],
        "solicitante_id": solicitante_id,
        "destinatario_id": destinatario_id,
        "status": "Pendente",
        "produto": oferta["produto"],
        "quantidade": oferta["quantidade"],
        "preco": oferta["preco"]
    }
    dados["solicitacoes"].append(solicitacao)
    salvar_dados(dados)
    return True, "Solicitação enviada."

def atualizar_solicitacao(dados, solicitacao_id, novo_status):
    for item in dados["solicitacoes"]:
        if item["id"] == solicitacao_id:
            item["status"] = novo_status
            salvar_dados(dados)
            return True
    return False

def buscar_usuario(dados, usuario_id):
    for usuario in dados["usuarios"]:
        if usuario["id"] == usuario_id:
            return usuario
    return None


# ===== EXCLUIR OFERTA / DEMANDA =====
def excluir_oferta(dados, oferta_id, usuario_id):
    """Remove a oferta (só se ela for do usuário) e cancela os pedidos ainda pendentes dela."""
    oferta = next((x for x in dados["ofertas"]
                   if x["id"] == oferta_id and x["usuario_id"] == usuario_id), None)
    if oferta is None:
        return False
    dados["ofertas"].remove(oferta)
    dados["solicitacoes"][:] = [
        s for s in dados["solicitacoes"]
        if not (s["oferta_id"] == oferta_id and s["status"] == "Pendente")
    ]
    salvar_dados(dados)
    return True


def excluir_demanda(dados, demanda_id, usuario_id):
    """Remove a demanda (só se ela for do usuário) e cancela os pedidos ainda pendentes dela."""
    demanda = next((x for x in dados["demandas"]
                    if x["id"] == demanda_id and x["usuario_id"] == usuario_id), None)
    if demanda is None:
        return False
    dados["demandas"].remove(demanda)
    dados["solicitacoes"][:] = [
        s for s in dados["solicitacoes"]
        if not (s["demanda_id"] == demanda_id and s["status"] == "Pendente")
    ]
    salvar_dados(dados)
    return True
