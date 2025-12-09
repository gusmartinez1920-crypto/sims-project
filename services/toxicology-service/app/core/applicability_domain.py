# Arquivo: SIMS_Project/services/toxicology-service/app/core/applicability_domain.py
import logging
from typing import Dict, Any, Tuple
import numpy as np

logger = logging.getLogger('ApplicabilityDomain')
logger.setLevel(logging.INFO)

# NOTA: Em uma implementação real, o AD seria calculado usando métodos como:
# 1. Distância ao K-Nearest Neighbors (KNN) dos dados de treinamento.
# 2. Análise de Resíduos de Student (para modelos de regressão). [cite: 89]
# 3. Bounding box nos descritores.

# Simulação: Média e Desvio Padrão dos descritores dos dados de treinamento fictícios
TRAINING_DATA_STATS = {
    "MW": {"mean": 250.0, "std": 50.0},
    "LogP": {"mean": 3.0, "std": 1.5}
}

def check_domain_applicability(features: Dict[str, float]) -> Tuple[str, float]:
    """
    Determina se um conjunto de features cai dentro do Domínio de Aplicabilidade (AD) 
    dos dados de treinamento QSAR.
    
    Retorna (status_AD, índice_confiança).
    """
    
    # O Domínio de Aplicabilidade é um índice de confiança
    confidence_index = 1.0 # Começa com confiança total
    ad_status = "IN_DOMAIN"
    
    is_in_domain = True
    
    for key, stats in TRAINING_DATA_STATS.items():
        if key in features:
            value = features[key]
            # Usa a regra 3-sigma (3 desvios padrão) como uma borda simples para o AD
            lower_bound = stats['mean'] - 3 * stats['std']
            upper_bound = stats['mean'] + 3 * stats['std']
            
            if not (lower_bound <= value <= upper_bound):
                # Se uma feature estiver muito longe, a confiança cai
                confidence_index *= 0.7 
                ad_status = "OUT_OF_DOMAIN"
                is_in_domain = False
                logger.warning(f"⚠️ Feature '{key}' ({value:.2f}) está fora do AD (Limite: {lower_bound:.2f} a {upper_bound:.2f}).")

    if not is_in_domain:
        # Qualifica o risco e a validade científica. [cite: 89]
        logger.error(f"🚨 ESTRUTURA ATÍPICA: O resultado QSAR deve ser usado com cautela.")
        
    return ad_status, round(confidence_index, 2)