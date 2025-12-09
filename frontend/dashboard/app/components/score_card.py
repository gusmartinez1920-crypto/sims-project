# Arquivo: SIMS_Project/frontend/dashboard/app/components/score_card.py
import streamlit as st
from typing import List, Dict, Any

def display_score_card(columns: List[st.delta_generator.DeltaGenerator], data: Dict[str, Any] = None):
    """
    Exibe o Score Card de Sustentabilidade comparativo para um material.
    
    Args:
        columns: Lista de colunas Streamlit (criadas por st.columns(N)).
        data: Dicionário contendo os scores consolidados do backend (Analysis Service).
    """
    
    # Dados Mockados (Simulando o resultado final do Analysis Service)
    # Em produção, viriam do data.get('score_breakdown')
    if data is None:
        data = {
            "name": "Material B (Candidato)",
            "final_sustainability_score": 88.5, # Índice Final (0-100)
            "risk_score": 0.2,                   # Risco Preditivo (0.0-1.0)
        
            # Valores mockados literais, conforme a tabela que carregou
            "LCA_Score": 30.0,                   # Correção: Valor literal (era 30 na tabela)
            "TCO_USD": 480000.0,                 # Correção: Valor literal (era 480k na tabela)
        
            # Adicione outros campos necessários
            "Risco_AD": "Baixo"
        }

    # 1. Índice de Sustentabilidade (Agregado)
    with columns[0]:
        score_index = data.get("final_sustainability_score", 0.0)
        st.metric(
            label=f"🌟 Índice de Sustentabilidade - {data.get('name')}",
            value=f"{score_index:.1f} / 100",
            delta="Aprovado" if score_index > 75 else "Em Revisão"
        )

    # 2. Risco Químico Preditivo
    with columns[1]:
        risk_score = data.get("risk_score", 0.0)
        # Risco de 0.0 (baixo) a 1.0 (alto). Inverte a lógica delta.
        delta_risk = 1.0 - risk_score 
        
        st.metric(
            label="☣️ Risco Químico Preditivo",
            value=f"{risk_score:.2f} (0-Alto)",
            delta=f"{delta_risk:.2f} (Maior Segurança)",
            delta_color="inverse" # A cor verde será aplicada a um delta NEGATIVO (baixo risco)
        )

    # 3. Impacto Ambiental (LCA Score)
    with columns[2]:
        lca_score = data.get("LCA_Score", 0.0) # Assume-se que 'LCA_Score' é a chave correta
        # Formata para 'k' (milhares) e garante o valor
        lca_value_formatted = f"{lca_score:,.0f} kg CO2-eq"
        st.metric(
            label="🌍 Impacto Ambiental (GWP)",
            value=lca_value_formatted,
            delta="-15.5%" # MOCK
        )

    # 4. Viabilidade Econômica (TCO)
    with columns[3]:
        # Formata para 'k' (milhares) e 'USD'
        tco_score = data.get("TCO_USD", 0.0)
        tco_value_formatted = f"${tco_score/1000:,.0f} k"
        st.metric(
            label="💲 Custo Total (TCO)",
            value=tco_value_formatted,
            delta="- $50,000",
            delta_color="inverse"
        )
        
    st.markdown("---")


# Exemplo de Uso (para teste individual)
if __name__ == '__main__':
    st.title("Teste do Componente Score Card")
    cols = st.columns(4)
    
    # Simula o resultado de um material A (baseline)
    baseline_data = {
        "name": "Material A (Baseline)",
        "final_sustainability_score": 60.0,
        "risk_score": 0.5,
        "lca_score": 50.0,
        "tco_score": 300000.0,
    }
    display_score_card(cols, baseline_data)
    
    # Simula o resultado de um material B (candidato)
    candidate_data = {
        "name": "Material B (Candidato)",
        "final_sustainability_score": 85.0,
        "risk_score": 0.1,
        "lca_score": 15.5,
        "tco_score": 250000.0,
    }
    display_score_card(cols, candidate_data)