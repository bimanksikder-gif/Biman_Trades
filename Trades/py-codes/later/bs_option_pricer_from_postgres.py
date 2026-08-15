import math
import os
import sys
from datetime import datetime, date
from pathlib import Path

import psycopg2
import pandas as pd

# Make config importable
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import config


RISK_FREE_RATE = 0.065

DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_option_rows(strike_price=None, expiry_date=None, option_type=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            query = """
                SELECT symbol, dhan_sec_id, expiry_date, strike_price, option_type,
                       ltp, delta, gamma, theta, vega, iv, oi, volume
                FROM nifty_option_chain
                WHERE 1=1
            """
            params = []
            if strike_price is not None:
                query += " AND strike_price = %s"
                params.append(strike_price)
            if expiry_date is not None:
                query += " AND expiry_date = %s"
                params.append(expiry_date)
            if option_type is not None:
                query += " AND option_type = %s"
                params.append(option_type)
            query += " ORDER BY expiry_date, strike_price, option_type"
            cur.execute(query, params)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()


def black_scholes_price(spot, strike, time_to_maturity_years, risk_free_rate, volatility, option_type):
    if time_to_maturity_years <= 0 or volatility <= 0:
        return None

    d1 = (math.log(spot / strike) + (risk_free_rate + 0.5 * volatility * volatility) * time_to_maturity_years) / (
        volatility * math.sqrt(time_to_maturity_years)
    )
    d2 = d1 - volatility * math.sqrt(time_to_maturity_years)

    if option_type.lower() == "ce":
        return spot * 0.5 * (1 + math.erf(d1 / math.sqrt(2))) - strike * math.exp(-risk_free_rate * time_to_maturity_years) * 0.5 * (1 + math.erf(d2 / math.sqrt(2)))
    if option_type.lower() == "pe":
        return strike * math.exp(-risk_free_rate * time_to_maturity_years) * 0.5 * (1 - math.erf(d2 / math.sqrt(2))) - spot * 0.5 * (1 - math.erf(d1 / math.sqrt(2)))
    return None


def estimate_time_to_maturity(expiry_date):
    if expiry_date is None:
        return None
    if isinstance(expiry_date, str):
        expiry_date = datetime.strptime(expiry_date, "%Y-%m-%d").date()
    if isinstance(expiry_date, datetime):
        expiry_date = expiry_date.date()
    today = date.today()
    days_left = (expiry_date - today).days
    return max(days_left / 365.0, 1 / 365.0)


def estimate_gap_signal(strike_price, risk_free_rate=0.06, volatility_override=None):
    df = get_option_rows(strike_price=strike_price)
    if df.empty:
        print(f"No rows found for strike {strike_price}")
        return []

    results = []
    for _, row in df.iterrows():
        expiry_date = row.get("expiry_date")
        option_type = row.get("option_type")
        if option_type is None:
            continue

        # Use the stored implied vol if available, otherwise use a fallback
        iv = row.get("iv")
        if pd.isna(iv) or iv in (None, ""):
            volatility = 0.20
        else:
            volatility = float(iv)

        if volatility_override is not None:
            volatility = volatility_override

        spot = float(strike_price) + 100.0  # simple proxy for underlying level; replace with actual NIFTY spot if available
        strike = float(strike_price)
        ttm = estimate_time_to_maturity(expiry_date)
        bs_price = black_scholes_price(spot, strike, ttm, risk_free_rate, volatility, option_type)

        if bs_price is None:
            continue

        results.append({
            "expiry_date": expiry_date,
            "strike_price": strike,
            "option_type": option_type.upper(),
            "ltp": row.get("ltp"),
            "delta": row.get("delta"),
            "gamma": row.get("gamma"),
            "theta": row.get("theta"),
            "vega": row.get("vega"),
            "iv": row.get("iv"),
            "bs_price": round(bs_price, 4),
        })

    results.sort(key=lambda x: (x["expiry_date"], x["option_type"], x["strike_price"]))
    return results


def main():
    # Example input: you can change this to any strike you want.
    strike_input = input("Enter strike price (e.g. 22000): ").strip()
    if not strike_input:
        strike_input = "24500"
    strike_price = int(float(strike_input))

    print(f"\nEstimating Black-Scholes-like option prices for strike {strike_price} using nifty_option_chain data...\n")
    rows = estimate_gap_signal(strike_price)

    if not rows:
        print("No pricing data found.")
        return

    for item in rows:
        print(
            f"Expiry={item['expiry_date']} | Type={item['option_type']} | Strike={item['strike_price']} | "
            f"LTP={item['ltp']} | BS_Price={item['bs_price']} | Delta={item['delta']} | Gamma={item['gamma']} | "
            f"Theta={item['theta']} | Vega={item['vega']} | IV={item['iv']}"
        )


if __name__ == "__main__":
    main()
