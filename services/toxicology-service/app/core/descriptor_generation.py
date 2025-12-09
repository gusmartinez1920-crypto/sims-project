# Arquivo: SIMS_Project/services/toxicology-service/app/core/descriptor_generation.py
from rdkit import Chem
from rdkit.Chem import Descriptors
from rdkit.Chem import AllChem
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger('DescriptorGenerator')
logger.setLevel(logging.INFO)

def generate_rdkit_descriptors(smiles: str) -> Optional[Dict[str, float]]:
    """
    Recebe uma string SMILES e calcula um conjunto padronizado de descritores RDKit.
    
    Estes descritores são as features de entrada para os modelos QSAR/QSPR.
    """
    try:
        # 1. Converte SMILES para o objeto RDKit Mol
        mol = Chem.MolFromSmiles(smiles)
        
        if mol is None:
            logger.error(f"❌ SMILES inválido para RDKit: {smiles}")
            return None

        # 2. Cálculo dos Descritores (Exemplos Comuns)
        # O TSP pode calcular descritores 2D e fingerprints[cite: 23].
        descriptors = {
            "MW": Descriptors.MolWt(mol),             # Peso Molecular
            "LogP": Descriptors.MolLogP(mol),         # Coeficiente de Partição (Lipofilicidade)
            "HBA": Descriptors.NumHAcceptors(mol),    # Número de Acceptors de Ligação de H
            "HBD": Descriptors.NumHDonors(mol),       # Número de Doadores de Ligação de H
            "TPSA": Descriptors.TPSA(mol),            # Área de Superfície Polar
            "RotatableBonds": Descriptors.NumRotatableBonds(mol)
        }
        
        # 3. Geração de Fingerprints (Opcional - mas importante para QSAR)
        # descriptors['MorganFingerprint'] = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048).ToList()
        
        logger.info(f"✅ {len(descriptors)} descritores RDKit calculados para o SMILES.")
        return descriptors
        
    except Exception as e:
        logger.error(f"❌ Erro na geração de descritores RDKit: {e}")
        return None

def standardize_and_get_features(smiles: str) -> Optional[Dict]:
    """
    Função wrapper para garantir que a estrutura seja padronizada antes da feature engineering.
    """
    # Em uma implementação completa, a padronização viria do Identification Service,
    # mas aqui, chamamos o gerador de descritores diretamente.
    return generate_rdkit_descriptors(smiles)

# Exemplo de uso
if __name__ == '__main__':
    test_smiles = 'CCC(=O)c1ccc(C)cc1'
    features = standardize_and_get_features(test_smiles)
    if features:
        print(f"Features para {test_smiles}: {features}")