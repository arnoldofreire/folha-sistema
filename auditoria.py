def auditar_competencia(dados_pgdas, notas_fiscais, dados_rh):
    alertas = []
    tolerancia = 1.00

    receita_pgdas = dados_pgdas.get('receita', 0)
    receita_notas = sum(n['valor'] for n in notas_fiscais)
    if abs(receita_pgdas - receita_notas) > tolerancia:
        alertas.append(f'Receita inconsistente: PGDAS={receita_pgdas}, NF={receita_notas}')

    fs12_rh = dados_rh.get('fs12', 0)
    fs12_pgdas = dados_pgdas.get('fs12', 0)
    if abs(fs12_rh - fs12_pgdas) > tolerancia:
        alertas.append(f'FS12 inconsistente: RH={fs12_rh}, PGDAS={fs12_pgdas}')

    das_total = dados_pgdas.get('das_total', 0)
    detalhamento = dados_pgdas.get('detalhamento', {})
    soma_reparticao = sum(detalhamento.values())
    if abs(soma_reparticao - das_total) > 0.01:
        alertas.append(f'Reparticao inconsistente: soma={soma_reparticao}, DAS={das_total}')

    receita_publica = sum(n.get('valor', 0) for n in notas_fiscais if n.get('orgao_publico'))
    if receita_publica > 0 and dados_pgdas.get('receita_orgao_publico', 0) == 0:
        alertas.append('Receitas de orgaos publicos nao segregadas no PGDAS-D')

    return alertas
