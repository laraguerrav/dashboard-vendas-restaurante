"""Gera pedidos SINTÉTICOS de um restaurante (90 dias), com padrões realistas:
picos no almoço e no jantar, mais movimento no fim de semana, canais e pagamentos variados.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

PRODUTOS = {  # nome: (categoria, preço)
    "Baião de dois": ("Pratos", 32.9), "Carne de sol com macaxeira": ("Pratos", 45.0),
    "Peixe ao molho de camarão": ("Pratos", 52.5), "Frango grelhado": ("Pratos", 29.9),
    "Tapioca de queijo coalho": ("Lanches", 14.0), "Cuscuz com ovo": ("Lanches", 12.5),
    "Suco de caju": ("Bebidas", 9.0), "Cajuína": ("Bebidas", 7.5), "Refrigerante": ("Bebidas", 6.0),
    "Cocada de forno": ("Sobremesas", 8.0),
}
CANAIS = {"Cardápio digital": 0.42, "iFood": 0.30, "WhatsApp": 0.16, "Balcão": 0.12}
PAGAMENTOS = {"Pix": 0.48, "Cartão de crédito": 0.32, "Cartão de débito": 0.12, "Dinheiro": 0.08}
BAIRROS = ["Meireles", "Aldeota", "Varjota", "Papicu", "Cocó", "Fátima", "Benfica", "Centro"]

# peso de cada hora do dia (11h às 23h): pico no almoço e no jantar
PESO_HORA = {11: 4, 12: 10, 13: 8, 14: 3, 15: 1, 16: 1, 17: 2, 18: 5, 19: 9, 20: 10, 21: 7, 22: 3}
PESO_DIA = [0.8, 0.85, 0.9, 1.0, 1.3, 1.5, 1.25]  # seg..dom


def gerar(dias: int = 90, fim: date = date(2026, 12, 15), semente: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(semente)
    horas, pesos_h = zip(*PESO_HORA.items())
    pesos_h = np.array(pesos_h) / sum(pesos_h)
    nomes = list(PRODUTOS)
    popularidade = np.array([10, 7, 3, 6, 5, 4, 8, 6, 5, 3], dtype=float)
    popularidade /= popularidade.sum()
    linhas, pedido_id = [], 1
    for d in range(dias):
        dia = fim - timedelta(days=dias - 1 - d)
        tendencia = 1 + 0.15 * d / dias  # restaurante crescendo
        n = rng.poisson(55 * PESO_DIA[dia.weekday()] * tendencia)
        for _ in range(n):
            hora = int(rng.choice(horas, p=pesos_h))
            momento = datetime.combine(dia, datetime.min.time()) + timedelta(hours=hora, minutes=int(rng.integers(0, 60)))
            canal = rng.choice(list(CANAIS), p=list(CANAIS.values()))
            itens = rng.choice(nomes, size=int(rng.integers(1, 4)), replace=False, p=popularidade)
            valor = sum(PRODUTOS[i][1] for i in itens)
            entrega = canal != "Balcão"
            linhas.append({
                "pedido_id": pedido_id,
                "data_hora": momento,
                "canal": canal,
                "itens": " | ".join(itens),
                "qtd_itens": len(itens),
                "valor": round(valor + (6.0 if entrega else 0), 2),
                "pagamento": rng.choice(list(PAGAMENTOS), p=list(PAGAMENTOS.values())),
                "bairro": rng.choice(BAIRROS) if entrega else "Balcão",
                "tempo_preparo_min": int(np.clip(rng.normal(22 + (8 if hora in (12, 13, 19, 20) else 0), 6), 8, 60)),
                "status": "Cancelado" if rng.random() < 0.04 else "Entregue",
            })
            pedido_id += 1
    return pd.DataFrame(linhas)


if __name__ == "__main__":
    destino = Path(__file__).resolve().parents[2] / "data" / "pedidos.csv"
    df = gerar()
    df.to_csv(destino, index=False)
    print(f"{len(df)} pedidos -> {destino}")
