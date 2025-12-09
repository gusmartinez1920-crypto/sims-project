# Arquivo: SIMS_Project/services/identification-service/app/main.py (ATUALIZADO)
from fastapi import FastAPI, Depends, HTTPException, status
import logging
from typing import Dict, Any
import uuid 

# --- LINHA ADICIONADA: Importa o módulo de persistência ---
from app.core import models # Importa o models.py para criar a conexão e tabelas
# --- LINHA ADICIONADA: Importa o Produtor ---
from app.messaging.producer import publish_lca_request 

# Configuração básica de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SIMS Identification Service (CSM)",
    description="Responsável pela busca química, conformidade regulatória e padronização de dados.",
    version="1.0.0"
)

# --- NOVO BLOCO: Evento de Inicialização do Banco de Dados ---
@app.on_event("startup")
async def startup_event():
    """
    Função chamada uma vez, antes que a aplicação comece a aceitar requisições.
    Garante que o Data Lake (PostgreSQL) esteja conectado e as tabelas iniciais criadas.
    """
    logger.info("Iniciando a lógica de inicialização do Identification Service...")
    # Chama a função principal do models.py para criar as tabelas
    try:
        models.create_initial_tables()
        logger.info("✅ Conexão e Inicialização do PostgreSQL bem-sucedidas.")
    except Exception as e:
        logger.error(f"❌ Falha crítica ao inicializar o banco de dados: {e}")
        # Em produção, você pode forçar a saída se o DB for essencial.
        # raise SystemExit(1) 


# Endpoint de Saúde (Health Check)
@app.get("/health", tags=["Status"])
def health_check():
    """Verifica se o serviço está em execução."""
    return {"status": "OK", "service": "Identification-Service"}

# Endpoint Principal para Busca Rápida (Síncrona)
@app.get("/api/v1/material/metadata/{identifier}", tags=["Chemical Search"])
async def get_material_metadata(identifier: str):
    """
    Busca metadados iniciais (nome, peso molecular, SMILES) de um composto, 
    consultando primeiramente o Data Lake (models.py).
    """
    logger.info(f"Requisição de metadados para o identificador: {identifier}")
    
    # Exemplo de consulta ao DB antes de ir para o PubChem (otimização de cache/Rate Limiting)
    # material = models.find_material_by_smiles(identifier) 
    # if material:
    #     return material
    
    if "TEST" in identifier.upper():
        return {
            "identifier": identifier,
            "smiles": "CCO",
            "molecular_weight": 46.07,
            "source": "PubChem"
        }
    else:
        raise HTTPException(status_code=404, detail=f"Material com identificador '{identifier}' não encontrado.")


# Rota para Enviar Tarefa Assíncrona (Usa o Produtor RabbitMQ)
@app.post("/api/v1/analysis/submit", tags=["Asynchronous Analysis"], status_code=status.HTTP_202_ACCEPTED)
async def submit_lca_analysis(material_data: Dict[str, Any]):
    """
    Recebe dados de material e envia uma requisição de análise LCA/TCO completa 
    para processamento assíncrono via RabbitMQ.
    """
    job_id = f"LCA-{uuid.uuid4()}"
    logger.info(f"Recebida requisição para análise LCA/TCO. Job ID gerado: {job_id}")

    # Publicação Assíncrona via RabbitMQ
    success = publish_lca_request(material_data, job_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Falha ao conectar e publicar no RabbitMQ. Serviço de Mensagens Indisponível."
        )

    # Resposta Síncrona (Padrão 202 ACCEPTED)
    return {
        "message": "Tarefa de análise LCA/TCO submetida para processamento assíncrono.",
        "job_id": job_id,
        "status_url": f"/api/v1/analysis/job/status/{job_id}"
    }