# Sistema de Folha de Pagamento, Contábil, Fiscal, Simples Nacional, Auditoria, Certificados e Pagamentos

Sistema desktop em Python (Tkinter) para cálculo de folha de pagamento, lançamentos contábeis, módulo fiscal, Simples Nacional (Anexos I, III e V, Fator R e Simples Híbrido), auditoria cruzada, certificados digitais A1 e geração de cobranças Pix/Boleto.

## Módulos

- **RH / Folha (`rh.py`):** INSS progressivo por faixa (teto R$ 8.475,55), IRRF 2026 (isenção até R$ 5.000,00), FGTS 8%, horas extras 50%, faltas, 13º salário, férias + 1/3 e rescisão trabalhista (4 tipos de desligamento).
- **Contábil (`contabil.py`):** lançamentos de débito/crédito e balancete.
- **Fiscal (`fiscal.py`):** CFOP, classificação de notas fiscais, segregação de receitas (ST, Retenção na Fonte, Órgão Público) e cruzamento IBS/CBS (Módulo 4).
- **Simples Nacional (`simples.py`):** Anexos I, III e V, Fator R (28%), alíquota efetiva, rateio CBS/IBS e Simples Híbrido (CBS 10,5% + IBS 0,1% por fora do DAS).
- **Auditoria Cruzada (`auditoria.py`):** confronto entre Receita PGDAS, Notas Fiscais, FS12 do RH e Rateio do DAS.
- **RH / eSocial / DCTFWeb (`rh_esocial_dctfweb.py`):** resumo S-1200/S-2299 e totalizadores para DCTFWeb com validação de `indCPRB`.
- **Certificados Digitais (`certificados.py`):** validação de certificados A1 (`.pfx`/`.p12`) e assinatura de XML com RSA-SHA256 via `cryptography`.
- **Pagamentos (`pagamentos.py`):** geração de Pix Copia e Cola (BR Code EMV com CRC16) e resumo de boleto em HTML/PDF.
- **Máscara Tkinter (`mascara_sistema.py`):** 4 abas (Empresa e Simples, Funcionários, Notas Fiscais, Férias e Rescisão), importação CSV e geração de relatórios.
- **Relatórios (`relatorio.py`, `relatorio_xml.py`, `gerar_tudo.py`):** geração em lote de Excel, XML, HTML e CSV.

## Saídas geradas na execução

- `folha_pagamento.xlsx` — Excel com 6 abas (Holerite, Simples Nacional, Lançamentos Contábeis, Férias e Rescisão, Fiscal e Auditoria).
- `documentos_acessorios/` — holerites individuais, recibo de férias, TRCT, guia DAS, resumo INSS/FGTS, espelho de auditoria e índice HTML pronto para PDF.
- `xml_relatorios/` — XMLs puros e HTMLs de conferência.
- `csv_planilhas/` — arquivos CSV com separador `;` e UTF-8.
- `pagamentos_gerados/` — cobranças Pix/Boleto em HTML e `cobrancas.csv`.

## Tecnologias

- Python 3.11+ (testado em Python 3.15)
- Tkinter, openpyxl, tomli, cryptography, PyInstaller
- XML, XHTML, HTML, CSS e CSV

## Estrutura do projeto

```text
tabelas/
  inss_2026.toml
  irrf_2026.toml
  simples_2026.toml
rh.py
simples.py
contabil.py
fiscal.py
auditoria.py
rh_esocial_dctfweb.py
certificados.py
pagamentos.py
relatorio.py
relatorio_xml.py
mascara_sistema.py
gerar_tudo.py
manual_de_uso.xml
requirements.txt
.gitignore
README.md
