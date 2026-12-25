import base64
import shutil
import subprocess
import webbrowser
from pathlib import Path

CSS = r"""
* { display: block; box-sizing: border-box; }
manual_de_uso { max-width: 1050px; margin: 28px auto; background: #f8fafc; font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; line-height: 1.55; border-radius: 12px; overflow: hidden; box-shadow: 0 6px 24px rgba(0,0,0,0.12); }
capa { background: linear-gradient(135deg, #1e3a5f 0%, #2f5496 100%); color: #ffffff; padding: 36px 40px; }
capa titulo { font-size: 26px; font-weight: 700; margin-bottom: 8px; }
capa subtitulo { font-size: 15px; opacity: 0.92; margin-bottom: 16px; }
capa meta { display: inline-block; background: rgba(255,255,255,0.16); padding: 6px 12px; border-radius: 6px; font-size: 13px; margin-right: 10px; }
sumario { background: #eff6ff; border-bottom: 1px solid #bfdbfe; padding: 16px 40px; }
sumario item { display: inline-block; background: #ffffff; border: 1px solid #93c5fd; color: #1d4ed8; padding: 4px 10px; border-radius: 5px; margin: 4px 6px 4px 0; font-size: 12.5px; font-weight: 600; }
sumario item::before { content: attr(numero) ". "; }
secao { background: #ffffff; margin: 20px 28px; padding: 22px 26px; border-radius: 10px; border: 1px solid #e2e8f0; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
secao > titulo { font-size: 19px; font-weight: 700; color: #1e3a5f; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 14px; }
secao > titulo::before { content: attr(numero) ". "; color: #2f5496; }
descricao { font-size: 14px; color: #334155; margin-bottom: 12px; }
passo { position: relative; padding: 10px 14px 10px 44px; margin-bottom: 10px; background: #f8fafc; border-left: 4px solid #2f5496; border-radius: 0 6px 6px 0; font-size: 13.8px; }
passo::before { content: attr(numero); position: absolute; left: 10px; top: 10px; width: 24px; height: 24px; background: #2f5496; color: #ffffff; border-radius: 50%; text-align: center; line-height: 24px; font-weight: 700; font-size: 12px; }
aba { border: 1px solid #cbd5e1; border-radius: 8px; margin-bottom: 14px; overflow: hidden; }
aba > nome { background: #2f5496; color: #ffffff; padding: 10px 14px; font-weight: 700; font-size: 14.5px; }
aba > nome::before { content: "Aba " attr(numero) " — "; opacity: 0.9; }
aba > conteudo { padding: 12px 14px; background: #ffffff; }
campo { padding: 6px 0; border-bottom: 1px dashed #e2e8f0; font-size: 13.8px; }
campo:last-child { border-bottom: none; }
campo::before { content: attr(nome) ": "; font-weight: 700; color: #0f172a; }
grade { display: table; width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 13.5px; }
linha, cabecalho_grade { display: table-row; }
celula { display: table-cell; padding: 8px 10px; border: 1px solid #cbd5e1; vertical-align: top; }
cabecalho_grade > celula { background: #1e3a5f; color: #ffffff; font-weight: 700; }
linha:nth-child(even) > celula { background: #f8fafc; }
etiqueta { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 12px; font-weight: 700; background: #dbeafe; color: #1e40af; margin-right: 6px; }
etiqueta[tipo="ok"] { background: #dcfce7; color: #166534; }
etiqueta[tipo="alerta"] { background: #fee2e2; color: #991b1b; }
documento { padding: 8px 12px; margin-bottom: 8px; background: #f1f5f9; border-left: 4px solid #10b981; border-radius: 0 6px 6px 0; font-size: 13.5px; }
documento::before { content: attr(nome) " (" attr(arquivo) "): "; font-weight: 700; color: #065f46; }
problema { border: 1px solid #fecaca; background: #fef2f2; border-radius: 8px; padding: 12px 14px; margin-bottom: 10px; font-size: 13.5px; }
problema > sintoma { font-weight: 700; color: #991b1b; margin-bottom: 4px; }
problema > sintoma::before { content: "Sintoma: "; }
problema > solucao { color: #1e293b; }
problema > solucao::before { content: "Solução: "; font-weight: 700; color: #166534; }
aviso { background: #fefce8; border-left: 4px solid #ca8a04; padding: 10px 14px; border-radius: 0 6px 6px 0; font-size: 13.5px; margin: 10px 0; }
rodape { text-align: center; padding: 16px; font-size: 12px; color: #64748b; background: #f1f5f9; margin-top: 16px; }
@media print { manual_de_uso { box-shadow: none; margin: 0; max-width: 100%; } secao { page-break-inside: avoid; } }
"""

