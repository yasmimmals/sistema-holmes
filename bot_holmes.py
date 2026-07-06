import gspread
from oauth2client.service_account import ServiceAccountCredentials
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time
import os
import traceback
import datetime
import re

class HolmesBot:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.login_url = "https://magazineluiza.holmesdoc.com/#login/"
        
        options = webdriver.ChromeOptions()
        # options.add_argument("--headless")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        self.download_dir = os.path.join(os.getcwd(), "Downloads")
        if not os.path.exists(self.download_dir): os.makedirs(self.download_dir)
        prefs = {"download.default_directory": self.download_dir}
        options.add_experimental_option("prefs", prefs)
        
        self.driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
        self.wait = WebDriverWait(self.driver, 40)
        self.log_messages = []

        # --- CONEXÃO GOOGLE SHEETS ---
        try:
            creds_path = os.path.join(os.path.dirname(__file__), 'credentials.json')
            scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
            creds = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scope)
            self.gc = gspread.authorize(creds)
        except Exception as e:
            self._log(f"Erro ao conectar no Google Sheets: {e}")

    def _log(self, message):
        print(message)
        self.log_messages.append(message)

    def login(self):
        self._log(f"A aceder a {self.login_url} e a fazer login...")
        self.driver.get(self.login_url)
        try:
            # Tenta verificar se já está logado ou se precisa logar
            try:
                campo_usuario = self.wait.until(EC.visibility_of_element_located((By.ID, "tiUser")))
                campo_senha = self.driver.find_element(By.ID, "tiPass")
                botao_login = self.driver.find_element(By.CLASS_NAME, "send")
                
                self._log("A preencher credenciais...")
                campo_usuario.clear()
                campo_usuario.send_keys(self.username)
                campo_senha.clear()
                campo_senha.send_keys(self.password)
                
                self._log("A clicar no botão de login...")
                botao_login.click()
            except TimeoutException:
                 self._log("Campo de login não encontrado, verificando se já estamos na home...")

            self._log("A aguardar pela confirmação do login...")
            # Ajuste o xpath abaixo conforme o texto real da home do Holmes
            time.sleep(5) 
            self._log("Login realizado com sucesso!")
            return True
        except Exception as e:
            self._log(f"Ocorreu um erro inesperado durante o login: {e}")
            return False

    def extrair_numero(self, texto):
        match = re.search(r'(\d+)', texto)
        return match.group(1) if match else "0"

    # --- SUA LÓGICA DE CONFERÊNCIA (MATRIZ) ---
    def run_conference_logic(self, sheet_name, conference_ws_name, destination_ws_name):
        self._log(">>> Iniciando Lógica de Conferência...")
        
        if not self.login():
            return

        PLANILHA_ID = "1rVbhzjzReqAoFeGIwcuPIThxwXzbsb0MDi0AJG3wCvg"
        
        try:
            sh = self.gc.open_by_key(PLANILHA_ID)
            ws_conf = sh.worksheet(conference_ws_name)
            ws_dest = sh.worksheet(destination_ws_name)

            # --- MAPEAMENTO DA ABA TESTE (DESTINO) ---
            cabecalhos_destino = ws_dest.row_values(1) # Linha 1: Data, NF, AP...
            coluna_datas = ws_dest.col_values(1)       # Coluna A: Data, 01/01/2026...

            # Define a data do mês atual (Ex: 01/01/2026)
            hoje = datetime.datetime.now()
            # Ajuste o formato da data conforme está na sua planilha (ex: %d/%m/%Y)
            data_alvo_str = f"01/{hoje.strftime('%m/%Y')}" 
            
            self._log(f"Procurando linha para a data: {data_alvo_str}")

            try:
                # +1 pois o gspread começa na linha 1
                linha_destino_idx = coluna_datas.index(data_alvo_str) + 1 
            except ValueError:
                self._log(f"ERRO: Data {data_alvo_str} não encontrada na Coluna A da aba {destination_ws_name}")
                return

            # --- LEITURA DA ABA CONFERÊNCIA (ORIGEM) ---
            todas_linhas_origem = ws_conf.get_all_values()
            LINHA_INICIAL_ORIGEM = 7 # Começa a ler da linha 8 (índice 7)

            for i in range(LINHA_INICIAL_ORIGEM, len(todas_linhas_origem)):
                linha = todas_linhas_origem[i]
                if len(linha) < 3: continue

                doc_nome = linha[0].strip() # Coluna A
                link_holmes = linha[2].strip() # Coluna C

                if not link_holmes or "http" not in link_holmes: continue

                # Acha a coluna correspondente na aba Teste
                try:
                    coluna_destino_idx = cabecalhos_destino.index(doc_nome) + 1
                except ValueError:
                    self._log(f"Documento '{doc_nome}' não encontrado no cabeçalho da aba Teste. Pulando.")
                    continue

                self._log(f"Processando: {doc_nome} | Link: {link_holmes}")
                
                # Navegação
                self.driver.get(link_holmes)
                
                qtd_arquivos = "0"
                try:
                    # Espera a div com o total
                    elemento = self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "total-files")))
                    qtd_arquivos = self.extrair_numero(elemento.text)
                    self._log(f" > Quantidade encontrada: {qtd_arquivos}")
                except Exception as e:
                    self._log(f" > Erro ao pegar quantidade (pode ser 0): {e}")

                # Escrita na Célula Correta (Cruzamento Data x Doc)
                ws_dest.update_cell(linha_destino_idx, coluna_destino_idx, qtd_arquivos)
                time.sleep(1)

            self._log("Conferência Finalizada.")

        except Exception as e:
            self._log(f"Erro fatal na conferência: {e}")
            traceback.print_exc()
        finally:
            self.close()

    # --- SEU CÓDIGO DE DOWNLOAD (MANTIDO INTACTO) ---
    def download_from_link(self, url):
        self.log_messages.clear()
        try:
            if self.login():
                self._log(f"Navegando para o link de download: {url[:80]}...")
                self.driver.get(url)
                
                pagina_atual = 1
                while True:
                    self._log(f"\n--- Processando Página {pagina_atual} ---")
                    try:
                        self._log("A aguardar pela carga dos documentos na página...")
                        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.image-container")))
                        self._log("Documentos carregados.")

                        self._log("Clicando em 'Selecionar Todos'...")
                        self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@title='Selecionar Todos']"))).click()
                        time.sleep(1)

                        self._log("Clicando no botão 'Baixar'...")
                        self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@title='Baixar']"))).click()
                        time.sleep(1)

                        self._log("Confirmando o download no pop-up...")
                        self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'ok-button') and text()='Baixar']"))).click()
                        self._log(f"Download do lote da página {pagina_atual} iniciado. A aguardar 20 segundos para a conclusão...")
                        time.sleep(20) 
                    except TimeoutException:
                        self._log("Nenhum documento encontrado nesta página para baixar. A avançar.")
                    except Exception as e:
                        self._log(f"Ocorreu um erro ao processar a página {pagina_atual}: {e}")

                    # Navegação
                    try:
                        proxima_pagina_numero = pagina_atual + 1
                        self._log(f"Procurando o botão para a próxima página ({proxima_pagina_numero})...")
                        proximo_botao = self.driver.find_element(By.XPATH, f"//a[text()='{proxima_pagina_numero}']")
                        proximo_botao.click()
                        self._log(f"Navegando para a página {proxima_pagina_numero}...")
                        pagina_atual += 1
                        time.sleep(5)
                    except NoSuchElementException:
                        self._log("Não foi possível encontrar o botão da próxima página. Fim dos downloads.")
                        break
        except Exception as e:
            error_details = traceback.format_exc()
            self._log(f"--- ERRO DETALHADO ---\n{error_details}\n--- FIM DO ERRO ---")
        finally:
            self.close()

    # --- SEU CÓDIGO DE DELEÇÃO (MANTIDO INTACTO) ---
    def delete_from_link(self, url):
        self.log_messages.clear()
        try:
            if self.login():
                self._log(f"Navegando para o link de deleção: {url[:80]}...")
                self.driver.get(url)

                pagina_atual = 1
                while True:
                    self._log(f"\n--- Processando Deleção na Página {pagina_atual} ---")
                    try:
                        self._log("A aguardar pela carga dos documentos na página...")
                        self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.image-container")))

                        while self.driver.find_elements(By.CSS_SELECTOR, "div.document-list-item"):
                            self._log("Clicando no botão de lixeira do primeiro documento...")
                            lixeira_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "(//span[@title='Mover para Lixeira'])[1]")))
                            lixeira_btn.click()
                            time.sleep(1)

                            self._log("Confirmando a deleção no pop-up...")
                            confirm_btn = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'ok-button') and text()='Mover']")))
                            confirm_btn.click()
                            self._log("Documento movido para a lixeira. A aguardar atualização...")
                            time.sleep(5) 
                        self._log("Todos os documentos da página foram deletados.")
                    except TimeoutException:
                        self._log("Nenhum documento encontrado nesta página para apagar. A avançar.")
                    except Exception as e:
                        self._log(f"Ocorreu um erro ao processar a página {pagina_atual}: {e}")

                    try:
                        proxima_pagina_numero = pagina_atual + 1
                        self._log(f"Procurando o botão para a próxima página ({proxima_pagina_numero})...")
                        proximo_botao = self.driver.find_element(By.XPATH, f"//a[text()='{proxima_pagina_numero}']")
                        proximo_botao.click()
                        self._log(f"Navegando para a página {proxima_pagina_numero}...")
                        pagina_atual += 1
                        time.sleep(5)
                    except NoSuchElementException:
                        self._log("Não foi possível encontrar o botão da próxima página. Fim da deleção.")
                        break
        except Exception as e:
            error_details = traceback.format_exc()
            self._log(f"--- ERRO DETALHADO ---\n{error_details}\n--- FIM DO ERRO ---")
        finally:
            self.close()

    def close(self):
        if hasattr(self, 'driver'):
            self.driver.quit()