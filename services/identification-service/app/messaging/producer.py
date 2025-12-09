# Arquivo: SIMS_Project/services/identification-service/app/messaging/producer.py
import pika
import os
import json
import logging
from typing import Dict, Any

logger = logging.getLogger('LCA_Producer')
logger.setLevel(logging.INFO)

# Variáveis de Ambiente (o host 'rabbitmq' é resolvido pelo Docker Compose)
RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
QUEUE_NAME = 'lca_analysis_queue' # A fila para o Analysis Service

def publish_lca_request(data: Dict[str, Any], job_id: str):
    """
    Publica uma requisição de análise LCA/TCO na fila do RabbitMQ.
    """
    connection = None
    try:
        logger.info(f"🔗 Tentando conectar ao RabbitMQ em: {RABBITMQ_HOST}")
        
        # Conexão síncrona bloqueante.
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=RABBITMQ_HOST)
        )
        channel = connection.channel()

        # Garante que a fila exista.
        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        # Prepara a mensagem JSON
        message_body = json.dumps({
            "job_id": job_id,
            "data": data
        })

        # Publica a mensagem
        channel.basic_publish(
            exchange='',              # Usamos o exchange padrão (default)
            routing_key=QUEUE_NAME,   # A fila é a chave de roteamento
            body=message_body.encode('utf-8'),
            properties=pika.BasicProperties(
                delivery_mode=pika.DeliveryMode.Transient, # Mensagem persistente
                correlation_id=job_id # Para rastreamento
            )
        )
        logger.info(f"✉️ Mensagem JOB ID {job_id} publicada com sucesso na fila '{QUEUE_NAME}'.")
        return True

    except pika.exceptions.AMQPConnectionError as e:
        logger.error(f"❌ Falha ao conectar ou publicar no RabbitMQ: {e}")
        return False
        
    finally:
        if connection:
            connection.close()