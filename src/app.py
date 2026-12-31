import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.express as px
import streamlit as st

from src.llm import ask_openrouter
from src.metrics import (
    average_ticket_value,
    monthly_revenue,
    revenue_per_client,
    top_cities,
    total_orders,
    total_revenue,
)


@st.cache_data
def load_data():
    return pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")


def brl(value):
    return "R$ " + f"{value:,.2f}".translate(str.maketrans(",.", ".,"))


def dashboard():
    df = load_data()

    with st.sidebar:
        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            key="categories",
        )

    filtered_df = df[df["categoria"].isin(categories)] if categories else df
    data = monthly_revenue(filtered_df)

    st.title(":violet[DataPilot]", anchor=False)
    st.caption("Visão consolidada das vendas por categoria e período.")

    col1, col2 = st.columns(2)
    col1.metric("Receita total", brl(total_revenue(filtered_df)), border=True)
    col2.metric("Pedidos", total_orders(filtered_df), border=True)
    col1.metric("Ticket médio", brl(average_ticket_value(filtered_df)), border=True)
    col2.metric("Receita por cliente", brl(revenue_per_client(filtered_df)), border=True)

    st.subheader("Receita por mês")
    fig = px.line(data, x="mes", y="receita", markers=True)
    fig.update_layout(xaxis_title=None, yaxis_title=None, separators=",.")
    fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
    st.plotly_chart(fig, width="stretch")

    st.subheader("Cinco cidades que mais vendem")
    bars = px.bar(top_cities(filtered_df), x="receita", y="cidade", orientation="h")
    bars.update_layout(xaxis_title=None, yaxis_title=None,
                       yaxis_autorange="reversed", separators=",.")
    bars.update_xaxes(tickprefix="R$ ")
    st.plotly_chart(bars, width="stretch")


def data_chat():
    st.title("Converse com os dados", anchor=False)
    messages = st.session_state.setdefault("messages", [])

    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"].replace("$", "\\$"))

    if question := st.chat_input("Faça uma pergunta sobre os dados"):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question.replace("$", "\\$"))
        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                result = ask_openrouter(question, load_data())
            answer = result[0] if isinstance(result, tuple) else result
            st.markdown(answer.replace("$", "\\$"))
        messages.append({"role": "assistant", "content": answer})


def main():
    st.set_page_config(page_title="DataPilot", layout="wide")
    st.navigation([
        st.Page(dashboard, title="Painel", default=True),
        st.Page(data_chat, title="Conversa com os dados"),
    ]).run()


if __name__ == "__main__":
    main()