import datetime
from datetime import timedelta
import time
import math
import sys
import dhanhq
from dhanhq import DhanContext
import pandas as pd
import talib as ta
import psycopg2
from psycopg2.extras import execute_values

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config


DB_CONFIG = config.DB_CONFIG
CLIENT_ID = config.Biman.DHAN_CLIENT_ID
ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN
RATE_LIMIT_SLEEP = 1.0
RETRY_SLEEP = 0.5
PER_SYMBOL_SLEEP = 0.6


class Initial:
    today = datetime.datetime.now()
    weeknum = today.weekday()
    daydiff = 3 if weeknum < 1 else 1
    predayfor5min = (today - timedelta(days=daydiff)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=72)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str = today.strftime("%Y-%m-%d")

    dhan_context = DhanContext(CLIENT_ID, ACCESS_TOKEN)
    con_obj = dhanhq.dhanhq(dhan_context)


def connect_db():
    try:
        return psycopg2.connect(**DB_CONFIG)
    except Exception as e:
        print(f"Database connection error: {e}")
        sys.exit(1)


def get_symbols():
    query = """
        SELECT symbol, dhan_sec_id
        FROM symbols
        WHERE exch_seg NOT LIKE '%IDX_I%'
          AND dhan_sec_id IS NOT NULL
        ORDER BY symbol
    """

    conn = connect_db()
    try:
        return pd.read_sql(query, conn)
    finally:
        conn.close()


def clean_value(value):
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except TypeError:
        pass
    if isinstance(value, str):
        value = value.strip()
        return value or None
    if isinstance(value, (int, float)) and not math.isfinite(value):
        return None
    return value


def round_value(value, digits=2):
    value = clean_value(value)
    if value is None:
        return None
    return round(float(value), digits)


def cpr_perc(high, low, close):
    if close in (None, 0):
        return None

    pivot = (high + low + close) / 3
    bottom_central = (high + low) / 2
    top_central = 2 * pivot - bottom_central
    top_to_bottom_diff = top_central - bottom_central
    range_perc = (top_to_bottom_diff / close) * 100

    return f"{round(range_perc, 2)}%; {round(top_to_bottom_diff, 2)}"


def fetch_daily_data(symbol, security_id):
    for attempt in range(4):
        response = Initial.con_obj.historical_daily_data(
            security_id=str(security_id),
            exchange_segment="NSE_EQ",
            instrument_type="EQUITY",
            from_date=Initial.start_str,
            to_date=Initial.end_str,
        )

        if response.get("status") == "success":
            return response.get("data", {})

        remarks = response.get("remarks", {})
        if isinstance(remarks, dict) and remarks.get("error_type") == "Invalid_Authentication":
            raise RuntimeError("Dhan API token has expired - update config.Biman.DHAN_ACCESS_TOKEN")
        if isinstance(remarks, dict) and remarks.get("error_type") == "Input_Exception":
            print(f"{symbol}: daily input error", response)
            return {}

        print(f"{symbol}: daily retry {attempt + 1}/4", response)
        retry_sleep = RATE_LIMIT_SLEEP if isinstance(remarks, dict) and remarks.get("error_type") == "Rate_Limit" else RETRY_SLEEP
        time.sleep(retry_sleep)

    return {}


def fetch_5m_data(symbol, security_id):
    for attempt in range(4):
        response = Initial.con_obj.intraday_minute_data(
            str(security_id),
            "NSE_EQ",
            "EQUITY",
            Initial.predayfor5min,
            Initial.end_str,
            5,
        )

        if response.get("status") == "success":
            return response.get("data", {})

        remarks = response.get("remarks", {})
        if isinstance(remarks, dict) and remarks.get("error_type") == "Invalid_Authentication":
            raise RuntimeError("Dhan API token has expired - update config.Biman.DHAN_ACCESS_TOKEN")
        if isinstance(remarks, dict) and remarks.get("error_type") == "Input_Exception":
            print(f"{symbol}: 5m input error", response)
            return {}

        print(f"{symbol}: 5m retry {attempt + 1}/4", response)
        retry_sleep = RATE_LIMIT_SLEEP if isinstance(remarks, dict) and remarks.get("error_type") == "Rate_Limit" else RETRY_SLEEP
        time.sleep(retry_sleep)

    return {}

