import csv
import html
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from rh import (
    calcular_inss,
    calcular_irrf,
    calcular_fgts,
    calcular_rescisao,
)

ARQ_DADOS = Path("dados_sistema.json")
PASTA_XML = Path("xml_relatorios")
PASTA_CSV = Path("csv_planilhas")


def carregar_dados():
    if ARQ_DADOS.exists():
        return json.loads(ARQ_DADOS.read_text(encoding="utf-8"))
    return {"empresa": {}, "funcionarios": [], "ferias_rescisao": {}}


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
.container {{ max-width: 1050px; margin: 0 auto; }}
.topo {{ background: #1e3a5f; color: #fff; padding: 20px 24px; border-radius: 10px 10px 0 0; }}
.topo h1 {{ margin: 0 0 8px 0; font-size: 21px; }}
.meta span {{ display: inline-block; margin-right: 18px; font-size: 13px; }}
.secao {{ background: #fff; margin-top: 16px; padding: 18px 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
.secao h2 {{ margin: 0 0 12px 0; font-size: 16px; color: #1e3a5f; border-bottom: 2px solid #e5e7eb; padding-bottom: 8px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
th {{ background: #2f5496; color: #fff; text-align: left; padding: 8px 10px; }}
td {{ padding: 8px 10px; border-bottom: 1px solid #e5e7eb; }}
@media print {{ .no-print {{ display: none; }} body {{ background: #fff; }} }}
</style>
</head>
<body>
<div class="container">
  <div class="topo">
    <h1>{html.escape(titulo)}</h1>
    <div class="meta">
      <span><strong>Competencia:</strong> {html.escape(competencia)}</span>
      <span><strong>Gerado em:</strong> {datetime.now().isoformat(timespec='seconds')}</span>
    </div>
  </div>
  {conteudo}
  <div class="secao" style="text-align:center;">
    <button class="no-print" onclick="window.print()" style="background:#2f5496;color:#fff;border:none;padding:10px 18px;border-radius:6px;font-weight:600;cursor:pointer;">Imprimir / Salvar em PDF</button>
  </div>
</div>
</body>
</html>"""
    caminho = PASTA_XML / nome
    caminho.write_text(pagina, encoding="utf-8")
    return caminho


def gerar_rh_esocial_dctfweb():
    dados = carregar_dados()
    empresa = dados.get("empresa", {})
    funcionarios = dados.get("funcionarios", [])
    comp = empresa.get("competencia", datetime.now().strftime("%Y-%m"))

    total_bruto = 0.0
    total_inss_empregado = 0.0
    total_irrf = 0.0
    total_fgts = 0.0
    total_liquido = 0.0
    linhas_esocial = []

    for f in funcionarios:
        bruto = f["salario"] + f.get("horas_extras", 0) - f.get("faltas", 0)
        inss = calcular_inss(bruto)
        irrf = calcular_irrf(bruto, inss, f.get("dependentes", 0))
        fgts = calcular_fgts(bruto)
        liquido = round(bruto - inss - irrf, 2)

        total_bruto += bruto
        total_inss_empregado += inss
        total_irrf += irrf
        total_fgts += fgts
        total_liquido += liquido

        linhas_esocial.append({
            "nome": f["nome"],
            "cpf": f.get("cpf", ""),
            "bruto": bruto,
            "inss": inss,
            "irrf": irrf,
            "fgts": fgts,
            "liquido": liquido,
        })

    ind_cprb = empresa.get("indCPRB", 0)
    if ind_cprb == 1:
        patronal = round(total_bruto * 0.035, 2)
        base_patronal = "Receita Bruta (CPRB 3,5%)"
    elif ind_cprb == 2:
        patronal = round(total_bruto * 0.045, 2)
        base_patronal = "Receita Bruta (CPRB 4,5%)"
    else:
        patronal = round(total_bruto * 0.20, 2)
        base_patronal = "Folha de Pagamento (20%)"

    alertas = []
    if ind_cprb not in (0, 1, 2):
        alertas.append("indCPRB invalido (use 0, 1 ou 2) - risco de debito incorreto na DCTFWeb.")
    if patronal <= 0 and total_bruto > 0:
        alertas.append("INSS patronal zerado com folha positiva - verificar enquadramento.")

    root = ET.Element("relatorio_rh_esocial_dctfweb")
    cab = ET.SubElement(root, "cabecalho")
    ET.SubElement(cab, "tipo_relatorio").text = "RH - eSocial S-1200 e DCTFWeb"
    ET.SubElement(cab, "competencia").text = comp
    ET.SubElement(cab, "empresa").text = empresa.get("razao_social", "")
    ET.SubElement(cab, "cnpj").text = empresa.get("cnpj", "")
    ET.SubElement(cab, "data_geracao").text = datetime.now().isoformat(timespec="seconds")

    es = ET.SubElement(root, "esocial_s1200")
    for i, x in enumerate(linhas_esocial, 1):
        trab = ET.SubElement(es, "trabalhador", id=str(i))
        ET.SubElement(trab, "nome").text = x["nome"]
        ET.SubElement(trab, "cpf").text = x["cpf"]
        ET.SubElement(trab, "remuneracao_bruta").text = f"{x['bruto']:.2f}"
        ET.SubElement(trab, "inss_segurado").text = f"{x['inss']:.2f}"
        ET.SubElement(trab, "irrf").text = f"{x['irrf']:.2f}"
        ET.SubElement(trab, "fgts").text = f"{x['fgts']:.2f}"
        ET.SubElement(trab, "liquido").text = f"{x['liquido']:.2f}"

    tot = ET.SubElement(root, "totais_dctfweb")
    ET.SubElement(tot, "total_remuneracao_bruta").text = f"{total_bruto:.2f}"
    ET.SubElement(tot, "total_inss_empregado").text = f"{total_inss_empregado:.2f}"
    ET.SubElement(tot, "total_inss_patronal").text = f"{patronal:.2f}"
    ET.SubElement(tot, "base_patronal").text = base_patronal
    ET.SubElement(tot, "ind_cprb").text = str(ind_cprb)
    ET.SubElement(tot, "total_irrf").text = f"{total_irrf:.2f}"
    ET.SubElement(tot, "total_fgts").text = f"{total_fgts:.2f}"
    ET.SubElement(tot, "total_liquido").text = f"{total_liquido:.2f}"

    fr = dados.get("ferias_rescisao", {})
    if fr:
        resc = calcular_rescisao(
            float(fr.get("salario_base", 0)),
            int(fr.get("dias_trabalhados", 0)),
            int(fr.get("meses_trabalhados", 0)),
            fr.get("tipo_desligamento", "sem_justa_causa"),
            float(fr.get("fgts_depositado", 0)),
            int(fr.get("aviso_previo_dias", 0)),
        )
        s2299 = ET.SubElement(root, "esocial_s2299")
        ET.SubElement(s2299, "tipo_desligamento").text = str(fr.get("tipo_desligamento", ""))
        ET.SubElement(s2299, "total_bruto").text = f"{resc['total_bruto']:.2f}"
        ET.SubElement(s2299, "total_liquido").text = f"{resc['total_liquido']:.2f}"
        ET.SubElement(s2299, "inss").text = f"{resc['inss']:.2f}"
        ET.SubElement(s2299, "irrf").text = f"{resc['irrf']:.2f}"
        ET.SubElement(s2299, "multa_fgts").text = f"{resc['multa_fgts']:.2f}"

    res = ET.SubElement(root, "auditoria_rh_dctfweb")
    ET.SubElement(res, "situacao").text = "OK" if not alertas else "ALERTA"
    an = ET.SubElement(res, "alertas", total=str(len(alertas)))
    for a in alertas:
        ET.SubElement(an, "alerta").text = a

    salvar_xml(root, "rh_esocial_dctfweb.xml")

    linhas_csv = [
        ["Total Remuneracao Bruta", f"{total_bruto:.2f}"],
        ["INSS Empregado", f"{total_inss_empregado:.2f}"],
        ["INSS Patronal", f"{patronal:.2f}"],
        ["Base Patronal", base_patronal],
        ["indCPRB", str(ind_cprb)],
        ["Total IRRF", f"{total_irrf:.2f}"],
        ["Total FGTS", f"{total_fgts:.2f}"],
        ["Total Liquido", f"{total_liquido:.2f}"],
    ] + [["Alerta", a] for a in alertas]
    salvar_csv("rh_esocial_dctfweb.csv", ["Item", "Valor"], linhas_csv)

    trs_trab = "".join(
        f"<tr><td>{html.escape(x['nome'])}</td><td>{html.escape(x['cpf'])}</td>"
        f"<td>{x['bruto']:.2f}</td><td>{x['inss']:.2f}</td><td>{x['irrf']:.2f}</td>"
        f"<td>{x['fgts']:.2f}</td><td>{x['liquido']:.2f}</td></tr>"
        for x in linhas_esocial
    )
    alertas_html = "".join(f"<li>{html.escape(a)}</li>" for a in alertas) if alertas else "<li>Nenhuma inconsistencia encontrada.</li>"
    conteudo = f"""
    <div class="secao">
      <h2>Trabalhadores - eSocial S-1200 (Resumo)</h2>
      <table>
        <tr><th>Nome</th><th>CPF</th><th>Bruto</th><th>INSS Segurado</th><th>IRRF</th><th>FGTS</th><th>Liquido</th></tr>
        {trs_trab}
      </table>
    </div>
    <div class="secao">
      <h2>Totais para DCTFWeb</h2>
      <table>
        <tr><th>Item</th><th>Valor</th></tr>
        <tr><td>Remuneracao Bruta</td><td>R$ {total_bruto:.2f}</td></tr>
        <tr><td>INSS Empregado</td><td>R$ {total_inss_empregado:.2f}</td></tr>
        <tr><td>INSS Patronal ({base_patronal})</td><td>R$ {patronal:.2f}</td></tr>
        <tr><td>IRRF</td><td>R$ {total_irrf:.2f}</td></tr>
        <tr><td>FGTS</td><td>R$ {total_fgts:.2f}</td></tr>
        <tr><td>Liquido a pagar</td><td>R$ {total_liquido:.2f}</td></tr>
        <tr><td>indCPRB</td><td>{ind_cprb}</td></tr>
      </table>
    </div>
    <div class="secao">
      <h2>Auditoria RH x DCTFWeb</h2>
      <ul>{alertas_html}</ul>
    </div>
    """
    salvar_html("rh_esocial_dctfweb.html", "RH - eSocial S-1200/S-2299 e DCTFWeb", comp, conteudo)

    print("Gerados: rh_esocial_dctfweb.xml, .html e .csv")


if __name__ == "__main__":
    gerar_rh_esocial_dctfweb()