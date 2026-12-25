import subprocess
import webbrowser
from pathlib import Path

XML_PURO = r'''<?xml version="1.0" encoding="UTF-8"?>
<manual_de_uso>
  <identificacao>
    <nome_sistema>Sistema de Folha de Pagamento, Contábil, Fiscal, Simples Nacional e Auditoria</nome_sistema>
    <versao>2.5</versao>
    <idioma>pt-BR</idioma>
    <data_atualizacao>18/12/2026</data_atualizacao>
    <publico_alvo>RH, Contabilidade, Departamento Fiscal e Gestores</publico_alvo>
    <finalidade>Automatizar cálculos trabalhistas, contábeis, fiscais, Simples Nacional (Anexos I, III e V, Fator R e Simples Híbrido), auditoria cruzada e geração de documentos acessórios.</finalidade>
  </identificacao>
  <instalacao>
    <requisito>Windows 10 ou 11 (64 bits)</requisito>
    <requisito>Não é necessário ter Python instalado para usar o executável</requisito>
    <requisito>Google Chrome, Edge ou Firefox para visualizar HTML/PDF</requisito>
    <passo numero="1">Descompacte SistemaFolhaSimples_para_teste.zip</passo>
    <passo numero="2">Mantenha SistemaFolhaSimples.exe e a pasta _internal juntos</passo>
    <passo numero="3">Dê duplo clique em SistemaFolhaSimples.exe</passo>
    <passo numero="4">Se o Windows exibir SmartScreen, clique em Mais informações e Executar assim mesmo</passo>
  </instalacao>
  <abas>
    <aba numero="1" nome="Empresa e Simples">
      <campo nome="Razao Social">Nome empresarial exibido nos relatórios.</campo>
      <campo nome="CNPJ">CNPJ da empresa.</campo>
      <campo nome="Competencia">AAAA-MM (ex.: 2026-12). Define o nome dos arquivos.</campo>
      <campo nome="Atividade">comercio, industria ou servicos (define o Anexo do Simples).</campo>
      <campo nome="RBT12">Receita Bruta dos últimos 12 meses.</campo>
      <campo nome="Faturamento do Mes">Receita bruta do mês.</campo>
      <campo nome="FS12">Folha de pagamento dos últimos 12 meses (obrigatória no PGDAS-D).</campo>
      <campo nome="Simples Hibrido">Marcar apenas se recolher CBS e IBS por fora do DAS.</campo>
    </aba>
    <aba numero="2" nome="Funcionarios">
      <campo nome="Nome">Nome completo.</campo>
      <campo nome="CPF">Máscara automática 000.000.000-00.</campo>
      <campo nome="Salario Base">Salário mensal contratual.</campo>
      <campo nome="Dependentes">Dedução de R$ 189,59 por dependente no IRRF.</campo>
      <campo nome="Horas Extras">Valor em reais a acrescentar no bruto.</campo>
      <campo nome="Faltas">Valor em reais a descontar.</campo>
    </aba>
    <aba numero="3" nome="Notas Fiscais">
      <campo nome="Numero">Número da nota fiscal.</campo>
      <campo nome="Valor">Valor total da nota.</campo>
      <campo nome="Tipo">Geral, Orgao Publico, Substituicao Tributaria ou Retencao na Fonte.</campo>
    </aba>
    <aba numero="4" nome="Ferias e Rescisao">
      <campo nome="Salario Base">Salário de referência.</campo>
      <campo nome="Meses Trabalhados">Fração >= 15 dias conta como mês inteiro.</campo>
      <campo nome="Dias Trabalhados">Dias no mês da rescisão.</campo>
      <campo nome="FGTS Depositado">Saldo para multa rescisória.</campo>
      <campo nome="Aviso Previo">Dias de aviso indenizado.</campo>
      <campo nome="Tipo de Desligamento">sem_justa_causa, pedido_demissao, acordo ou justa_causa.</campo>
      <campo nome="Abono Pecuniario">Venda de 10 dias de férias.</campo>
    </aba>
  </abas>
  <saidas>
    <arquivo>folha_pagamento.xlsx (6 abas)</arquivo>
    <pasta>documentos_acessorios/ (holerites, ferias, TRCT, guia DAS, INSS/FGTS, auditoria)</pasta>
    <pasta>xml_relatorios/ (XML e HTML de conferência)</pasta>
    <pasta>csv_planilhas/ (CSV com ; e UTF-8)</pasta>
  </saidas>
  <legislacao>
    <inss teto="8475.55">7,5% até 1621,00; 9% até 2902,84; 12% até 4354,27; 14% até 8475,55</inss>
    <irrf isencao="5000.00">Redução 978,62 - (0,133145 * bruto) até 7350,00; acima tabela progressiva</irrf>
    <fgts aliquota="8%">Depósito pelo empregador</fgts>
    <simples fator_r="28%">Anexos I, III e V; alíquota efetiva = (RBT12 * nominal - dedução) / RBT12</simples>
    <simples_hibrido> CBS 10,5% + IBS 0,1% por fora do DAS</simples_hibrido>
  </legislacao>
</manual_de_uso>
'''