UPDATED_AT = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def calculate_stock_indicators(symbol, sec_id, daily_data, five_min_data):
    if not daily_data or len(daily_data.get("close", [])) < 46:
        raise ValueError("not enough daily data")

    close_np = pd.Series(daily_data["close"]).to_numpy(dtype="double")
    high_np = pd.Series(daily_data["high"]).to_numpy(dtype="double")
    low_np = pd.Series(daily_data["low"]).to_numpy(dtype="double")
    volume_np = pd.Series(daily_data["volume"]).to_numpy(dtype="double")

    bb5_h_r = 0.0
    bb5_l_r = 0.0
    if five_min_data and five_min_data.get("close"):
        close_5m_np = pd.Series(five_min_data["close"]).to_numpy(dtype="double")
        if len(close_5m_np) >= 21:
            bb5_h, _, bb5_l = ta.BBANDS(close_5m_np, timeperiod=21)
            bb5_h_r = round_value(bb5_h[-1])
            bb5_l_r = round_value(bb5_l[-1])

    pre_open = daily_data["open"][-2]
    pre_high = daily_data["high"][-2]
    pre_low = daily_data["low"][-2]
    pre_close = daily_data["close"][-2]
    pre_volume = daily_data["volume"][-2]

    open_price = daily_data["open"][-1]
    high = daily_data["high"][-1]
    low = daily_data["low"][-1]
    close = daily_data["close"][-1]
    volume = daily_data["volume"][-1]

    atr = ta.ATR(high_np, low_np, close_np, timeperiod=14)
    vol_ma = ta.EMA(volume_np, timeperiod=14)
    bb_h, bb_m, bb_l = ta.BBANDS(close_np, timeperiod=21, matype=1)

    rsi5 = ta.RSI(close_np, timeperiod=5)
    rsi15 = ta.RSI(close_np, timeperiod=15)
    rsi30 = ta.RSI(close_np, timeperiod=30)
    rsi45 = ta.RSI(close_np, timeperiod=45)
    rsi15_ma = ta.EMA(rsi15, timeperiod=14)

    rsi_ma_crs = ""
    if rsi15[-2] < rsi15_ma[-2] and rsi15[-1] > rsi15_ma[-1]:
        rsi_ma_crs = "RSI Cross UP MA"
    elif rsi15[-2] > rsi15_ma[-2] and rsi15[-1] < rsi15_ma[-1]:
        rsi_ma_crs = "RSI Cross DOWN MA"

    ema5 = ta.EMA(close_np, timeperiod=5)
    ema10 = ta.EMA(close_np, timeperiod=10)

    ema_crs_parts = []
    if ema5[-2] < ema10[-2] and ema5[-1] > ema10[-1]:
        ema_crs_parts.append("5P Cross UP 10P")
    elif ema5[-2] > ema10[-2] and ema5[-1] < ema10[-1]:
        ema_crs_parts.append("5P Cross DOWN 10P")

    if ema5[-2] < bb_m[-2] and ema5[-1] > bb_m[-1]:
        ema_crs_parts.append("5P Cross UP 21P")
    elif ema5[-2] > bb_m[-2] and ema5[-1] < bb_m[-1]:
        ema_crs_parts.append("5P Cross DOWN 21P")

    ltp_crs = ""
    if open_price < bb_m[-1] and close > bb_m[-1]:
        ltp_crs = "LTP Cross UP 21EMA"
    elif open_price > bb_m[-1] and close < bb_m[-1]:
        ltp_crs = "LTP Cross DOWN 21EMA"

    roc10 = ta.ROC(close_np, timeperiod=10)
    roc21 = ta.ROC(close_np, timeperiod=21)
    roc45 = ta.ROC(close_np, timeperiod=45)

    return {
        'symbol': symbol,
        'dhan_sec_id':str(sec_id),
        'l_close': round_value(close),
        'ema_distance_perc':float(0),
        'volume_cross':str('yet to decide'),
        'rsi_cross':str('dekh ki hoi'), 
        'ema_cross':str('dekh'), 
        'bb_cross':str('abar'), 
        'roc_cross':str('abar'),

        "l_open": round_value(open_price),
        "l_high": round_value(high),
        "l_low": round_value(low),   #  
        
        "bb_1d_high": round_value(bb_h[-1]),
        "bb_1d_low": round_value(bb_l[-1]),
        "change_latest_percent": round_value((close - open_price) / open_price * 100),
        "change_1d_percent": round_value((pre_close - pre_open) / pre_close * 100),
        "change_2d_percent": round_value(
            (daily_data["close"][-3] - daily_data["open"][-3]) / daily_data["close"][-3] * 100
        ),
        "atr": round_value(atr[-1]),
        "rsi_30": round_value(rsi30[-1]),
        "rsi_5": round_value(rsi5[-1]),
        "rsi_15": round_value(rsi15[-1]),
        "rsi_45": round_value(rsi45[-1]),
        "rsi_ma": round_value(rsi15_ma[-1]),
        "rsi_ma_crossover": rsi_ma_crs,
        "ema5": round_value(ema5[-1]),
        "ema10": round_value(ema10[-1]),
        "ema21": round_value(bb_m[-1]),
        "ema_crossover": "; ".join(ema_crs_parts),
        "ltp_crossover": ltp_crs,
        "volume": round_value(volume, 0),
        "volume_ma": round_value(vol_ma[-1]),
        "roc_10": round_value(roc10[-1]),
        "roc_21": round_value(roc21[-1]),
        "roc_45": round_value(roc45[-1]),
        "bb_5m_high": bb5_h_r,
        "bb_5m_low": bb5_l_r,
        "cpr_latest": cpr_perc(high, low, close),
        "cpr_1d": cpr_perc(daily_data["high"][-2], daily_data["low"][-2], daily_data["close"][-2]),
        "cpr_2d": cpr_perc(daily_data["high"][-3], daily_data["low"][-3], daily_data["close"][-3]),
        "pre_open": round_value(pre_open),
        "pre_high": round_value(pre_high),
        "pre_low": round_value(pre_low),
        "pre_close": round_value(pre_close),
        "pre_vol": round_value(pre_volume, 0),
    }


