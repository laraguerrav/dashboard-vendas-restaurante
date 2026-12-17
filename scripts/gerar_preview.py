"""Gera docs/preview.png (imagem estática do dashboard para o README)."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
from vendas.metricas import faturamento_diario, kpis, mapa_calor, por_coluna, preparar, ranking_produtos  # noqa: E402

AZUL, CINZA = "#1F6E8C", "#9AA5B1"
df = preparar(pd.read_csv(RAIZ / "data" / "pedidos.csv"))
k = kpis(df)

fig, ax = plt.subplots(2, 2, figsize=(14, 8.5), gridspec_kw={"hspace": 0.45, "wspace": 0.3})
def br(v, casas=0):
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


fig.suptitle(f"Faturamento R\\$ {br(k['faturamento'])} · {br(k['pedidos'])} pedidos · ticket médio R\\$ {br(k['ticket_medio'], 2)}",
             fontsize=14, fontweight="bold", x=0.06, ha="left")

d = faturamento_diario(df)
ax[0, 0].plot(d["data"], d["faturamento"], color=CINZA, lw=1, label="Por dia")
ax[0, 0].plot(d["data"], d["media_7d"], color=AZUL, lw=2.5, label="Média de 7 dias")
ax[0, 0].set_title("Faturamento diário (R$): cresce e tem pico no fim de semana", loc="left", fontsize=10)
ax[0, 0].legend(frameon=False, fontsize=9)
ax[0, 0].tick_params(axis="x", labelsize=8, rotation=30)

m = mapa_calor(df)
im = ax[0, 1].imshow(m.values, cmap="Blues", aspect="auto")
ax[0, 1].set_xticks(range(len(m.columns)), [f"{h}h" for h in m.columns], fontsize=8)
ax[0, 1].set_yticks(range(len(m.index)), m.index, fontsize=8)
ax[0, 1].set_title("Pedidos por hora: picos às 12h e às 20h, sábado é o dia mais cheio", loc="left", fontsize=10)
fig.colorbar(im, ax=ax[0, 1], shrink=0.8)

t = ranking_produtos(df, 8).iloc[::-1]
ax[1, 0].barh(t["produto"], t["vendas"], color=AZUL)
ax[1, 0].set_title("Produtos mais vendidos (unidades)", loc="left", fontsize=10)
ax[1, 0].tick_params(labelsize=8)

c = por_coluna(df, "canal")
ax[1, 1].bar(c["canal"], c["faturamento"] / 1000, color=[AZUL] + [CINZA] * (len(c) - 1))
ax[1, 1].set_title("Faturamento por canal (R$ mil): o cardápio digital lidera", loc="left", fontsize=10)
ax[1, 1].tick_params(labelsize=8)

for a in ax.flat:
    a.spines[["top", "right"]].set_visible(False)
(RAIZ / "docs").mkdir(exist_ok=True)
fig.savefig(RAIZ / "docs" / "preview.png", dpi=110, bbox_inches="tight")
print("ok")
