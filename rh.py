import sys
import tomli
from pathlib import Path

BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / "tabelas"


def carregar(nome):
    with open(BASE / nome, "rb") as f:
        raw = f.read()
    return tomli.loads(raw.decode("utf-8-sig"))


def calcular_inss(salario_bruto):
    cfg = carregar("inss_2026.toml")
    base = min(salario_bruto, cfg["teto"])
    contrib = 0.0
    anterior = 0.0
    for faixa in cfg["faixas"]:
        if base > anterior:
            contrib += (min(base, faixa["limite"]) - anterior) * faixa["aliquota"]
            anterior = faixa["limite"]
        else:
            break
    return round(contrib, 2)


def calcular_irrf(salario_bruto, inss, dependentes=0):
    cfg = carregar("irrf_2026.toml")
    base = salario_bruto - inss - dependentes * cfg["deducao_dependente"]
    imposto = 0.0
    for faixa in cfg["faixas"]:
        if base <= faixa["limite"]:
            imposto = max(0.0, base * faixa["aliquota"] - faixa["deducao"])
            break
    if salario_bruto <= cfg["isencao_mensal"]:
        return 0.0
    if salario_bruto <= cfg["limite_reducao"]:
        reducao = cfg["reducao_base"] - cfg["reducao_coef"] * salario_bruto
        imposto = max(0.0, imposto - reducao)
    return round(imposto, 2)


def calcular_fgts(salario_bruto):
    return round(salario_bruto * 0.08, 2)


def calcular_hora_extra(salario_base, horas, jornada=220):
    return round((salario_base / jornada) * 1.5 * horas, 2)


def calcular_falta(salario_base, dias, dias_mes=30):
    return round((salario_base / dias_mes) * dias, 2)


def calcular_decimo_terceiro(salario_base, meses, media_he=0.0):
    base = salario_base + media_he
    bruto = round((base / 12) * meses, 2)
    inss = calcular_inss(bruto)
    irrf = calcular_irrf(bruto, inss, 0)
    return {
        "salario_base": salario_base,
        "media_horas_extras": media_he,
        "meses": meses,
        "bruto": bruto,
        "inss": inss,
        "irrf": irrf,
        "liquido": round(bruto - inss - irrf, 2),
        "fgts": calcular_fgts(bruto),
    }


def calcular_ferias(salario_base, meses_trabalhados, abono_pecuniario=False, dias_gozados=30):
    ferias = round((salario_base / 12) * meses_trabalhados, 2)
    terco = round(ferias / 3, 2)
    abono = 0.0
    if abono_pecuniario:
        abono = round((ferias / 30) * 10 + (ferias / 90) * 10, 2)
    bruto = round(ferias + terco + abono, 2)
    inss = calcular_inss(ferias + terco)
    irrf = calcular_irrf(ferias + terco, inss, 0)
    return {
        "salario_base": salario_base,
        "meses_trabalhados": meses_trabalhados,
        "dias_gozados": dias_gozados,
        "ferias": ferias,
        "terco": terco,
        "abono": abono,
        "bruto": bruto,
        "inss": inss,
        "irrf": irrf,
        "liquido": round(bruto - inss - irrf, 2),
    }


def calcular_rescisao(
    salario_base,
    dias_trabalhados,
    meses_proporcionais,
    tipo_desligamento,
    fgts_depositado=0.0,
    aviso_previo_dias=0,
    ferias_vencidas=0.0,
    ferias_vencidas_terco=0.0,
    adiantamento_13=False,
):
    saldo_salario = round((salario_base / 30) * dias_trabalhados, 2)
    ferias_prop = 0.0
    terco_prop = 0.0
    decimo_prop = 0.0
    if tipo_desligamento != "justa_causa":
        ferias_prop = round((salario_base / 12) * meses_proporcionais, 2)
        terco_prop = round(ferias_prop / 3, 2)
        decimo_prop = round((salario_base / 12) * meses_proporcionais, 2)

    fv = round(ferias_vencidas, 2)
    fvt = round(ferias_vencidas_terco if ferias_vencidas_terco else ferias_vencidas / 3, 2)

    aviso = 0.0
    if tipo_desligamento in ("sem_justa_causa", "acordo") and aviso_previo_dias > 0:
        aviso = round((salario_base / 30) * aviso_previo_dias, 2)
        if tipo_desligamento == "acordo":
            aviso = round(aviso / 2, 2)

    multa_fgts = 0.0
    if tipo_desligamento == "sem_justa_causa":
        multa_fgts = round(fgts_depositado * 0.40, 2)
    elif tipo_desligamento == "acordo":
        multa_fgts = round(fgts_depositado * 0.20, 2)

    total_bruto = round(
        saldo_salario + ferias_prop + terco_prop + fv + fvt + decimo_prop + aviso + multa_fgts,
        2,
    )
    inss = calcular_inss(saldo_salario + decimo_prop)
    irrf = calcular_irrf(saldo_salario + decimo_prop, inss, 0)
    if adiantamento_13:
        irrf = 0.0

    return {
        "tipo_desligamento": tipo_desligamento,
        "saldo_salario": saldo_salario,
        "ferias_proporcionais": ferias_prop,
        "terco_ferias_proporcionais": terco_prop,
        "ferias_vencidas": fv,
        "terco_ferias_vencidas": fvt,
        "decimo_proporcional": decimo_prop,
        "aviso_previo": aviso,
        "multa_fgts": multa_fgts,
        "inss": inss,
        "irrf": irrf,
        "total_bruto": total_bruto,
        "total_liquido": round(total_bruto - inss - irrf, 2),
    }


def acumular_fs12(historico_mensal, ano_apuracao, mes_apuracao):
    fim_ano, fim_mes = (ano_apuracao, mes_apuracao - 1) if mes_apuracao > 1 else (ano_apuracao - 1, 12)
    total = 0.0
    ano, mes = fim_ano, fim_mes
    for _ in range(12):
        dados = historico_mensal.get(f"{ano:04d}-{mes:02d}", {})
        total += (
            dados.get("salarios", 0)
            + dados.get("pro_labore", 0)
            + dados.get("decimo_terceiro", 0)
            + dados.get("ferias", 0)
            + dados.get("cpp", 0)
            + dados.get("fgts", 0)
        )
        mes -= 1
        if mes == 0:
            mes = 12
            ano -= 1
    return round(total, 2)