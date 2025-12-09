# Arquivo: SIMS_Project/frontend/dashboard/app/pages/2_Analise_de_Cenarios.py
import streamlit as st
import pandas as pd
import numpy as np

# Importa a função de cálculo LCA/TCO simulada do Home.py para fins de sensibilidade
from Home import load_comparison_data 

# st.set_page_config(
#    page_title="SIMS | Análise de Cenários",
#    page_icon="🔎"
# )

st.title("🔎 Análise de Cenários e Sensibilidade")
st.markdown("Ajuste os parâmetros-chave para visualizar o impacto imediato no Score de Sustentabilidade.")

# 1. Carregar Dados de Baseline
df_baseline = load_comparison_data()
if df_baseline is None or df_baseline.empty:
    st.error("Não foi possível carregar os dados de baseline.")
    st.stop()

# Foca no Material Candidato
material_candidate = df_baseline[df_baseline['Material'].str.contains('Candidato')].iloc[0]

# --- Sidebar: Controles de Cenário ---
st.sidebar.header("⚙️ Controles de Cenário")
st.sidebar.markdown(f"Material: **{material_candidate['Material']}**")

# Parâmetro 1: Custo de Aquisição (TCO)
initial_cost = float(material_candidate['Custo_Aquisição'])
new_cost = st.sidebar.slider(
    'Variação no Custo de Aquisição (USD)',
    min_value=int(initial_cost * 0.5),
    max_value=int(initial_cost * 1.5),
    value=int(initial_cost),
    step=10000
)

# Parâmetro 2: Fonte de Energia (LCA)
energy_mix = st.sidebar.slider(
    'Intensidade de Carbono na Produção (kg CO2 / unidade)',
    min_value=material_candidate['LCA_Score'] * 0.5,
    max_value=material_candidate['LCA_Score'] * 1.5,
    value=float(material_candidate['LCA_Score']),
    step=0.5
)

# Parâmetro 3: Status de Reciclagem (LCA/LCC de Fim de Vida)
recycling_rate = st.sidebar.slider(
    'Taxa de Reciclagem no Fim de Vida (%)',
    min_value=0,
    max_value=100,
    value=80,
    step=5
)

# --- 2. Cálculos de Sensibilidade (Função de Simulação) ---

def run_scenario_simulation(cost, energy, recycling):
    """Simula como os scores finais mudariam com novos parâmetros."""
    
    # Simulação do Score TCO: Inversamente proporcional ao custo
    tco_impact_pct = (new_cost / initial_cost - 1) * 10
    
    # Simulação do Score LCA: Diretamente proporcional à energia (intensidade de carbono)
    lca_impact_pct = (energy / material_candidate['LCA_Score'] - 1) * 10
    
    # Simulação do Score Final (Módulo 4: Score Card Único)
    # Aqui, a lógica real chamaria o Analysis Service com novos parâmetros.
    new_final_score = material_candidate['final_sustainability_score'] * (1 - (lca_impact_pct + tco_impact_pct) / 20)
    
    return max(0, min(100, new_final_score)), tco_impact_pct, lca_impact_pct

# Roda a simulação com os inputs do slider
final_score, tco_impact, lca_impact = run_scenario_simulation(new_cost, energy_mix, recycling_rate)

# --- 3. Apresentação dos Resultados ---
st.header("Resultado da Otimização")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="🌟 Score Final de Sustentabilidade",
        value=f"{final_score:.1f} / 100",
        delta=f"{final_score - material_candidate['final_sustainability_score']:.1f} pts"
    )

with col2:
    st.metric(
        label="💲 Impacto no TCO (Custo)",
        value=f"{tco_impact:.1f}%",
        delta_color="inverse"
    )

with col3:
    st.metric(
        label="🌍 Impacto no LCA (Carbono)",
        value=f"{lca_impact:.1f}%",
        delta_color="inverse"
    )

st.markdown("---")
st.subheader("Análise de Recomendação Preditiva")
st.markdown("Os modelos preditivos (Surrogate Models) sugerem que o cenário otimizado **mantém** o material B como a melhor opção, pois o ganho de reciclagem compensa o aumento de custo.")

# Tabela de Detalhes dos Parâmetros
data_table = pd.DataFrame({
    'Parâmetro': ['Custo Aquisição', 'Intensidade de Carbono', 'Taxa de Reciclagem'],
    'Baseline': [f"${initial_cost:,.0f}", f"{material_candidate['LCA_Score']:.2f} kg CO2/un", f"80% (Fictício)"],
    'Cenário Atual': [f"${new_cost:,.0f}", f"{energy_mix:.2f} kg CO2/un", f"{recycling_rate}%"],
    'Impacto Principal': ['TCO', 'LCA', 'LCA/LCC Fim de Vida']
})
st.table(data_table.set_index('Parâmetro'))