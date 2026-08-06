"""
Fase 1 — Coleta de dados REAIS do mini índice (WIN) via MetaTrader5.

Este script roda APENAS no Windows (desktop), com o terminal MT5 aberto
e logado na conta demo da XP. Ele se conecta à instância do MT5 já
rodando, baixa o histórico de candles do WIN, e salva em CSV.

Antes de rodar:
1. Abra e faça login no MT5 (servidor demo.mt5.xpi.com.br:443)
2. Confirme que o WIN está na sua "Observação de Mercado"
3. Ajuste a variável SYMBOL abaixo para o código exato do contrato
   vigente (ex: "WINQ26") — confira no MT5 qual está ativo agora
"""

import MetaTrader5 as mt5
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

# ---- CONFIGURAÇÃO ----
SYMBOL = "WINQ26"          # TROQUE para o código do vencimento vigente
TIMEFRAME = mt5.TIMEFRAME_M5   # candles de 5 em 5 minutos (pode trocar por M1, M15 etc.)
DAYS_BACK = 30              # quantos dias de histórico buscar

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def connect():
    """Conecta à instância do MT5 que já deve estar aberta e logada."""
    if not mt5.initialize():
        raise RuntimeError(f"Falha ao conectar ao MT5: {mt5.last_error()}")
    print("Conectado ao MT5 com sucesso.")
    print("Conta:", mt5.account_info())


def fetch_candles(symbol=SYMBOL, timeframe=TIMEFRAME, days_back=DAYS_BACK):
    """Baixa candles históricos do ativo informado."""
    # Garante que o símbolo está visível/selecionado
    if not mt5.symbol_select(symbol, True):
        raise RuntimeError(
            f"Não foi possível selecionar o símbolo '{symbol}'. "
            f"Confirme o código exato do contrato vigente no MT5."
        )

    end = datetime.now()
    start = end - timedelta(days=days_back)

    rates = mt5.copy_rates_range(symbol, timeframe, start, end)
    if rates is None or len(rates) == 0:
        raise RuntimeError(
            f"Nenhum dado retornado para '{symbol}'. "
            f"Verifique se o símbolo está correto e se o mercado tem histórico "
            f"suficiente para o período pedido."
        )

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = df.rename(columns={
        "time": "datetime",
        "tick_volume": "volume",
    })
    df = df[["datetime", "open", "high", "low", "close", "volume", "spread"]]
    return df


def main():
    connect()
    try:
        df = fetch_candles()
        output_path = DATA_DIR / f"{SYMBOL}_{TIMEFRAME}_candles.csv"
        df.to_csv(output_path, index=False)
        print(f"\n{len(df)} candles salvos em: {output_path}")
        print(df.tail())
    finally:
        mt5.shutdown()


if __name__ == "__main__":
    main()
