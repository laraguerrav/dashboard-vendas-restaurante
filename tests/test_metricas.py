import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from vendas.dados import gerar  # noqa: E402
from vendas.metricas import kpis, mapa_calor, preparar, ranking_produtos  # noqa: E402


@pytest.fixture
def pequeno():
    return preparar(pd.DataFrame([
        {"pedido_id": 1, "data_hora": "2026-12-14 12:10", "canal": "iFood", "itens": "A | B", "qtd_itens": 2,
         "valor": 50.0, "pagamento": "Pix", "bairro": "Meireles", "tempo_preparo_min": 20, "status": "Entregue"},
        {"pedido_id": 2, "data_hora": "2026-12-14 19:30", "canal": "Balcão", "itens": "A", "qtd_itens": 1,
         "valor": 30.0, "pagamento": "Dinheiro", "bairro": "Balcão", "tempo_preparo_min": 30, "status": "Entregue"},
        {"pedido_id": 3, "data_hora": "2026-12-15 20:00", "canal": "iFood", "itens": "B", "qtd_itens": 1,
         "valor": 99.0, "pagamento": "Pix", "bairro": "Aldeota", "tempo_preparo_min": 25, "status": "Cancelado"},
    ]))


def test_kpis_ignoram_cancelados(pequeno):
    k = kpis(pequeno)
    assert k["faturamento"] == 80.0
    assert k["pedidos"] == 2
    assert k["ticket_medio"] == 40.0
    assert k["taxa_cancelamento"] == pytest.approx(1 / 3, abs=1e-4)


def test_ranking_conta_itens_de_cada_pedido(pequeno):
    top = ranking_produtos(pequeno)
    assert top.iloc[0].tolist() == ["A", 2]


def test_mapa_calor_tem_os_7_dias(pequeno):
    assert len(mapa_calor(pequeno)) == 7


def test_gerador_tem_pico_no_almoco_e_jantar():
    df = preparar(gerar(dias=28))
    por_hora = df.groupby("hora").size()
    assert por_hora[12] > por_hora[15] and por_hora[20] > por_hora[16]
