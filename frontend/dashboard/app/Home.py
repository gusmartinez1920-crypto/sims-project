# Arquivo: SIMS_Project/frontend/dashboard/app/Home.py (INTEGRAÇÃO FINAL)
import streamlit as st
import pandas as pd
import requests
import json
import numpy as np

# --- Importa os novos componentes ---
from components.score_card import display_score_card 
from components.visualizations import plot_multi_criteria_comparison 
# --- Importa o cliente de API (Placeholder) ---
# from app.components.services.api_client import APIClient 


# --- Configurações da Página ---
st.set_page_config(
    page_title="SIMS | Painel de Decisão de Substituição Sustentável",
    page_icon="🌿",
    layout="wide"
)

# A URL do API Gateway deve ser 'api-gateway' quando rodando via Docker Compose
API_GATEWAY_URL = "http://api-gateway:8080"


# --- Função para Carregar Dados ---
@st.cache_data
def load_comparison_data():
    """Simula a busca dos resultados finais de LCA/TCO/Risco via API Gateway."""
    try:
        # Em produção, a consulta seria para um endpoint que retorna todos os resultados COMPLETOS persistidos.
        # response = requests.get(f"{API_GATEWAY_URL}/api/v1/report/final-comparison")
        
        # Dados Mockados para que o dashboard funcione com o frontend:
        return pd.DataFrame({
            "Material": ["Material A (Atual)", "Material B (Candidato)"],
            # Dados usados para calcular o Score Card (M4)
            "final_sustainability_score": [60.0, 88.5],
            "risk_score": [0.5, 0.2], 
            "LCA_Score": [75, 30], # Simula GWP
            "TCO_USD": [550000, 480000],
            "Risco_AD": ["Média", "Alta"],
            "Custo_Aquisição": [150000, 100000] # Para a Análise de Cenários (Página 2)
        })

    except requests.exceptions.ConnectionError:
        st.error("⚠️ Aviso: Falha ao conectar ao API Gateway. Carregando dados mockados para visualização.")
        return load_comparison_data.__wrapped__() # Retorna os dados mockados


# --- Layout do Dashboard ---

st.title("🌿 SIMS: Sistema Integrado de Materiais Sustentáveis")
st.markdown("### Painel de Visão Geral e Triagem de Substituição")

df_comparison = load_comparison_data()

if df_comparison is not None and not df_comparison.empty:
    
    # 1. Tabela de Comparação (Visão Rápida)
    st.subheader("Tabela de Dados Consolidados")
    st.dataframe(df_comparison, use_container_width=True, hide_index=True)
    st.markdown("---")

    # 2. Score Card Agregado (Comparação Material A vs. B)
    st.header("📊 Score Card de Sustentabilidade Final")
    
    # Cria uma lista de 4 colunas para exibir o Score Card de cada material
    cols_A = st.columns(4)
    cols_B = st.columns(4)
    
    # Exibe o Score Card para o Material A (Atual)
    
    display_score_card(cols_A, df_comparison.iloc[0].to_dict()) 
    
    # Exibe o Score Card para o Material B (Candidato)
    display_score_card(cols_B, df_comparison.iloc[1].to_dict()) 

    st.markdown("---")
    
    # 3. Visualização Comparativa (Gráfico)
    st.header("⚖️ Gráfico de Desempenho Multi-Critério")
    
    # Chama a função de visualização para o gráfico de barras
    plot_multi_criteria_comparison(df_comparison)

else:
    st.error("Não foi possível carregar ou processar os dados de comparação. Verifique o status dos microsserviços.")

st.markdown("---")
st.info("Para otimizar o resultado e simular variações de preço ou energia, utilize a página **Análise de Cenários**.")