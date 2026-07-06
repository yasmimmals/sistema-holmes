from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel
from holmes_client import HolmesClient

app = FastAPI()
client = HolmesClient()

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RequestData(BaseModel):
    url: str
    pasta_destino: str = "" # Pasta é opcional para o delete

@app.post("/api/download")
async def endpoint_download(data: RequestData):
    ids = client.preparar_ids_pela_url(data.url)
    if not ids: return {"status": "error", "message": "Nada encontrado"}
    res = client.executar_download(ids, data.pasta_destino)
    return {"status": "success", "detalhes": res}

@app.post("/api/delete-mass")
async def endpoint_delete(data: RequestData):
    ids = client.preparar_ids_pela_url(data.url)
    if not ids: return {"status": "error", "message": "Nenhum documento encontrado para excluir."}
    
    print(f"📢 Preparando para excluir {len(ids)} documentos...")
    res = client.executar_exclusao(ids)
    return {"status": "success", "detalhes": res}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=5001)