from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse # <-- NOVO IMPORT
import uvicorn
from pydantic import BaseModel
from datetime import datetime
from holmes_client import HolmesClient
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import sqlite3 
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import calendar
import json # <-- NOVO IMPORT

import database as db 

app = FastAPI(title="Bot Holmes Magalu")
client = HolmesClient()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db.init_db()

# ==============================================================
# CONFIGURAÇÕES FINANCEIRAS E DE E-MAIL
# ==============================================================
EMAIL_REMETENTE = "yasmim.ferreira@magazineluiza.com.br"
SENHA_REMETENTE = "lklg lxvt pmob jkpc" 
EMAIL_DESTINATARIO = "gestao.documentos@magazineluiza.com.br"

FAIXAS_PRECO = [
    {"limite": 100000, "valor": 23941.27, "nome": "Faixa 1 (Até 100k)"},
    {"limite": 125000, "valor": 26441.27, "nome": "Faixa 2 (Até 125k)"},
    {"limite": 150000, "valor": 28309.44, "nome": "Faixa 3 (Até 150k)"},
    {"limite": 175000, "valor": 31416.21, "nome": "Faixa 4 (Até 175k)"},
    {"limite": 200000, "valor": 34618.51, "nome": "Faixa 5 (Até 200k)"},
    {"limite": 225000, "valor": 38260.53, "nome": "Faixa 6 (Até 225k)"},
    {"limite": 250000, "valor": 41532.72, "nome": "Faixa 7 (Até 250k)"},
    {"limite": 275000, "valor": 43863.61, "nome": "Faixa 8 (Até 275k)"},
    {"limite": 300000, "valor": 45903.13, "nome": "Faixa 9 (Até 300k)"},
    {"limite": 325000, "valor": 47225.46, "nome": "Faixa 10 (Até 325k)"},
]

# ==============================================================
# FUNÇÕES DE E-MAIL E ALERTAS
# ==============================================================
def enviar_email_aviso(assunto, corpo_html):
    msg = MIMEMultipart()
    msg['From'] = EMAIL_REMETENTE
    msg['To'] = EMAIL_DESTINATARIO
    msg['Subject'] = assunto
    msg.attach(MIMEText(corpo_html, 'html'))
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_REMETENTE, SENHA_REMETENTE)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"❌ Erro ao enviar e-mail: {e}")
        return False

def verificar_e_notificar_faixa(total_docs):
    if total_docs <= 0: return

    faixa_atual = FAIXAS_PRECO[-1]
    for faixa in FAIXAS_PRECO:
        if total_docs <= faixa["limite"]:
            faixa_atual = faixa
            break
            
    status_db = db.obter_status_notificacao()
    ultima_faixa = status_db["ultima_faixa"]
    alerta_enviado = status_db["alerta_limite_enviado"]
    
    falta_para_proxima = faixa_atual["limite"] - total_docs

    if ultima_faixa != faixa_atual["nome"]:
        assunto = f"🚀 Alerta Holmes: Mudança para {faixa_atual['nome']}"
        corpo = f"""
        <html><body>
            <h2>Atenção, a faixa de faturamento do Holmes mudou!</h2>
            <p>O robô acaba de processar os dados da planilha e detectou uma alteração na faixa atual.</p>
            <ul>
                <li><b>Nova Faixa:</b> {faixa_atual['nome']}</li>
                <li><b>Valor Mensal Estimado:</b> R$ {faixa_atual['valor']:,.2f}</li>
                <li><b>Total de Documentos Atual:</b> {total_docs:,}</li>
            </ul>
        </body></html>
        """
        if enviar_email_aviso(assunto, corpo):
            db.atualizar_status_notificacao(faixa_atual["nome"], False)
        return 
        
    if falta_para_proxima <= 1000 and not alerta_enviado:
        assunto = f"⚠️ Atenção: Faltam {falta_para_proxima} documentos para estourar o limite da {faixa_atual['nome']}!"
        corpo = f"""
        <html><body>
            <h2>Aviso de Limite de Faixa Próximo!</h2>
            <p>Atenção, o volume de documentos está perigosamente perto de pular para a próxima faixa de preço.</p>
            <ul>
                <li><b>Faixa Atual:</b> {faixa_atual['nome']}</li>
                <li><b>Limite dessa faixa:</b> {faixa_atual['limite']:,}</li>
                <li><b>Total Atual consumido:</b> {total_docs:,}</li>
                <li><b style="color:red;">Faltam apenas: {falta_para_proxima:,} documentos</b></li>
            </ul>
        </body></html>
        """
        if enviar_email_aviso(assunto, corpo):
            db.atualizar_status_notificacao(faixa_atual["nome"], True)

