from dataclasses import dataclass
from rh import calcular_inss, calcular_irrf, calcular_fgts

@dataclass
class Lancamento:
    data: str
    historico: str
    debito: str
    credito: str
    valor: float

def gerar_lancamentos(funcionarios, competencia):
    lancs = []
    for f in funcionarios:
        bruto = f["salario"] + f.get("horas_extras", 0) - f.get("faltas", 0)
        inss = calcular_inss(bruto)
        irrf = calcular_irrf(bruto, inss, f.get("dependentes", 0))
        fgts = calcular_fgts(bruto)

        # 1. Salario bruto (despesa) -> Salarios a pagar
        lancs.append(Lancamento(
            data=competencia,
            historico=f"Salario bruto {f['nome']}",
            debito="4.1.01.001",
            credito="2.1.02.001",
            valor=bruto
        ))
        # 2. Retencao INSS (empregado) -> INSS a recolher
        lancs.append(Lancamento(
            data=competencia,
            historico=f"INSS empregado {f['nome']}",
            debito="2.1.02.001",
            credito="2.1.03.001",
            valor=inss
        ))
        # 3. Retencao IRRF -> IRRF a recolher
        if irrf > 0:
            lancs.append(Lancamento(
                data=competencia,
                historico=f"IRRF {f['nome']}",
                debito="2.1.02.001",
                credito="2.1.05.001",
                valor=irrf
            ))
        # 4. FGTS (despesa da empresa) -> FGTS a recolher
        lancs.append(Lancamento(
            data=competencia,
            historico=f"FGTS {f['nome']}",
            debito="4.1.02.001",
            credito="2.1.04.001",
            valor=fgts
        ))
    return lancs

def balancete(lancamentos):
    saldos = {}
    for l in lancamentos:
        saldos[l.debito] = saldos.get(l.debito, 0) + l.valor
        saldos[l.credito] = saldos.get(l.credito, 0) - l.valor
    return saldos
