# Arquivo: SIMS_Project/services/identification-service/app/core/models.py
import psycopg2
import os
import logging

logger = logging.getLogger('DataModel')
logger.setLevel(logging.INFO)

# --- Configurações do PostgreSQL (Do Docker Compose) ---
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'sims_db')
DB_USER = os.getenv('DB_USER', 'sims_user')
DB_PASSWORD = os.getenv('DB_PASS', 'sims_password')
DB_PORT = os.getenv('DB_PORT', '5432')

# --- Funções de Conexão e Inicialização ---

def get_db_connection():
    """Tenta estabelecer e retornar a conexão com o banco de dados PostgreSQL."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        return conn
    except psycopg2.Error as e:
        logger.error(f"❌ Erro de Conexão com o PostgreSQL: {e}")
        raise ConnectionError("Falha ao conectar ao Data Lake (PostgreSQL).")

def create_initial_tables():
    """
    Cria as tabelas essenciais para o Identification Service (CSM), 
    garantindo que SMILES e InChI sejam armazenados de forma canônica[cite: 71].
    """
    commands = (
        """
        CREATE TABLE IF NOT EXISTS Material (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            cas_number VARCHAR(50),
            smiles VARCHAR(1024) UNIQUE,        -- Estrutura Química Canônica [cite: 71]
            inchi VARCHAR(1024) UNIQUE,         -- Estrutura Química Canônica [cite: 71]
            molecular_weight FLOAT,
            xlogp FLOAT,
            pubchem_cid VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS RegulatoryStatus (
            id SERIAL PRIMARY KEY,
            material_id INTEGER REFERENCES Material(id) ON DELETE CASCADE,
            echa_svhc BOOLEAN DEFAULT FALSE,    -- Substâncias de Alta Preocupação (SVHC) [cite: 66]
            reach_status VARCHAR(50),           -- Status de conformidade REACH [cite: 66]
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        for command in commands:
            cur.execute(command)
            
        cur.close()
        conn.commit()
        logger.info("✅ Tabelas iniciais do Data Lake criadas/verificadas com sucesso.")
        
    except psycopg2.Error as e:
        logger.error(f"❌ Erro ao criar tabelas: {e}")
        
    finally:
        if conn:
            conn.close()

# --- Função de Busca (Exemplo) ---

def find_material_by_smiles(smiles: str) -> Optional[Dict]:
    """Busca um material pelo SMILES canônico no banco de dados."""
    conn = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT id, name, smiles, inchi, molecular_weight FROM Material WHERE smiles = %s", (smiles,))
        row = cur.fetchone()
        
        if row:
            # Retorna o resultado como um dicionário
            return {
                "id": row[0], 
                "name": row[1], 
                "smiles": row[2], 
                "inchi": row[3], 
                "molecular_weight": row[4]
            }
        return None

    except psycopg2.Error as e:
        logger.error(f"❌ Erro de busca: {e}")
        return None
        
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    # Esta função pode ser chamada no startup do Identification Service.
    create_initial_tables()