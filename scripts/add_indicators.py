"""
Fase 2 — Indicadores técnicos e preparação dos dados para o motor de
estratégias.

Lê o CSV de candles do WIN (coletado na Fase 1 via MT5), trata os dados
(gaps, tipos) e calcula um conjunto de indicadores técnicos comumente
usados em day trade.

Roda no Mac (é aqui que temos o pandas-ta instalado).
"""

import pandas as pd
import pandas_ta as ta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_candles(filename):
    """Carrega o CSV de candles e prepara o índice de tempo."""
    path = DATA_DIR / filename
    df = pd.read_csv(path, parse_dates=["datetime"])
    df = df.sort_values("datetime").reset_index(drop=True)

    # Timestamps duplicados quebram o cálculo de alguns indicadores
    # (ex: MACD) mais adiante. É raro, mas acontece em dados de mercado
    # reais — melhor tratar aqui, de forma explícita, do que deixar
    # quebrar silenciosamente lá na frente.
    n_before = len(df)
    df = df.drop_duplicates(subset="datetime", keep="last")
    n_dropped = n_before - len(df)
    if n_dropped > 0:
        print(f"Aviso: {n_dropped} timestamp(s) duplicado(s) removido(s).")

    df = df.set_index("datetime")
    return df


def flag_gaps(df, expected_minutes=5):
    """
    Marca candles onde o intervalo em relação ao anterior é maior que o
    esperado — sinal de gap de liquidez ou pausa no pregão (ex: o buraco
    de 18:20 -> 18:30 que vimos na Fase 1).

    Não removemos essas linhas automaticamente: cada estratégia pode
    querer tratar isso de um jeito diferente (ex: ignorar o candle
    seguinte a um gap grande, ou tratá-lo normalmente). Deixamos marcado
    para decidir depois.
    """
    diffs = df.index.to_series().diff().dt.total_seconds() / 60
    df["gap_minutes"] = diffs
    df["is_gap"] = diffs > expected_minutes
    return df


def add_indicators(df):
    """Adiciona um conjunto inicial de indicadores técnicos ao DataFrame."""

    # Médias móveis — tendência de curto e médio prazo
    df["sma_9"] = ta.sma(df["close"], length=9)
    df["sma_21"] = ta.sma(df["close"], length=21)
    df["ema_9"] = ta.ema(df["close"], length=9)

    # RSI — força relativa (sobrecompra/sobrevenda)
    df["rsi_14"] = ta.rsi(df["close"], length=14)

    # MACD — momentum
    macd = ta.macd(df["close"])
    df = pd.concat([df, macd], axis=1)

    # Bandas de Bollinger — volatilidade
    bbands = ta.bbands(df["close"], length=20)
    df = pd.concat([df, bbands], axis=1)

    # ATR — volatilidade em pontos, útil para dimensionar stops
    df["atr_14"] = ta.atr(df["high"], df["low"], df["close"], length=14)

    # VWAP — preço médio ponderado por volume, referência clássica em day trade
    # (calculado por dia, reiniciando a cada novo pregão)
    df["date"] = df.index.date
    df["vwap"] = (
        df.groupby("date")
        .apply(lambda g: (g["close"] * g["volume"]).cumsum() / g["volume"].cumsum())
        .reset_index(level=0, drop=True)
    )
    df = df.drop(columns=["date"])

    return df


def main(filename="WINQ26_5_candles.csv"):
    print(f"Carregando {filename}...")
    df = load_candles(filename)
    print(f"{len(df)} candles carregados.")

    df = flag_gaps(df)
    n_gaps = df["is_gap"].sum()
    print(f"{n_gaps} gaps detectados (intervalos maiores que o esperado).")

    df = add_indicators(df)

    output_path = DATA_DIR / filename.replace(".csv", "_with_indicators.csv")
    df.to_csv(output_path)
    print(f"\nSalvo com indicadores em: {output_path}")
    print(df.tail())


if __name__ == "__main__":
    main()
