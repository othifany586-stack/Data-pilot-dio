from metrics import (
    average_ticket, cancellation_rate, monthly_revenue, total_orders,
    total_revenue, top_cities, unique_customers,
)

def _category_schema():
    return {"type": "object", "properties": {
        "categoria": {"type": "string", "description": "Categoria exata ou 'Todas'."}
    }}

TOOLS = [
    {"type": "function", "function": {"name": "receita_total",
     "description": "Calcula a receita de pedidos concluídos.",
     "parameters": _category_schema()}},
    {"type": "function", "function": {"name": "total_pedidos",
     "description": "Conta pedidos concluídos únicos.",
     "parameters": _category_schema()}},
    {"type": "function", "function": {"name": "ticket_medio",
     "description": "Calcula a receita média por pedido concluído.",
     "parameters": _category_schema()}},
    {"type": "function", "function": {"name": "clientes_unicos",
     "description": "Conta clientes únicos com pedidos concluídos.",
     "parameters": _category_schema()}},
    {"type": "function", "function": {"name": "taxa_cancelamento",
     "description": "Calcula a porcentagem de pedidos cancelados.",
     "parameters": _category_schema()}},
    {"type": "function", "function": {"name": "cinco_cidades",
     "description": "Lista as cinco cidades com maior receita.",
     "parameters": _category_schema()}},
]

def execute_tool(df, name: str, arguments: dict):
    category = arguments.get("categoria")
    category = None if not category or category.lower() == "todas" else category
    functions = {
        "receita_total": lambda: {"receita": total_revenue(df, category)},
        "total_pedidos": lambda: {"pedidos": total_orders(df, category)},
        "ticket_medio": lambda: {"ticket_medio": average_ticket(df, category)},
        "clientes_unicos": lambda: {"clientes_unicos": unique_customers(df, category)},
        "taxa_cancelamento": lambda: {"taxa_cancelamento_percentual": cancellation_rate(df, category)},
        "cinco_cidades": lambda: {"cidades": top_cities(df, category=category).to_dict(orient="records")},
    }
    return functions[name]() if name in functions else {"erro": f"Ferramenta desconhecida: {name}"}
