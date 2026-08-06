# Quant Platform — Mini Índice (WIN)

Plataforma pessoal de análise quantitativa para day trade do mini índice (B3),
com detecção de padrões, geração de estratégias e backtest.

## Estrutura de pastas

```
quant-platform/
├── data/          # Dados brutos e processados (CSV, banco local)
├── scripts/       # Scripts de coleta e processamento de dados
├── notebooks/      # Jupyter notebooks para exploração e prototipagem
├── strategies/    # Definições de estratégias (regras de entrada/saída)
├── backtests/     # Resultados e relatórios de backtest
└── venv/          # Ambiente virtual Python (não versionar no Git)
```

## Roadmap

- [x] Fase 0 — Ambiente configurado
- [ ] Fase 1 — Coleta de dados intraday (MT5 + XP)
- [ ] Fase 2 — Indicadores e detecção de padrões
- [ ] Fase 3 — Motor de geração de estratégias
- [ ] Fase 4 — Backtest + validação walk-forward
- [ ] Fase 5 — Dashboard (Streamlit)
- [ ] Fase 6 — Refinamento de dados (tick/book)
- [ ] Fase 7 — Automação de execução (MT5 Expert Advisor)

## Ativo alvo

Mini Índice Futuro (WIN) — B3, via MetaTrader5 conectado à conta XP.

## Como rodar

```bash
source venv/bin/activate       # ativa o ambiente virtual
pip install -r requirements.txt
python scripts/fetch_sample_data.py   # coleta dados de exemplo (fase 0/1)
```
