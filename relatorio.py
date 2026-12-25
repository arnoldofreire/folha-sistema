import html
import json
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from rh import (
    calcular_ferias,
    calcular_fgts,
    calcular_inss,
    calcular_irrf,
    calcular_rescisao,
)
from simples import calcular_das, calcular_rateio, calcular_simples_hibrido
from contabil import gerar_lancamentos
from fiscal import classificar_nota, determinar_cfop, segregar_receita
from auditoria import auditar_competencia

ARQ_DADOS = Path("dados_sistema.json")
PASTA_DOCS = Path("documentos_acessorios")


def carregar_dados():
    if ARQ_DADOS.exists():
        return json.loads(ARQ_DADOS.read_text(encoding="utf-8"))
    return {
        "empresa": {
            "razao_social": "MINHA EMPRESA LTDA",
            "cnpj": "",
            "competencia": datetime.now().strftime("%Y-%m"),
            "atividade": "servicos",
            "rbt12": 300000.0,
            "faturamento_mes": 25000.0,
            "folha_12m": 90000.0,
            "simples_hibrido": False,
        },
        "funcionarios": [],
        "notas_fiscais": [],
        "ferias_rescisao": {
            "salario_base": 5000.0,
            "meses_trabalhados": 6,
            "dias_trabalhados": 15,
            "abono_pecuniario": False,
            "tipo_desligamento": "sem_justa_causa",
            "fgts_depositado": 10000.0,
            "aviso_previo_dias": 30,
        },
    }


