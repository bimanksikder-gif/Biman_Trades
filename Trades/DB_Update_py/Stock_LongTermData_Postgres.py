# Update stock_longterm table to store long term indicators of stock.
# Do run on Sunday Evening, Wednesday evening

from pathlib import Path

import requests
import pandas as pd
#import numpy as np
import psycopg2
from psycopg2.extras import execute_values
#import talib as ta
from ta.momentum import RSIIndicator
from ta.volatility import AverageTrueRange, BollingerBands
from ta.trend import EMAIndicator
from datetime import datetime, timedelta
import sys


sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

# Modified by Biman and it is working

# ==========================================================
# CONFIGURATION
# ==========================================================

DB_CONFIG = config.DB_CONFIG

DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

# ==========================================================
# POSTGRES
# ==========================================================

def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_symbols():
    conn = get_connection()

    query = """
        SELECT symbol,
               dhan_sec_id,
               nse_index,
               nifty_group as tag1
        FROM stock_fundamentals
        WHERE market_cap>20000000000
        ORDER BY symbol
    """

    df = pd.read_sql(query, conn)

    conn.close()

    return df


# ==========================================================
# DHAN HISTORICAL DATA
# ==========================================================

def get_historical_data(security_id):
    file_path = Path("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes\\config.py")
    epoch_time = file_path.stat().st_mtime
    file_time = datetime.fromtimestamp(epoch_time)
    to_date = datetime.today()
    if (to_date - file_time).days > 0 :
        print("Access token is expired. Please update the access token in config.py")
        exit()

    from_date = to_date - timedelta(days=450)

    url = "https://api.dhan.co/v2/charts/historical"

    payload = {
        "securityId": str(security_id),
        "exchangeSegment": "NSE_EQ",
        "instrument": "EQUITY",
        "expiryCode": 0,
        "oi": False,
        "fromDate": from_date.strftime("%Y-%m-%d"),
        "toDate": to_date.strftime("%Y-%m-%d")
    }

    headers = {
        "access-token": DHAN_ACCESS_TOKEN,
        "client-id": DHAN_CLIENT_ID,
        "Content-Type": "application/json"
    }

    r = requests.post(
        url,
        json=payload,
        headers=headers,
        timeout=60
    )

    r.raise_for_status()

    data = r.json()

    if "open" not in data:
        return None

    df = pd.DataFrame({
        "date": pd.to_datetime(data["timestamp"], unit="s"),
        "open": data["open"],
        "high": data["high"],
        "low": data["low"],
        "close": data["close"],
        "volume": data["volume"]
    })

    df.sort_values("date", inplace=True)

    return df


# ==========================================================
# INDICATORS
# ==========================================================

def add_rsi(df, period=14):

    rsi = RSIIndicator(df["close"], period)

    df["rsi"] = rsi.rsi()

    df["rsi_ema"] = (
        df["rsi"]
        .ewm(span=period, adjust=False)
        .mean()
    )

    return df


def add_atr(df, period=14):

    atr = AverageTrueRange(
        high=df["high"],
        low=df["low"],
        close=df["close"],
        window=period
    )

    df["atr"] = atr.average_true_range()

    return df


def add_ema(df, period):

    ema = EMAIndicator(
        close=df["close"],
        window=period
    )

    df[f"ema_{period}"] = ema.ema_indicator()

    return df


def add_bb(df):

    bb = BollingerBands(
        close=df["close"],
        window=21,
        window_dev=2
    )

    df["bb_high"] = bb.bollinger_hband()
    df["bb_low"] = bb.bollinger_lband()
    df["bb_mid"] = bb.bollinger_mavg()

    return df


# ==========================================================
# RESAMPLING
# ==========================================================

def create_weekly(df):

    return (
        df
        .set_index("date")
        .resample("W")
        .agg({
            "open":"first",
            "high":"max",
            "low":"min",
            "close":"last",
            "volume":"sum"
        })
        .dropna()
        .reset_index()
    )


def create_monthly(df):

    return (
        df
        .set_index("date")
        .resample("ME")
        .agg({
            "open":"first",
            "high":"max",
            "low":"min",
            "close":"last",
            "volume":"sum"
        })
        .dropna()
        .reset_index()
    )


# ==========================================================
# CALCULATE INDICATORS
# ==========================================================

