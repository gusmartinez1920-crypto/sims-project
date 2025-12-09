# Arquivo: SIMS_Project/services/analysis-service/app/main.py
import threading
from fastapi import FastAPI, HTTPException
import logging
from typing import Dict, Any, Optional
import time

# Importa o consumidor RabbitMQ que acabamos de criar
from app.messaging import consumer 

# Configuração de Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('AnalysisService')

# Inicializa a aplicação FastAPI
app = FastAPI(
    title="SIMS Analysis Service (LCA Engine)",
    description="Motor de cálculo assíncrono para Avaliação do Ciclo de Vida (LCA) e Custo do Ciclo de Vida (LCC/TCO).",
    version="1.0.0"
)


# --- 1. Inicialização do Consumidor Assíncrono (Startup) ---

def start_consumer_thread():
    """Função para iniciar o consumidor RabbitMQ em loop infinito."""
    consumer.start_consuming()

@app.on_event("startup")
async def startup_event():
    """
    Evento disparado ao iniciar a aplicação.
    Lança o consumidor RabbitMQ em uma thread separada.
    """
    logger.info("Iniciando a lógica de inicialização do Analysis Service...")
    
    # Inicia o Consumidor de RabbitMQ em uma thread separada (daemon=True)
    # Isso garante que ele não bloqueie o servidor web (FastAPI/Uvicorn).
    consumer_thread = threading.Thread(target=start_consumer_thread, daemon=True)
    consumer_thread.start()
    logger.info("✅ Consumidor LCA Assíncrono (RabbitMQ) iniciado em thread de background.")
    
    logger.info("⏳ Aguardando a inicialização completa do serviço de mensagens e BD...")
    time.sleep(5) 


# --- 2. Endpoints Síncronos (Status e Health Check) ---

# Endpoint de Saúde (Health Check)
@app.get("/health", tags=["Status"])
def health_check():
    """Verifica se o serviço está em execução."""
    return {"status": "OK", "service": "Analysis-Service", "consumer_status": "Running in background"}

# Endpoint para Polling do Status da Tarefa LCA/TCO
@app.get("/api/v1/analysis/job/status/{job_id}", tags=["Analysis"])
async def get_job_status(job_id: str):
    """
    Permite que o API Gateway consulte o status de uma tarefa LCA/TCO enviada.
    O status é tipicamente consultado no Data Lake (PostgreSQL).
    """
    logger.info(f"Requisição de status para o Job ID: {job_id}")
    
    # Dados Mockados para o placeholder
    if job_id == "LCA-123":
        return {
            "job_id": job_id,
            "status": "PROCESSING",
            "progress": 75,
            "submitted_at": "2025-11-27T10:00:00Z"
        }
    elif job_id == "LCA-999":
        return {
            "job_id": job_id,
            "status": "COMPLETED",
            "progress": 100,
            "final_score": 45.2,
            "submitted_at": "2025-11-27T08:00:00Z"
        }
    else:
        raise HTTPException(status_code=404, detail=f"Job ID '{job_id}' não encontrado.")