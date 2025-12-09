# Arquivo: SIMS_Project/frontend/dashboard/app/components/visualizations.py
import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Dict, Any

def plot_multi_criteria_comparison(df: pd.DataFrame):
    """
    Cria um gráfico de barras para comparar o Score Card Final dos materiais candidatos.
    
    Args:
        df: DataFrame contendo os dados consolidados dos materiais (LCA, TCO, Risco, Score Final).
    """
    
    if df.empty:
        st.warning("Não há dados de comparação para exibir.")
        return

    # 1. Preparação dos Dados: Renomear as colunas para labels amigáveis
    # NOTE: O DataFrame de entrada (df) tem as colunas 'LCA_Score', 'TCO_USD', 'risk_score' (minúsculo)
    
    # Criamos o df_plot renomeando as colunas originais para labels do gráfico
    df_plot = df.rename(columns={
        'LCA_Score': 'Impacto Ambiental (CO2-eq)',
        'TCO_USD': 'Custo Total de Propriedade (USD)',
        'risk_score': 'Risco Químico (0-1)'  # A chave original deve ser 'risk_score' (minúsculo)
    }).set_index('Material')

    # 2. Criação do DataFrame transposto para Plotly (DataFrame já está renomeado)
    # Acessamos as colunas PELA CHAVE RENOMEADA:
    df_transposed = df_plot[[
        'Impacto Ambiental (CO2-eq)', 
        'Custo Total de Propriedade (USD)', 
        'Risco Químico (0-1)' # Esta chave DEVE existir no df_plot
    ]].reset_index()

    # 3. Criação do Gráfico de Barras (Plotly Express)
    fig = px.bar(
        df_transposed, 
        x='Material', 
        y=['Impacto Ambiental (CO2-eq)', 'Custo Total de Propriedade (USD)', 'Risco Químico (0-1)'], 
        barmode='group',
        title='Comparação de Desempenho Multi-Critério',
        height=500
    )
    
    # Renderiza o gráfico no Streamlit
    st.plotly_chart(fig, use_container_width=True)


def plot_score_index(df: pd.DataFrame):
    """Cria um gráfico de pizza/donut para visualizar a composição do Score de Sustentabilidade."""
    
    # Simulação: Assume que o primeiro material no DF é o foco
    scores_breakdown = {
        'LCA (40%)': df['LCA_Score'].iloc[0],
        'TCO (35%)': df['TCO_USD'].iloc[0],
        'Risco (25%)': df['Toxicidade_Score'].iloc[0]
    }
    
    df_breakdown = pd.DataFrame(scores_breakdown.items(), columns=['Critério', 'Contribuição'])
    
    fig = px.pie(
        df_breakdown, 
        values='Contribuição', 
        names='Critério', 
        title='Composição Ponderada do Score de Sustentabilidade',
        hole=.3
    )
    st.plotly_chart(fig, use_container_width=True)


# Exemplo de Uso (para teste individual)
if __name__ == '__main__':
    mock_data = pd.DataFrame({
        "Material": ["Material A (Atual)", "Material B (Candidato)"],
        "LCA_Score": [75, 30], 
        "TCO_USD": [550000, 480000],
        "Toxicidade_Score": [0.8, 0.2], 
        "Risco_AD": ["Alto", "Baixo"]
    })
    
    st.title("Teste do Componente de Visualização")
    plot_multi_criteria_comparison(mock_data)
    plot_score_index(mock_data)