def calculate_indicators(symbol, nse_index, tag1, daily_df):

    weekly_df = create_weekly(daily_df)
    monthly_df = create_monthly(daily_df)

    # Daily
    daily_df = add_rsi(daily_df)
    daily_df = add_ema(daily_df, 100)
    daily_df = add_ema(daily_df, 200)

    # Weekly
    weekly_df = add_rsi(weekly_df)
    weekly_df = add_atr(weekly_df)
    weekly_df = add_ema(weekly_df, 5)
    weekly_df = add_ema(weekly_df, 21)
    weekly_df = add_bb(weekly_df)

    weekly_df["volume_ema_14"] = (
        weekly_df["volume"]
        .ewm(span=14, adjust=False)
        .mean()
    )

    # Monthly
    monthly_df = add_rsi(monthly_df)
    monthly_df = add_atr(monthly_df)
    monthly_df = add_ema(monthly_df, 5)

    monthly_df["volume_ema_5"] = (
        monthly_df["volume"]
        .ewm(span=5, adjust=False)
        .mean()
    )

    latest_daily = daily_df.iloc[-1]
    latest_weekly = weekly_df.iloc[-1]
    latest_monthly = monthly_df.iloc[-1]

    # print(latest_daily['rsi'])
    # exit()


    return {
        "symbol": symbol,
        "nse_index": nse_index,
        "tag1": tag1,

        "monthly_rsi_14": float(latest_monthly["rsi"]),
        "monthly_rsi_ema": float(latest_monthly["rsi_ema"]),

        "weekly_rsi_14": float(latest_weekly["rsi"]),
        "weekly_rsi_ema": float(latest_weekly["rsi_ema"]),

        "daily_rsi_14": float(latest_daily["rsi"]),

        "monthly_atr": float(latest_monthly["atr"]),
        "weekly_atr": float(latest_weekly["atr"]),

        "monthly_ema_5": float(latest_monthly["ema_5"]),
        "weekly_ema_5": float(latest_weekly["ema_5"]),
        "weekly_ema_21": float(latest_weekly["bb_mid"]),

        "daily_ema_100": float(latest_daily["ema_100"]),
        "daily_ema_200": float(latest_daily["ema_200"]),

        "weekly_bb_high": float(latest_weekly["bb_high"]),
        "weekly_bb_low": float(latest_weekly["bb_low"]),

        "monthly_volume": float(latest_monthly["volume"]),
        "monthly_volume_ema_5": float(latest_monthly["volume_ema_5"]),

        "weekly_volume": float(latest_weekly["volume"]),
        "weekly_volume_ema_14": float(latest_weekly["volume_ema_14"])
    }


# ==========================================================
# UPSERT
# ==========================================================

def upsert_stock_long_term(rows):

    conn = get_connection()

    cur = conn.cursor()

    sql = """
    INSERT INTO stock_longterm(
        symbol,
        nse_index,
        tag1,
        monthly_rsi_14,
        monthly_rsi_ema,
        weekly_rsi_14,
        weekly_rsi_ema,
        daily_rsi_14,
        monthly_atr,
        weekly_atr,
        monthly_ema_5,
        weekly_ema_5,
        weekly_ema_21,
        daily_ema_100,
        daily_ema_200,
        weekly_bb_high,
        weekly_bb_low,
        monthly_volume,
        monthly_volume_ema_5,
        weekly_volume,
        weekly_volume_ema_14,
        updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        nse_index=EXCLUDED.nse_index,
        tag1=EXCLUDED.tag1,
        monthly_rsi_14=EXCLUDED.monthly_rsi_14,
        monthly_rsi_ema=EXCLUDED.monthly_rsi_ema,
        weekly_rsi_14=EXCLUDED.weekly_rsi_14,
        weekly_rsi_ema=EXCLUDED.weekly_rsi_ema,
        daily_rsi_14=EXCLUDED.daily_rsi_14,
        monthly_atr=EXCLUDED.monthly_atr,
        weekly_atr=EXCLUDED.weekly_atr,
        monthly_ema_5=EXCLUDED.monthly_ema_5,
        weekly_ema_5=EXCLUDED.weekly_ema_5,
        weekly_ema_21=EXCLUDED.weekly_ema_21,
        daily_ema_100=EXCLUDED.daily_ema_100,
        daily_ema_200=EXCLUDED.daily_ema_200,
        weekly_bb_high=EXCLUDED.weekly_bb_high,
        weekly_bb_low=EXCLUDED.weekly_bb_low,
        monthly_volume=EXCLUDED.monthly_volume,
        monthly_volume_ema_5=EXCLUDED.monthly_volume_ema_5,
        weekly_volume=EXCLUDED.weekly_volume,
        weekly_volume_ema_14=EXCLUDED.weekly_volume_ema_14,
        updated_at=NOW()
    """

    values = [
        tuple(list(r.values()) + [datetime.now()])
        for r in rows
    ]

    execute_values(cur, sql, values)

    conn.commit()
    cur.close()
    conn.close()


# ==========================================================
# MAIN
# ==========================================================

def main():
    symbols_df = get_symbols()

    results = []

    for _, row in symbols_df.iterrows():
        try:
            print("Processing", row["symbol"])
            daily_df = get_historical_data(row["dhan_sec_id"])
            if daily_df is None:
                continue

            result = calculate_indicators(
                row["symbol"],
                row["nse_index"],
                row["tag1"],
                daily_df
            )

            results.append(result)

        except Exception as e:
            print(row["symbol"], e)

    if results:
        upsert_stock_long_term(results)

    print("Completed")


main()