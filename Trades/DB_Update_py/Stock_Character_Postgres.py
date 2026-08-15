"""Print a stock-character summary from the SYMBOL_HIGH_LOW table."""

import sys
from datetime import datetime
from collections import Counter
import math
import pandas as pd
import psycopg2


sys.path.append(r"d:\Trade\Algo-Trade\Django-app\trade_venv1\Biman_Trades\Trades\py-codes")
import config
from psycopg2.extras import execute_values


TRENDS = ("Bull-Reversal", "Bear-Reversal", "Up Trend", "Down Trend")
# DISPLAY_SYMBOL = "360ONE"
INDICATORS = (
    "volume_to_volume_ma_pct",
    "volume_pre_to_volume_ma_pct",
    "distance_ema_pre",
    "distance_ema",
    "distance_macd",
    "distance_macd_pre",
    "macd",
    "distance_bb",
    "distance_bb_pre",
    "rsi",
)

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_data() -> pd.DataFrame:
    """Read the complete table; trends are filtered while preparing each group."""
    query = """
        SELECT symbol, trend, volume, volume_pre, volume_ma, 
                distance_ema, distance_ema_pre, distance_bb, distance_bb_pre,
                macd, rsi, distance_macd, distance_macd_pre
        FROM symbol_high_low
        ORDER BY symbol, trend, dates
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()

    # with psycopg2.connect(**config.DB_CONFIG) as connection:
    #     return pd.read_sql_query(query, connection)


def numeric_mode(values: pd.Series):
    """Return one mode after two-decimal rounding, or None when no data exists."""
    values = pd.to_numeric(values, errors="coerce").dropna().round(2)
    if values.empty:
        return None
    return values.mode().iloc[0]


def prepare_indicator_data(data: pd.DataFrame) -> pd.DataFrame:
    """Prepare the requested numeric columns before calculating statistics."""
    data = data.copy()
    for column in ("volume", "volume_pre", "volume_ma", 
                "distance_ema", "distance_ema_pre", "distance_bb", "distance_bb_pre",
                "macd", "rsi", "distance_macd", "distance_macd_pre"):
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data["volume_to_volume_ma_pct"] = (
        (data["volume"] - data["volume_ma"])
        / data["volume_ma"]
        * 100
    )
    data["volume_pre_to_volume_ma_pct"] = (
            (data["volume_pre"] - data["volume_ma"])
            / data["volume_ma"]
            * 100
        )
    data.loc[data["volume_ma"] == 0, "volume_to_volume_ma_pct"] = pd.NA
    data.loc[data["volume_ma"] == 0, "volume_pre_to_volume_ma_pct"] = pd.NA
    return data


def make_report(data: pd.DataFrame) -> pd.DataFrame:
    """Prepare each sorted symbol/trend dataset, then calculate mode and range."""
    data = prepare_indicator_data(data)

    rows = []
    symbols = sorted(data["symbol"].dropna().unique())

    for symbol in symbols:
        symbol_data = data[data["symbol"] == symbol]
        for trend in TRENDS:
            # This is the prepared data for one symbol and one trend.

            trend_data = symbol_data[symbol_data["trend"] == trend]
            if trend_data.empty:
                continue

            row = {"symbol": symbol, "trend": trend, "records": len(trend_data)}
            for indicator in INDICATORS:
                values = trend_data[indicator].dropna()

                # Assign each float to its lower bin boundary
                # e.g., 57.0 with bin_size 10 becomes floor(5.7)*10 = 50.0
                bin = 1 if ('ema' in indicator) or ('_bb' in indicator) else 3
                bin_data = [math.floor(float(val) / bin) * bin for val in values]

                # Count frequencies of each bin range
                bin_counts = Counter(bin_data)
                # Extract the highest frequency range
                most_common_low_boundary, highest_count = bin_counts.most_common(1)[0]
                second_common_low_boundary, second_count = bin_counts.most_common(2)[-1]
                high_boundary = most_common_low_boundary + bin
                sec_boundary = second_common_low_boundary + bin
                value_str = ((high_boundary, highest_count), (sec_boundary, second_count))
                # print(str(value_str))
                # exit()

                row[f"{indicator}_mode"] = str(value_str)
                # row[f"{indicator}_min"] = values.min() if not values.empty else None
                # row[f"{indicator}_max"] = values.max() if not values.empty else None
            rows.append(row)

    return pd.DataFrame(rows)

def upsert_report(report: pd.DataFrame) -> None:
    """Insert report modes, or update them when symbol/trend already exists."""
    if report.empty:
        return

    columns = [
        "symbol", "trend", "volume_to_volume_ma_pct_mode",
        "volume_pre_to_volume_ma_pct_mode", "distance_ema_pre_mode",
        "distance_ema_mode", "distance_macd_mode", "distance_macd_pre_mode",
        "macd_mode", "distance_bb_mode", "distance_bb_pre_mode", "rsi_mode",
    ]
    update_time = datetime.now()
    values = []
    for _, row in report.iterrows():
        modes = [None if pd.isna(row[column]) else row[column]
                 for column in columns[2:]]
        values.append((row["symbol"], row["trend"], *modes, update_time))

    query = """
        INSERT INTO stock_character (
            symbol, trend, volume_to_volume_ma_pct,
            volume_pre_to_volume_ma_pct, distance_ema_pre, distance_ema,
            distance_macd, distance_macd_pre, macd, distance_bb,
            distance_bb_pre, rsi, updated_at
        ) VALUES %s
        ON CONFLICT (symbol, trend) DO UPDATE SET
            volume_to_volume_ma_pct = EXCLUDED.volume_to_volume_ma_pct,
            volume_pre_to_volume_ma_pct = EXCLUDED.volume_pre_to_volume_ma_pct,
            distance_ema_pre = EXCLUDED.distance_ema_pre,
            distance_ema = EXCLUDED.distance_ema,
            distance_macd = EXCLUDED.distance_macd,
            distance_macd_pre = EXCLUDED.distance_macd_pre,
            macd = EXCLUDED.macd,
            distance_bb = EXCLUDED.distance_bb,
            distance_bb_pre = EXCLUDED.distance_bb_pre,
            rsi = EXCLUDED.rsi,
            updated_at = EXCLUDED.updated_at
    """
    with get_connection() as connection:
        with connection.cursor() as cursor:
            execute_values(cursor, query, values)


def main() -> None:
    report = make_report(get_data())
    upsert_report(report)


main()