XHTML = r'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" lang="pt-BR">
<head>
  <meta http-equiv="Content-Type" content="application/xhtml+xml; charset=UTF-8" />
  <title>Manual do Sistema de Folha, Contábil, Fiscal e Simples Nacional</title>
  <style type="text/css">
    * { box-sizing: border-box; }
    body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #f1f5f9; color: #1e293b; line-height: 1.55; }
    .layout { display: flex; max-width: 1200px; margin: 24px auto; gap: 24px; padding: 0 16px; }
    .sidebar { width: 260px; flex-shrink: 0; background: #ffffff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 18px; height: fit-content; position: sticky; top: 20px; }
    .sidebar h3 { margin: 0 0 12px 0; font-size: 15px; color: #1e3a5f; border-bottom: 2px solid #e2e8f0; padding-bottom: 6px; }
    .sidebar ul { list-style: none; padding: 0; margin: 0; }
    .sidebar li { margin-bottom: 8px; }
    .sidebar a { color: #1d4ed8; text-decoration: none; font-size: 13.5px; font-weight: 600; }
    .sidebar a:hover { text-decoration: underline; }
    .content { flex: 1; background: #ffffff; border-radius: 10px; border: 1px solid #cbd5e1; box-shadow: 0 4px 16px rgba(0,0,0,0.06); overflow: hidden; }
    .banner { background: linear-gradient(135deg, #1e3a5f 0%, #2f5496 100%); color: #ffffff; padding: 32px 36px; }
    .banner h1 { margin: 0 0 8px 0; font-size: 24px; }
    .banner p { margin: 4px 0; font-size: 14px; opacity: 0.95; }
    .badges { margin-top: 12px; }
    .badge { display: inline-block; background: rgba(255,255,255,0.18); padding: 4px 10px; border-radius: 5px; font-size: 12px; margin-right: 8px; font-weight: 600; }
    .secao { padding: 22px 30px; border-bottom: 1px solid #e2e8f0; }
    .secao:last-child { border-bottom: none; }
    .secao h2 { margin: 0 0 12px 0; font-size: 18px; color: #1e3a5f; border-left: 4px solid #2f5496; padding-left: 10px; }
    .secao h3 { margin: 18px 0 8px 0; font-size: 15px; color: #334155; }
    .passo { position: relative; padding: 10px 14px 10px 44px; margin-bottom: 8px; background: #f8fafc; border-left: 4px solid #2f5496; border-radius: 0 6px 6px 0; font-size: 13.5px; }
    .passo .num { position: absolute; left: 10px; top: 10px; width: 24px; height: 24px; background: #2f5496; color: #fff; border-radius: 50%; text-align: center; line-height: 24px; font-weight: 700; font-size: 12px; }
    table { width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13.5px; }
    th { background: #1e3a5f; color: #fff; text-align: left; padding: 9px 10px; }
    td { border: 1px solid #cbd5e1; padding: 8px 10px; vertical-align: top; }
    tr:nth-child(even) td { background: #f8fafc; }
    .destaque { background: #eff6ff; border-left: 4px solid #1d4ed8; padding: 12px 14px; border-radius: 0 6px 6px 0; margin: 12px 0; font-size: 13.5px; }
    .ok { background: #f0fdf4; border-left: 4px solid #166534; padding: 10px 14px; border-radius: 0 6px 6px 0; margin: 10px 0; font-size: 13.5px; }
    .alerta { background: #fef2f2; border-left: 4px solid #b91c1c; padding: 10px 14px; border-radius: 0 6px 6px 0; margin: 10px 0; font-size: 13.5px; }
    .aviso { background: #fefce8; border-left: 4px solid #ca8a04; padding: 10px 14px; border-radius: 0 6px 6px 0; margin: 10px 0; font-size: 13.5px; }
    .botoes { padding: 16px 30px; background: #f8fafc; text-align: right; }
    button { background: #2f5496; color: #fff; border: none; padding: 10px 18px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }
    button:hover { background: #1e3a5f; }
    .rodape { text-align: center; padding: 16px; font-size: 12px; color: #64748b; }
    @media print {
      body { background: #fff; }
      .layout { display: block; max-width: 100%; margin: 0; padding: 0; }
      .sidebar, .botoes { display: none; }
      .content { border: none; box-shadow: none; }
      .secao { page-break-inside: avoid; }
    }
  </style>
</head>
<body>
<div class="layout">
  <div class="sidebar">
    <h3>Índice do Manual</h3>
    <ul>
      <li><a href="#s1">1. Visão Geral e Módulos</a></li>
      <li><a href="#s2">2. Requisitos e Instalação</a></li>
      <li><a href="#s3">3. Estrutura de Arquivos</a></li>
      <li><a href="#s4">4. Guia Rápido de Operação</a></li>
      <li><a href="#s5">5. Detalhamento das Abas</a></li>
      <li><a href="#s6">6. Documentos e Relatórios</a></li>
      <li><a href="#s7">7. Regras e Simples Nacional</a></li>
      <li><a href="#s8">8. Auditoria Cruzada</a></li>
      <li><a href="#s9">9. Rotina Mensal e Backup</a></li>
      <li><a href="#s10">10. Problemas e Glossário</a></li>
    </ul>
  </div>
  <div class="content">
    <div class="banner">
      <h1>Sistema de Folha de Pagamento, Contábil, Fiscal, Simples Nacional e Auditoria</h1>
      <p>Manual Oficial do Usuário e Guia de Conferência dos Documentos Acessórios</p>
      <div class="badges">
        <span class="badge">Versão 2.5</span>
        <span class="badge">Português (Brasil)</span>
        <span class="badge">Atualizado em 18/12/2026</span>
        <span class="badge">Público: RH, Contabilidade, Fiscal e Gestores</span>
      </div>
    </div>

    <div class="secao" id="s1">
      <h2>1. Visão Geral e Módulos</h2>
      <p>O sistema automatiza o fechamento mensal da folha, gera lançamentos contábeis, aplica regras fiscais, calcula o Simples Nacional (Anexos I, III e V, Fator R e Simples Híbrido) e realiza auditoria cruzada entre PGDAS-D, notas fiscais e FS12. Os dados ficam em <strong>dados_sistema.json</strong> e podem ser exportados em Excel, XML, HTML e CSV.</p>
      <table>
        <tr><th>Módulo</th><th>Função Principal</th></tr>
        <tr><td>RH / Folha</td><td>INSS progressivo, IRRF 2026, FGTS 8%, horas extras 50%, faltas, 13º salário, férias + 1/3 e rescisão trabalhista (4 tipos de desligamento).</td></tr>
        <tr><td>Contábil</td><td>Lançamentos de débito e crédito e apuração de balancete.</td></tr>
        <tr><td>Fiscal</td><td>CFOP, segregação de receitas (ST, Retenção na Fonte e Órgão Público) e classificação de notas.</td></tr>
        <tr><td>Simples Nacional</td><td>Anexos I, III e V, Fator R (28%), alíquota efetiva, rateio CBS/IBS e Simples Híbrido.</td></tr>
        <tr><td>Auditoria Cruzada</td><td>Confronto entre Receita PGDAS, Soma das Notas Fiscais, FS12 do RH e Rateio do DAS.</td></tr>
      </table>
    </div>

    <div class="secao" id="s2">
      <h2>2. Requisitos e Instalação</h2>
      <div class="passo"><span class="num">1</span>Descompacte o arquivo <strong>SistemaFolhaSimples_para_teste.zip</strong> em uma pasta de sua preferência.</div>
      <div class="passo"><span class="num">2</span>Mantenha <strong>SistemaFolhaSimples.exe</strong> e a pasta <strong>_internal</strong> sempre juntos. Não apague nem mova a _internal.</div>
      <div class="passo"><span class="num">3</span>Dê duplo clique em <strong>SistemaFolhaSimples.exe</strong>. Não é necessário ter Python, Excel ou internet instalados para calcular.</div>
      <div class="passo"><span class="num">4</span>Se o Windows exibir o aviso azul do SmartScreen, clique em <strong>Mais informações</strong> e depois em <strong>Executar assim mesmo</strong>.</div>
      <div class="passo"><span class="num">5</span>Para visualizar relatórios e salvar em PDF, utilize Google Chrome, Microsoft Edge ou Firefox.</div>
      <div class="aviso">O programa foi compilado com PyInstaller. Executáveis sem assinatura comercial podem gerar alerta preventivo no Windows; isso não significa vírus.</div>
    </div>

    <div class="secao" id="s3">
      <h2>3. Estrutura de Arquivos</h2>
      <table>
        <tr><th>Arquivo / Pasta</th><th>Conteúdo</th></tr>
        <tr><td>SistemaFolhaSimples.exe</td><td>Programa principal com a máscara gráfica de 4 abas.</td></tr>
        <tr><td>_internal/</td><td>Tabelas de impostos (inss_2026.toml, irrf_2026.toml, simples_2026.toml) e bibliotecas internas.</td></tr>
        <tr><td>dados_sistema.json</td><td>Base local com empresa, funcionários, notas fiscais e parâmetros de férias/rescisão.</td></tr>
        <tr><td>folha_pagamento.xlsx</td><td>Excel gerado com 6 abas: Holerite, Simples Nacional, Lançamentos Contábeis, Férias e Rescisão, Fiscal e Auditoria.</td></tr>
        <tr><td>documentos_acessorios/</td><td>Holerites, recibo de férias, TRCT, guia DAS, resumo INSS/FGTS, espelho de auditoria e índice HTML.</td></tr>
        <tr><td>xml_relatorios/</td><td>XMLs puros e HTMLs visuais de conferência (indice_de_conferencia.html).</td></tr>
        <tr><td>csv_planilhas/</td><td>CSVs com separador ponto e vírgula e UTF-8 para Excel ou Google Planilhas.</td></tr>
      </table>
    </div>

    <div class="secao" id="s4">
      <h2>4. Guia Rápido de Operação</h2>
      <div class="passo"><span class="num">1</span>Abra o SistemaFolhaSimples.exe.</div>
      <div class="passo"><span class="num">2</span>Aba 1 (Empresa e Simples): preencha Razão Social, CNPJ, Competência (AAAA-MM), Atividade, RBT12, Faturamento do Mês e FS12. Marque Simples Híbrido se for o caso.</div>
      <div class="passo"><span class="num">3</span>Aba 2 (Funcionários): cadastre nome, CPF, salário base, dependentes, horas extras e faltas. Para cadastro em massa use Criar CSV Modelo e depois Importar CSV.</div>
      <div class="passo"><span class="num">4</span>Aba 3 (Notas Fiscais): lance número, valor e tipo (Geral, Órgão Público, ST ou Retenção na Fonte).</div>
      <div class="passo"><span class="num">5</span>Aba 4 (Férias e Rescisão): ajuste salário base, meses trabalhados, dias trabalhados, FGTS depositado, aviso prévio, tipo de desligamento e abono pecuniário.</div>
      <div class="passo"><span class="num">6</span>Clique em <strong>Salvar Dados (JSON)</strong>.</div>
      <div class="passo"><span class="num">7</span>Clique em <strong>Gerar Todos os Relatórios e Documentos</strong>.</div>
      <div class="passo"><span class="num">8</span>Abra <strong>documentos_acessorios\indice_documentos_AAAA-MM.html</strong> no Chrome para visualizar e clicar em Imprimir / Salvar PDF.</div>
    </div>

    <div class="secao" id="s5">
      <h2>5. Detalhamento das Abas da Máscara</h2>
      <h3>Aba 1 — Empresa e Simples</h3>
      <table>
        <tr><th>Campo</th><th>Explicação</th></tr>
        <tr><td>Razão Social</td><td>Nome empresarial exibido nos relatórios e holerites.</td></tr>
        <tr><td>CNPJ</td><td>Número do CNPJ da empresa.</td></tr>
        <tr><td>Competência (AAAA-MM)</td><td>Mês e ano de apuração (ex.: 2026-12); define os nomes dos arquivos.</td></tr>
        <tr><td>Atividade</td><td>Digite comercio, industria ou servicos; define o Anexo do Simples.</td></tr>
        <tr><td>RBT12 (R$)</td><td>Receita Bruta dos últimos 12 meses.</td></tr>
        <tr><td>Faturamento do Mês (R$)</td><td>Receita bruta do mês atual.</td></tr>
        <tr><td>FS12 (R$)</td><td>Folha de pagamento dos últimos 12 meses (salários, pró-labore, 13º, férias, CPP e FGTS). Obrigatória no PGDAS-D.</td></tr>
        <tr><td>Simples Híbrido</td><td>Marque somente se a empresa recolhe CBS e IBS por fora do DAS.</td></tr>
      </table>
      <h3>Aba 2 — Funcionários</h3>
      <p>Nome, CPF (máscara automática 000.000.000-00), Salário Base, Dependentes (dedução de R$ 189,59 cada no IRRF), Horas Extras e Faltas. O arquivo CSV modelo usa separador ponto e vírgula e colunas: <code>nome;cpf;salario;dependentes;horas_extras;faltas</code>.</p>
      <h3>Aba 3 — Notas Fiscais</h3>
      <p>Número, Valor e Tipo (Geral, Órgão Público, Substituição Tributária ou Retenção na Fonte). Notas de Órgão Público são segregadas; notas com ST/Retenção não entram na base do DAS na parte já tributada.</p>
      <h3>Aba 4 — Férias e Rescisão</h3>
      <p>Salário Base, Meses Trabalhados (fração ≥ 15 dias conta como mês inteiro), Dias Trabalhados no Mês, FGTS Depositado, Aviso Prévio (dias), Tipo de Desligamento (sem_justa_causa, pedido_demissao, acordo ou justa_causa) e Abono Pecuniário (10 dias).</p>
    </div>

    <div class="secao" id="s6">
      <h2>6. Documentos Acessórios e Relatórios Gerados</h2>
      <div class="ok"><strong>Holerite individual (holerite_AAAA-MM_N_Nome.html):</strong> salário base, horas extras, faltas, INSS, IRRF, FGTS, líquido e bases de cálculo.</div>
      <div class="ok"><strong>Recibo de Férias (recibo_ferias_AAAA-MM.html):</strong> férias + 1/3, abono (se marcado), INSS, IRRF e líquido.</div>
      <div class="ok"><strong>Termo de Rescisão (termo_rescisao_AAAA-MM.html):</strong> TRCT com saldo de salário, férias proporcionais, 13º proporcional, aviso prévio, multa FGTS, INSS, IRRF e totais.</div>
      <div class="ok"><strong>Guia DAS (guia_das_simples_AAAA-MM.html):</strong> RBT12, FS12, Anexo, Fator R, alíquota efetiva, DAS, rateio por tributo e Simples Híbrido.</div>
      <div class="ok"><strong>Resumo INSS/FGTS (resumo_guias_inss_fgts_AAAA-MM.html):</strong> totalizadores para DCTFWeb/GFIP, FGTS Digital e líquido a pagar.</div>
      <div class="ok"><strong>Espelho de Auditoria (espelho_auditoria_AAAA-MM.html):</strong> alertas de divergência ou confirmação de regularidade.</div>
      <div class="ok"><strong>Índice (indice_documentos_AAAA-MM.html):</strong> links amigáveis para todos os documentos acima.</div>
    </div>

    <div class="secao" id="s7">
      <h2>7. Regras Trabalhistas e Simples Nacional (2026/2027)</h2>
      <table>
        <tr><th>Item</th><th>Parâmetro / Fórmula</th></tr>
        <tr><td>INSS 2026</td><td>Teto R$ 8.475,55. Faixas: 7,5% até R$ 1.621,00; 9% até R$ 2.902,84; 12% até R$ 4.354,27; 14% até R$ 8.475,55.</td></tr>
        <tr><td>IRRF 2026</td><td>Isenção até R$ 5.000,00. Entre R$ 5.000,01 e R$ 7.350,00: redução de 978,62 − (0,133145 × salário bruto). Acima: tabela progressiva (até 27,5%). Dependente: R$ 189,59.</td></tr>
        <tr><td>FGTS</td><td>8% sobre o salário bruto, pago pelo empregador (não descontado do empregado).</td></tr>
        <tr><td>Férias</td><td>(Salário base ÷ 12) × meses + 1/3 constitucional. Abono: venda de 10 dias com 1/3.</td></tr>
        <tr><td>Rescisão</td><td>Sem justa causa: saldo, férias + 1/3, 13º proporcional, aviso prévio e multa 40% FGTS. Pedido demissão: sem aviso e sem multa. Acordo: multa 20% e aviso pela metade. Justa causa: saldo e férias vencidas.</td></tr>
        <tr><td>Simples Nacional</td><td>Anexos I (comércio/indústria), III (serviços Fator R ≥ 28%) e V (serviços Fator R &lt; 28%). Alíquota efetiva = (RBT12 × nominal − dedução) ÷ RBT12.</td></tr>
        <tr><td>FS12 e Fator R</td><td>FS12 = folha dos últimos 12 meses; obrigatória no PGDAS-D desde 2026-11. Fator R = FS12 ÷ RBT12.</td></tr>
        <tr><td>Simples Híbrido</td><td>CBS 10,5% e IBS 0,1% por fora do DAS (fase de teste 2027-2028).</td></tr>
      </table>
    </div>

    <div class="secao" id="s8">
      <h2>8. Auditoria Cruzada</h2>
      <div class="passo"><span class="num">1</span>Receita PGDAS x Soma das Notas Fiscais.</div>
      <div class="passo"><span class="num">2</span>FS12 informado na Aba 1 x FS12 calculado pelo RH.</div>
      <div class="passo"><span class="num">3</span>Soma do rateio por tributo x valor total do DAS.</div>
      <div class="passo"><span class="num">4</span>Receitas de Órgão Público x segregação no PGDAS-D.</div>
      <div class="ok"><strong>Regular:</strong> nenhuma divergência acima de R$ 1,00.</div>
      <div class="alerta"><strong>Alerta:</strong> revise os dados antes de enviar ao RH ou ao governo.</div>
    </div>

    <div class="secao" id="s9">
      <h2>9. Rotina Mensal e Backup</h2>
      <div class="passo"><span class="num">1</span>Reunir salários, horas extras, faltas, notas fiscais, RBT12 e FS12.</div>
      <div class="passo"><span class="num">2</span>Atualizar as 4 abas no executável.</div>
      <div class="passo"><span class="num">3</span>Clicar em Salvar Dados (JSON) e Gerar Todos os Relatórios e Documentos.</div>
      <div class="passo"><span class="num">4</span>Conferir os HTMLs no Chrome e salvar em PDF o que precisar.</div>
      <div class="passo"><span class="num">5</span>Fazer backup mensal da pasta inteira (especialmente dados_sistema.json) em nuvem ou HD externo.</div>
    </div>

    <div class="secao" id="s10">
      <h2>10. Solução de Problemas e Glossário</h2>
      <div class="alerta"><strong>SmartScreen ao abrir o .exe:</strong> clique em Mais informações e depois Executar assim mesmo.</div>
      <div class="alerta"><strong>Programa não abre:</strong> mantenha o .exe e a pasta _internal juntos.</div>
      <div class="alerta"><strong>Erro JSONDecodeError:</strong> apague dados_sistema.json e abra novamente; o programa recria os dados modelo.</div>
      <div class="alerta"><strong>XML/CSV sem formatação ou acentos:</strong> abra os arquivos .html gerados; para CSV use Excel → Dados → De Texto/CSV com delimitador ; e UTF-8, ou importe no Google Planilhas.</div>
      <table>
        <tr><th>Termo</th><th>Definição</th></tr>
        <tr><td>INSS</td><td>Contribuição Previdenciária progressiva por faixa.</td></tr>
        <tr><td>IRRF</td><td>Imposto de Renda Retido na Fonte, calculado após INSS e dependentes.</td></tr>
        <tr><td>FGTS</td><td>Depósito mensal de 8% feito pelo empregador.</td></tr>
        <tr><td>DAS</td><td>Documento de Arrecadação do Simples Nacional.</td></tr>
        <tr><td>RBT12</td><td>Receita Bruta acumulada dos últimos 12 meses.</td></tr>
        <tr><td>FS12</td><td>Folha de Salários dos últimos 12 meses declarada no PGDAS-D.</td></tr>
        <tr><td>Fator R</td><td>FS12 ÷ RBT12; define Anexo III (≥28%) ou V (&lt;28%).</td></tr>
        <tr><td>Simples Híbrido</td><td>Permanece no Simples para IRPJ/CSLL/CPP, mas recolhe CBS e IBS por fora.</td></tr>
        <tr><td>TRCT</td><td>Termo de Rescisão do Contrato de Trabalho.</td></tr>
        <tr><td>CFOP</td><td>Código Fiscal de Operações e Prestações.</td></tr>
        <tr><td>Auditoria Cruzada</td><td>Conferência automática entre PGDAS-D, notas fiscais e FS12.</td></tr>
      </table>
      <div class="aviso">Os XMLs do sistema são de conferência interna. Para transmissão oficial (SEFAZ, eSocial, DCTFWeb, PGDAS-D), valide o layout nos schemas oficiais vigentes. O contador ou responsável legal deve conferir os resultados antes do envio.</div>
    </div>

    <div class="botoes">
      <button type="button" onclick="window.print()">Imprimir / Salvar em PDF</button>
    </div>
    <div class="rodape">Sistema de Folha, Contábil, Fiscal, Simples Nacional e Auditoria — Manual v2.5 — 2026</div>
  </div>
</div>
</body>
</html>
'''

def main():
    Path("manual_de_uso.xml").write_text(XML_PURO, encoding="utf-8")
    xhtml = Path("manual_de_uso.xhtml")
    xhtml.write_text(XHTML, encoding="utf-8")

    dist = Path("dist") / "SistemaFolhaSimples"
    if dist.exists():
        (dist / "manual_de_uso.xml").write_text(XML_PURO, encoding="utf-8")
        (dist / "manual_de_uso.xhtml").write_text(XHTML, encoding="utf-8")

    print("Gerados: manual_de_uso.xml (XML puro) e manual_de_uso.xhtml (XML visual para Chrome).")

    caminho = xhtml.resolve().as_uri()
    for chrome in [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]:
        if chrome.exists():
            subprocess.Popen([str(chrome), caminho])
            return
    webbrowser.open(caminho)

if __name__ == "__main__":
    main()