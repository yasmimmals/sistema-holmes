import requests
import os
import urllib.parse
import urllib3
import json
from typing import List

# Desativa avisos de segurança SSL (necessário para a rede Magalu)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class HolmesClient:
    def __init__(self):
        # Tokens e Client ID que deram certo na busca
        self.client_id = "4a04687e308836101a62c9852e195769a12fa8a3"
        self.api_token = "981d74e6-c020-4821-bb87-d9534fb1843f"
        
        self.base_site = "https://magazineluiza.holmesdoc.com"
        self.api_search = f"{self.base_site}/holmes/api/search"
        self.api_download = f"{self.base_site}/holmes/api/document/download"
        self.api_delete = f"{self.base_site}/holmes/api/document/delete"

    def preparar_ids_pela_url(self, url_holmes: str) -> List[str]:
        try:
            print(f"🔗 Processando URL: {url_holmes[:60]}...")
            
            # Caso seja URL de preview individual
            if "/preview/" in url_holmes:
                doc_id = url_holmes.split("/preview/")[1].split("/")[0]
                return [doc_id]
            
            # Caso seja URL de busca (Grid)
            parte_busca = url_holmes.split('#search/')[1].split('/p1')[0]
            query = urllib.parse.unquote(urllib.parse.unquote(parte_busca))
            
            headers = {"clientId": self.client_id, "accessToken": self.api_token}
            res = requests.post(self.api_search, headers=headers, params={"start": 0, "rows": 1000}, data={"query": query}, verify=False)
            
            if res.status_code == 200:
                docs = res.json().get('response', {}).get('docs', [])
                ids = [str(d.get('_document')) for d in docs if '_document' in d]
                print(f"✅ IDs encontrados: {len(ids)}")
                return ids
            return []
        except Exception as e:
            print(f"❌ Erro ao extrair IDs: {e}")
            return []

    def executar_download(self, lista_ids: List[str], pasta_destino: str):
        """Função de download corrigida"""
        if not os.path.exists(pasta_destino):
            os.makedirs(pasta_destino)

        print(f"📥 Iniciando download de {len(lista_ids)} documentos...")
        contagem = {"sucesso": 0, "erro": 0}
        headers = {"clientId": self.client_id, "accessToken": self.api_token, "X-Requested-With": "XMLHttpRequest"}
        
        for doc_id in lista_ids:
            try:
                # Tentativa de download direto via versionId
                url = f"{self.api_download}?versionId={doc_id}&accessToken={self.api_token}&clientId={self.client_id}"
                res = requests.get(url, headers=headers, verify=False, stream=True, timeout=20)
                
                if res.status_code == 200 and len(res.content) > 1000:
                    with open(os.path.join(pasta_destino, f"{doc_id}.pdf"), 'wb') as f:
                        f.write(res.content)
                    print(f"✅ ID {doc_id} baixado.")
                    contagem["sucesso"] += 1
                else:
                    print(f"❌ ID {doc_id} falhou (Status {res.status_code})")
                    contagem["erro"] += 1
            except:
                contagem["erro"] += 1
        return contagem

    def executar_exclusao(self, lista_ids: List[str]):
        """Nova função para Remoção em Massa"""
        print(f"🗑️ Iniciando exclusão de {len(lista_ids)} documentos...")
        contagem = {"sucesso": 0, "erro": 0}
        headers = {
            "clientId": self.client_id, 
            "accessToken": self.api_token,
            "Content-Type": "application/json"
        }
        
        for doc_id in lista_ids:
            try:
                # O Holmes costuma deletar via POST enviando o documentId
                payload = {"documentId": doc_id}
                res = requests.post(self.api_delete, headers=headers, json=payload, verify=False, timeout=20)
                
                if res.status_code in [200, 204]:
                    print(f"🚮 Documento {doc_id} excluído com sucesso!")
                    contagem["sucesso"] += 1
                else:
                    print(f"🔴 Erro ao excluir {doc_id} (Status {res.status_code})")
                    contagem["erro"] += 1
            except Exception as e:
                print(f"⚠️ Falha no ID {doc_id}: {e}")
                contagem["erro"] += 1
        return contagem