from rh import calcular_inss, calcular_irrf, calcular_fgts
from simples import calcular_das

def main():
    print("=== MODULO RH ===")
    funcionarios = [
        {"nome": "Joao Silva", "salario": 5000.00, "dependentes": 1, "horas_extras": 0, "faltas": 0},
        {"nome": "Maria Souza", "salario": 3000.00, "dependentes": 0, "horas_extras": 400.00, "faltas": 0},
    ]

    for f in funcionarios:
        bruto = f["salario"] + f["horas_extras"] - f["faltas"]
        inss = calcular_inss(bruto)
        irrf = calcular_irrf(bruto, inss, f["dependentes"])
        fgts = calcular_fgts(bruto)
        liquido = bruto - inss - irrf
        print(f"{f['nome']}: Bruto R$ {bruto:.2f} | INSS R$ {inss:.2f} | IRRF R$ {irrf:.2f} | FGTS R$ {fgts:.2f} | Liquido R$ {liquido:.2f}")

    print("\n=== SIMPLES NACIONAL ===")
    resultado = calcular_das(rbt12=300000, faturamento_mes=25000, atividade="servicos", folha_12m=90000)
    print(resultado)

if __name__ == "__main__":
    main()
