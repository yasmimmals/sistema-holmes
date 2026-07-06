import requests
import os
import urllib.parse
import urllib3
import time
from typing import List
from datetime import datetime
import calendar

# Importa o mapeamento de naturezas
try:
    from config_naturezas import MAPA_NATUREZAS
except ImportError:
    MAPA_NATUREZAS = {}
    print("⚠️ Erro: config_naturezas.py não encontrado.")

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class HolmesClient:
    def __init__(self):
        # Esse client_id fixo abaixo vai ser ignorado, mas mantive por segurança.
        # Agora o sistema usará o client_id dinâmico salvo no banco pelo usuário.
        self.client_id = "4a04687e308836101a62c9852e195769a12fa8a3"
        self.base_site = "https://magazineluiza.holmesdoc.com"
        
        # URLs
        self.api_search = f"{self.base_site}/holmes/api/search"
        self.api_download = f"{self.base_site}/holmes/api/download"
        self.api_document = f"{self.base_site}/holmes/api/document" # <-- Usada para exclusão agora

    def contar_documentos_por_natureza(self, nome_planilha: str, user_token: str, client_id: str) -> int:
        """Lógica para CONFERÊNCIA: Soma as naturezas do grupo no mês atual."""
        naturezas_reais = MAPA_NATUREZAS.get(nome_planilha, [])
        agora = datetime.now()
        ultimo_dia = calendar.monthrange(agora.year, agora.month)[1]
        dt_ini = f"{agora.year}{agora.month:02d}01"
        dt_fim = f"{agora.year}{agora.month:02d}{ultimo_dia}"

        headers = {"clientId": client_id, "accessToken": user_token}
        params = {"start": 0, "rows": 0} 
        total_acumulado = 0

        if not naturezas_reais:
            naturezas_reais = ["*"] if nome_planilha == "Total" else [nome_planilha]

        for nat in naturezas_reais:
            query = f'+_nature:"{nat}" +_uploaddate:"[{dt_ini} TO {dt_fim}]"'
            if nat == "*": query = f'+_nature:* +_uploaddate:"[{dt_ini} TO {dt_fim}]"'
            
            try:
                res = requests.post(self.api_search, headers=headers, params=params, data={"query": query}, verify=False, timeout=20)
                if res.status_code == 200:
                    total_acumulado += res.json().get('response', {}).get('numFound', 0)
                elif res.status_code == 404:
                    print(f"   ❌ 404 na natureza: '{nat}'")
            except Exception as e:
                print(f"   ⚠️ Erro em '{nat}': {e}")
        return total_acumulado

    def preparar_ids_pela_url(self, url_holmes: str, user_token: str, client_id: str) -> List[dict]:
        """Captura IDs para as rotas de DOWNLOAD e REMOÇÃO."""
        try:
            if "/preview/" in url_holmes:
                doc_id = url_holmes.split("/preview/")[1].split("/")[0]
                query = f"+_document:{doc_id}"
            else:
                parte_split = url_holmes.split('#search/')
                if len(parte_split) < 2: return []
                query = urllib.parse.unquote(urllib.parse.unquote(parte_split[1].split('/p1')[0]))

            headers = {"clientId": client_id, "accessToken": user_token}
            params = {"start": 0, "rows": 1000, "sortBy": "_uploaddate", "order": "DESC"}
            res = requests.post(self.api_search, headers=headers, params=params, data={"query": query}, verify=False)
            
            if res.status_code == 200:
                docs = res.json().get('response', {}).get('docs', [])
                return [{"doc_id": d.get('_document'), "version_id": d.get('_documentversionid')} for d in docs if d.get('_document')]
            return []
        except Exception as e:
            print(f"❌ Erro IDs: {e}")
            return []

    def executar_download(self, lista_docs: List[dict], pasta_destino: str, user_token: str, client_id: str):
        """Executa o download real (10 em 10)."""
        if not os.path.exists(pasta_destino): os.makedirs(pasta_destino)
        contagem = {"sucesso": 0, "erro": 0}
        headers = {"clientId": client_id, "accessToken": user_token}

        for i, doc in enumerate(lista_docs):
            if i > 0 and i % 10 == 0: time.sleep(5)
            try:
                url = f"{self.api_download}?versionId={doc['version_id']}"
                res = requests.get(url, headers=headers, verify=False, stream=True, timeout=30)
                if res.status_code == 200:
                    with open(os.path.join(pasta_destino, f"{doc['doc_id']}.pdf"), 'wb') as f:
                        f.write(res.content)
                    contagem["sucesso"] += 1
                else: contagem["erro"] += 1
            except: contagem["erro"] += 1
        return contagem

    def executar_exclusao(self, lista_docs: List[dict], user_token: str, client_id: str):
        """
        Deleta documentos em massa no Holmes seguindo a collection do Leandro.
        Instruções atendidas:
        - URL usa o documentId e não o versionId.
        - Método é POST.
        - Body da requisição é form-data contendo _method=DELETE.
        """
        contagem = {"sucesso": 0, "erro": 0}
        
        headers = {
            "clientId": client_id,
            "accessToken": user_token
        }

        for i, doc in enumerate(lista_docs):
            if i > 0 and i % 10 == 0: time.sleep(2)
            
            try:
                doc_id = doc['doc_id']
                # URL no formato: https://magazineluiza.holmesdoc.com/holmes/api/document/{{documentId}}
                url_final = f"{self.api_document}/{doc_id}"
                
                # Payload form-data com o método DELETE
                payload = {
                    "_method": "DELETE"
                }
                
                res = requests.post(url_final, headers=headers, data=payload, verify=False, timeout=20)
                
                if res.status_code in [200, 204]:
                    contagem["sucesso"] += 1
                else:
                    print(f"⚠️ Erro ao deletar {doc_id}: {res.status_code} - {res.text}")
                    contagem["erro"] += 1
            except Exception as e:
                print(f"❌ Falha crítica ao deletar {doc.get('doc_id')}: {e}")
                contagem["erro"] += 1
                
        return contagem