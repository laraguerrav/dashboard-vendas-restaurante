"""Dashboard: streamlit run app.py"""

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RAIZ = Path(__file__).parent
sys.path.insert(0, str(RAIZ / "src"))
from vendas.metricas import faturamento_diario, kpis, mapa_calor, por_coluna, preparar, ranking_produtos  # noqa: E402

st.set_page_config(page_title="Vendas do restaurante", page_icon="📊", layout="wide")


@st.cache_data
def carregar():
    return preparar(pd.read_csv(RAIZ / "data" / "pedidos.csv"))


df = carregar()
st.title("📊 Dashboard de vendas do restaurante")
st.caption("Dados sintéticos de 90 dias de pedidos.")

with st.sidebar:
    st.header("Filtros")
    inicio, fim = st.date_input("Período", (df["data"].min(), df["data"].max()))
    canais = st.multiselect("Canais", sorted(df["canal"].unique()), default=sorted(df["canal"].unique()))
f = df[(df["data"] >= inicio) & (df["data"] <= fim) & (df["canal"].isin(canais))]

def br(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


k = kpis(f)
c = st.columns(5)
c[0].metric("Faturamento", f"R$ {br(k['faturamento'])}")
c[1].metric("Pedidos", br(k["pedidos"]))
c[2].metric("Ticket médio", f"R$ {br(k['ticket_medio'], 2)}")
c[3].metric("Cancelamentos", f"{br(k['taxa_cancelamento'] * 100, 1)}%")
c[4].metric("Preparo médio", f"{k['tempo_medio_preparo']:.0f} min")

diario = faturamento_diario(f)
fig = px.line(diario, x="data", y=["faturamento", "media_7d"], labels={"value": "R$", "data": "", "variable": ""})
fig.for_each_trace(lambda t: t.update(name={"faturamento": "Por dia", "media_7d": "Média de 7 dias"}[t.name]))
st.subheader("Faturamento ao longo do tempo")
st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Horários de pico (pedidos por hora)")
    st.plotly_chart(px.imshow(mapa_calor(f), color_continuous_scale="Teal", aspect="auto",
                              labels={"x": "Hora", "y": "", "color": "Pedidos"}), use_container_width=True)
with col2:
    st.subheader("Produtos mais vendidos")
    top = ranking_produtos(f)
    st.plotly_chart(px.bar(top.iloc[::-1], x="vendas", y="produto", orientation="h", labels={"produto": "", "vendas": "Unidades"}),
                    use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    st.subheader("Faturamento por canal")
    st.plotly_chart(px.bar(por_coluna(f, "canal"), x="canal", y="faturamento", labels={"canal": "", "faturamento": "R$"}),
                    use_container_width=True)
with col4:
    st.subheader("Faturamento por bairro")
    st.plotly_chart(px.bar(por_coluna(f, "bairro"), x="bairro", y="faturamento", labels={"bairro": "", "faturamento": "R$"}),
                    use_container_width=True)