XML_BASE = r'''<?xml version="1.0" encoding="UTF-8"?>
<?xml-stylesheet type="text/css" href="__HREF__"?>
<manual_de_uso>

  <capa>
    <titulo>Sistema de Folha de Pagamento, Contábil, Fiscal, Simples Nacional e Auditoria</titulo>
    <subtitulo>Manual Oficial do Usuário e Guia de Conferência dos Documentos Acessórios</subtitulo>
    <meta>Versão 2.4</meta>
    <meta>Idioma: Português (Brasil)</meta>
    <meta>Atualizado em: 18/12/2026</meta>
    <meta>Público-alvo: RH, Contabilidade, Departamento Fiscal e Gestores</meta>
  </capa>

  <sumario>
    <item numero="1">Visão Geral e Módulos</item>
    <item numero="2">Requisitos e Instalação</item>
    <item numero="3">Estrutura de Arquivos</item>
    <item numero="4">Guia Rápido de Operação</item>
    <item numero="5">Detalhamento das Abas</item>
    <item numero="6">Documentos Acessórios e Relatórios</item>
    <item numero="7">Regras Trabalhistas e Simples Nacional</item>
    <item numero="8">Auditoria Cruzada</item>
    <item numero="9">Rotina Mensal e Backup</item>
    <item numero="10">Solução de Problemas e Glossário</item>
  </sumario>

  <secao numero="1">
    <titulo>Visão Geral e Módulos</titulo>
    <descricao>O sistema automatiza o fechamento mensal da folha de pagamento, gera lançamentos contábeis, aplica regras fiscais, calcula o Simples Nacional (Anexos I, III e V, Fator R e Simples Híbrido) e realiza auditoria cruzada entre PGDAS-D, notas fiscais e FS12. Os dados ficam armazenados localmente em dados_sistema.json e podem ser exportados em Excel, XML, HTML e CSV.</descricao>
    <grade>
      <cabecalho_grade><celula>Módulo</celula><celula>Função Principal</celula></cabecalho_grade>
      <linha><celula>RH / Folha</celula><celula>INSS progressivo, IRRF 2026, FGTS 8%, horas extras 50%, faltas, 13º salário, férias + 1/3 e rescisão trabalhista (4 tipos de desligamento).</celula></linha>
      <linha><celula>Contábil</celula><celula>Geração de lançamentos de débito e crédito e apuração de balancete.</celula></linha>
      <linha><celula>Fiscal</celula><celula>Classificação de CFOP, segregação de receitas (ST, Retenção na Fonte e Órgão Público) e classificação das notas fiscais.</celula></linha>
      <linha><celula>Simples Nacional</celula><celula>Cálculo de DAS pelos Anexos I, III e V, Fator R (28%), alíquota efetiva, rateio CBS/IBS e Simples Híbrido.</celula></linha>
      <linha><celula>Auditoria Cruzada</celula><celula>Confronto automático entre Receita PGDAS, Soma das Notas Fiscais, FS12 do RH e Rateio do DAS.</celula></linha>
    </grade>
  </secao>

  <secao numero="2">
    <titulo>Requisitos e Instalação</titulo>
    <passo numero="1">Descompacte o arquivo SistemaFolhaSimples_para_teste.zip em uma pasta de sua preferência.</passo>
    <passo numero="2">Mantenha sempre o SistemaFolhaSimples.exe e a pasta _internal juntos na mesma pasta. Não mova nem apague a _internal.</passo>
    <passo numero="3">Dê duplo clique em SistemaFolhaSimples.exe. Não é necessário ter Python, Excel ou internet instalados para o cálculo funcionar.</passo>
    <passo numero="4">Se o Windows exibir o aviso azul do SmartScreen ou do Windows Defender, clique em Mais informações e depois em Executar assim mesmo.</passo>
    <passo numero="5">Para visualizar os relatórios e imprimir em PDF, recomenda-se Google Chrome, Microsoft Edge ou Firefox.</passo>
    <passo numero="6">Os arquivos .xlsx e .csv podem ser abertos no Excel, LibreOffice Calc ou importados no Google Planilhas.</passo>
    <aviso>O programa foi compilado com PyInstaller. Executáveis sem assinatura comercial podem gerar alerta preventivo no Windows; isso não significa vírus.</aviso>
  </secao>

  <secao numero="3">
    <titulo>Estrutura de Arquivos</titulo>
    <descricao>Arquivos que acompanham o executável e arquivos criados após o processamento:</descricao>
    <documento nome="Programa principal" arquivo="SistemaFolhaSimples.exe">Abre a máscara gráfica com 4 abas e dispara os cálculos.</documento>
    <documento nome="Bibliotecas e tabelas" arquivo="_internal/">Contém inss_2026.toml, irrf_2026.toml, simples_2026.toml, openpyxl, tomli e módulos Python empacotados.</documento>
    <documento nome="Manual e leitura" arquivo="LEIA-ME.txt e manual_de_uso.xml">Instruções rápidas e este manual completo.</documento>
    <documento nome="Base local" arquivo="dados_sistema.json">Criado/atualizado com empresa, funcionários, notas fiscais e parâmetros de férias/rescisão.</documento>
    <documento nome="Excel gerencial" arquivo="folha_pagamento.xlsx">Planilha com 6 abas: Holerite, Simples Nacional, Lançamentos Contábeis, Férias e Rescisão, Fiscal e Auditoria.</documento>
    <documento nome="Documentos acessórios" arquivo="documentos_acessorios/">Holerites, recibo de férias, TRCT, guia DAS, resumo INSS/FGTS, espelho de auditoria e índice HTML para impressão/PDF.</documento>
    <documento nome="XML e HTML de conferência" arquivo="xml_relatorios/">XMLs puros e HTMLs visuais com indice_de_conferencia.html.</documento>
    <documento nome="Planilhas CSV" arquivo="csv_planilhas/">CSVs com separador ponto e vírgula e UTF-8 para Excel ou Google Planilhas.</documento>
  </secao>

  <secao numero="4">
    <titulo>Guia Rápido de Operação</titulo>
    <passo numero="1">Abra o SistemaFolhaSimples.exe.</passo>
    <passo numero="2">Na Aba 1 (Empresa e Simples), confira Razão Social, CNPJ, Competência (AAAA-MM), Atividade, RBT12, Faturamento do Mês e FS12. Marque Simples Híbrido se aplicável.</passo>
    <passo numero="3">Na Aba 2 (Funcionários), cadastre nome, CPF, salário base, dependentes, horas extras e faltas. Para muitos funcionários, use Criar CSV Modelo, preencha no Excel e clique em Importar CSV.</passo>
    <passo numero="4">Na Aba 3 (Notas Fiscais), lance número, valor e tipo (Geral, Órgão Público, Substituição Tributária ou Retenção na Fonte).</passo>
    <passo numero="5">Na Aba 4 (Férias e Rescisão), ajuste salário base, meses trabalhados, dias trabalhados, FGTS depositado, aviso prévio, tipo de desligamento e abono pecuniário.</passo>
    <passo numero="6">Clique em Salvar Dados (JSON) para gravar em dados_sistema.json.</passo>
    <passo numero="7">Clique em Gerar Todos os Relatórios e Documentos e aguarde a mensagem de conclusão.</passo>
    <passo numero="8">Abra documentos_acessorios\indice_documentos_AAAA-MM.html no Chrome para visualizar e clicar em Imprimir / Salvar PDF.</passo>
    <passo numero="9">Abra xml_relatorios\indice_de_conferencia.html para conferir os relatórios gerais em HTML.</passo>
  </secao>

  <secao numero="5">
    <titulo>Detalhamento das Abas da Máscara</titulo>
    <aba numero="1">
      <nome>Empresa e Simples</nome>
      <conteudo>
        <campo nome="Razão Social">Nome empresarial exibido em todos os relatórios, holerites e guias.</campo>
        <campo nome="CNPJ">Número do CNPJ da empresa.</campo>
        <campo nome="Competência (AAAA-MM)">Mês e ano de apuração (ex.: 2026-12). Define os nomes dos arquivos gerados.</campo>
        <campo nome="Atividade">Digite comercio, industria ou servicos. Define o Anexo do Simples Nacional.</campo>
        <campo nome="RBT12 (R$)">Receita Bruta acumulada dos últimos 12 meses, usada para localizar a faixa do Simples e calcular a alíquota efetiva.</campo>
        <campo nome="Faturamento do Mês (R$)">Receita bruta do mês de apuração.</campo>
        <campo nome="Folha 12 meses / FS12 (R$)">Soma dos últimos 12 meses de salários, pró-labore, 13º, férias, CPP e FGTS. Obrigatória para todas as empresas do Simples no PGDAS-D.</campo>
        <campo nome="Optante pelo Simples Híbrido">Marque apenas se a empresa optou por recolher CBS e IBS por fora do DAS.</campo>
      </conteudo>
    </aba>
    <aba numero="2">
      <nome>Funcionários</nome>
      <conteudo>
        <campo nome="Nome">Nome completo do funcionário.</campo>
        <campo nome="CPF">Aceita números e aplica máscara automática 000.000.000-00.</campo>
        <campo nome="Salário Base (R$)">Salário mensal contratual.</campo>
        <campo nome="Dependentes">Quantidade de dependentes legais para dedução do IRRF (R$ 189,59 cada).</campo>
        <campo nome="Horas Extras (R$)">Valor em reais a acrescentar no salário bruto.</campo>
        <campo nome="Faltas (R$)">Valor em reais a descontar do salário bruto.</campo>
        <campo nome="Importação CSV">O arquivo modelo usa separador ponto e vírgula e colunas: nome; cpf; salario; dependentes; horas_extras; faltas.</campo>
      </conteudo>
    </aba>
    <aba numero="3">
      <nome>Notas Fiscais</nome>
      <conteudo>
        <campo nome="Número">Número da nota fiscal emitida.</campo>
        <campo nome="Valor (R$)">Valor total da nota.</campo>
        <campo nome="Tipo">Geral, Órgão Público, Substituição Tributária ou Retenção na Fonte.</campo>
        <campo nome="Regra de Segregação">Notas de Órgão Público são segregadas para correta destinação de IBS/CBS. Notas com ST ou Retenção não entram na base do DAS na parte já tributada.</campo>
      </conteudo>
    </aba>
    <aba numero="4">
      <nome>Férias e Rescisão</nome>
      <conteudo>
        <campo nome="Salário Base (R$)">Salário de referência para férias e verbas rescisórias.</campo>
        <campo nome="Meses Trabalhados">Período aquisitivo ou proporcional; fração maior ou igual a 15 dias conta como mês inteiro.</campo>
        <campo nome="Dias Trabalhados no Mês">Dias trabalhados no mês da rescisão para cálculo do saldo de salário.</campo>
        <campo nome="FGTS Depositado (R$)">Saldo do FGTS para cálculo da multa rescisória.</campo>
        <campo nome="Aviso Prévio (dias)">Dias de aviso prévio indenizado (ex.: 30, 33, 36...).</campo>
        <campo nome="Tipo de Desligamento">sem_justa_causa, pedido_demissao, acordo ou justa_causa.</campo>
        <campo nome="Abono Pecuniário">Marque para vender 10 dias de férias (abono constitucional).</campo>
      </conteudo>
    </aba>
  </secao>

  <secao numero="6">
    <titulo>Documentos Acessórios e Relatórios Gerados</titulo>
    <descricao>Todos os arquivos são criados automaticamente na pasta do executável. Os documentos HTML possuem botão Imprimir / Salvar PDF e abrem direto no navegador, sem servidor local.</descricao>
    <documento nome="Holerite individual" arquivo="documentos_acessorios/holerite_AAAA-MM_N_Nome.html">Recibo de pagamento do funcionário com salário base, horas extras, faltas, INSS, IRRF, FGTS, líquido e bases de cálculo.</documento>
    <documento nome="Recibo de férias" arquivo="documentos_acessorios/recibo_ferias_AAAA-MM.html">Férias + 1/3 constitucional, abono pecuniário (se marcado), INSS, IRRF e líquido.</documento>
    <documento nome="Termo de rescisão" arquivo="documentos_acessorios/termo_rescisao_AAAA-MM.html">TRCT simplificado com saldo de salário, férias proporcionais, 13º proporcional, aviso prévio, multa FGTS, INSS, IRRF e totais.</documento>
    <documento nome="Guia DAS" arquivo="documentos_acessorios/guia_das_simples_AAAA-MM.html">Resumo do DAS com RBT12, FS12, Anexo, Fator R, alíquota efetiva, valor do DAS, rateio por tributo e Simples Híbrido.</documento>
    <documento nome="Resumo INSS/FGTS" arquivo="documentos_acessorios/resumo_guias_inss_fgts_AAAA-MM.html">Totalizadores para DCTFWeb/GFIP, FGTS Digital (8%) e líquido a pagar.</documento>
    <documento nome="Espelho de auditoria" arquivo="documentos_acessorios/espelho_auditoria_AAAA-MM.html">Lista de alertas encontrados na auditoria cruzada ou confirmação de regularidade.</documento>
    <documento nome="Índice de documentos" arquivo="documentos_acessorios/indice_documentos_AAAA-MM.html">Página com links amigáveis para todos os documentos acima (não lista a si mesma).</documento>
    <documento nome="Excel gerencial" arquivo="folha_pagamento.xlsx">6 abas completas para RH e contabilidade.</documento>
    <documento nome="XMLs de conferência" arquivo="xml_relatorios/*.xml">folha_pagamento.xml, simples_nacional.xml, lancamentos_contabeis.xml, ferias_e_rescisao.xml, modulo_fiscal.xml e auditoria_cruzada.xml.</documento>
    <documento nome="HTMLs de conferência" arquivo="xml_relatorios/*.html">Versões visuais dos relatórios e indice_de_conferencia.html.</documento>
    <documento nome="CSVs" arquivo="csv_planilhas/*.csv">Separador ponto e vírgula e UTF-8, prontos para Excel ou Google Planilhas.</documento>
  </secao>

  <secao numero="7">
    <titulo>Regras Trabalhistas e Simples Nacional (2026/2027)</titulo>
    <grade>
      <cabecalho_grade><celula>Item</celula><celula>Parâmetro / Fórmula</celula></cabecalho_grade>
      <linha><celula>INSS 2026</celula><celula>Teto R$ 8.475,55. Progressivo por faixa: 7,5% até R$ 1.621,00; 9% até R$ 2.902,84; 12% até R$ 4.354,27; 14% até R$ 8.475,55.</celula></linha>
      <linha><celula>IRRF 2026</celula><celula>Isenção até R$ 5.000,00. Entre R$ 5.000,01 e R$ 7.350,00: redução de 978,62 − (0,133145 × salário bruto). Acima de R$ 7.350,00: tabela progressiva tradicional (até 27,5%). Dependente: R$ 189,59.</celula></linha>
      <linha><celula>FGTS</celula><celula>8% sobre o salário bruto, depositado pelo empregador (não descontado do empregado).</celula></linha>
      <linha><celula>Férias</celula><celula>(Salário base ÷ 12) × meses trabalhados + 1/3 constitucional. Abono pecuniário: venda de 10 dias com acréscimo de 1/3.</celula></linha>
      <linha><celula>Rescisão</celula><celula>Sem justa causa: saldo de salário, férias proporcionais + 1/3, 13º proporcional, aviso prévio e multa de 40% do FGTS. Pedido de demissão: sem aviso indenizado e sem multa. Acordo (Art. 484-A): multa de 20% e aviso pela metade. Justa causa: saldo de salário e férias vencidas.</celula></linha>
      <linha><celula>Simples Nacional</celula><celula>Anexos I (comércio/indústria), III (serviços com Fator R &gt;= 28%) e V (serviços com Fator R &lt; 28%). Alíquota efetiva = (RBT12 × alíquota nominal − parcela a deduzir) ÷ RBT12.</celula></linha>
      <linha><celula>FS12 e Fator R</celula><celula>FS12 = folha dos últimos 12 meses (salários, pró-labore, 13º, férias, CPP e FGTS). Obrigatória no PGDAS-D a partir da competência 2026-11. Fator R = FS12 ÷ RBT12.</celula></linha>
      <linha><celula>Simples Híbrido</celula><celula>CBS calculada por fora a 10,5% e IBS a 0,1% (fase de teste 2027-2028), somadas ao DAS interno.</celula></linha>
    </grade>
  </secao>

  <secao numero="8">
    <titulo>Auditoria Cruzada</titulo>
    <descricao>O módulo compara automaticamente os dados informados e gera alertas quando encontra divergência acima de R$ 1,00:</descricao>
    <passo numero="1">Receita declarada no PGDAS versus soma das notas fiscais lançadas na Aba 3.</passo>
    <passo numero="2">FS12 informado na Aba 1 versus FS12 calculado a partir do módulo RH.</passo>
    <passo numero="3">Soma do rateio por tributo (IRPJ, CSLL, CBS, CPP, ICMS/ISS, IBS) versus valor total do DAS.</passo>
    <passo numero="4">Receitas de Órgão Público lançadas nas notas versus segregação no PGDAS-D.</passo>
    <etiqueta tipo="ok">Regular</etiqueta> Nenhum alerta encontrado: os valores conferem.
    <etiqueta tipo="alerta">Alerta</etiqueta> Existe divergência: revise os dados antes de enviar ao RH ou ao governo.
  </secao>

  <secao numero="9">
    <titulo>Rotina Mensal e Backup</titulo>
    <passo numero="1">Reunir salários, horas extras, faltas, notas fiscais, RBT12 e FS12 do mês.</passo>
    <passo numero="2">Abrir o SistemaFolhaSimples.exe e atualizar as 4 abas.</passo>
    <passo numero="3">Clicar em Salvar Dados (JSON) e em Gerar Todos os Relatórios e Documentos.</passo>
    <passo numero="4">Conferir os documentos acessórios em HTML no Chrome e salvar em PDF o que for necessário.</passo>
    <passo numero="5">Conferir o folha_pagamento.xlsx e a aba Auditoria / espelho_auditoria.</passo>
    <passo numero="6">Fazer backup mensal da pasta inteira (especialmente dados_sistema.json e os relatórios gerados) em nuvem ou HD externo.</passo>
  </secao>

  <secao numero="10">
    <titulo>Solução de Problemas e Glossário</titulo>
    <problema><sintoma>Aviso azul do SmartScreen ao abrir o .exe.</sintoma><solucao>Clique em Mais informações e depois em Executar assim mesmo. É normal em programas Python sem assinatura digital comercial.</solucao></problema>
    <problema><sintoma>O programa não abre ou fecha sozinho.</sintoma><solucao>Mantenha o arquivo SistemaFolhaSimples.exe e a pasta _internal juntos na mesma pasta. Se necessário, descompacte novamente o .zip.</solucao></problema>
    <problema><sintoma>Erro JSONDecodeError ao iniciar.</sintoma><solucao>O arquivo dados_sistema.json foi editado incorretamente. Apague-o e abra o programa novamente; ele recria os dados modelo.</solucao></problema>
    <problema><sintoma>O manual XML ou os relatórios abrem como texto puro no Edge/Chrome.</sintoma><solucao>Use a versão manual_de_uso_profissional.xml (CSS embutido) ou mantenha manual.css junto do manual_de_uso.xml e abra no Google Chrome. Para os relatórios, abra os arquivos .html gerados em xml_relatorios e documentos_acessorios.</solucao></problema>
    <problema><sintoma>Acentos estranhos ao abrir CSV no Excel.</sintoma><solucao>Importe via Excel → Dados → De Texto/CSV, delimitador ponto e vírgula e codificação UTF-8, ou abra no Google Planilhas.</solucao></problema>

    <grade>
      <cabecalho_grade><celula>Termo</celula><celula>Definição</celula></cabecalho_grade>
      <linha><celula>INSS</celula><celula>Contribuição Previdenciária oficial, progressiva por faixa.</celula></linha>
      <linha><celula>IRRF</celula><celula>Imposto de Renda Retido na Fonte, calculado após INSS e dependentes.</celula></linha>
      <linha><celula>FGTS</celula><celula>Fundo de Garantia do Tempo de Serviço, depósito mensal de 8% pelo empregador.</celula></linha>
      <linha><celula>DAS</celula><celula>Documento de Arrecadação do Simples Nacional.</celula></linha>
      <linha><celula>RBT12</celula><celula>Receita Bruta acumulada dos últimos 12 meses.</celula></linha>
      <linha><celula>FS12</celula><celula>Folha de Salários dos últimos 12 meses declarada no PGDAS-D.</celula></linha>
      <linha><celula>Fator R</celula><celula>FS12 ÷ RBT12; define Anexo III (&gt;=28%) ou Anexo V (&lt;28%) nos serviços.</celula></linha>
      <linha><celula>Simples Híbrido</celula><celula>Empresa permanece no Simples para IRPJ/CSLL/CPP, mas recolhe CBS e IBS por fora.</celula></linha>
      <linha><celula>TRCT</celula><celula>Termo de Rescisão do Contrato de Trabalho.</celula></linha>
      <linha><celula>CFOP</celula><celula>Código Fiscal de Operações e Prestações.</celula></linha>
      <linha><celula>Auditoria Cruzada</celula><celula>Conferência automática entre PGDAS-D, notas fiscais e FS12.</celula></linha>
    </grade>

    <aviso>Os XMLs gerados pelo sistema são de conferência interna. Para transmissão oficial à SEFAZ, eSocial, DCTFWeb ou PGDAS-D, valide o layout contra os schemas oficiais vigentes. O contador ou responsável legal deve conferir os resultados antes do envio.</aviso>
  </secao>

  <rodape>Sistema de Folha, Contábil, Fiscal, Simples Nacional e Auditoria — Manual em XML v2.4 — 2026</rodape>
</manual_de_uso>'''

