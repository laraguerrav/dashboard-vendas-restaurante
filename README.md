# 📊 Dashboard de vendas de restaurante

Um dashboard interativo que transforma os pedidos de um restaurante em respostas para o dono: **quanto vendi, quando vendo mais, o que mais sai e por qual canal**. Feito com **Pandas**, **Streamlit** e **Plotly**.

![Prévia do dashboard](docs/preview.png)

## O que o dashboard responde

| Pergunta do dono | Visualização |
| --- | --- |
| Estou vendendo mais ou menos? | Faturamento por dia + média móvel de 7 dias |
| Quando preciso de mais gente na cozinha? | Mapa de calor de dia da semana × hora |
| O que mais sai? | Ranking de produtos |
| De onde vêm as vendas? | Faturamento por canal (cardápio digital, iFood, WhatsApp, balcão) e por bairro |
| A operação está saudável? | Ticket médio, taxa de cancelamento e tempo médio de preparo |

Filtros na barra lateral: **período** e **canais**.

## Principais leituras (com os dados de exemplo)

- Os picos são às **12h e às 20h**, e **sábado** é o dia mais cheio: é aí que vale reforçar a equipe.
- O **cardápio digital** é o canal que mais fatura, à frente do iFood (onde o restaurante paga comissão).
- A **média móvel de 7 dias** tira o "sobe e desce" do fim de semana e mostra a tendência real.

> **Sobre os dados:** são **sintéticos**, gerados por `src/vendas/dados.py` (90 dias, cerca de 5.800 pedidos) com padrões realistas: picos no almoço e no jantar, mais movimento no fim de semana, crescimento leve ao longo do período e cerca de 4% de cancelamentos. Para usar dados reais, basta um CSV com as mesmas colunas.

## Decisões de projeto

- **Cálculos separados da interface:** todas as métricas ficam em `metricas.py`, como funções puras que recebem um DataFrame. Assim dá para testar sem abrir o dashboard.
- **Cancelados fora do faturamento:** entram só na taxa de cancelamento.
- **Mapa de calor em média por semana**, e não em total, para comparar períodos de tamanhos diferentes.

## Como rodar

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m vendas.dados    # gera data/pedidos.csv
streamlit run app.py
pytest
python scripts/gerar_preview.py          # atualiza a imagem do README
```

## Estrutura

```
├── app.py                    # dashboard (Streamlit + Plotly)
├── data/pedidos.csv          # pedidos sintéticos
├── docs/preview.png
├── scripts/gerar_preview.py
├── src/vendas/
│   ├── dados.py              # gerador de dados
│   └── metricas.py           # KPIs, séries, mapa de calor e rankings
└── tests/test_metricas.py
```

## Próximos passos

- Conectar direto ao banco de dados do sistema de pedidos
- Previsão de demanda por hora para planejar a equipe
- Alerta quando o tempo de preparo passar do normal

---
Feito por **Lara Guerra** · [Portfólio](https://laraguerrav.github.io) · [LinkedIn](https://linkedin.com/in/laraguerra)
