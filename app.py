from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from chat import ask_data_pilot
from data_processor import prepare_sales, save_clean_sales
from metrics import (
    average_ticket,
    cancellation_rate,
    monthly_revenue,
    top_cities,
    total_orders,
    total_revenue,
    unique_customers,
)

BASE_DIR = Path(__file__).resolve().parent
SALES_FILE = BASE_DIR / "sales.csv"
CLEAN_FILE = BASE_DIR / "data" / "sales_clean.csv"

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")
st.title("📊 Data Pilot")
st.caption("Dashboard de análise de vendas com assistente de IA.")

@st.cache_data
def load_data(file_path: str, modified_time: float) -> pd.DataFrame:
    return prepare_sales(file_path)

try:
    if not SALES_FILE.exists():
        st.error("O arquivo sales.csv não foi encontrado. Coloque-o na mesma pasta de app.py.")
        st.stop()

    df = load_data(str(SALES_FILE), SALES_FILE.stat().st_mtime)
    save_clean_sales(df, CLEAN_FILE)
except Exception as error:
    st.error(f"Não foi possível carregar os dados: {error}")
    st.stop()

categories = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
selected_category = st.sidebar.selectbox("Filtrar por categoria", categories)
filtered = df if selected_category == "Todas" else df[df["categoria"] == selected_category]

st.sidebar.markdown("---")
st.sidebar.caption("Os indicadores consideram pedidos concluídos, exceto a taxa de cancelamento.")

revenue = total_revenue(filtered)
orders = total_orders(filtered)
ticket = average_ticket(filtered)
customers = unique_customers(filtered)
cancel_rate = cancellation_rate(filtered)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Receita total", f"R$ {revenue:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col2.metric("Pedidos concluídos", f"{orders:,}".replace(",", "."))
col3.metric("Ticket médio", f"R$ {ticket:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col4.metric("Clientes únicos", f"{customers:,}".replace(",", "."))
col5.metric("Taxa de cancelamento", f"{cancel_rate:.1f}%".replace(".", ","))

st.subheader("Evolução mensal da receita")
monthly = monthly_revenue(filtered)
if monthly.empty:
    st.info("Não há pedidos concluídos para exibir no período.")
else:
    fig_monthly = px.line(
        monthly, x="mes", y="receita", markers=True,
        labels={"mes": "Mês", "receita": "Receita (R$)"},
        title="Receita por mês",
    )
    st.plotly_chart(fig_monthly, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Receita por cidade")
    cities = top_cities(filtered, limit=10)
    if cities.empty:
        st.info("Sem dados disponíveis.")
    else:
        fig_cities = px.bar(
            cities.sort_values("receita"), x="receita", y="cidade",
            orientation="h",
            labels={"receita": "Receita (R$)", "cidade": "Cidade"},
        )
        st.plotly_chart(fig_cities, use_container_width=True)

with right:
    st.subheader("Vendas por categoria")
    category_data = (
        filtered[filtered["status"] == "concluido"]
        .groupby("categoria", as_index=False)["receita"].sum()
        .sort_values("receita", ascending=False)
    )
    if category_data.empty:
        st.info("Sem dados disponíveis.")
    else:
        fig_category = px.pie(
            category_data, names="categoria", values="receita",
            title="Participação na receita",
        )
        st.plotly_chart(fig_category, use_container_width=True)

with st.expander("Visualizar dados tratados"):
    st.dataframe(filtered, use_container_width=True)
    st.caption(f"Arquivo tratado salvo em: {CLEAN_FILE.relative_to(BASE_DIR)}")

st.divider()
st.subheader("💬 Converse com seus dados")
st.write("Faça perguntas sobre receita, pedidos, clientes, cancelamentos ou cidades.")
question = st.text_input(
    "Sua pergunta",
    placeholder="Ex.: Qual foi a receita total e quais cidades venderam mais?",
)
if st.button("Perguntar à IA", type="primary", disabled=not question.strip()):
    with st.spinner("Analisando os dados..."):
        try:
            answer = ask_data_pilot(filtered, question.strip())
            st.markdown(answer)
        except Exception as error:
            st.error(f"Não foi possível consultar a IA: {error}")
            st.info("Confira sua conexão e as configurações do arquivo .env.")
