# Arquivo: SIMS_Project/services/analysis-service/app/core/lca_engine.py
import brightway2 as bw
import logging
from typing import Dict, Any, Optional, Tuple

logger = logging.getLogger('LCAEngine')
logger.setLevel(logging.INFO)

# --- Configuração do Banco de Dados Brightway ---
PROJECT_NAME = "SIMS_LCA_Database"
DEFAULT_DB_NAME = "ecoinvent_38_simulated"

def setup_lca_project():
    """Garante que o projeto Brightway esteja inicializado e o banco de dados pronto."""
    try:
        if PROJECT_NAME not in bw.projects:
            # Cria o projeto se não existir
            bw.projects.create_project(PROJECT_NAME, exist_ok=True)
            logger.info(f"✅ Projeto Brightway '{PROJECT_NAME}' criado.")
        
        bw.projects.set_current(PROJECT_NAME)
        
        if DEFAULT_DB_NAME not in bw.databases:
            # Simula a importação de um banco de dados de inventário (processo demorado na prática)
            logger.warning(f"⚠️ Banco de dados LCA '{DEFAULT_DB_NAME}' não encontrado. Criando base de dados mockada.")
            
            # Cria um banco de dados de placeholder
            db = bw.Database(DEFAULT_DB_NAME)
            db.write({
                ('sims', 'material_production'): {
                    'name': 'material production (sims)',
                    'unit': 'kilogram',
                    'exchanges': [
                        # Exemplo de fluxo: CO2 emitido por kg de material
                        {'input': ('sims', 'co2_emission'), 'amount': 1.5, 'type': 'production'},
                        {'input': ('biosphere3', 'carbon dioxide'), 'amount': 2.0, 'type': 'biosphere'},
                    ]
                },
                ('biosphere3', 'carbon dioxide'): {
                    'name': 'carbon dioxide',
                    'unit': 'kilogram',
                    'type': 'biosphere'
                },
                ('sims', 'co2_emission'): {
                    'name': 'CO2 emission',
                    'unit': 'kilogram',
                    'type': 'emission'
                }
            })
            # Importação de métodos de avaliação de impacto (ex: ReCiPe, CML)
            bw.methods.add_methods_to_project() 

        logger.info("✅ Configuração do Projeto LCA concluída.")
        
    except Exception as e:
        logger.error(f"❌ Erro na configuração do Brightway: {e}")
        raise

def calculate_material_impact(material_id: str, quantity: float = 1.0) -> Optional[Tuple[float, Dict]]:
    """
    Executa a Avaliação do Ciclo de Vida (LCA) para um material.
    
    Args:
        material_id: O identificador do material (ex: ID de processo Brightway).
        quantity: A unidade funcional (ex: 1.0 kg).
        
    Returns:
        O Score LCA Agregado (ex: GWP) e todos os scores de impacto.
    """
    try:
        # Garante que o projeto esteja configurado
        setup_lca_project() 
        
        # 1. Definição do Processo (Busca pelo material)
        # Em uma implementação real, buscaríamos o processo LCA usando o material_id do PostgreSQL
        target_process = bw.get_activity(('sims', 'material_production')) 
        
        # 2. Definição da Unidade Funcional
        functional_unit = {target_process: quantity}
        
        # 3. Definição do Método de Avaliação (Ex: GWP)
        # O Potencial de Aquecimento Global (Global Warming Potential - GWP) é um indicador chave.
        gwp_method = ('IPCC 2013', 'climate change', 'GWP 100a') 
        
        # 4. Execução da LCA
        lca = bw.LCA(functional_unit, gwp_method)
        lca.lci() # Life Cycle Inventory
        lca.lcia() # Life Cycle Impact Assessment
        
        gwp_score = lca.score
        
        # 5. Mapeamento de todos os Scores (para o dashboard)
        all_scores = {}
        for method in bw.methods:
             if 'GWP' in method[2]: # Apenas GWP, para evitar sobrecarga de cálculo
                 lca = bw.LCA(functional_unit, method)
                 lca.lci()
                 lca.lcia()
                 all_scores[method[2]] = lca.score

        logger.info(f"✅ Cálculo LCA concluído. GWP Score: {gwp_score:.4f} kg CO2-eq/kg.")
        
        # Retorna o score principal e o mapeamento detalhado dos impactos
        return gwp_score, all_scores
        
    except Exception as e:
        logger.error(f"❌ Falha na execução do cálculo LCA: {e}")
        return None

# Exemplo de Uso
if __name__ == '__main__':
    score, detailed_scores = calculate_material_impact('sims:material_production', 1.0)
    if score:
        print(f"LCA Score Principal (GWP): {score}")
        print(f"Scores Detalhados: {detailed_scores}")