# ==============================================================
# NOVA FUNÇÃO AUXILIAR: Pega o Token e Client ID do banco
# ==============================================================
def obter_token_seguro(username: str):
    conn = sqlite3.connect("holmes_data.db")
    c = conn.cursor()
    c.execute('SELECT holmes_token, client_id FROM users WHERE username = ?', (username,))
    row = c.fetchone()
    conn.close()
    
    if not row or not row[0] or not row[1]:
        raise HTTPException(status_code=403, detail="Usuário sem Token ou Client ID configurados. Por favor, valide suas credenciais.")
    
    return row[0], row[1] 

# ==============================================================
# INTEGRAÇÃO GOOGLE SHEETS
# ==============================================================
class SheetsClient:
    def __init__(self):
        self.scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
                 "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
        try:
            self.creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", self.scope)
            self.sheet_client = gspread.authorize(self.creds)
            self.sheet = self.sheet_client.open_by_key("1rVbhzjzReqAoFeGIwcuPIThxwXzbsb0MDi0AJG3wCvg")
            print("✅ Sheets Conectado!")
        except Exception as e:
            print(f"⚠️ Erro Sheets: {e}")
            self.sheet = None

    def ler_lista_conferencia(self):
        if not self.sheet: return []
        IGNORAR = ["DOCUMENTO", "DIA DE HOJE:", "MÊS ATUAL:", "ANO ATUAL", "MÊS ANO:", "DIAS DO MÊS", "DIAS ÚTEIS", "META", "DIAS UTEIS", "CONF.", "CONFERÊNCIA", "CONFERENCIA"]
        try:
            ws = self.sheet.worksheet("Dados conferência")
            return [str(v).strip() for v in ws.col_values(1) if v and str(v).strip().upper() not in IGNORAR]
        except: return []

    def escrever_resultado(self, natureza, qtd, data_obj):
        if not self.sheet: return False
        try:
            ws = self.sheet.worksheet("Teste")
            data_alvo = data_obj.replace(day=1).strftime("%d/%m/%Y")
            mes_ano = data_obj.replace(day=1).strftime("%m/%Y")

            col_idx = ws.find(natureza).col
            row_idx = None
            datas = ws.col_values(1)
            for i, d in enumerate(datas):
                if str(d).strip() in [data_alvo, mes_ano]:
                    row_idx = i + 1
                    break
            
            if row_idx:
                ws.update_cell(row_idx, col_idx, qtd) 
                ws.update_cell(row_idx, 25, datetime.now().strftime("%d/%m/%Y")) 
                return True
            return False
        except: return False

    def obter_total_financeiro(self):
        if not self.sheet: return 0
        try:
            ws = self.sheet.worksheet("Teste")
            data_alvo = datetime.now().replace(day=1).strftime("%d/%m/%Y")
            datas = ws.col_values(1)
            
            row_idx = None
            for i, d in enumerate(datas):
                if str(d).strip() == data_alvo:
                    row_idx = i + 1
                    break
            
            if row_idx:
                valor = ws.cell(row_idx, 24).value
                if valor:
                    valor_limpo = str(valor).replace('.', '').replace(',', '').strip()
                    return int(valor_limpo)
            return 0
        except Exception as e:
            print(f"⚠️ Erro ao ler o Total da planilha: {e}")
            return 0

sheets = SheetsClient()

# ==============================================================
# MODELOS DE DADOS
# ==============================================================
class RequestData(BaseModel):
    url: str
    pasta_destino: str = "C:/Users/ferreira.yasmim/Downloads/DESTINO TESTE"
    username: str = "sistema"

class TaskRequest(BaseModel):
    task: str
    url: str = ""
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenRequest(BaseModel):
    username: str
    token: str
    client_id: str 
    clientId: Optional[str] = None 

# ==============================================================
# ENDPOINTS / ROTAS
# ==============================================================

