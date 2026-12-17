"""Cálculos do dashboard. Funções puras sobre o DataFrame de pedidos, fáceis de testar."""

from __future__ import annotations

import pandas as pd

DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


def preparar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["data_hora"] = pd.to_datetime(df["data_hora"])
    df["data"] = df["data_hora"].dt.date
    df["hora"] = df["data_hora"].dt.hour
    df["dia_semana"] = df["data_hora"].dt.dayofweek.map(dict(enumerate(DIAS)))
    return df


def kpis(df: pd.DataFrame) -> dict:
    entregues = df[df["status"] == "Entregue"]
    return {
        "faturamento": round(float(entregues["valor"].sum()), 2),
        "pedidos": int(len(entregues)),
        "ticket_medio": round(float(entregues["valor"].mean()), 2) if len(entregues) else 0.0,
        "taxa_cancelamento": round(float((df["status"] == "Cancelado").mean()), 4) if len(df) else 0.0,
        "tempo_medio_preparo": round(float(entregues["tempo_preparo_min"].mean()), 1) if len(entregues) else 0.0,
    }


def faturamento_diario(df: pd.DataFrame) -> pd.DataFrame:
    e = df[df["status"] == "Entregue"]
    diario = e.groupby("data", as_index=False).agg(faturamento=("valor", "sum"), pedidos=("pedido_id", "count"))
    diario["media_7d"] = diario["faturamento"].rolling(7, min_periods=1).mean()
    return diario


def mapa_calor(df: pd.DataFrame) -> pd.DataFrame:
    """Pedidos médios por dia da semana × hora: mostra os horários de pico."""
    e = df[df["status"] == "Entregue"]
    semanas = max(e["data"].nunique() / 7, 1)
    tabela = e.pivot_table(index="dia_semana", columns="hora", values="pedido_id", aggfunc="count", fill_value=0)
    return (tabela / semanas).round(1).reindex(DIAS)


def ranking_produtos(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    e = df[df["status"] == "Entregue"]
    itens = e["itens"].str.split(r" \| ").explode()
    return itens.value_counts().head(n).rename_axis("produto").reset_index(name="vendas")


def por_coluna(df: pd.DataFrame, coluna: str) -> pd.DataFrame:
    e = df[df["status"] == "Entregue"]
    return (e.groupby(coluna, as_index=False).agg(faturamento=("valor", "sum"), pedidos=("pedido_id", "count"))
            .sort_values("faturamento", ascending=False))
