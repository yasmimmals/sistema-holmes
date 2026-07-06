from datetime import datetime
import calendar

def formatar_data_solr(data_iso: str) -> str:
    """
    Formata YYYY-MM-DD para YYYYMMDD (padrão Solr).
    """
    if not data_iso or data_iso == "*":
        return "*"
    try:
        dt = datetime.strptime(data_iso, "%Y-%m-%d")
        return dt.strftime("%Y%m%d")
    except ValueError:
        return data_iso

def construir_query_postman(natureza: str, data_inicio: str = None, data_fim: str = None) -> str:
    """
    Busca Simples (Uma única natureza).
    Usado pelo método buscar_documentos antigo.
    """
    query = f'+_nature:"{natureza}"'
    
    if data_inicio:
        dt_ini = formatar_data_solr(data_inicio)
        dt_fim = formatar_data_solr(data_fim) if data_fim else "*" 
        query += f' +_uploaddate:"[{dt_ini} TO {dt_fim}]"'
        
    return query

def construir_query_multipla(lista_naturezas: list, data_inicio: str, data_fim: str) -> str:
    """
    Busca Avançada (Múltiplas naturezas com OR).
    """
    query_parts = []
    
    # 1. Filtro de Natureza
    if lista_naturezas:
        # Monta algo como: ("NFE" OR "NF" OR "OUTRA")
        or_group = " OR ".join([f'"{n}"' for n in lista_naturezas])
        query_parts.append(f'+_nature:({or_group})')
    else:
        # Se a lista estiver vazia (Caso do "Total"), busca TODAS as naturezas
        query_parts.append('+_nature:*')
    
    # 2. Filtro de Data
    dt_ini = formatar_data_solr(data_inicio)
    dt_fim = formatar_data_solr(data_fim)
    query_parts.append(f'+_uploaddate:"[{dt_ini} TO {dt_fim}]"')
    
    # Junta tudo com espaço
    return " ".join(query_parts)

def get_intervalo_mes_atual():
    """
    Calcula automaticamente o primeiro e último dia do mês corrente.
    """
    agora = datetime.now()
    ano = agora.year
    mes = agora.month
    
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    
    dt_ini = f"{ano}-{mes:02d}-01"
    dt_fim = f"{ano}-{mes:02d}-{ultimo_dia}"
    
    return dt_ini, dt_fim, agora