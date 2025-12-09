# Arquivo: SIMS_Project/services/analysis-service/app/messaging/consumer.py (Foco na Integração)
import pika
import time
import os
import json
import logging
from typing import Dict, Any

# Importa os módulos de cálculo do core
# from app.core.lca_engine import run_lca_simulation # (Para iniciar LCA)
# from app.core.lcc_tco_calculator import calculate_total_cost_of_ownership # (Para calcular TCO)
# from app.core.recommendation_engine import generate_material_recommendations # (Para recomendar)

logger = logging.getLogger('LCA_Consumer')
logger.setLevel(logging.INFO)

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
WORK_QUEUE_NAME = 'scientific_work_queue' # Fila de trabalho

# --- Lógica de Integração e Pontuação (Matriz Multi-Critério) ---

def calculate_sustainability_score_card(lca_score: float, tco_score: float, risk_score: float, ad_confidence: float) -> Tuple[float, Dict]:
    """
    Implementa o sistema de pontuação agregada (Score Card Único)
    [cite_start]que traduz os resultados complexos de LCA, TCO e Toxicidade em um índice interpretável. [cite: 130, 131]
    
    [cite_start]A sustentabilidade requer a inclusão de aspectos econômicos (TCO) junto ao impacto ambiental (LCA) e risco (Toxicidade). [cite: 99]
    """
    
    # 1. Normalização e Pesos (Exemplo de Matriz de Integração)
    # A pontuação final é uma média ponderada.
    [cite_start]WEIGHT_LCA = 0.40  # Impacto Ambiental (LCA) [cite: 127]
    [cite_start]WEIGHT_TCO = 0.35  # Viabilidade Econômica (TCO) [cite: 128]
    [cite_start]WEIGHT_RISK = 0.25 # Risco Químico (TSP/RCS) [cite: 129]
    
    # Normalização: Converter scores (onde menor é melhor) para 0-100 (onde maior é melhor).
    # Simulação de normalização simples:
    # LCA: Assume que 100 kg CO2-eq é o baseline ruim (Score 0).
    normalized_lca = max(0, 100 - lca_score) 
    
    # TCO: Assume que 500k USD é o baseline ruim.
    normalized_tco = max(0, 100 - (tco_score / 5000)) 
    
    # Risco: Score já está em 0.0-1.0 (onde 1.0 é pior). Inverte.
    normalized_risk = (1.0 - risk_score) * 100 
    
    # 2. Índice Agregado (Score Card Único)
    final_sustainability_index = (
        (normalized_lca * WEIGHT_LCA) +
        (normalized_tco * WEIGHT_TCO) +
        (normalized_risk * WEIGHT_RISK)
    )
    
    # 3. Penalidade por Baixa Confiança (Domínio de Aplicabilidade - AD)
    # [cite_start]A previsão deve ser qualificada pelo status do AD. [cite: 160, 161]
    if ad_confidence < 0.8:
        penalty = (1.0 - ad_confidence) * 20 # Penalidade maior
        final_sustainability_index -= penalty
        logger.warning(f"⚠️ Penalidade aplicada devido à baixa Confiança AD ({ad_confidence:.2f}).")
        
    final_sustainability_index = max(0, min(100, final_sustainability_index))
    
    breakdown = {
        "index_score": round(final_sustainability_index, 2),
        "lca_component": round(normalized_lca, 2),
        "tco_component": round(normalized_tco, 2),
        "risk_component": round(normalized_risk, 2),
    }
    
    return final_sustainability_index, breakdown


