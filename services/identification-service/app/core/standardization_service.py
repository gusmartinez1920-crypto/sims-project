# Arquivo: SIMS_Project/services/identification-service/app/core/standardization_service.py
import logging
from typing import Dict, Any, Optional
from datetime import datetime

# Importa os módulos de que dependemos
from app.adapters.pubchem_client import search_compound_by_identifier
from app.adapters.echa_s2s_client import ECHAS2SClient
from app.core.models import get_db_connection # Usaremos a conexão direta para inserção/atualização

logger = logging.getLogger('StandardizationService')
logger.setLevel(logging.INFO)

def standardize_and_enrich_material(identifier: str, identifier_type: str = 'smiles') -> Optional[Dict[str, Any]]:
    """
    Função principal do CSM. Orquestra a busca, padronização, enriquecimento regulatório e persistência.
    
    Args:
        identifier: O SMILES, InChI, ou nome do composto.
        identifier_type: O tipo de busca ('smiles', 'name', etc.).
        
    Returns:
        Dicionário com dados padronizados e enriquecidos.
    """
    
    # 1. Busca e Padronização de Metadados Químicos via PubChem
    # A padronização para SMILES e InChI canônicos é fundamental[cite: 71].
    pubchem_data = search_compound_by_identifier(identifier, identifier_type)
    
    if not pubchem_data:
        logger.error(f"❌ Falha na busca ou padronização via PubChem para '{identifier}'.")
        return None

    # 2. Enriquecimento Regulatório (RCS) via ECHA S2S
    # O CAS Number seria a chave para a consulta regulatória na prática.
    # Usaremos o nome ou ID como placeholder, já que não temos o CAS.
    echa_client = ECHAS2SClient()
    regulatory_data = echa_client.check_svhc_status(str(pubchem_data.get('pubchem_cid', '0')))
    
    # 3. Consolidação dos Dados (Formato Canônico do SIMS)
    final_data = {
        "name": pubchem_data.get('name'),
        "smiles": pubchem_data.get('smiles'),
        "inchi": pubchem_data.get('inchi'),
        "molecular_weight": pubchem_data.get('molecular_weight'),
        "xlogp": pubchem_data.get('xlogp'),
        "pubchem_cid": pubchem_data.get('pubchem_cid'),
        "echa_svhc": regulatory_data.get('echa_svhc', False), # Lista restritiva
        "reach_status": regulatory_data.get('reach_status', 'UNKNOWN'),
        "standardized_at": datetime.now().isoformat()
    }
    
    # 4. Persistência no Data Lake (PostgreSQL)
    # Persistimos os dados padronizados.
    try:
        material_id = persist_standardized_data(final_data)
        final_data['db_id'] = material_id
        logger.info(f"✅ Material '{final_data['name']}' persistido com sucesso (DB ID: {material_id}).")
    except Exception as e:
        logger.error(f"❌ Falha na persistência dos dados: {e}")
        # Se a persistência falhar, o serviço ainda pode retornar os dados, mas o cache falha.
    
    return final_data


def persist_standardized_data(data: Dict[str, Any]) -> Optional[int]:
    """Insere ou atualiza o material e seu status regulatório no PostgreSQL."""
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # SQL para UPSERT (INSERT OR UPDATE - simplificado aqui)
        # Tenta inserir o Material:
        cur.execute(
            """
            INSERT INTO Material (name, smiles, inchi, molecular_weight, xlogp, pubchem_cid)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (smiles) 
            DO UPDATE SET name = EXCLUDED.name, molecular_weight = EXCLUDED.molecular_weight
            RETURNING id;
            """, 
            (data['name'], data['smiles'], data['inchi'], data['molecular_weight'], data['xlogp'], data['pubchem_cid'])
        )
        material_id = cur.fetchone()[0]
        
        # Atualiza o Status Regulatório:
        cur.execute(
            """
            INSERT INTO RegulatoryStatus (material_id, echa_svhc, reach_status)
            VALUES (%s, %s, %s)
            ON CONFLICT (material_id) 
            DO UPDATE SET echa_svhc = EXCLUDED.echa_svhc, reach_status = EXCLUDED.reach_status;
            """,
            (material_id, data['echa_svhc'], data['reach_status'])
        )
        
        conn.commit()
        cur.close()
        return material_id

    except Exception as e:
        logger.error(f"❌ Erro de persistência no DB: {e}")
        if conn:
            conn.rollback()
        raise
        
    finally:
        if conn:
            conn.close()


# Exemplo de Uso (para triagem síncrona)
if __name__ == '__main__':
    # SMILES do Etanol
    result = standardize_and_enrich_material('CCO', 'smiles')
    if result:
        print(f"Resultado final do CSM: {result}")