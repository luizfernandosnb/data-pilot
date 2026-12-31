from decimal import Decimal
import pandas as pd


def completed_orders(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"].copy()


def total_revenue(df: pd.DataFrame) -> Decimal:
    total = completed_orders(df)["receita"].sum()
    return Decimal(str(total)).quantize(Decimal("0.01"))


def total_orders(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["pedido_id"].nunique())


def products_sold(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["quantidade"].sum())


def unique_clients(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["cliente_id"].nunique())


def average_ticket_value(df: pd.DataFrame) -> Decimal:
    orders = total_orders(df)
    if orders == 0:
        return Decimal("0.00")
    return (total_revenue(df) / orders).quantize(Decimal("0.01"))


def revenue_per_client(df: pd.DataFrame) -> Decimal:
    clients = unique_clients(df)
    if clients == 0:
        return Decimal("0.00")
    return (total_revenue(df) / clients).quantize(Decimal("0.01"))


def cancellation_rate(df: pd.DataFrame) -> float:
    total = df["pedido_id"].nunique()
    cancelled = df.loc[df["status"] == "cancelado", "pedido_id"].nunique()
    return float(cancelled / total * 100) if total else 0.0


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    valid = completed_orders(df)
    return valid.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")


def top_cities(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    valid = completed_orders(df)
    return valid.groupby("cidade", as_index=False)["receita"].sum().nlargest(n, "receita")