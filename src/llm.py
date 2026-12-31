import json
import os

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import (
    average_ticket_value,
    cancellation_rate,
    monthly_revenue,
    products_sold,
    revenue_per_client,
    top_cities,
    total_orders,
    total_revenue,
    unique_clients,
)


def summary(df):
    return {
        "receita_total": total_revenue(df),
        "pedidos_concluidos": total_orders(df),
        "ticket_medio": average_ticket_value(df),
        "clientes_unicos": unique_clients(df),
        "receita_por_cliente": revenue_per_client(df),
        "unidades_vendidas": products_sold(df),
    }


FUNCTIONS = {
    "resumo_vendas": ("Receita, pedidos, ticket médio, clientes e unidades.", summary),
    "receita_mensal": ("Receita mês a mês.",
                       lambda df: monthly_revenue(df).round(2).to_dict("records")),
    "taxa_cancelamento": ("Percentual de pedidos cancelados.",
                          lambda df: round(cancellation_rate(df), 2)),
    "top_cidades": ("As cinco cidades com maior receita.",
                    lambda df: top_cities(df).round(2).to_dict("records")),
}

PARAMETERS = {
    "type": "object",
    "properties": {
        "inicio": {"type": "string", "description": "Data inicial AAAA-MM-DD"},
        "fim": {"type": "string", "description": "Data final AAAA-MM-DD"},
        "categoria": {"type": "string", "description": "Categoria do produto"},
    },
}

TOOLS = [
    {"type": "function",
     "function": {"name": name, "description": text, "parameters": PARAMETERS}}
    for name, (text, _) in FUNCTIONS.items()
]


def execute_tool(name, df, args):
    if name not in FUNCTIONS:
        return {"erro": "Função desconhecida."}
    if args.get("inicio"):
        df = df[df["data"] >= args["inicio"]]
    if args.get("fim"):
        df = df[df["data"] <= args["fim"]]
    if args.get("categoria"):
        df = df[df["categoria"].str.casefold() == args["categoria"].casefold()]
    if df.empty:
        return {"erro": "Não há dados para esse filtro."}
    return {"resultado": FUNCTIONS[name][1](df)}


def ask_openrouter(question, df):
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY no arquivo .env."

    system = (
        "Responda em português. Use as funções para obter todos os números; "
        "não calcule nem estime. "
        f"Os dados vão de {df['data'].min()} a {df['data'].max()}. "
        f"Categorias: {', '.join(df['categoria'].unique())}."
    )
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": question}]
    used_tool = False

    try:
        with OpenRouter(api_key=api_key) as client:
            for _ in range(3):
                message = client.chat.send(
                    model=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
                    messages=messages,
                    tools=TOOLS,
                ).choices[0].message

                if not message.tool_calls:
                    text = message.content or ""
                    if not used_tool and any(c.isdigit() for c in text):
                        return "O modelo não consultou os dados. Tente novamente."
                    return text or "Sem resposta. Tente novamente."

                messages.append(message.model_dump(by_alias=True, exclude_none=True))
                for call in message.tool_calls:
                    args = json.loads(call.function.arguments or "{}")
                    result = execute_tool(call.function.name, df, args)
                    used_tool = True
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call.id,
                        "content": json.dumps(result, ensure_ascii=False, default=float),
                    })
        return "Não consegui concluir. Tente uma pergunta mais direta."
    except Exception as error:
        print(error)
        return "O modelo não respondeu. Veja o erro no terminal e tente de novo."