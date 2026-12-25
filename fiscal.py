CFOP_MAP = {
    ("venda", "interna", "propria"): "5101",
    ("venda", "interna", "terceiros"): "5102",
    ("venda", "interestadual", "propria"): "6101",
    ("venda", "interestadual", "terceiros"): "6102",
    ("devolucao", "interna", "venda"): "1202",
    ("bonificacao", "interna", "brinde"): "5910",
}

def determinar_cfop(tipo, ambito, natureza):
    chave = (tipo, ambito, natureza)
    if chave not in CFOP_MAP:
        raise ValueError(f"CFOP nao encontrado: {chave}")
    return CFOP_MAP[chave]

def segregar_receita(receita_total, receita_st, receita_retencao, receita_orgao_publico=0.0):
    receita_das = receita_total - receita_st - receita_retencao - receita_orgao_publico
    return {
        "receita_total": receita_total,
        "receita_das": receita_das,
        "receita_st": receita_st,
        "receita_retencao": receita_retencao,
        "receita_orgao_publico": receita_orgao_publico,
    }

def classificar_nota(nota):
    if nota.get("orgao_publico"):
        return "receita_orgao_publico"
    if nota.get("substituicao_tributaria"):
        return "receita_st"
    if nota.get("retencao_fonte"):
        return "receita_retencao"
    return "receita_geral"
