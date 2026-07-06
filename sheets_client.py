import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

class SheetsClient:
    def __init__(self):
        self.scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
                 "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
        
        try:
            self.creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", self.scope)
            self.client = gspread.authorize(self.creds)
            
            # --- CONFIRA SE O NOME ESTÁ CERTO ---
            NOME_DA_PLANILHA = "Indicador Gestão de Documentos"
            
            self.sheet = self.client.open_by_key("1rVbhzjzReqAoFeGIwcuPIThxwXzbsb0MDi0AJG3wCvg")
            print("✅ Conectado ao Google Sheets com sucesso!")
        except Exception as e:
            print(f"⚠️ Erro ao conectar no Google Sheets: {e}")
            self.sheet = None

    def ler_lista_conferencia(self):
        """
        Lê a coluna A da aba 'Dados conferência'.
        Filtra palavras que não são documentos.
        """
        if not self.sheet: return []
        
        # Lista de palavras "Lixo" para IGNORAR (Baseado no seu Log)
        IGNORAR = [
            "DOCUMENTO", "DIA DE HOJE:", "MÊS ATUAL:", "ANO ATUAL", 
            "MÊS ANO:",  "DIAS DO MÊS", "DIAS ÚTEIS", "META",
            "DIAS UTEIS", "CONF.", "CONFERÊNCIA", "CONFERENCIA"
        ]
        
        try:
            worksheet = self.sheet.worksheet("Dados conferência")
            valores = worksheet.col_values(1)
            
            lista_limpa = []
            for v in valores:
                if not v: continue # Pula vazio
                v_upper = str(v).strip().upper()
                
                # Se não estiver na lista de ignorados, adiciona
                if v_upper not in IGNORAR:
                    lista_limpa.append(str(v).strip())
                    
            return lista_limpa
        except Exception as e:
            print(f"Erro ao ler aba 'Dados conferência': {e}")
            return []

    def escrever_resultado(self, natureza, qtd, data_obj):
        """
        Escreve o resultado na aba 'Teste'.
        """
        if not self.sheet: return False
        
        try:
            ws = self.sheet.worksheet("Teste")
            
            # --- CORREÇÃO DA DATA ---
            # O erro era buscar '29/01/2026'. Planilhas usam '01/01/2026'.
            # Forçamos o dia para ser sempre 01.
            data_primeiro_dia = data_obj.replace(day=1)
            
            # Formatos para tentar encontrar a linha
            busca_a = data_primeiro_dia.strftime("%d/%m/%Y") # 01/01/2026 (Padrão Excel BR)
            busca_b = data_primeiro_dia.strftime("%m/%Y")    # 01/2026
            busca_c = data_primeiro_dia.strftime("%b/%y")    # jan/26 (Dependendo do locale pode falhar)
            
            # 1. Achar a Coluna da Natureza
            # Nota: Se na planilha estiver 'NF' e no Holmes 'NFE', o Holmes dá erro antes de chegar aqui.
            # Mas se o Holmes achar, precisamos achar a coluna certa.
            try:
                cell_col = ws.find(natureza)
                col_idx = cell_col.col
            except:
                print(f"⚠️ Coluna '{natureza}' não encontrada na aba Teste.")
                return False

            # 2. Achar a Linha da Data (na Coluna 1/A)
            row_idx = None
            coluna_datas = ws.col_values(1)
            
            for index, valor_celula in enumerate(coluna_datas):
                # Compara strings
                v = str(valor_celula).strip()
                if v == busca_a or v == busca_b:
                    row_idx = index + 1
                    print(f"🎯 Linha encontrada: {v} (Linha {row_idx})")
                    break
            
            if not row_idx:
                print(f"⚠️ Linha de data não encontrada. Procurei por: {busca_a} ou {busca_b}")
                # Fallback: Tentar achar só o ano '2026' se for muito específico, mas perigoso.
                return False
            
            # 3. Atualiza
            ws.update_cell(row_idx, col_idx, qtd)
            print(f"📝 SUCESSO: {natureza} atualizado para {qtd} na linha {row_idx}")
            return True

        except Exception as e:
            print(f"❌ Erro de escrita para {natureza}: {e}")
            return False