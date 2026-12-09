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
        "status": "Pendente"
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
