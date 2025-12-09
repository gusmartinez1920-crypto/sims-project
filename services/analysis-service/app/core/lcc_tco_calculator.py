# Arquivo: SIMS_Project/services/analysis-service/app/core/lcc_tco_calculator.py
import logging
from typing import Dict, Any, Tuple

logger = logging.getLogger('LCCTCOCalculator')
logger.setLevel(logging.INFO)

# --- Fases do Modelo TCO (Baseado no Relatório) ---
# Fase 1: Identificação e categorização dos componentes de custo [cite: 104]
# Fase 2: Análise do ciclo de vida do produto [cite: 104]

def calculate_life_cycle_costing(acquisition_cost: float, operational_data: Dict[str, float]) -> float:
    """
    Calcula o Custo do Ciclo de Vida (LCC) seguindo a metodologia (ISO ou openLCA).
    
    O LCC inclui custos de compra, custos operacionais e custos/receitas de fim de vida[cite: 102].
    """
    
    # 1. Custos de Aquisição e Logística (obtidos do CSM)
    logistics_cost = operational_data.get('logistics_cost', 0.0)
    
    # 2. Custos Operacionais
    energy_cost = operational_data.get('energy_consumption_kwh', 0) * operational_data.get('energy_price_per_kwh', 0.15)
    maintenance_cost = operational_data.get('annual_maintenance_pct', 0.05) * acquisition_cost
    
    # 3. Custos de Fim de Vida (ex: Descarte ou Receita de Reciclagem)
    disposal_cost = operational_data.get('disposal_cost', 500.0)
    
    total_lcc = acquisition_cost + logistics_cost + energy_cost + maintenance_cost + disposal_cost
    
    logger.info(f"💰 LCC calculado: {total_lcc:.2f}")
    return total_lcc

def calculate_total_cost_of_ownership(material_data: Dict[str, Any], lifecycle_years: int = 5) -> Tuple[float, Dict]:
    """
    Implementa o algoritmo customizado de TCO, alinhando compras com objetivos da empresa.
    
    Este cálculo é abrangente e gera um dado de custo robusto para comparação.
    """
    
    # Simula a obtenção de dados econômicos do Identification Service (CSM) [cite: 63]
    acquisition = material_data.get('initial_cost', 100000.0)
    operational = material_data.get('operational_profile', {})
    
    # Aplica o LCC em um período de ciclo de vida (Fase 2 da análise TCO) [cite: 104]
    lcc_annual = calculate_life_cycle_costing(acquisition, operational)
    
    # O TCO, para simplificação, será o LCC anual estendido ao ciclo de vida
    total_tco = lcc_annual * lifecycle_years
    
    # O TCO deve considerar todos os custos ao longo do ciclo de vida do produto.
    
    tco_breakdown = {
        "Acquisition": acquisition,
        "Total_Operational_Cost": (lcc_annual - acquisition) * lifecycle_years,
        "Total_TCO": total_tco
    }
    
    logger.info(f"💲 TCO calculado para {lifecycle_years} anos: {total_tco:.2f}")
    
    return total_tco, tco_breakdown

# Exemplo de Uso
if __name__ == '__main__':
    mock_data = {
        'initial_cost': 250000.0,
        'operational_profile': {
            'logistics_cost': 5000.0,
            'energy_consumption_kwh': 15000,
            'energy_price_per_kwh': 0.12,
            'annual_maintenance_pct': 0.03,
            'disposal_cost': 10000.0
        }
    }
    tco_score, breakdown = calculate_total_cost_of_ownership(mock_data, 10)
    print(f"TCO Final: {tco_score}")