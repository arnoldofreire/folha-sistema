import csv
import html
from datetime import datetime
from pathlib import Path

PASTA_PAGAMENTOS = Path("pagamentos_gerados")


def crc16_ccitt(payload: str) -> str:
    crc = 0xFFFF
    for byte in payload.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def _campo(tag: str, valor: str) -> str:
    return f"{tag}{len(valor):02d}{valor}"


def gerar_pix_brcode(chave_pix, nome_recebedor, cidade, valor, txid="***"):
    nome = nome_recebedor.upper()[:25]
    cidade = cidade.upper()[:15]
    valor_str = f"{valor:.2f}"
    merchant = _campo("00", "br.gov.bcb.pix") + _campo("01", chave_pix)
    adicional = _campo("05", txid[:25] or "***")
    payload = (
        _campo("00", "01")
        + _campo("26", merchant)
        + _campo("52", "0000")
        + _campo("53", "986")
        + _campo("54", valor_str)
        + _campo("58", "BR")
        + _campo("59", nome)
        + _campo("60", cidade)
        + _campo("62", adicional)
        + "6304"
    )
    return payload + crc16_ccitt(payload)


def gerar_pagamento_html(cliente, valor, vencimento, pix_copia_cola, linha_digitavel, txid):
    PASTA_PAGAMENTOS.mkdir(exist_ok=True)
    nome_limpo = "".join(c for c in cliente if c.isalnum() or c in " _-").strip().replace(" ", "_") or "cliente"
    arquivo = PASTA_PAGAMENTOS / f"cobranca_{txid}_{nome_limpo}.html"
    arquivo.write_text(f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8"><title>Cobranca - {html.escape(cliente)}</title>
<style>
body {{ font-family: Arial, sans-serif; padding: 20px; background: #f4f6f9; }}
.box {{ max-width: 720px; margin: auto; background: #fff; border: 1px solid #333; padding: 24px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 12px; }}
th, td {{ border: 1px solid #999; padding: 8px; text-align: left; }}
th {{ background: #1e3a5f; color: #fff; }}
.pix {{ background: #f0fdf4; border: 1px dashed #166534; padding: 10px; word-break: break-all; font-family: monospace; }}
@media print {{ .no-print {{ display: none; }} body {{ background: #fff; }} }}
</style></head><body>
<div class="box">
  <h2>RESUMO DE COBRANCA — PIX E BOLETO</h2>
  <p><strong>Cliente/Pagador:</strong> {html.escape(cliente)}</p>
  <p><strong>Vencimento:</strong> {html.escape(str(vencimento))}</p>
  <table>
    <tr><th>Item</th><th>Valor / Identificacao</th></tr>
    <tr><td>Valor</td><td>R$ {valor:.2f}</td></tr>
    <tr><td>TXID</td><td>{html.escape(txid)}</td></tr>
    <tr><td>Linha Digitavel (Boleto)</td><td>{html.escape(linha_digitavel)}</td></tr>
  </table>
  <h3>Pix Copia e Cola (BR Code EMV)</h3>
  <div class="pix">{html.escape(pix_copia_cola)}</div>
  <button class="no-print" onclick="window.print()" style="background:#2f5496;color:#fff;border:none;padding:10px 18px;border-radius:6px;font-weight:600;cursor:pointer;margin-top:12px;">Imprimir / Salvar PDF</button>
</div></body></html>""", encoding="utf-8")
    return arquivo


def emitir_cobranca(cliente, valor, vencimento, chave_pix="pix@empresa.com.br",
                    nome_recebedor="MINHA EMPRESA LTDA", cidade="MANAUS",
                    linha_digitavel="34191.79001 01043.510047 91020.150008 1 00000000015000"):
    PASTA_PAGAMENTOS.mkdir(exist_ok=True)
    txid = datetime.now().strftime("%Y%m%d%H%M%S")
    brcode = gerar_pix_brcode(chave_pix, nome_recebedor, cidade, valor, txid)
    html_path = gerar_pagamento_html(cliente, valor, vencimento, brcode, linha_digitavel, txid)

    csv_path = PASTA_PAGAMENTOS / "cobrancas.csv"
    novo = not csv_path.exists()
    with open(csv_path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        if novo:
            w.writerow(["TXID", "Cliente", "Valor", "Vencimento", "Pix_Copia_Cola", "Linha_Digitavel"])
        w.writerow([txid, cliente, f"{valor:.2f}", vencimento, brcode, linha_digitavel])

    return {"txid": txid, "pix": brcode, "html": str(html_path), "csv": str(csv_path)}