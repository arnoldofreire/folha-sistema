import openpyxl
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment

ARQ = "folha_pagamento.xlsx"
wb = openpyxl.load_workbook(ARQ)
ws = wb["Holerite"]

# Lê funcionários (linha 6 em diante, até a primeira célula vazia na coluna A)
dados = []
r = 6
while ws.cell(r, 1).value:
    dados.append([ws.cell(r, c).value for c in range(1, 7)])
    r += 1

if "Dashboard" in wb.sheetnames:
    del wb["Dashboard"]
d = wb.create_sheet("Dashboard", 0)
d.sheet_view.showGridLines = False

azul = PatternFill("solid", fgColor="2F5597")
cinza = PatternFill("solid", fgColor="F2F2F2")
branco = Font(bold=True, color="FFFFFF")

d["A1"] = "DASHBOARD - FOLHA DE PAGAMENTO"
d["A1"].font = Font(size=18, bold=True, color="2F5597")
d["A2"] = f"Competência: {ws['B3'].value}"

# Tabela de apoio (os gráficos usam estes dados)
cab = ["Funcionário", "Salário Bruto", "INSS", "IRRF", "FGTS", "Líquido"]
for i, t in enumerate(cab, 1):
    c = d.cell(10, i, t)
    c.fill, c.font = azul, branco
    c.alignment = Alignment(horizontal="center")
for i, linha in enumerate(dados, 11):
    for j, v in enumerate(linha, 1):
        c = d.cell(i, j, v)
        if j > 1:
            c.number_format = '"R$" #,##0.00'
fim = 10 + len(dados)

# Indicadores (KPIs)
kpis = [
    ("Funcionários", f"=COUNTA(A11:A{fim})", "0"),
    ("Total Bruto", f"=SUM(B11:B{fim})", '"R$" #,##0.00'),
    ("Total Líquido", f"=SUM(F11:F{fim})", '"R$" #,##0.00'),
    ("Total INSS", f"=SUM(C11:C{fim})", '"R$" #,##0.00'),
    ("Total IRRF", f"=SUM(D11:D{fim})", '"R$" #,##0.00'),
    ("Total FGTS", f"=SUM(E11:E{fim})", '"R$" #,##0.00'),
]
for i, (nome, formula, fmt) in enumerate(kpis, 1):
    a = d.cell(4, i, nome)
    a.fill, a.font = azul, branco
    a.alignment = Alignment(horizontal="center")
    v = d.cell(5, i, formula)
    v.fill, v.number_format = cinza, fmt
    v.font = Font(size=14, bold=True)
    v.alignment = Alignment(horizontal="center")

for col, w in zip("ABCDEF", [20, 18, 16, 16, 16, 16]):
    d.column_dimensions[col].width = w

cats = Reference(d, min_col=1, min_row=11, max_row=fim)

# Gráfico 1: Bruto x Líquido
g1 = BarChart()
g1.title = "Bruto x Líquido por funcionário"
g1.add_data(Reference(d, min_col=2, min_row=10, max_row=fim), titles_from_data=True)
g1.add_data(Reference(d, min_col=6, min_row=10, max_row=fim), titles_from_data=True)
g1.set_categories(cats)
g1.height, g1.width = 8, 14
d.add_chart(g1, "A14")

# Gráfico 2: Descontos e encargos
g2 = BarChart()
g2.type = "col"
g2.grouping = "stacked"
g2.overlap = 100
g2.title = "INSS, IRRF e FGTS por funcionário"
g2.add_data(Reference(d, min_col=3, max_col=5, min_row=10, max_row=fim), titles_from_data=True)
g2.set_categories(cats)
g2.height, g2.width = 8, 14
d.add_chart(g2, "E14")

# Gráfico 3: Composição do custo total (pizza)
d["H10"], d["I10"] = "Composição", "Valor"
d["H11"], d["I11"] = "Líquido", f"=SUM(F11:F{fim})"
d["H12"], d["I12"] = "INSS", f"=SUM(C11:C{fim})"
d["H13"], d["I13"] = "IRRF", f"=SUM(D11:D{fim})"
d["H14"], d["I14"] = "FGTS", f"=SUM(E11:E{fim})"
g3 = PieChart()
g3.title = "Composição do custo da folha"
g3.add_data(Reference(d, min_col=9, min_row=10, max_row=14), titles_from_data=True)
g3.set_categories(Reference(d, min_col=8, min_row=11, max_row=14))
g3.dataLabels = DataLabelList()
g3.dataLabels.showPercent = True
g3.height, g3.width = 8, 12
d.add_chart(g3, "J2")

wb.save(ARQ)
print("Dashboard criado na aba 'Dashboard' de", ARQ)