def integrate_toxicity_result(result: Dict[str, Any]):
    """
    Lida com o resultado QSAR/AD que chega do Toxicology Service (M2).
    Integra o score de risco ao LCA/TCO e finaliza a análise multi-critério.
    """
    job_id = result.get('job_id')
    risk_score = result.get('risk_score', 0.5)
    ad_confidence = result.get('ad_confidence', 0.5)
    
    logger.info(f"🧪 Recebido Resultado QSAR para Job ID: {job_id}. Score: {risk_score:.2f}, Confiança AD: {ad_confidence:.2f}.")
    
    # --- SIMULAÇÃO DE DADOS LCA/TCO CALCULADOS EM PARALELO ---
    # Em uma implementação real, estes dados seriam buscados do DB.
    lca_data = 15.5  # Simulação: kg CO2-eq/kg (melhor que 100.0)
    tco_data = 250000.0 # Simulação: USD total (melhor que 500k)

    # 1. Cálculo da Pontuação Final Multi-Critério
    final_index, breakdown = calculate_sustainability_score_card(
        lca_score=lca_data, 
        tco_score=tco_data, 
        risk_score=risk_score, 
        ad_confidence=ad_confidence
    )

    # 2. Geração de Recomendações (Otimização)
    # recommendations = generate_material_recommendations(..., lca_data, tco_data)
    
    # 3. Finalização e Persistência do Resultado Final
    final_payload = {
        "job_id": job_id,
        "final_sustainability_score": final_index,
        "score_breakdown": breakdown,
        "status": "COMPLETED",
        "timestamp": datetime.now().isoformat()
    }

    logger.info(f"🎉 Análise Multi-Critério COMPLETA para {job_id}. Score Final: {final_index:.2f}/100.")
    # Persistir final_payload no Data Lake (PostgreSQL) para que o Dashboard (M5) possa consultá-lo.
    
    # (db_client.save_final_report(final_payload))


def process_initial_request(data: Dict[str, Any]):
    """
    Lida com a requisição inicial do cliente (M1), iniciando as tarefas LCA e QSAR.
    """
    job_id = data.get('job_id')
    smiles = data.get('data', {}).get('smiles')
    
    logger.info(f"🧬 Recebida requisição inicial para Job ID: {job_id}. Disparando QSAR e LCA.")

    # 1. Publicar Tarefa QSAR (para o Módulo 2)
    # (Em uma implementação real, o Analysis Service atuaria aqui como splitter/router)
    # ... publish_task(qsar_task, 'qsar_prediction_queue') 
    
    logger.info("📤 Tarefa QSAR publicada para o Serviço de Toxicologia.")

    # 2. Iniciar Simulação LCA/TCO (Módulo 4)
    # ... run_lca_simulation(job_id, data) 
    
    logger.info("⏳ Simulação LCA/TCO iniciada. Aguardando resultados QSAR para integração.")
    # Persiste o status como 'LCA_IN_PROGRESS'

def process_analysis_message(body):
    """
    Função principal que roteia a mensagem com base no seu tipo.
    """
    try:
        data = json.loads(body.decode('utf-8'))
        
        # O roteamento aqui é baseado no 'status' ou 'task_type'
        if data.get('status') == "TOXICITY_COMPLETED":
            # Mensagem chegando do Toxicology Service
            integrate_toxicity_result(data)
        elif data.get('task_type') == "INITIAL_REQUEST":
            # Mensagem chegando do Identification Service
            process_initial_request(data)
        else:
            logger.warning(f"Mensagem de tipo desconhecido/não roteável recebida: {data}")
            
    except json.JSONDecodeError:
        logger.error("❌ Erro ao decodificar JSON da mensagem.")
    except Exception as e:
        logger.error(f"❌ Erro Crítico no roteamento da mensagem: {e}")

# ... (As funções callback, start_consuming e __main__ permanecem inalteradas)
def callback(ch, method, properties, body):
    process_analysis_message(body)
    ch.basic_ack(delivery_tag=method.delivery_tag)
    logger.info("ACK enviado. Pronto para a próxima tarefa de Análise.")

# ...
def start_consuming():
    # ... (código para iniciar a conexão e consumo) ...
    pass # Implementação detalhada está em etapa anterior

if __name__ == '__main__':
    start_consuming()