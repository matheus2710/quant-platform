"""
Fase 0/1 — Coleta de dados de EXEMPLO (não é a fonte final).

Este script usa o Yahoo Finance (via yfinance) apenas para termos dados
reais para prototipar a lógica de indicadores e backtest enquanto
configuramos a conexão MT5 -> XP no desktop (fonte definitiva para o
mini índice intraday).

Limitações conhecidas deste script (por isso é temporário):
- Não tem o WIN (mini índice futuro) diretamente; usamos o ^BVSP
  (índice Ibovespa à vista) como proxy para prototipar.
- Dados diários, não intraday — só serve para testar a estrutura do
  pipeline (baixar -> limpar -> salvar), não para estratégias de
  day trade de verdade.

Quando a Fase 1 "de verdade" estiver pronta, este script será
substituído por um que se conecta ao MetaTrader5 e traz o WIN em
timeframes de minutos.
"""

import yfinance as yf
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def fetch_ibovespa_daily(start="2020-01-01"):
    """Baixa histórico diário do Ibovespa (proxy temporário do WIN)."""
    df = yf.download("^BVSP", start=start, auto_adjust=True)

    # yfinance recente retorna colunas em MultiIndex (ex: ('Close', '^BVSP')).
    # Achatamos para ficar só com o nome da métrica (ex: 'close').
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns=str.lower)
    df.index.name = "date"
    return df


def main():
    print("Baixando dados de exemplo (Ibovespa diário)...")
    df = fetch_ibovespa_daily()

    output_path = DATA_DIR / "ibovespa_daily_sample.csv"
    df.to_csv(output_path)

    print(f"Concluído. {len(df)} linhas salvas em: {output_path}")
    print(df.tail())


if __name__ == "__main__":
    main()