def main():
    pasta = Path("Manual_XML")
    pasta.mkdir(exist_ok=True)

    # Versão com CSS separado (pasta)
    (pasta / "manual.css").write_text(CSS, encoding="utf-8")
    xml_pasta = XML_BASE.replace("__HREF__", "manual.css")
    (pasta / "manual_de_uso.xml").write_text(xml_pasta, encoding="utf-8")

    # Versão autocontida (CSS embutido em Base64) - abre sozinha no Chrome
    b64 = base64.b64encode(CSS.encode("utf-8")).decode("ascii")
    data_uri = "data:text/css;base64," + b64
    xml_unico = XML_BASE.replace("__HREF__", data_uri)
    alvo_unico = Path("manual_de_uso_profissional.xml")
    alvo_unico.write_text(xml_unico, encoding="utf-8")
    (pasta / "manual_de_uso_profissional.xml").write_text(xml_unico, encoding="utf-8")

    # Copiar para o pacote do executável, se existir
    dist = Path("dist") / "SistemaFolhaSimples"
    if dist.exists():
        shutil.copy2(pasta / "manual.css", dist / "manual.css")
        shutil.copy2(pasta / "manual_de_uso.xml", dist / "manual_de_uso.xml")
        shutil.copy2(alvo_unico, dist / "manual_de_uso_profissional.xml")

    print("Arquivos gerados:")
    print(" - Manual_XML/manual.css")
    print(" - Manual_XML/manual_de_uso.xml")
    print(" - manual_de_uso_profissional.xml (arquivo único, CSS embutido)")
    if dist.exists():
        print(" - Cópias enviadas para dist/SistemaFolhaSimples")

    # Abrir no Chrome
    caminho = alvo_unico.resolve()
    chromes = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    ]
    for c in chromes:
        if c.exists():
            subprocess.Popen([str(c), caminho.as_uri()])
            return
    webbrowser.open(caminho.as_uri())

if __name__ == "__main__":
    main()