@app.post("/api/register")
def endpoint_register(data: LoginRequest):
    if db.cadastrar_usuario(data.username, data.password):
        db.registrar_log(data.username, "CADASTRO", "Novo usuário registrado")
        return {"status": "success", "message": "Usuário cadastrado com sucesso!"}
    raise HTTPException(status_code=400, detail="Este nome de usuário já existe.")

@app.post("/api/login")
def endpoint_login(data: LoginRequest):
    resultado = db.verificar_login(data.username, data.password)
    if resultado["valido"]:
        db.registrar_log(data.username, "LOGIN", "Acesso ao sistema")
        tem_credenciais_completas = bool(resultado["token"] and resultado["client_id"])
        return {"status": "success", "message": "Login aprovado", "hasToken": tem_credenciais_completas, "username": data.username}
    raise HTTPException(status_code=401, detail="Usuário ou senha incorretos.")

@app.post("/api/save-token")
def endpoint_save_token(data: TokenRequest):
    chave_cliente = data.client_id if data.client_id else data.clientId
    db.save_user_token(data.username, data.token, chave_cliente)
    db.registrar_log(data.username, "TOKEN", "Usuário salvou credenciais")
    return {"status": "success", "message": "Credenciais salvas com sucesso."}

@app.post("/api/preview")
async def endpoint_preview(data: RequestData):
    user_token, client_id = obter_token_seguro(data.username) 
    docs = client.preparar_ids_pela_url(data.url, user_token, client_id) 
    return {"status": "success", "total": len(docs), "documentos": docs}

@app.post("/api/download")
async def endpoint_download(data: RequestData):
    user_token, client_id = obter_token_seguro(data.username) 
    ids = client.preparar_ids_pela_url(data.url, user_token, client_id)
    res = client.executar_download(ids, data.pasta_destino, user_token, client_id) 
    db.registrar_log(data.username, "DOWNLOAD", f"Baixou {len(ids)} arquivos.")
    return {"status": "success", "resultado": res}

@app.post("/api/delete-mass")
async def endpoint_delete(data: RequestData):
    user_token, client_id = obter_token_seguro(data.username) 
    ids = client.preparar_ids_pela_url(data.url, user_token, client_id)
    res = client.executar_exclusao(ids, user_token, client_id) 
    db.registrar_log(data.username, "DELEÇÃO", f"Deletou {len(ids)} arquivos.")
    return {"status": "success", "resultado": res}

# 🔥 NOVO MOTOR DE PROCESSAMENTO EM TEMPO REAL
@app.post("/api/run-task")
def endpoint_run_task(data: TaskRequest):
    if data.task == 'conference':
        def gerador_conferencia():
            try:
                user_token, client_id = obter_token_seguro(data.username) 
                
                yield json.dumps({"status": "progress", "message": "Lendo planilhas do Google Sheets...", "progresso": 5}) + "\n"
                lista = sheets.ler_lista_conferencia()
                data_atual = datetime.now()
                sucessos = 0
                total = len(lista)

                if total == 0:
                    yield json.dumps({"status": "error", "message": "Nenhum documento encontrado para verificar.", "progresso": 0}) + "\n"
                    return

                for i, natureza in enumerate(lista):
                    progresso_atual = int((i / total) * 85) + 5 # Progresso de 5% a 90%
                    yield json.dumps({"status": "progress", "message": f"Verificando no Holmes: {natureza}", "progresso": progresso_atual}) + "\n"
                    
                    qtd = client.contar_documentos_por_natureza(natureza, user_token, client_id)
                    db.salvar_conferencia(natureza, data_atual.strftime("%m/%Y"), qtd, data.username)
                    
                    if sheets.escrever_resultado(natureza, qtd, data_atual): 
                        sucessos += 1

                yield json.dumps({"status": "progress", "message": "Calculando projeções financeiras...", "progresso": 95}) + "\n"
                total_planilha = sheets.obter_total_financeiro()
                verificar_e_notificar_faixa(total_planilha)
                        
                db.registrar_log(data.username, "CONFERÊNCIA", f"Atualizou {sucessos} itens no Sheets e BD Local.")
                yield json.dumps({"status": "success", "message": f"Finalizado! {sucessos} itens atualizados com sucesso.", "progresso": 100}) + "\n"
            
            except Exception as e:
                yield json.dumps({"status": "error", "message": f"Ocorreu um erro: {str(e)}", "progresso": 0}) + "\n"

        return StreamingResponse(gerador_conferencia(), media_type="application/x-ndjson")
    
    raise HTTPException(status_code=400, detail="Task inválida.")

