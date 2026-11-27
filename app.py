import os

import pandas as pd
import plotly.express as px
import streamlit as st

FONTE = "https://basedosdados.org/"
CIDADES = ["Belo Horizonte", "Betim", "Contagem"]

st.set_page_config(page_title="Frota de Veículos - MG", layout="wide")


@st.cache_data
def carregar_dados():
    
    if os.path.exists("numero_veiculos.csv"):
        df = pd.read_csv("numero_veiculos.csv", sep=None, engine="python")
    else:
        df = pd.read_excel("numero_veiculos.xlsx", engine="openpyxl")

    df.columns = df.columns.str.strip()
    df["id_municipio_nome"] = df["id_municipio_nome"].astype(str).str.strip()
    df["ano"] = pd.to_numeric(df["ano"], errors="coerce")
    df["mes"] = pd.to_numeric(df["mes"], errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)

    
    df = df[df["id_municipio_nome"].isin(CIDADES)]

    
    df = df[(df["ano"] == 2025) & (df["mes"] == 12)]

    
    df = (
        df.groupby(["id_municipio_nome", "tipo_veiculo"], as_index=False)["quantidade"]
        .sum()
    )

    
    df = df[df["quantidade"] > 0]

    df["quantidade"] = df["quantidade"].astype(int)
    return df.sort_values(["id_municipio_nome", "quantidade"], ascending=[True, False]).reset_index(drop=True)


df = carregar_dados()

st.title("Frota de Veículos — Belo Horizonte, Betim e Contagem")

st.sidebar.header("Navegação")
opcao = st.sidebar.radio("Escolha a visualização:", ["Tabela", "Gráficos"])
st.sidebar.markdown(f"**Fonte dos dados:** [{FONTE}]({FONTE})")

if opcao == "Tabela":
    st.header("Tabela — Frota em dezembro de 2025")
    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.header("Gráficos — Frota por tipo de veículo (dezembro de 2025)")
    colunas = st.columns(3)
    for coluna, cidade in zip(colunas, CIDADES):
        dados_cidade = df[df["id_municipio_nome"] == cidade]
        fig = px.pie(
            dados_cidade,
            names="tipo_veiculo",
            values="quantidade",
            title=cidade,
        )
        fig.update_traces(textposition="inside", textinfo="percent")
        coluna.plotly_chart(fig, use_container_width=True)

st.caption(f"Fonte dos dados: {FONTE}")