def upsert_stock_indicators(rows):
    if not rows:
        print("No rows to update.")
        return

    run_timestamp = datetime.datetime.now()
    columns = [
        'symbol', 'dhan_sec_id', 'l_close', 'ema_distance_perc', 'volume_cross', 'rsi_cross', 'ema_cross', 'bb_cross', 'roc_cross',
        'cpr_pivot', 'cpr_top', 'cpr_bottom', 'atr', 'l_open', 'l_high', 'l_low', 'rsi_15', 'rsi_30', 'ema_21', 'rsi_5',
        'ema_5', 'ema_10', 'ema_30', 'ema_50', 'bb_h', 'bb_l', 'CCI', 'stochK', 'stochD', 'l_volume', 'volume_ma', 'roc10',
        'roc21', 'roc45', 'pre_close', 'pre_open', 'pre_high', 'pre_low', 'pre_volume', 'updated_at'
    ]

    update_columns = [column for column in columns if column != "symbol"]
    update_clause = ", ".join(f"{column} = EXCLUDED.{column}" for column in update_columns)
    indicator_columns = [column for column in columns if column != "created_at"]
    values = [
        tuple(clean_value(row[column]) for column in indicator_columns) + (run_timestamp,)
        for row in rows
    ]

    query = f"""
        INSERT INTO stock_indicators ({", ".join(columns)})
        VALUES %s
        ON CONFLICT (symbol) DO UPDATE SET
            {update_clause}
    """

    conn = connect_db()
    try:
        cur = conn.cursor()
        execute_values(cur, query, values)
        conn.commit()

        cur.execute("SELECT COUNT(*) FROM stock_indicators")
        total_records = cur.fetchone()[0]
        print(f"Total records in stock_indicators: {total_records}")
    finally:
        conn.close()


def main():
    start_time = datetime.datetime.now()
    symbols_df = get_symbols()
    results = []
    skipped = 0

    print(f"Preparing indicators for {len(symbols_df)} symbols...")

    for idx, row in symbols_df.iterrows():
        symbol = row["symbol"]
        security_id = row["dhan_sec_id"]

        try:
            daily_data = fetch_daily_data(symbol, security_id)
            if not daily_data:
                skipped += 1
                print(f"{symbol}: daily data not found")
                continue

            five_min_data = fetch_5m_data(symbol, security_id)
            results.append(calculate_stock_indicators(symbol, security_id, daily_data, five_min_data))

            if (idx + 1) % 50 == 0:
                print(f"Processed {idx + 1}/{len(symbols_df)}")
            else:
                print(".", end="")

            time.sleep(PER_SYMBOL_SLEEP)

        except Exception as e:
            skipped += 1
            print(f"\n{symbol}: {e}")

    print(f"\nUpdating stock_indicators with {len(results)} rows...")
    upsert_stock_indicators(results)
    print(f"Skipped: {skipped}")
    print("Time Difference:", datetime.datetime.now() - start_time)


if __name__ == "__main__":
    main()