@app.get("/api/historico")
def endpoint_historico():
    historico = db.ler_historico()
    return {"status": "success", "dados": historico}

# ==============================================================
# ROTA PARA O DASHBOARD FINANCEIRO DO REACT
# ==============================================================
@app.get("/api/financeiro")
def endpoint_financeiro():
    hoje = datetime.now()
    mes_atual = hoje.strftime("%m/%Y")
    total_docs = sheets.obter_total_financeiro()
    
    campea = db.obter_natureza_campea(mes_atual)
    
    faixa_atual = FAIXAS_PRECO[-1]
    for faixa in FAIXAS_PRECO:
        if total_docs <= faixa["limite"]:
            faixa_atual = faixa
            break
            
    falta_para_proxima = faixa_atual["limite"] - total_docs

    dia_atual = hoje.day
    _, dias_no_mes = calendar.monthrange(hoje.year, hoje.month)
    
    if dia_atual > 0 and total_docs > 0:
        media_diaria = total_docs / dia_atual
        projecao_docs = int(media_diaria * dias_no_mes)
    else:
        projecao_docs = total_docs

    faixa_projecao = FAIXAS_PRECO[-1]
    for faixa in FAIXAS_PRECO:
        if projecao_docs <= faixa["limite"]:
            faixa_projecao = faixa
            break

    conn = sqlite3.connect("holmes_data.db")
    c = conn.cursor()
    try:
        c.execute("""
            SELECT mes_ano, SUM(qtd) 
            FROM conferencia_log 
            WHERE UPPER(natureza) != 'TOTAL' 
            GROUP BY mes_ano 
            ORDER BY substr(mes_ano, 4, 4) DESC, substr(mes_ano, 1, 2) DESC 
            LIMIT 6
        """)
        rows = c.fetchall()
        historico_grafico = [{"name": r[0], "documentos": r[1]} for r in reversed(rows)]
        
        if not historico_grafico:
            historico_grafico = [{"name": mes_atual, "documentos": total_docs}]
    except Exception as e:
        print(f"Erro no gráfico: {e}")
        historico_grafico = [{"name": mes_atual, "documentos": total_docs}]
    finally:
        conn.close()

    return {
        "status": "success",
        "mes_referencia": mes_atual,
        "total_documentos": total_docs,
        "faixa_nome": faixa_atual["nome"],
        "valor_mensal": faixa_atual["valor"],
        "limite_faixa": faixa_atual["limite"],
        "falta_para_proxima": falta_para_proxima if falta_para_proxima > 0 else 0,
        "natureza_campea": campea["natureza"],
        "natureza_campea_qtd": campea["qtd"],
        "projecao_documentos": projecao_docs,
        "projecao_valor": faixa_projecao["valor"],
        "projecao_faixa": faixa_projecao["nome"],
        "historico_grafico": historico_grafico
    }

# ==============================================================
# ROTA PARA AUDITORIA (LOGS GERAIS)
# ==============================================================
@app.get("/api/auditoria")
def endpoint_auditoria():
    logs = db.ler_auditoria()
    return {"status": "success", "dados": logs}

# ==============================================================
# ROTA PARA AUDITORIA (LOGS GERAIS)
# ==============================================================
@app.get("/api/auditoria")
def endpoint_auditoria():
    logs = db.ler_auditoria()
    return {"status": "success", "dados": logs}

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import webbrowser
from threading import Timer

# Configuração para servir o Frontend
frontend_path = os.path.join(os.path.dirname(__file__), "dist")

if os.path.exists(frontend_path):
    # Serve os arquivos de assets (JS, CSS)
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")

    # Rota para carregar o index.html em qualquer rota que não seja da API
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        if full_path.startswith("api/"):
            return {"error": "Not Found"}
        return FileResponse(os.path.join(frontend_path, "index.html"))

# Função para abrir o navegador automaticamente
def open_browser():
    webbrowser.open("http://127.0.0.1:5001")

if __name__ == "__main__":
    # Abre o navegador após 2 segundos (tempo para o servidor subir)
    Timer(2, open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=5001)