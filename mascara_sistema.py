import csv
import json
import os
import shutil
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

if getattr(sys, "frozen", False):
    # Rodando como executavel (.exe): usa a pasta onde o .exe esta
    BASE_DIR = Path(sys.executable).parent
    os.chdir(BASE_DIR)
else:
    BASE_DIR = Path(__file__).parent

ARQ_DADOS = BASE_DIR / "dados_sistema.json"
ARQ_IMPORTACAO = BASE_DIR / "funcionarios_importar.csv"


def carregar_dados():
    if ARQ_DADOS.exists():
        return json.loads(ARQ_DADOS.read_text(encoding="utf-8"))

    # Se estiver rodando como .exe e o JSON ainda nao existir na pasta,
    # tenta copiar o modelo empacotado dentro do executavel
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        modelo = Path(sys._MEIPASS) / "dados_sistema.json"
        if modelo.exists():
            shutil.copy(modelo, ARQ_DADOS)
            return json.loads(ARQ_DADOS.read_text(encoding="utf-8"))

    return {
        "empresa": {
            "razao_social": "MINHA EMPRESA LTDA",
            "cnpj": "",
            "competencia": "2026-12",
            "atividade": "servicos",
            "rbt12": 0.0,
            "faturamento_mes": 0.0,
            "folha_12m": 0.0,
            "simples_hibrido": False,
            "regime_caixa_2026": False,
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


def salvar_dados(dados):
    ARQ_DADOS.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def converter_float(txt):
    if txt is None:
        return 0.0
    return float(str(txt).strip().replace(".", "").replace(",", ".") or 0)


def formatar_cpf(evento, entry):
    texto = "".join(filter(str.isdigit, entry.get()))[:11]
    if len(texto) > 9:
        texto = f"{texto[:3]}.{texto[3:6]}.{texto[6:9]}-{texto[9:]}"
    elif len(texto) > 6:
        texto = f"{texto[:3]}.{texto[3:6]}.{texto[6:]}"
    elif len(texto) > 3:
        texto = f"{texto[:3]}.{texto[3:]}"
    entry.delete(0, tk.END)
    entry.insert(0, texto)


def criar_csv_modelo():
    with open(ARQ_IMPORTACAO, "w", encoding="utf-8-sig", newline="") as f:
        escritor = csv.writer(f, delimiter=";")
        escritor.writerow(["nome", "cpf", "salario", "dependentes", "horas_extras", "faltas"])
        escritor.writerow(["Joao Silva", "123.456.789-00", "5000.00", "1", "0.00", "0.00"])
        escritor.writerow(["Maria Souza", "987.654.321-00", "3000.00", "0", "400.00", "0.00"])
    messagebox.showinfo("Modelo CSV", f"Arquivo criado:\n{ARQ_IMPORTACAO.resolve()}")


root = tk.Tk()
root.title("Sistema de Folha, Contabil, Fiscal e Simples Nacional")
root.geometry("820x660")

dados = carregar_dados()

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

# ========== ABA 1: EMPRESA E SIMPLES ==========
aba_empresa = ttk.Frame(notebook)
notebook.add(aba_empresa, text="1. Empresa e Simples")

campos_empresa = [
    ("Razao Social:", "razao_social", "texto"),
    ("CNPJ:", "cnpj", "texto"),
    ("Competencia (AAAA-MM):", "competencia", "texto"),
    ("Atividade (comercio/servicos/industria):", "atividade", "texto"),
    ("RBT12 (R$):", "rbt12", "float"),
    ("Faturamento do Mes (R$):", "faturamento_mes", "float"),
    ("Folha 12 meses / FS12 (R$):", "folha_12m", "float"),
]

vars_empresa = {}
for i, (label, chave, tipo) in enumerate(campos_empresa):
    ttk.Label(aba_empresa, text=label).grid(row=i, column=0, sticky="e", padx=8, pady=6)
    var = tk.StringVar(value=str(dados["empresa"].get(chave, "")))
    vars_empresa[chave] = (var, tipo)
    ttk.Entry(aba_empresa, textvariable=var, width=42).grid(row=i, column=1, padx=8, pady=6)

var_hibrido = tk.BooleanVar(value=bool(dados["empresa"].get("simples_hibrido", False)))
ttk.Checkbutton(
    aba_empresa,
    text="Optante pelo Simples Hibrido (CBS/IBS por fora)",
    variable=var_hibrido,
).grid(row=len(campos_empresa), column=1, sticky="w", padx=8, pady=6)

# ========== ABA 2: FUNCIONARIOS ==========
aba_func = ttk.Frame(notebook)
notebook.add(aba_func, text="2. Funcionarios")

ttk.Label(aba_func, text="Nome:").grid(row=0, column=0, sticky="e", padx=6, pady=4)
e_nome = ttk.Entry(aba_func, width=30)
e_nome.grid(row=0, column=1, padx=6, pady=4)

ttk.Label(aba_func, text="CPF:").grid(row=0, column=2, sticky="e", padx=6, pady=4)
e_cpf = ttk.Entry(aba_func, width=18)
e_cpf.grid(row=0, column=3, padx=6, pady=4)
e_cpf.bind("<KeyRelease>", lambda ev: formatar_cpf(ev, e_cpf))

ttk.Label(aba_func, text="Salario Base (R$):").grid(row=1, column=0, sticky="e", padx=6, pady=4)
e_sal = ttk.Entry(aba_func, width=15)
e_sal.grid(row=1, column=1, sticky="w", padx=6, pady=4)

ttk.Label(aba_func, text="Dependentes:").grid(row=1, column=2, sticky="e", padx=6, pady=4)
e_dep = ttk.Entry(aba_func, width=8)
e_dep.grid(row=1, column=3, sticky="w", padx=6, pady=4)

ttk.Label(aba_func, text="Horas Extras (R$):").grid(row=2, column=0, sticky="e", padx=6, pady=4)
e_he = ttk.Entry(aba_func, width=15)
e_he.grid(row=2, column=1, sticky="w", padx=6, pady=4)

ttk.Label(aba_func, text="Faltas (R$):").grid(row=2, column=2, sticky="e", padx=6, pady=4)
e_falta = ttk.Entry(aba_func, width=15)
e_falta.grid(row=2, column=3, sticky="w", padx=6, pady=4)

lista_func = tk.Listbox(aba_func, width=110, height=12)
lista_func.grid(row=5, column=0, columnspan=4, padx=6, pady=10)


def atualizar_lista_func():
    lista_func.delete(0, tk.END)
    for f in dados["funcionarios"]:
        lista_func.insert(
            tk.END,
            f"{f['nome']} | CPF {f.get('cpf','')} | Salario R$ {f['salario']:.2f} | Dep {f.get('dependentes',0)} | HE R$ {f.get('horas_extras',0):.2f} | Faltas R$ {f.get('faltas',0):.2f}",
        )


def add_func():
    try:
        f = {
            "nome": e_nome.get().strip(),
            "cpf": e_cpf.get().strip(),
            "salario": converter_float(e_sal.get()),
            "dependentes": int(e_dep.get() or 0),
            "horas_extras": converter_float(e_he.get()),
            "faltas": converter_float(e_falta.get()),
        }
    except ValueError:
        messagebox.showerror("Erro", "Verifique os campos numericos do funcionario.")
        return
    if not f["nome"]:
        messagebox.showwarning("Aviso", "Informe o nome do funcionario.")
        return
    dados["funcionarios"].append(f)
    atualizar_lista_func()
    for e in (e_nome, e_cpf, e_sal, e_dep, e_he, e_falta):
        e.delete(0, tk.END)


def remover_func():
    sel = lista_func.curselection()
    if sel:
        dados["funcionarios"].pop(sel[0])
        atualizar_lista_func()


def importar_funcionarios_csv():
    caminho = filedialog.askopenfilename(
        title="Selecione o CSV de funcionarios",
        filetypes=[("CSV", "*.csv"), ("Todos", "*.*")],
    )
    if not caminho:
        return
    try:
        with open(caminho, "r", encoding="utf-8-sig") as f:
            leitor = csv.DictReader(f, delimiter=";")
            importados = 0
            for linha in leitor:
                nome = (linha.get("nome") or "").strip()
                if not nome:
                    continue
                dados["funcionarios"].append({
                    "nome": nome,
                    "cpf": (linha.get("cpf") or "").strip(),
                    "salario": converter_float(linha.get("salario")),
                    "dependentes": int(linha.get("dependentes") or 0),
                    "horas_extras": converter_float(linha.get("horas_extras")),
                    "faltas": converter_float(linha.get("faltas")),
                })
                importados += 1
        atualizar_lista_func()
        messagebox.showinfo("Importacao", f"{importados} funcionarios importados com sucesso.")
    except Exception as ex:
        messagebox.showerror("Erro", f"Falha ao importar CSV:\n{ex}")


ttk.Button(aba_func, text="Adicionar Funcionario", command=add_func).grid(row=3, column=0, columnspan=2, pady=4)
ttk.Button(aba_func, text="Remover Selecionado", command=remover_func).grid(row=3, column=2, columnspan=2, pady=4)
ttk.Button(aba_func, text="Importar CSV", command=importar_funcionarios_csv).grid(row=4, column=0, columnspan=2, pady=4)
ttk.Button(aba_func, text="Criar CSV Modelo", command=criar_csv_modelo).grid(row=4, column=2, columnspan=2, pady=4)
atualizar_lista_func()

# ========== ABA 3: NOTAS FISCAIS ==========
aba_notas = ttk.Frame(notebook)
notebook.add(aba_notas, text="3. Notas Fiscais")

ttk.Label(aba_notas, text="Numero:").grid(row=0, column=0, sticky="e", padx=6, pady=4)
e_num = ttk.Entry(aba_notas, width=15)
e_num.grid(row=0, column=1, padx=6, pady=4)

ttk.Label(aba_notas, text="Valor (R$):").grid(row=0, column=2, sticky="e", padx=6, pady=4)
e_val = ttk.Entry(aba_notas, width=15)
e_val.grid(row=0, column=3, padx=6, pady=4)

ttk.Label(aba_notas, text="Tipo:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
var_tipo_nota = tk.StringVar(value="Geral")
combo_tipo = ttk.Combobox(
    aba_notas,
    textvariable=var_tipo_nota,
    values=["Geral", "Orgao Publico", "Substituicao Tributaria", "Retencao na Fonte"],
    state="readonly",
    width=28,
)
combo_tipo.grid(row=1, column=1, columnspan=3, sticky="w", padx=6, pady=4)

lista_notas = tk.Listbox(aba_notas, width=110, height=12)
lista_notas.grid(row=4, column=0, columnspan=4, padx=6, pady=10)


def atualizar_lista_notas():
    lista_notas.delete(0, tk.END)
    for n in dados["notas_fiscais"]:
        flags = []
        if n.get("orgao_publico"):
            flags.append("Orgao Publico")
        if n.get("substituicao_tributaria"):
            flags.append("ST")
        if n.get("retencao_fonte"):
            flags.append("Retencao")
        tipo = ", ".join(flags) if flags else "Geral"
        lista_notas.insert(tk.END, f"NF {n['numero']} | R$ {n['valor']:.2f} | {tipo}")


def add_nota():
    try:
        valor = converter_float(e_val.get())
    except ValueError:
        messagebox.showerror("Erro", "Valor da nota invalido.")
        return
    tipo = var_tipo_nota.get()
    nota = {
        "numero": e_num.get().strip() or "000000",
        "valor": valor,
        "orgao_publico": tipo == "Orgao Publico",
        "substituicao_tributaria": tipo == "Substituicao Tributaria",
        "retencao_fonte": tipo == "Retencao na Fonte",
    }
    dados["notas_fiscais"].append(nota)
    atualizar_lista_notas()
    e_num.delete(0, tk.END)
    e_val.delete(0, tk.END)


def remover_nota():
    sel = lista_notas.curselection()
    if sel:
        dados["notas_fiscais"].pop(sel[0])
        atualizar_lista_notas()


ttk.Button(aba_notas, text="Adicionar Nota", command=add_nota).grid(row=2, column=0, columnspan=2, pady=4)
ttk.Button(aba_notas, text="Remover Selecionada", command=remover_nota).grid(row=2, column=2, columnspan=2, pady=4)
atualizar_lista_notas()

# ========== ABA 4: FERIAS E RESCISAO ==========
aba_fr = ttk.Frame(notebook)
notebook.add(aba_fr, text="4. Ferias e Rescisao")

fr = dados.get("ferias_rescisao", {})
campos_fr = [
    ("Salario Base (R$):", "salario_base", "float"),
    ("Meses Trabalhados:", "meses_trabalhados", "int"),
    ("Dias Trabalhados no Mes:", "dias_trabalhados", "int"),
    ("FGTS Depositado (R$):", "fgts_depositado", "float"),
    ("Aviso Previo (dias):", "aviso_previo_dias", "int"),
]

vars_fr = {}
for i, (label, chave, tipo) in enumerate(campos_fr):
    ttk.Label(aba_fr, text=label).grid(row=i, column=0, sticky="e", padx=8, pady=6)
    var = tk.StringVar(value=str(fr.get(chave, "")))
    vars_fr[chave] = (var, tipo)
    ttk.Entry(aba_fr, textvariable=var, width=25).grid(row=i, column=1, sticky="w", padx=8, pady=6)

ttk.Label(aba_fr, text="Tipo de Desligamento:").grid(row=len(campos_fr), column=0, sticky="e", padx=8, pady=6)
var_tipo_deslig = tk.StringVar(value=fr.get("tipo_desligamento", "sem_justa_causa"))
combo_deslig = ttk.Combobox(
    aba_fr,
    textvariable=var_tipo_deslig,
    values=["sem_justa_causa", "pedido_demissao", "acordo", "justa_causa"],
    state="readonly",
    width=22,
)
combo_deslig.grid(row=len(campos_fr), column=1, sticky="w", padx=8, pady=6)

var_abono = tk.BooleanVar(value=bool(fr.get("abono_pecuniario", False)))
ttk.Checkbutton(aba_fr, text="Abono Pecuniario (vender 10 dias de ferias)", variable=var_abono).grid(
    row=len(campos_fr) + 1, column=1, sticky="w", padx=8, pady=6
)

# ========== BOTOES FINAIS ==========
def salvar_tudo():
    for chave, (var, tipo) in vars_empresa.items():
        valor = var.get().strip()
        dados["empresa"][chave] = converter_float(valor) if tipo == "float" else valor
    dados["empresa"]["simples_hibrido"] = bool(var_hibrido.get())

    for chave, (var, tipo) in vars_fr.items():
        valor = var.get().strip()
        if tipo == "float":
            dados["ferias_rescisao"][chave] = converter_float(valor)
        else:
            dados["ferias_rescisao"][chave] = int(valor or 0)
    dados["ferias_rescisao"]["tipo_desligamento"] = var_tipo_deslig.get()
    dados["ferias_rescisao"]["abono_pecuniario"] = bool(var_abono.get())

    salvar_dados(dados)
    messagebox.showinfo("Salvo", "Dados gravados em dados_sistema.json com sucesso!")


def gerar_relatorios():
    salvar_tudo()
    try:
        import relatorio
        import relatorio_xml

        relatorio.gerar_relatorio()
        relatorio_xml.main()
        messagebox.showinfo(
            "Concluido",
            "Relatorios gerados!\n\n- folha_pagamento.xlsx\n- documentos_acessorios/\n- xml_relatorios/\n- csv_planilhas/",
        )
    except Exception as ex:
        messagebox.showerror("Erro ao gerar", str(ex))


barra = ttk.Frame(root)
barra.pack(fill="x", padx=10, pady=8)
ttk.Button(barra, text="Salvar Dados (JSON)", command=salvar_tudo).pack(side="left", padx=6)
ttk.Button(barra, text="Gerar Todos os Relatorios e Documentos", command=gerar_relatorios).pack(side="left", padx=6)

root.mainloop()