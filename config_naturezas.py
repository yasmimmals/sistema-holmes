# Mapeamento: "NOME NA PLANILHA": ["Natureza Holmes 1", "Natureza Holmes 2", ...]

MAPA_NATUREZAS = {
    # Agrupadores Simples
    "NFE": ["NFE"],
    "AP": ["Evidencia AP", "Controle AP"],
    "Federal": ["DARF", "GPS", "GRF"],
    "ICMS": ["ICMS"],
    "ISS": ["ISS", "CHEQUE ISS"],
    "Difal DT Judicial": ['APURAÇÃO JUDICIAL', 'COMPROVANTE JUDICIAL', 'DIFAL DT JUDICIAL', 'GIA JUDICIAL', 'fcp'],
    
    # Agrupadores Complexos
    "Comprovantes": [
        "Comprovante GM", "Comprovante OBB", "Comprovante RS", 
        "COMPROVANTE SANTANDER", "COMPROVANTE CAIXA", "comprovantes de pagamento"
    ],
    
    "Admissão": [
        "CTPS Contrato de Trabalho", "Exame Toxicologico", "Previdencia Privada", 
        "Parecer Conselho de Loja", "Parecer do Ex Gerente Regional", 
        "Parecer do Gerente Regional Atual", "Regras ponto E Beneficios", "telegrama", 
        "Procuração", "Órgão de Classe", "Contrato de Trabalho", "Apólice de Seguro", 
        "Termo Contratual", "Termo de Prorrogacao de Horas", "Protocolo Devolução CTPS", 
        "Opção Vale Transporte", "Termo Imagem Voz", "Autorização Descontos", 
        "Declaração Dependentes IRR", "Termo Responsabilidade SF", "Contrato Experiencia", 
        "FRE", "Exame de Audiometria", "Exame de Acuidade Visual", "Certificado do INSS", 
        "Carta De Autorizacao Para Inclusao Na Cota De Pcd", 
        "Laudo Medico Para Inclusao Da Cota De Pcd", "Salário Familia menor de 11 anos", 
        "Comprovante de parentesco", "Autorização da Diretoria", "ASO Admissional", 
        "Código Conduta", "Endereço", "Dados Bancários", "Certidão Casamento", 
        "Certificado Reservista", "Titulo Eleitor", "CNH", "CTPS Contribuição Sindical", 
        "CTPS Ultimo Contrato Trabalho", "CTPS Qualificação Civil", "CTPS Número Série", 
        "Declaracao De PIS Ativo", "PIS", "RNE RG Estrangeiro", "RG Carteira de identidade", 
        "CPF", "Foto"
    ],
    
    "Periódico": [
        "regras ponto e beneficios", "PGR", "EvidÊncia DP", "Controle DP", "RAIS", 
        "Nome Social", "Hipersuficiência", "Termo Preventivo de Estoque", "PCMSO", "PPRA", 
        "CAGED", "Aditivo Home Office", "Abatimento", "Convocação Férias", 
        "Recibo de Uniforme", "SINDICAL", "MENSALIDADE", "CONFEDERATIVA", "ASSISTENCIAL", 
        "MOVIMENTO DE CHEQUE", "DESCONTO SINDICAL", "Termo de Responsabilidade de Arquivo", 
        "TERMO COMPROMISSO DE ARQUIVO", "OUTROS", "TERMO DE CONFIDENCIALIDADE", 
        "Adesão Plano de Saúde", "Premiação CD", "Politica CVM", "ASO Afastamento", 
        "ASO Movimentação", "Convocação", "Aviso de Férias", "Atualização CTPS", 
        "CARTA DE VENDEDOR ESPECIAL", "Promoção Intermitente", "Aditivo Contrato", 
        "Aceite Eletronico Aditivo", "Carta Transferência"
    ],
    
    "Ponto": ["Ponto", "Laudo Ponto"],
    
    "Demissão": [
        "Justa Causa", "Holerite", "Entrevista de Desligamento", "Termo Extensão de Saúde", 
        "Seguro Desemprego", "Termo Rescisão de Contrato de Trabalho", 
        "Termo Homologação de Rescisão", "Aviso Demissão", "ASO Demissional", 
        "Extrato FGTS", "Pagamento de Multa FGTS", "Guia FGTS", "Demonstrativo FGTS", 
        "FGTS", "Comprovante de Verbas Rescisórias"
    ],
    
    "Contratos": [
        "Analise Financeira", "Analise Integridade", "Contrato Fornecedor", "Cotações", 
        "Condições Gerais de Fornecimento", "Alçada de Aprovação", "Certificado FGTS", 
        "CND Trabalhista", "CND Federal", "Relatório de Fornecedor", "Contrato Social", 
        "CND Municipal", "CND Estadual"
    ],
    
    "Energia": ["Conta Energia"],
    "Água": ["Conta Agua"],
    "Taxas": ["Taxas"],
    "IPTU": ["IPTU", "IPTU Comprovante"],
    "Aluguel": ["Aluguel"],
    "Outros": ["SINISTRO"],
    
    # CASO ESPECIAL: Lista vazia significa "Não filtrar natureza, trazer TUDO pela data"
    "Total": [] 
}