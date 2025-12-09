# Arquivo: SIMS_Project/services/identification-service/app/adapters/pubchem_client.py
import pubchempy as pcp
import time
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger('PubChemClient')
logger.setLevel(logging.INFO)

# A política de uso do PUG-REST limita o acesso a 5 requisições por segundo.
# Para aderir, implementamos um atraso mínimo entre as chamadas.
RATE_LIMIT_DELAY = 1.0 / 5.0 # 0.2 segundos por requisição

# Variável para rastrear a última vez que fizemos uma chamada
last_request_time = 0.0

def enforce_rate_limit():
    """Garante que haja um atraso mínimo entre as requisições para PubChem."""
    global last_request_time
    now = time.time()
    elapsed = now - last_request_time
    
    if elapsed < RATE_LIMIT_DELAY:
        sleep_time = RATE_LIMIT_DELAY - elapsed
        logger.debug(f"Aguardando {sleep_time:.3f}s para respeitar o Rate Limit do PubChem.")
        time.sleep(sleep_time)
        
    last_request_time = time.time()

def search_compound_by_identifier(identifier: str, namespace: str = 'cid') -> Optional[Dict[str, Any]]:
    """
    Busca um composto no PubChem usando um identificador (ex: SMILES, InChI, Nome, CID).
    
    Args:
        identifier: A string de busca (ex: 'ethanol', 'CCO').
        namespace: O tipo de identificador (ex: 'name', 'smiles', 'cid').
        
    Returns:
        Um dicionário com metadados essenciais.
    """
    enforce_rate_limit()
    
    logger.info(f"🔎 Buscando '{identifier}' ({namespace}) no PubChem...")
    
    try:
        # Usa a biblioteca PubChemPy para interagir com a API [cite: 62]
        compounds = pcp.get_compounds(identifier, namespace, listkey_only=False, record_type='substance')
        
        if not compounds:
            logger.warning(f"❌ Nenhum composto encontrado para o identificador: {identifier}")
            return None
            
        # Pega o primeiro resultado (o mais relevante)
        compound = compounds[0]
        
        # Extração de Propriedades Calculadas [cite: 62]
        return {
            "pubchem_cid": compound.cid,
            "name": compound.iupac_name or compound.synonyms[0] if compound.synonyms else "Nome Indisponível",
            "smiles": compound.canonical_smiles, # SMILES Canônico (para padronização)
            "inchi": compound.inchi,             # InChI (para padronização)
            "molecular_weight": compound.exact_mass,
            "xlogp": compound.xlogp,
            "molecular_formula": compound.molecular_formula
        }
        
    except pcp.PubChemPyError as e:
        logger.error(f"❌ Erro na API do PubChem para '{identifier}': {e}")
        return None
    except Exception as e:
        logger.error(f"❌ Erro inesperado: {e}")
        return None

# Exemplo de uso
if __name__ == '__main__':
    # Este teste será bloqueado pelo rate limit se for executado 5 vezes em menos de 1 segundo.
    data = search_compound_by_identifier('ethanol', 'name')
    if data:
        print(f"Resultado: {data['name']}, SMILES: {data['smiles']}")