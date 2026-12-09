import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Gestão & KPIs - Analista de Dados", layout="wide")

st.title("📊 Sistema de Gestão de Processos e Indicadores (KPIs)")
st.markdown("Ferramenta para controle operacional, análise de eficiência e acompanhamento de resultados.")

if "dados" not in st.session_state:
    st.session_state.dados = pd.DataFrame({
        "Data": ["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-05"],
        "Processo": ["Faturamento", "Logística", "Atendimento", "Faturamento", "Logística"],
        "Responsavel": ["Ana", "Carlos", "Beatriz", "Ana", "Carlos"],
        "Tempo_Execucao_Min": [45, 120, 30, 40, 95],
        "Meta_Min": [50, 100, 35, 50, 100],
        "Status": ["Concluído", "Atrasado", "Concluído", "Concluído", "Concluído"]
    })

df = st.session_state.dados

st.sidebar.header("➕ Registar Novo Processo")
with st.sidebar.form("form_processo", clear_on_submit=True):
    data_input = st.date_input("Data", datetime.today())
    processo_input = st.selectbox("Área / Processo", ["Faturamento", "Logística", "Atendimento", "Compras"])
    resp_input = st.text_input("Responsável")
    tempo_input = st.number_input("Tempo de Execução (min)", min_value=1, value=30)
    meta_input = st.number_input("Meta Esperada (min)", min_value=1, value=40)
    
    submitted = st.form_submit_button("Guardar Registo")
    if submitted and resp_input:
        status_calc = "Concluído" if tempo_input <= meta_input else "Atrasado"
        novo_registo = pd.DataFrame({
            "Data": [str(data_input)],
            "Processo": [processo_input],
            "Responsavel": [resp_input],
            "Tempo_Execucao_Min": [tempo_input],
            "Meta_Min": [meta_input],
            "Status": [status_calc]
        })
        st.session_state.dados = pd.concat([st.session_state.dados, novo_registo], ignore_index=True)
        st.rerun()

st.subheader("🎯 Indicadores de Desempenho (KPIs)")
col1, col2, col3, col4 = st.columns(4)

total_processos = len(df)
concluidos_no_prazo = len(df[df["Status"] == "Concluído"])
eficiencia = (concluidos_no_prazo / total_processos * 100) if total_processos > 0 else 0
tempo_medio = df["Tempo_Execucao_Min"].mean()

col1.metric("Total de Processos", total_processos)
col2.metric("Eficiência Operacional", f"{eficiencia:.1f}%")
col3.metric("Tempo Médio (min)", f"{tempo_medio:.1f}")
col4.metric("Processos Atrasados", total_processos - concluidos_no_prazo)

st.divider()

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Tempo Médio por Processo vs Meta")
    df_agrupado = df.groupby("Processo")[["Tempo_Execucao_Min", "Meta_Min"]].mean().reset_index()
    fig_bar = px.bar(
        df_agrupado, 
        x="Processo", 
        y=["Tempo_Execucao_Min", "Meta_Min"], 
        barmode="group",
        labels={"value": "Minutos", "variable": "Indicador"}
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_graf2:
    st.subheader("Distribuição de Status Operacional")
    fig_pie = px.pie(df, names="Status", hole=0.4, color="Status",
                     color_discrete_map={"Concluído": "#2ecc71", "Atrasado": "#e74c3c"})
    st.plotly_chart(fig_pie, use_container_width=True)

st.subheader("📋 Base de Dados Consolidada")
st.dataframe(df, use_container_width=True)

csv = df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Exportar Relatório para Excel/CSV",
    data=csv,
    file_name="relatorio_kpis.csv",
    mime="text/csv",
)
