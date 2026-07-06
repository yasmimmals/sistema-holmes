import sqlite3
import os

# Garante que o banco sempre será criado na pasta onde o database.py está
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "holmes_data.db")

print(f"--- DATABASE LOCALIZADO EM: {DB_NAME} ---") 

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 1. Tabela de Usuários (agora com holmes_token para bater com o main.py)
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT, holmes_token TEXT, api_token TEXT)''')
    
    # Patch de segurança caso sua tabela antiga só tenha 'api_token'
    try:
        c.execute("ALTER TABLE users ADD COLUMN holmes_token TEXT")
    except:
        pass # Coluna já existe

    try:
        c.execute("ALTER TABLE users ADD COLUMN api_token TEXT")
    except:
        pass # Coluna já existe

    # Patch de segurança para adicionar o novo Client ID exigido pelo Holmes
    try:
        c.execute("ALTER TABLE users ADD COLUMN client_id TEXT")
    except:
        pass # Coluna já existe

    # 2. Tabela de Histórico de Consultas / Logs Gerais
    c.execute('''CREATE TABLE IF NOT EXISTS logs_gerais 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  username TEXT, 
                  acao TEXT, 
                  detalhes TEXT, 
                  data TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # 3. Tabela Específica de Conferência 
    c.execute('''CREATE TABLE IF NOT EXISTS conferencia_log
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  natureza TEXT, 
                  mes_ano TEXT, 
                  qtd INTEGER, 
                  username TEXT, 
                  data TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    conn.commit()
    conn.close()

# ==========================================
# FUNÇÕES DE USUÁRIO E AUTENTICAÇÃO
# ==========================================

def cadastrar_usuario(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

def verificar_login(username, password):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Puxa a senha, as duas possíveis colunas de token e agora o client_id
    c.execute("SELECT password, holmes_token, api_token, client_id FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    conn.close()
    
    if row and row[0] == password:
        # Se tiver holmes_token ele usa, senão usa o api_token antigo
        token = row[1] if row[1] else row[2]
        client_id = row[3]
        return {"valido": True, "token": token, "client_id": client_id}
    
    return {"valido": False, "token": None, "client_id": None}

def save_user_token(username, token, client_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Atualiza as duas colunas de token e a coluna client_id
    c.execute("UPDATE users SET holmes_token = ?, api_token = ?, client_id = ? WHERE username = ?", (token, token, client_id, username))
    conn.commit()
    conn.close()

# ==========================================
# FUNÇÕES DE LOGS E HISTÓRICO
# ==========================================

def registrar_log(username, acao, detalhes):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO logs_gerais (username, acao, detalhes) VALUES (?, ?, ?)", 
              (username, acao, detalhes))
    conn.commit()
    conn.close()

def salvar_conferencia(natureza, mes_ano, qtd, username):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO conferencia_log (natureza, mes_ano, qtd, username) VALUES (?, ?, ?, ?)", 
              (natureza, mes_ano, qtd, username))
    conn.commit()
    conn.close()

def ler_historico():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        # Forçamos a ordem (data, username, natureza, mes, qtd)
        c.execute("""
            SELECT id, data, username, natureza, mes_ano, qtd 
            FROM conferencia_log 
            ORDER BY data DESC 
            LIMIT 100
        """)
        rows = c.fetchall()
        return rows
    except:
        return []
    finally:
        conn.close()

# ==========================================
# CONTROLE FINANCEIRO E NOTIFICAÇÕES
# ==========================================

def obter_status_notificacao():
    """Busca a última faixa salva e se o alerta de 'quase estourando' já foi enviado."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Garante que a tabela existe
    c.execute('''CREATE TABLE IF NOT EXISTS config_financeiro 
                 (id INTEGER PRIMARY KEY, ultima_faixa TEXT, alerta_limite_enviado INTEGER)''')
    
    c.execute("SELECT ultima_faixa, alerta_limite_enviado FROM config_financeiro WHERE id = 1")
    row = c.fetchone()
    conn.close()
    
    if row:
        return {"ultima_faixa": row[0], "alerta_limite_enviado": bool(row[1])}
    return {"ultima_faixa": None, "alerta_limite_enviado": False}

def atualizar_status_notificacao(faixa, alerta_enviado):
    """Salva no banco a faixa atual e o status do alerta para não repetir o e-mail."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS config_financeiro 
                 (id INTEGER PRIMARY KEY, ultima_faixa TEXT, alerta_limite_enviado INTEGER)''')
    
    # Atualiza ou insere o registro (id = 1 garante que só exista uma linha de configuração)
    c.execute("INSERT OR REPLACE INTO config_financeiro (id, ultima_faixa, alerta_limite_enviado) VALUES (1, ?, ?)", 
              (faixa, int(alerta_enviado)))
    conn.commit()
    conn.close()

def obter_natureza_campea(mes_ano: str):
    """Busca qual natureza teve o maior número de envios, ignorando totais."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("""
            SELECT natureza, MAX(qtd) as max_qtd 
            FROM conferencia_log 
            WHERE mes_ano = ? AND UPPER(natureza) != 'TOTAL' AND UPPER(natureza) NOT LIKE '%TOTAL%'
            GROUP BY natureza
            ORDER BY max_qtd DESC 
            LIMIT 1
        """, (mes_ano,))
        row = c.fetchone()
        
        if row:
            return {"natureza": row[0], "qtd": row[1]}
        return {"natureza": "Ainda sem dados", "qtd": 0}
    except Exception as e:
        print(f"Erro ao buscar natureza campeã: {e}")
        return {"natureza": "Erro", "qtd": 0}
    finally:
        conn.close()

def ler_auditoria():
    """Busca o histórico de ações dos usuários (Login, Downloads, Exclusões, etc)"""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("""
            SELECT id, data, username, acao, detalhes 
            FROM logs_gerais 
            ORDER BY data DESC 
            LIMIT 200
        """)
        return c.fetchall()
    except Exception as e:
        print(f"Erro ao buscar auditoria: {e}")
        return []
    finally:
        conn.close()