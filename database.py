import sqlite3
from datetime import datetime

DB_NAME = "holmes_data.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS historico_conferencia
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  data_registro TEXT, 
                  natureza TEXT, 
                  data_filtro TEXT, 
                  qtd_encontrada INTEGER, 
                  usuario TEXT)''')
    conn.commit()
    conn.close()

def salvar_conferencia(natureza, data_filtro, qtd, usuario):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO historico_conferencia (data_registro, natureza, data_filtro, qtd_encontrada, usuario) VALUES (?, ?, ?, ?, ?)",
              (datetime.now().isoformat(), natureza, data_filtro, qtd, usuario))
    conn.commit()
    conn.close()

def ler_historico():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM historico_conferencia ORDER BY id DESC LIMIT 50")
    rows = c.fetchall()
    conn.close()
    return rows