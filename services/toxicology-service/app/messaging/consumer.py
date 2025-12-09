# Arquivo: SIMS_Project/services/toxicology-service/app/messaging/consumer.py (ATUALIZADO)
import pika
import time
import os
import logging
import json
from typing import Dict, Any

# Importa a cadeia de valor científica
from app.core.descriptor_generation import generate_rdkit_descriptors
from app.core.qsar_modeling import predict_toxicity
from app.core.applicability_domain import check_domain_applicability

logger = logging.getLogger('QSAR_Consumer')
logger.setLevel(logging.INFO)

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
QUEUE_NAME = 'qsar_prediction_queue' 
RESULT_QUEUE_NAME = 'analysis_input_queue' # Fila onde o TSP enviará o resultado (pode ser a mesma fila de entrada do Analysis Service)


def publish_toxicity_result(result_data: Dict[str, Any]):
    """
    Publica o resultado final da toxicidade (Score + Confiança AD) no RabbitMQ.
    O Analysis Service consumirá este resultado para integrá-lo ao LCA/TCO.
    """
    connection = None
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=RABBITMQ_HOST)
        )
        channel = connection.channel()
        channel.queue_declare(queue=RESULT_QUEUE_NAME, durable=True)
        
        message_body = json.dumps(result_data).encode('utf-8')

        channel.basic_publish(
            exchange='',              
            routing_key=RESULT_QUEUE_NAME,
            body=message_body
        )
        logger.info(f"📤 Resultado QSAR (Job ID {result_data.get('job_id')}) publicado para o Analysis Service.")
        
    except pika.exceptions.AMQPConnectionError as e:
        logger.error(f"❌ Falha ao publicar o resultado QSAR: {e}")
        # Lógica de retry ou persistência em DB deve ser implementada aqui.
        
    finally:
        if connection:
            connection.close()


def process_qsar_request(body):
    """
    Executa a cadeia de valor QSAR: Features -> Predição -> AD -> Publicação.
    """
    try:
        request_data = json.loads(body.decode('utf-8'))
        job_id = request_data.get('job_id', 'UNKNOWN_JOB')
        smiles = request_data.get('data', {}).get('smiles')
        
        logger.info(f"🧪 Processando Job ID {job_id} para SMILES: {smiles}")

        if not smiles:
            logger.error("❌ SMILES não encontrado na requisição.")
            return

        # 1. Geração de Features (RDKit)
        features = generate_rdkit_descriptors(smiles)
        if features is None:
            return

        # 2. Domínio de Aplicabilidade (AD)
        ad_status, ad_confidence = check_domain_applicability(features)
        
        # 3. Predição QSAR
        prediction_result = predict_toxicity(smiles)
        
        if prediction_result is None:
            logger.error("❌ Predição QSAR falhou.")
            return
            
        risk_score, _ = prediction_result
        
        # 4. Construção do Resultado Final (Obrigatório incluir o AD status)
        final_result = {
            "job_id": job_id,
            "smiles": smiles,
            "risk_score": round(risk_score, 4),
            "ad_status": ad_status,
            "ad_confidence": ad_confidence,
            "status": "TOXICITY_COMPLETED",
        }
        
        logger.info(f"✅ Resultado QSAR/AD para {job_id}: Score={risk_score:.4f}, AD={ad_status}.")
        
        # 5. Publicação do Resultado de Volta (para o Analysis Service)
        publish_toxicity_result(final_result)
        
    except json.JSONDecodeError:
        logger.error("❌ Erro ao decodificar JSON da mensagem.")
    except Exception as e:
        logger.error(f"❌ Erro Crítico no processamento da requisição {job_id}: {e}")

# ... (O restante da lógica do Consumidor - callback, start_consuming - permanece inalterado)

def callback(ch, method, properties, body):
    process_qsar_request(body)
    ch.basic_ack(delivery_tag=method.delivery_tag)
    logger.info("ACK enviado. Pronto para a próxima tarefa QSAR.")
    
# ... (Função start_consuming permanece inalterada)
def start_consuming():
    # ... (código para iniciar a conexão e consumo, como fornecido anteriormente)
    try:
        # Lógica de conexão (omitida para brevidade)
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
        logger.info('🔬 Aguardando por requisições QSAR.')
        channel.start_consuming()

    except pika.exceptions.AMQPConnectionError as e:
        logger.error(f"Não foi possível conectar ao RabbitMQ. Erro: {e}")
        time.sleep(5)
        start_consuming() 
    except KeyboardInterrupt:
        logger.info("Consumidor desligado pelo usuário.")
    finally:
        if 'connection' in locals() and connection.is_open:
            connection.close()


if __name__ == '__main__':
    start_consuming()