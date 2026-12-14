import pandas as pd

def completed(df: pd.DataFrame, category: str | None = None) -> pd.DataFrame:
    result = df[df["status"].eq("concluido")].copy()
    if category and category != "Todas":
        result = result[result["categoria"].eq(category)]
    return result

def total_revenue(df, category=None) -> float:
    return float(completed(df, category)["receita"].sum())

def total_orders(df, category=None) -> int:
    return int(completed(df, category)["pedido"].nunique())

def average_ticket(df, category=None) -> float:
    result = completed(df, category)
    orders = result["pedido"].nunique()
    return float(result["receita"].sum() / orders) if orders else 0.0

def unique_customers(df, category=None) -> int:
    return int(completed(df, category)["cliente"].nunique())

def cancellation_rate(df, category=None) -> float:
    result = df.copy()
    if category and category != "Todas":
        result = result[result["categoria"].eq(category)]
    total = int(result["pedido"].nunique())
    cancelled = int(result[result["status"].eq("cancelado")]["pedido"].nunique())
    return float(cancelled / total * 100) if total else 0.0

def monthly_revenue(df, category=None) -> pd.DataFrame:
    result = completed(df, category).copy()
    if result.empty:
        return pd.DataFrame({"mes": pd.Series(dtype="datetime64[ns]"), "receita": pd.Series(dtype="float64")})
    result["mes"] = result["data"].dt.to_period("M").dt.to_timestamp()
    return result.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")

def top_cities(df, limit=5, category=None) -> pd.DataFrame:
    result = completed(df, category)
    if result.empty:
        return pd.DataFrame({"cidade": pd.Series(dtype="str"), "receita": pd.Series(dtype="float64")})
    return result.groupby("cidade", as_index=False)["receita"].sum().sort_values(
        "receita", ascending=False
    ).head(limit)
