import csv
import html
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from rh import calcular_inss, calcular_irrf, calcular_fgts, calcular_ferias, calcular_rescisao
from simples import calcular_das, calcular_rateio, calcular_simples_hibrido
from contabil import gerar_lancamentos, balancete
from fiscal import determinar_cfop, segregar_receita, classificar_nota
from auditoria import auditar_competencia

ARQ_DADOS = Path("dados_sistema.json")
PASTA_XML = Path("xml_relatorios")
PASTA_CSV = Path("csv_planilhas")


def carregar_dados():
    return json.loads(ARQ_DADOS.read_text(encoding="utf-8"))


def salvar_xml(root, nome):
    PASTA_XML.mkdir(exist_ok=True)
    ET.indent(root, space="  ")
    corpo = ET.tostring(root, encoding="utf-8")
    cab = b"<?xml version='1.0' encoding='utf-8'?>\n"
    caminho = PASTA_XML / nome
    caminho.write_bytes(cab + corpo)
    return caminho


def salvar_csv(nome, cabecalhos, linhas):
    PASTA_CSV.mkdir(exist_ok=True)
    caminho = PASTA_CSV / nome
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cabecalhos)
        for linha in linhas:
            w.writerow(linha)
    return caminho


def salvar_html(nome, titulo, competencia, conteudo):
    PASTA_XML.mkdir(exist_ok=True)
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>{html.escape(titulo)}</title>
<style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f4f6f9; color: #1f2937; margin: 0; padding: 24px; }}
.container {{ max-width: 1100px; margin: 0 auto; }}
.topo {{ background: #1e3a5f; color: #fff; padding: 20px 24px; border-radius: 10px 10px 0 0; }}
.topo h1 {{ margin: 0 0 10px 0; font-size: 22px; }}
.meta span {{ display: inline-block; margin-right: 18px; font-size: 13px; }}
.secao {{ background: #fff; margin-top: 16px; padding: 18px 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
.secao h2 {{ margin: 0 0 12px 0; font-size: 16px; color: #1e3a5f; border-bottom: 2px solid #e5e7eb; padding-bottom: 8px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
th {{ background: #2f5496; color: #fff; text-align: left; padding: 8px 10px; }}
td {{ padding: 8px 10px; border-bottom: 1px solid #e5e7eb; }}
tr:nth-child(even) td {{ background: #f9fafb; }}
.badge-ok {{ display: inline-block; background: #dcfce7; color: #166534; padding: 6px 12px; border-radius: 6px; font-weight: 600; }}
.badge-alerta {{ display: inline-block; background: #fee2e2; color: #991b1b; padding: 6px 12px; border-radius: 6px; font-weight: 600; }}
.rodape {{ margin-top: 20px; text-align: center; font-size: 12px; color: #6b7280; }}
a {{ color: #1d4ed8; text-decoration: none; }}
</style>
</head>
<body>
<div class="container">
  <div class="topo">
    <h1>{html.escape(titulo)}</h1>
    <div class="meta">
      <span><strong>Competencia:</strong> {html.escape(competencia)}</span>
      <span><strong>Gerado em:</strong> {datetime.now().isoformat(timespec='seconds')}</span>
      <span><strong>Moeda:</strong> Real (BRL)</span>
    </div>
  </div>
  {conteudo}
  <div class="rodape">Relatorio gerado automaticamente pelo Sistema de Folha, Contabil, Fiscal e Simples Nacional</div>
</div>
</body>
</html>"""
    caminho = PASTA_XML / nome
    caminho.write_text(pagina, encoding="utf-8")
    return caminho


def tabela_html(cab, linhas):
    ths = "".join(f"<th>{html.escape(str(c))}</th>" for c in cab)
    trs = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in l) + "</tr>" for l in linhas)
    return f"<div class='secao'><table><tr>{ths}</tr>{trs}</table></div>"


def bloco_kv(titulo, itens):
    linhas = "".join(f"<tr><td><strong>{html.escape(str(k))}</strong></td><td>{html.escape(str(v))}</td></tr>" for k, v in itens)
    return f"<div class='secao'><h2>{html.escape(titulo)}</h2><table>{linhas}</table></div>"


def adicionar_cabecalho(root, tipo, comp, empresa):
    cab = ET.SubElement(root, "cabecalho")
    ET.SubElement(cab, "tipo_relatorio").text = tipo
    ET.SubElement(cab, "competencia").text = comp
    ET.SubElement(cab, "empresa").text = empresa.get("razao_social", "")
    ET.SubElement(cab, "cnpj").text = empresa.get("cnpj", "")
    ET.SubElement(cab, "data_geracao").text = datetime.now().isoformat(timespec="seconds")
    ET.SubElement(cab, "moeda").text = "Real (BRL)"
    return cab


def main():
    dados = carregar_dados()
    empresa = dados["empresa"]
    funcionarios = dados["funcionarios"]
    notas = dados["notas_fiscais"]
    comp = empresa.get("competencia", datetime.now().strftime("%Y-%m"))

    # ===== FOLHA =====
    linhas_folha, totais = [], [0.0, 0.0, 0.0, 0.0, 0.0]
    root = ET.Element("relatorio_folha_pagamento")
    adicionar_cabecalho(root, "FOLHA DE PAGAMENTO - HOLERITE", comp, empresa)
    corpo = ET.SubElement(root, "funcionarios")
    for i, f in enumerate(funcionarios, 1):
        bruto = f["salario"] + f.get("horas_extras", 0) - f.get("faltas", 0)
        inss = calcular_inss(bruto)
        irrf = calcular_irrf(bruto, inss, f.get("dependentes", 0))
        fgts = calcular_fgts(bruto)
        liq = round(bruto - inss - irrf, 2)
        totais[0] += bruto
        totais[1] += inss
        totais[2] += irrf
        totais[3] += fgts
        totais[4] += liq
        linhas_folha.append([f["nome"], f.get("cpf", ""), f"{bruto:.2f}", f"{inss:.2f}", f"{irrf:.2f}", f"{fgts:.2f}", f"{liq:.2f}"])
        it = ET.SubElement(corpo, "funcionario", id=str(i))
        ET.SubElement(it, "nome").text = f["nome"]
        ET.SubElement(it, "cpf").text = f.get("cpf", "")
        ET.SubElement(it, "salario_bruto").text = f"{bruto:.2f}"
        ET.SubElement(it, "inss").text = f"{inss:.2f}"
        ET.SubElement(it, "irrf").text = f"{irrf:.2f}"
        ET.SubElement(it, "fgts").text = f"{fgts:.2f}"
        ET.SubElement(it, "liquido").text = f"{liq:.2f}"
    tot = ET.SubElement(root, "totais")
    for nome_t, val in zip(["salario_bruto", "inss", "irrf", "fgts", "liquido"], totais):
        ET.SubElement(tot, f"total_{nome_t}").text = f"{val:.2f}"
    salvar_xml(root, "folha_pagamento.xml")
    cab_folha = ["Funcionario", "CPF", "Bruto", "INSS", "IRRF", "FGTS", "Liquido"]
    salvar_csv("folha_pagamento.csv", cab_folha, linhas_folha)
    salvar_html(
        "folha_pagamento.html",
        "FOLHA DE PAGAMENTO - HOLERITE",
        comp,
        bloco_kv("Totais", [
            ("Total Bruto", f"R$ {totais[0]:.2f}"),
            ("Total INSS", f"R$ {totais[1]:.2f}"),
            ("Total IRRF", f"R$ {totais[2]:.2f}"),
            ("Total FGTS", f"R$ {totais[3]:.2f}"),
            ("Total Liquido", f"R$ {totais[4]:.2f}"),
        ]) + tabela_html(cab_folha, linhas_folha),
    )

    # ===== SIMPLES =====
    res = calcular_das(empresa["rbt12"], empresa["faturamento_mes"], empresa["atividade"], empresa["folha_12m"])
    rateio = calcular_rateio(res["das"], res["anexo"], None)
    hib = calcular_simples_hibrido(empresa["faturamento_mes"])
    root = ET.Element("relatorio_simples_nacional")
    adicionar_cabecalho(root, "SIMPLES NACIONAL - DAS, RATEIO E HIBRIDO", comp, empresa)
    calc = ET.SubElement(root, "calculo_das")
    ET.SubElement(calc, "rbt12").text = f"{empresa['rbt12']:.2f}"
    ET.SubElement(calc, "faturamento_mes").text = f"{empresa['faturamento_mes']:.2f}"
    ET.SubElement(calc, "folha_12m").text = f"{empresa['folha_12m']:.2f}"
    ET.SubElement(calc, "anexo").text = res["anexo"]
    ET.SubElement(calc, "fator_r").text = f"{res['fator_r']:.4f}"
    ET.SubElement(calc, "aliquota_efetiva").text = f"{res['aliquota_efetiva']:.4f}"
    ET.SubElement(calc, "valor_das").text = f"{res['das']:.2f}"
    rep = ET.SubElement(root, "rateio_do_das")
    for k, v in rateio.items():
        ET.SubElement(rep, k).text = f"{v:.2f}"
    salvar_xml(root, "simples_nacional.xml")
    linhas_rateio = [[k, f"{v:.2f}"] for k, v in rateio.items()]
    salvar_csv("simples_nacional_rateio.csv", ["Tributo", "Valor"], linhas_rateio)
    salvar_csv("simples_nacional_resumo.csv", ["Indicador", "Valor"], [
        ["RBT12", f"{empresa['rbt12']:.2f}"],
        ["Faturamento Mes", f"{empresa['faturamento_mes']:.2f}"],
        ["Folha 12M", f"{empresa['folha_12m']:.2f}"],
        ["Anexo", res["anexo"]],
        ["Fator R", f"{res['fator_r']:.4f}"],
        ["Aliquota Efetiva", f"{res['aliquota_efetiva']:.4f}"],
        ["DAS", f"{res['das']:.2f}"],
        ["CBS Externo", f"{hib['cbs_externo']:.2f}"],
        ["IBS Externo", f"{hib['ibs_externo']:.2f}"],
    ])
    salvar_html(
        "simples_nacional.html",
        "SIMPLES NACIONAL - DAS, RATEIO E HIBRIDO",
        comp,
        bloco_kv("Calculo do DAS", [
            ("RBT12", f"R$ {empresa['rbt12']:.2f}"),
            ("Faturamento Mes", f"R$ {empresa['faturamento_mes']:.2f}"),
            ("FS12 / Folha 12M", f"R$ {empresa['folha_12m']:.2f}"),
            ("Anexo", res["anexo"]),
            ("Fator R", f"{res['fator_r']:.2%}"),
            ("Aliquota Efetiva", f"{res['aliquota_efetiva']:.2%}"),
            ("DAS", f"R$ {res['das']:.2f}"),
        ]) + tabela_html(["Tributo", "Valor (R$)"], linhas_rateio) + bloco_kv("Simples Hibrido", [
            ("CBS Externo", f"R$ {hib['cbs_externo']:.2f}"),
            ("IBS Externo", f"R$ {hib['ibs_externo']:.2f}"),
            ("Total Externo", f"R$ {hib['total']:.2f}"),
        ]),
    )

    # ===== CONTABIL =====
    lancs = gerar_lancamentos(funcionarios, comp)
    linhas_lanc = [[l.data, l.historico, l.debito, l.credito, f"{l.valor:.2f}"] for l in lancs]
    saldos = balancete(lancs)
    linhas_bal = [[c, f"{round(s, 2):.2f}"] for c, s in saldos.items()]
    root = ET.Element("relatorio_lancamentos_contabeis")
    adicionar_cabecalho(root, "LANCAMENTOS CONTABEIS E BALANCETE", comp, empresa)
    corpo = ET.SubElement(root, "lancamentos", total=str(len(lancs)))
    for i, l in enumerate(lancs, 1):
        it = ET.SubElement(corpo, "lancamento", id=str(i))
        ET.SubElement(it, "data").text = l.data
        ET.SubElement(it, "historico").text = l.historico
        ET.SubElement(it, "conta_debito").text = l.debito
        ET.SubElement(it, "conta_credito").text = l.credito
        ET.SubElement(it, "valor").text = f"{l.valor:.2f}"
    salvar_xml(root, "lancamentos_contabeis.xml")
    salvar_csv("lancamentos_contabeis.csv", ["Data", "Historico", "Debito", "Credito", "Valor"], linhas_lanc)
    salvar_csv("balancete.csv", ["Conta", "Saldo"], linhas_bal)
    salvar_html(
        "lancamentos_contabeis.html",
        "LANCAMENTOS CONTABEIS E BALANCETE",
        comp,
        tabela_html(["Data", "Historico", "Debito", "Credito", "Valor (R$)"], linhas_lanc)
        + tabela_html(["Conta", "Saldo (R$)"], linhas_bal),
    )

    # ===== FERIAS E RESCISAO =====
    fr = dados.get("ferias_rescisao", {})
    sal_fr = float(fr.get("salario_base", 5000.0))
    meses_fr = int(fr.get("meses_trabalhados", 6))
    dias_fr = int(fr.get("dias_trabalhados", 15))
    tipo_fr = fr.get("tipo_desligamento", "sem_justa_causa")
    fgts_fr = float(fr.get("fgts_depositado", 10000.0))
    aviso_fr = int(fr.get("aviso_previo_dias", 30))
    abono_fr = bool(fr.get("abono_pecuniario", False))

    fer = calcular_ferias(sal_fr, meses_fr, abono_fr)
    resc = calcular_rescisao(sal_fr, dias_fr, meses_fr, tipo_fr, fgts_fr, aviso_fr)

    root = ET.Element("relatorio_ferias_e_rescisao")
    adicionar_cabecalho(root, "FERIAS E RESCISAO TRABALHISTA", comp, empresa)
    bf = ET.SubElement(root, "ferias")
    for k, v in fer.items():
        ET.SubElement(bf, k).text = f"{v:.2f}" if isinstance(v, (int, float)) else str(v)
    br = ET.SubElement(root, "rescisao", tipo_desligamento=tipo_fr)
    for k, v in resc.items():
        ET.SubElement(br, k).text = f"{v:.2f}" if isinstance(v, (int, float)) else str(v)
    salvar_xml(root, "ferias_e_rescisao.xml")

    linhas_fr = [["Ferias", k, f"{v:.2f}" if isinstance(v, (int, float)) else str(v)] for k, v in fer.items()]
    linhas_fr += [["Rescisao", k, f"{v:.2f}" if isinstance(v, (int, float)) else str(v)] for k, v in resc.items()]
    salvar_csv("ferias_e_rescisao.csv", ["Modulo", "Item", "Valor"], linhas_fr)
    salvar_html(
        "ferias_e_rescisao.html",
        "FERIAS E RESCISAO TRABALHISTA",
        comp,
        bloco_kv("Ferias", [(k, f"R$ {v:.2f}" if isinstance(v, (int, float)) else str(v)) for k, v in fer.items()])
        + bloco_kv("Rescisao Sem Justa Causa", [(k, f"R$ {v:.2f}" if isinstance(v, (int, float)) else str(v)) for k, v in resc.items()]),
    )

    # ===== FISCAL =====
    rec_total = sum(n["valor"] for n in notas)
    rec_st = sum(n["valor"] for n in notas if n.get("substituicao_tributaria"))
    rec_ret = sum(n["valor"] for n in notas if n.get("retencao_fonte"))
    rec_pub = sum(n["valor"] for n in notas if n.get("orgao_publico"))
    seg = segregar_receita(rec_total, rec_st, rec_ret, rec_pub)
    linhas_notas = [[n["numero"], f"{n['valor']:.2f}", classificar_nota(n)] for n in notas]
    root = ET.Element("relatorio_fiscal")
    adicionar_cabecalho(root, "MODULO FISCAL - CFOP, SEGREGACAO E NOTAS", comp, empresa)
    cf = ET.SubElement(root, "cfop")
    ET.SubElement(cf, "venda_interna_terceiros").text = determinar_cfop("venda", "interna", "terceiros")
    nn = ET.SubElement(root, "notas_fiscais", total=str(len(notas)))
    for n in notas:
        it = ET.SubElement(nn, "nota")
        ET.SubElement(it, "numero").text = n["numero"]
        ET.SubElement(it, "valor").text = f"{n['valor']:.2f}"
        ET.SubElement(it, "classificacao").text = classificar_nota(n)
    salvar_xml(root, "modulo_fiscal.xml")
    salvar_csv("fiscal_segregacao.csv", ["Tipo", "Valor"], [[k, f"{v:.2f}"] for k, v in seg.items()])
    salvar_csv("fiscal_notas.csv", ["Numero", "Valor", "Classificacao"], linhas_notas)
    salvar_html(
        "modulo_fiscal.html",
        "MODULO FISCAL - CFOP, SEGREGACAO E NOTAS",
        comp,
        bloco_kv("Segregacao de Receita", [
            ("Receita Total", f"R$ {seg['receita_total']:.2f}"),
            ("Receita DAS", f"R$ {seg['receita_das']:.2f}"),
            ("Receita ST", f"R$ {seg['receita_st']:.2f}"),
            ("Receita Retencao", f"R$ {seg['receita_retencao']:.2f}"),
            ("Receita Orgao Publico", f"R$ {seg['receita_orgao_publico']:.2f}"),
            ("CFOP Venda Interna Terceiros", determinar_cfop("venda", "interna", "terceiros")),
        ]) + tabela_html(["Nota", "Valor (R$)", "Classificacao"], linhas_notas),
    )

    # ===== AUDITORIA =====
    pgdas = {
        "receita": rec_total,
        "fs12": empresa["folha_12m"],
        "das_total": res["das"],
        "detalhamento": rateio,
        "receita_orgao_publico": rec_pub,
    }
    rh_dados = {"fs12": empresa["folha_12m"]}
    alertas = auditar_competencia(pgdas, notas, rh_dados)
    situacao = "Regular - nenhuma inconsistencia encontrada" if not alertas else "Alerta - verificar inconsistencias"
    root = ET.Element("relatorio_auditoria_cruzada")
    adicionar_cabecalho(root, "AUDITORIA CRUZADA - PGDAS, NOTAS E FS12", comp, empresa)
    ent = ET.SubElement(root, "dados_conferidos")
    ET.SubElement(ent, "receita_declarada_pgdas").text = f"{rec_total:.2f}"
    ET.SubElement(ent, "soma_notas_fiscais").text = f"{rec_total:.2f}"
    ET.SubElement(ent, "fs12_modulo_rh").text = f"{empresa['folha_12m']:.2f}"
    ET.SubElement(ent, "fs12_declarado_pgdas").text = f"{empresa['folha_12m']:.2f}"
    ET.SubElement(ent, "das_total").text = f"{res['das']:.2f}"
    rnode = ET.SubElement(root, "resultado")
    ET.SubElement(rnode, "situacao").text = situacao
    an = ET.SubElement(rnode, "alertas", total=str(len(alertas)))
    for a in alertas:
        ET.SubElement(an, "alerta").text = a
    salvar_xml(root, "auditoria_cruzada.xml")
    linhas_aud = [
        ["Receita PGDAS", f"{rec_total:.2f}"],
        ["Soma Notas", f"{rec_total:.2f}"],
        ["FS12 RH", f"{empresa['folha_12m']:.2f}"],
        ["FS12 PGDAS", f"{empresa['folha_12m']:.2f}"],
        ["DAS Total", f"{res['das']:.2f}"],
        ["Situacao", situacao],
    ] + [["Alerta", a] for a in alertas]
    salvar_csv("auditoria_cruzada.csv", ["Item", "Valor"], linhas_aud)
    badge = "badge-ok" if not alertas else "badge-alerta"
    salvar_html(
        "auditoria_cruzada.html",
        "AUDITORIA CRUZADA - PGDAS, NOTAS E FS12",
        comp,
        bloco_kv("Dados Conferidos", [
            ("Receita PGDAS", f"R$ {rec_total:.2f}"),
            ("Soma Notas", f"R$ {rec_total:.2f}"),
            ("FS12 RH", f"R$ {empresa['folha_12m']:.2f}"),
            ("FS12 PGDAS", f"R$ {empresa['folha_12m']:.2f}"),
            ("DAS Total", f"R$ {res['das']:.2f}"),
        ]) + f"<div class='secao'><h2>Resultado</h2><p><span class='{badge}'>{html.escape(situacao)}</span></p></div>",
    )

    # ===== INDICE HTML =====
    itens = [
        ("folha_pagamento.html", "Folha de pagamento e holerites"),
        ("simples_nacional.html", "Simples Nacional: DAS, rateio e hibrido"),
        ("lancamentos_contabeis.html", "Lancamentos contabeis e balancete"),
        ("ferias_e_rescisao.html", "Ferias e rescisao trabalhista"),
        ("modulo_fiscal.html", "Modulo fiscal: CFOP, segregacao e notas"),
        ("auditoria_cruzada.html", "Auditoria cruzada PGDAS x Notas x FS12"),
    ]
    trs = "".join(f"<tr><td><a href='{a}'>{a}</a></td><td>{html.escape(d)}</td></tr>" for a, d in itens)
    salvar_html(
        "indice_de_conferencia.html",
        "INDICE DOS RELATORIOS PARA CONFERENCIA",
        comp,
        f"<div class='secao'><h2>Relatorios Disponiveis</h2><table><tr><th>Arquivo</th><th>Descricao</th></tr>{trs}</table></div>",
    )
    print("XMLs, HTMLs e CSVs gerados em xml_relatorios/ e csv_planilhas/.")


if __name__ == "__main__":
    main()