def gerar_documentos_acessorios(dados, funcionarios_calc, resultado_simples, rateio, alertas):
    PASTA_DOCS.mkdir(exist_ok=True)
    empresa = dados["empresa"]
    comp = empresa.get("competencia", datetime.now().strftime("%Y-%m"))
    fr = dados.get("ferias_rescisao", {})
    sal_fr = float(fr.get("salario_base", 5000.0))
    meses_fr = int(fr.get("meses_trabalhados", 6))
    dias_fr = int(fr.get("dias_trabalhados", 15))
    tipo_fr = fr.get("tipo_desligamento", "sem_justa_causa")
    fgts_fr = float(fr.get("fgts_depositado", 10000.0))
    aviso_fr = int(fr.get("aviso_previo_dias", 30))
    abono_fr = bool(fr.get("abono_pecuniario", False))

    ferias = calcular_ferias(sal_fr, meses_fr, abono_fr)
    rescisao = calcular_rescisao(sal_fr, dias_fr, meses_fr, tipo_fr, fgts_fr, aviso_fr)

    # 1. Holerites individuais HTML
    for idx, f in enumerate(funcionarios_calc, start=1):
        nome_limpo = "".join(c for c in f["nome"] if c.isalnum() or c in " _-").strip().replace(" ", "_")
        arquivo = PASTA_DOCS / f"holerite_{comp}_{idx}_{nome_limpo}.html"
        arquivo.write_text(f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Holerite - {html.escape(f['nome'])}</title>
<style>
body {{ font-family: Arial, sans-serif; padding: 20px; background: #f4f6f9; }}
.box {{ max-width: 700px; margin: auto; background: #fff; border: 1px solid #333; padding: 20px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
th, td {{ border: 1px solid #999; padding: 8px; text-align: left; }}
th {{ background: #2f5496; color: #fff; }}
.tot {{ font-weight: bold; background: #f0f4f8; }}
@media print {{ .no-print {{ display: none; }} body {{ background: #fff; }} }}
</style></head><body>
<div class="box">
  <h2>RECIBO DE PAGAMENTO DE SALARIO - HOLERITE</h2>
  <p><strong>Empresa:</strong> {html.escape(empresa.get('razao_social',''))} | <strong>CNPJ:</strong> {html.escape(empresa.get('cnpj',''))}</p>
  <p><strong>Competencia:</strong> {html.escape(comp)} | <strong>Funcionario:</strong> {html.escape(f['nome'])} | <strong>CPF:</strong> {html.escape(f.get('cpf',''))}</p>
  <table>
    <tr><th>Descricao</th><th>Proventos (R$)</th><th>Descontos (R$)</th></tr>
    <tr><td>Salario Base</td><td>{f['salario']:.2f}</td><td>-</td></tr>
    <tr><td>Horas Extras</td><td>{f.get('horas_extras',0):.2f}</td><td>-</td></tr>
    <tr><td>Faltas</td><td>-</td><td>{f.get('faltas',0):.2f}</td></tr>
    <tr><td>INSS Empregado</td><td>-</td><td>{f['inss']:.2f}</td></tr>
    <tr><td>IRRF</td><td>-</td><td>{f['irrf']:.2f}</td></tr>
    <tr class="tot"><td>Salario Bruto / Liquido</td><td>{f['bruto']:.2f}</td><td>Liquido: {f['liquido']:.2f}</td></tr>
    <tr><td>FGTS (Deposito Empresa - 8%)</td><td colspan="2">R$ {f['fgts']:.2f}</td></tr>
  </table>
  <p style="margin-top:16px;"><strong>Base INSS:</strong> R$ {f['bruto']:.2f} | <strong>Base IRRF:</strong> R$ {max(0.0, f['bruto']-f['inss']):.2f}</p>
  <br><br>
  <p>________________________________________<br>Assinatura do Funcionario</p>
  <button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div>
</body></html>""", encoding="utf-8")

    # 2. Recibo de Ferias
    recibo_ferias = PASTA_DOCS / f"recibo_ferias_{comp}.html"
    recibo_ferias.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Recibo de Ferias - {html.escape(comp)}</title>
<style>body{{font-family:Arial;padding:20px;background:#f4f6f9}}.box{{max-width:700px;margin:auto;background:#fff;border:1px solid #333;padding:20px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #999;padding:8px}}th{{background:#2f5496;color:#fff}}@media print{{.no-print{{display:none}}body{{background:#fff}}}}</style></head>
<body><div class="box">
<h2>RECIBO DE FERIAS</h2>
<p><strong>Empresa:</strong> {html.escape(empresa.get('razao_social',''))} | <strong>CNPJ:</strong> {html.escape(empresa.get('cnpj',''))}</p>
<p><strong>Competencia:</strong> {html.escape(comp)} | <strong>Salario Base:</strong> R$ {sal_fr:.2f} | <strong>Meses:</strong> {meses_fr}</p>
<table>
<tr><th>Descricao</th><th>Valor (R$)</th></tr>
<tr><td>Ferias ({meses_fr}/12)</td><td>{ferias['ferias']:.2f}</td></tr>
<tr><td>1/3 Constitucional</td><td>{ferias['terco']:.2f}</td></tr>
<tr><td>Abono Pecuniario</td><td>{ferias['abono']:.2f}</td></tr>
<tr><td>INSS</td><td>{ferias['inss']:.2f}</td></tr>
<tr><td>IRRF</td><td>{ferias['irrf']:.2f}</td></tr>
<tr><th>Total Liquido</th><th>R$ {ferias['liquido']:.2f}</th></tr>
</table>
<br><p>________________________________________<br>Assinatura do Funcionario</p>
<button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")

    # 3. Termo de Rescisao (TRCT simplificado)
    termo_resc = PASTA_DOCS / f"termo_rescisao_{comp}.html"
    termo_resc.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Termo de Rescisao - {html.escape(comp)}</title>
<style>body{{font-family:Arial;padding:20px;background:#f4f6f9}}.box{{max-width:700px;margin:auto;background:#fff;border:1px solid #333;padding:20px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #999;padding:8px}}th{{background:#991b1b;color:#fff}}@media print{{.no-print{{display:none}}body{{background:#fff}}}}</style></head>
<body><div class="box">
<h2>TERMO DE RESCISAO DE CONTRATO DE TRABALHO (TRCT)</h2>
<p><strong>Empresa:</strong> {html.escape(empresa.get('razao_social',''))} | <strong>CNPJ:</strong> {html.escape(empresa.get('cnpj',''))}</p>
<p><strong>Tipo de Desligamento:</strong> {html.escape(str(tipo_fr))} | <strong>Salario Base:</strong> R$ {sal_fr:.2f} | <strong>Aviso Previo:</strong> {aviso_fr} dias</p>
<table>
<tr><th>Verba Rescisoria</th><th>Valor (R$)</th></tr>
<tr><td>Saldo de Salario ({dias_fr} dias)</td><td>{rescisao['saldo_salario']:.2f}</td></tr>
<tr><td>Ferias Proporcionais</td><td>{rescisao['ferias_proporcionais']:.2f}</td></tr>
<tr><td>1/3 Ferias Proporcionais</td><td>{rescisao['terco_ferias_proporcionais']:.2f}</td></tr>
<tr><td>13o Proporcional</td><td>{rescisao['decimo_proporcional']:.2f}</td></tr>
<tr><td>Aviso Previo Indenizado</td><td>{rescisao['aviso_previo']:.2f}</td></tr>
<tr><td>Multa FGTS</td><td>{rescisao['multa_fgts']:.2f}</td></tr>
<tr><td>INSS</td><td>{rescisao['inss']:.2f}</td></tr>
<tr><td>IRRF</td><td>{rescisao['irrf']:.2f}</td></tr>
<tr><th>Total Bruto</th><th>R$ {rescisao['total_bruto']:.2f}</th></tr>
<tr><th>Total Liquido</th><th>R$ {rescisao['total_liquido']:.2f}</th></tr>
</table>
<br><p>________________________________________<br>Assinatura do Funcionario / Empregador</p>
<button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")

    # 4. Guia / Resumo Simples Nacional (DAS)
    hib = calcular_simples_hibrido(empresa.get("faturamento_mes", 0))
    linhas_rateio = "".join(f"<tr><td>{k}</td><td>R$ {v:.2f}</td></tr>" for k, v in rateio.items())
    guia_das = PASTA_DOCS / f"guia_das_simples_{comp}.html"
    guia_das.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Guia DAS - {html.escape(comp)}</title>
<style>body{{font-family:Arial;padding:20px;background:#f4f6f9}}.box{{max-width:700px;margin:auto;background:#fff;border:1px solid #333;padding:20px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #999;padding:8px}}th{{background:#1e3a5f;color:#fff}}@media print{{.no-print{{display:none}}body{{background:#fff}}}}</style></head>
<body><div class="box">
<h2>DOCUMENTO DE ARRECADACAO DO SIMPLES NACIONAL (DAS) - RESUMO</h2>
<p><strong>Empresa:</strong> {html.escape(empresa.get('razao_social',''))} | <strong>CNPJ:</strong> {html.escape(empresa.get('cnpj',''))}</p>
<p><strong>Competencia:</strong> {html.escape(comp)}</p>
<table>
<tr><th>Item</th><th>Valor / Situacao</th></tr>
<tr><td>RBT12</td><td>R$ {empresa.get('rbt12',0):.2f}</td></tr>
<tr><td>Faturamento do Mes</td><td>R$ {empresa.get('faturamento_mes',0):.2f}</td></tr>
<tr><td>FS12 (Folha 12 meses)</td><td>R$ {empresa.get('folha_12m',0):.2f}</td></tr>
<tr><td>Anexo</td><td>{resultado_simples['anexo']}</td></tr>
<tr><td>Fator R</td><td>{resultado_simples['fator_r']:.4f}</td></tr>
<tr><td>Aliquota Efetiva</td><td>{resultado_simples['aliquota_efetiva']:.4%}</td></tr>
<tr><td><strong>Valor do DAS</strong></td><td><strong>R$ {resultado_simples['das']:.2f}</strong></td></tr>
</table>
<h3>Rateio por Tributo</h3>
<table><tr><th>Tributo</th><th>Valor</th></tr>{linhas_rateio}</table>
<h3>Simples Hibrido</h3>
<p>CBS Externo: R$ {hib['cbs_externo']:.2f} | IBS Externo: R$ {hib['ibs_externo']:.2f} | Total: R$ {hib['total']:.2f}</p>
<button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")

    # 5. Resumo de guias trabalhistas (INSS / FGTS)
    total_inss = sum(f["inss"] for f in funcionarios_calc)
    total_fgts = sum(f["fgts"] for f in funcionarios_calc)
    total_liq = sum(f["liquido"] for f in funcionarios_calc)
    guia_trab = PASTA_DOCS / f"resumo_guias_inss_fgts_{comp}.html"
    guia_trab.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Guias INSS e FGTS - {html.escape(comp)}</title>
<style>body{{font-family:Arial;padding:20px;background:#f4f6f9}}.box{{max-width:700px;margin:auto;background:#fff;border:1px solid #333;padding:20px}}table{{width:100%;border-collapse:collapse}}th,td{{border:1px solid #999;padding:8px}}th{{background:#166534;color:#fff}}@media print{{.no-print{{display:none}}body{{background:#fff}}}}</style></head>
<body><div class="box">
<h2>RESUMO DE ENCARGOS TRABALHISTAS PARA RECOLHIMENTO</h2>
<p><strong>Empresa:</strong> {html.escape(empresa.get('razao_social',''))} | <strong>CNPJ:</strong> {html.escape(empresa.get('cnpj',''))} | <strong>Competencia:</strong> {html.escape(comp)}</p>
<table>
<tr><th>Rubrica</th><th>Valor (R$)</th></tr>
<tr><td>Total INSS Empregado (DCTFWeb/GFIP)</td><td>{total_inss:.2f}</td></tr>
<tr><td>Total FGTS a depositar (FGTS Digital - 8%)</td><td>{total_fgts:.2f}</td></tr>
<tr><td>Total Liquido a pagar aos funcionarios</td><td>{total_liq:.2f}</td></tr>
</table>
<button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")

    # 6. Espelho de Auditoria
    alertas_html = "".join(f"<li>{html.escape(a)}</li>" for a in alertas) if alertas else "<li>Nenhuma inconsistencia encontrada.</li>"
    espelho = PASTA_DOCS / f"espelho_auditoria_{comp}.html"
    espelho.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Auditoria - {html.escape(comp)}</title>
<style>body{{font-family:Arial;padding:20px;background:#f4f6f9}}.box{{max-width:700px;margin:auto;background:#fff;border:1px solid #333;padding:20px}}@media print{{.no-print{{display:none}}body{{background:#fff}}}}</style></head>
<body><div class="box">
<h2>ESPELHO DE AUDITORIA CRUZADA</h2>
<p><strong>Competencia:</strong> {html.escape(comp)}</p>
<ul>{alertas_html}</ul>
<button class="no-print" onclick="window.print()">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")

    # 7. Indice dos documentos acessorios (sem incluir o proprio indice)
    indice = PASTA_DOCS / f"indice_documentos_{comp}.html"
    nomes_amigaveis = {
        "recibo_ferias": "Recibo de Ferias",
        "termo_rescisao": "Termo de Rescisao (TRCT)",
        "guia_das_simples": "Guia / Resumo do DAS - Simples Nacional",
        "resumo_guias_inss_fgts": "Resumo de Guias INSS e FGTS",
        "espelho_auditoria": "Espelho de Auditoria Cruzada",
        "holerite": "Holerite",
    }

    itens_indice = []
    for p in sorted(PASTA_DOCS.glob(f"*{comp}*.html")):
        if p.name == indice.name:
            continue
        rotulo = p.name
        for prefixo, descricao in nomes_amigaveis.items():
            if p.name.startswith(prefixo):
                complemento = p.stem.replace(prefixo, "").replace(comp, "").strip("_-")
                rotulo = f"{descricao} - {complemento}" if complemento else descricao
                break
        itens_indice.append((p.name, rotulo))

    links = "".join(
        f"<li><a href='{html.escape(nome)}' target='_blank'>{html.escape(rotulo)}</a> "
        f"<small>({html.escape(nome)})</small></li>"
        for nome, rotulo in itens_indice
    )
    indice.write_text(f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="UTF-8"><title>Documentos Acessorios - {html.escape(comp)}</title>
<style>
body {{ font-family: Arial, sans-serif; padding: 20px; background: #f4f6f9; }}
.box {{ max-width: 820px; margin: auto; border: 1px solid #ccc; padding: 24px; background: #fff; border-radius: 8px; }}
a {{ color: #1d4ed8; text-decoration: none; font-weight: 600; }}
a:hover {{ text-decoration: underline; }}
li {{ margin-bottom: 8px; }}
small {{ color: #6b7280; }}
</style></head>
<body><div class="box">
<h2>INDICE DE DOCUMENTOS ACESSORIOS - {html.escape(comp)}</h2>
<p>Empresa: {html.escape(empresa.get('razao_social', ''))} | CNPJ: {html.escape(empresa.get('cnpj', ''))}</p>
<ul>{links}</ul>
</div></body></html>""", encoding="utf-8")


def gerar_relatorio():
    dados = carregar_dados()
    empresa = dados["empresa"]
    funcionarios = dados["funcionarios"]
    notas = dados["notas_fiscais"]
    comp = empresa.get("competencia", datetime.now().strftime("%Y-%m"))
    fr = dados.get("ferias_rescisao", {})

    sal_fr = float(fr.get("salario_base", 5000.0))
    meses_fr = int(fr.get("meses_trabalhados", 6))
    dias_fr = int(fr.get("dias_trabalhados", 15))
    tipo_fr = fr.get("tipo_desligamento", "sem_justa_causa")
    fgts_fr = float(fr.get("fgts_depositado", 10000.0))
    aviso_fr = int(fr.get("aviso_previo_dias", 30))
    abono_fr = bool(fr.get("abono_pecuniario", False))

    wb = openpyxl.Workbook()
    header_font = Font(bold=True, size=12, color="FFFFFF")
    header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Aba 1: Holerite
    ws = wb.active
    ws.title = "Holerite"
    ws.merge_cells("A1:G1")
    ws["A1"] = f"RELATORIO DE FOLHA DE PAGAMENTO - {empresa.get('razao_social','')}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A3"] = "Competencia:"
    ws["B3"] = comp

    headers = ["Funcionario", "CPF", "Salario Bruto", "INSS", "IRRF", "FGTS", "Liquido"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=5, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
        cell.alignment = Alignment(horizontal="center")

    funcionarios_calc = []
    row = 6
    for f in funcionarios:
        bruto = f["salario"] + f.get("horas_extras", 0) - f.get("faltas", 0)
        inss = calcular_inss(bruto)
        irrf = calcular_irrf(bruto, inss, f.get("dependentes", 0))
        fgts = calcular_fgts(bruto)
        liquido = round(bruto - inss - irrf, 2)
        fc = dict(f, bruto=bruto, inss=inss, irrf=irrf, fgts=fgts, liquido=liquido)
        funcionarios_calc.append(fc)

        ws.cell(row=row, column=1, value=f["nome"]).border = border
        ws.cell(row=row, column=2, value=f.get("cpf", "")).border = border
        ws.cell(row=row, column=3, value=bruto).border = border
        ws.cell(row=row, column=4, value=inss).border = border
        ws.cell(row=row, column=5, value=irrf).border = border
        ws.cell(row=row, column=6, value=fgts).border = border
        ws.cell(row=row, column=7, value=liquido).border = border
        row += 1

    # Aba 2: Simples Nacional
    ws2 = wb.create_sheet("Simples Nacional")
    ws2["A1"] = "CALCULO SIMPLES NACIONAL COMPLETO"
    ws2["A1"].font = Font(bold=True, size=14)
    resultado = calcular_das(
        empresa["rbt12"], empresa["faturamento_mes"], empresa["atividade"], empresa["folha_12m"]
    )
    rateio = calcular_rateio(resultado["das"], resultado["anexo"], None)
    hibrido = calcular_simples_hibrido(empresa["faturamento_mes"])

    ws2["A3"], ws2["B3"] = "RBT12 (R$)", empresa["rbt12"]
    ws2["A4"], ws2["B4"] = "Faturamento Mes (R$)", empresa["faturamento_mes"]
    ws2["A5"], ws2["B5"] = "Folha 12 Meses (R$)", empresa["folha_12m"]
    ws2["A7"], ws2["B7"] = "Anexo", resultado["anexo"]
    ws2["A8"], ws2["B8"] = "Fator R", resultado["fator_r"]
    ws2["A9"], ws2["B9"] = "Aliquota Efetiva", resultado["aliquota_efetiva"]
    ws2["A10"], ws2["B10"] = "DAS (R$)", resultado["das"]
    ws2["A12"] = "RATEIO DO DAS"
    ws2["A12"].font = Font(bold=True)
    r = 13
    for k, v in rateio.items():
        ws2.cell(row=r, column=1, value=k)
        ws2.cell(row=r, column=2, value=v)
        r += 1
    ws2["A20"], ws2["B20"] = "CBS Externo (10,5%)", hibrido["cbs_externo"]
    ws2["A21"], ws2["B21"] = "IBS Externo (0,1%)", hibrido["ibs_externo"]
    ws2["A22"], ws2["B22"] = "Total Externo", hibrido["total"]
    ws2.column_dimensions["A"].width = 30

    # Aba 3: Lancamentos Contabeis
    ws3 = wb.create_sheet("Lancamentos Contabeis")
    ws3["A1"] = "LANCAMENTOS CONTABEIS"
    ws3["A1"].font = Font(bold=True, size=14)
    for col, h in enumerate(["Data", "Historico", "Debito", "Credito", "Valor"], 1):
        ws3.cell(row=3, column=col, value=h)
    lancs = gerar_lancamentos(funcionarios, comp)
    r = 4
    for l in lancs:
        ws3.cell(row=r, column=1, value=l.data)
        ws3.cell(row=r, column=2, value=l.historico)
        ws3.cell(row=r, column=3, value=l.debito)
        ws3.cell(row=r, column=4, value=l.credito)
        ws3.cell(row=r, column=5, value=l.valor)
        r += 1
    ws3.column_dimensions["B"].width = 35

    # Aba 4: Ferias e Rescisao
    ws4 = wb.create_sheet("Ferias e Rescisao")
    ws4["A1"] = "FERIAS E RESCISAO"
    ws4["A1"].font = Font(bold=True, size=14)
    ws4["A3"] = f"Salario R$ {sal_fr:.2f} | {meses_fr} meses | {tipo_fr} | FGTS R$ {fgts_fr:.2f} | Aviso {aviso_fr} dias"
    ferias = calcular_ferias(sal_fr, meses_fr, abono_fr)
    rescisao = calcular_rescisao(sal_fr, dias_fr, meses_fr, tipo_fr, fgts_fr, aviso_fr)
    r = 5
    for k, v in ferias.items():
        ws4.cell(row=r, column=1, value=f"Ferias - {k}")
        ws4.cell(row=r, column=2, value=v)
        r += 1
    for k, v in rescisao.items():
        ws4.cell(row=r, column=1, value=f"Rescisao - {k}")
        ws4.cell(row=r, column=2, value=v)
        r += 1
    ws4.column_dimensions["A"].width = 35

    # Aba 5: Fiscal
    ws5 = wb.create_sheet("Fiscal")
    ws5["A1"] = "MODULO FISCAL - CFOP E SEGREGACAO"
    ws5["A1"].font = Font(bold=True, size=14)
    ws5.column_dimensions["A"].width = 35
    ws5["A3"], ws5["B3"] = "CFOP Venda Interna Terceiros:", determinar_cfop("venda", "interna", "terceiros")

    receita_total = sum(n["valor"] for n in notas)
    rec_st = sum(n["valor"] for n in notas if n.get("substituicao_tributaria"))
    rec_ret = sum(n["valor"] for n in notas if n.get("retencao_fonte"))
    rec_pub = sum(n["valor"] for n in notas if n.get("orgao_publico"))
    seg = segregar_receita(receita_total, rec_st, rec_ret, rec_pub)

    r = 5
    for k, v in seg.items():
        ws5.cell(row=r, column=1, value=k)
        ws5.cell(row=r, column=2, value=v)
        r += 1

    # Aba 6: Auditoria
    ws6 = wb.create_sheet("Auditoria")
    ws6["A1"] = "AUDITORIA CRUZADA"
    ws6["A1"].font = Font(bold=True, size=14)
    ws6.column_dimensions["A"].width = 55

    pgdas = {
        "receita": receita_total,
        "fs12": empresa["folha_12m"],
        "das_total": resultado["das"],
        "detalhamento": rateio,
        "receita_orgao_publico": rec_pub,
    }
    rh_dados = {"fs12": empresa["folha_12m"]}
    alertas = auditar_competencia(pgdas, notas, rh_dados)
    ws6["A3"] = "Resultado:"
    if not alertas:
        ws6["B3"] = "OK - Nenhuma inconsistencia encontrada"
    else:
        ws6["B3"] = "ALERTAS"
        r = 4
        for a in alertas:
            ws6.cell(row=r, column=1, value=a)
            r += 1

    wb.save("folha_pagamento.xlsx")
    gerar_documentos_acessorios(dados, funcionarios_calc, resultado, rateio, alertas)
    print("Excel folha_pagamento.xlsx e documentos_acessorios/ gerados com sucesso.")


if __name__ == "__main__":
    gerar_relatorio()