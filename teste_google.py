import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os

print("🕵️‍♂️ A iniciar o diagnóstico do Google Sheets...")

# 1. Verificar se o ficheiro de credenciais existe
if not os.path.exists("credentials.json"):
    print("❌ ERRO: O ficheiro 'credentials.json' NÃO está na pasta backend.")
    exit()
else:
    print("✅ Ficheiro 'credentials.json' encontrado.")

# 2. Tentar autenticar
try:
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)
    print(f"✅ Autenticado com sucesso no Google como: {creds.service_account_email}")
except Exception as e:
    print(f"❌ ERRO de Autenticação: {e}")
    exit()

# 3. Tentar abrir a folha de cálculo (planilha)
# ATENÇÃO: Se o nome da sua folha for diferente, altere aqui!
NOME_TESTE = "Indicador Gestão de Documentos"

try:
    print(f"A tentar abrir a folha de cálculo '{NOME_TESTE}'...")
    sheet = client.open(NOME_TESTE)
    print(f"✅ SUCESSO! A folha de cálculo '{sheet.title}' foi aberta.")
    print("🎉 A conexão está perfeita!")
except gspread.exceptions.SpreadsheetNotFound:
    print("❌ ERRO: Folha de cálculo não encontrada.")
    print("   -> Dica 1: Verifique se o nome está EXATAMENTE igual (com espaços e maiúsculas).")
    print("   -> Dica 2: Verifique se partilhou a folha com o email que apareceu acima.")
except Exception as e:
    print(f"❌ ERRO Genérico: {e}")