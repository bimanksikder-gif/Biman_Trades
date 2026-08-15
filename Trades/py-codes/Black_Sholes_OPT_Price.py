import math
from datetime import datetime
import pandas as pd
import psycopg2
#from psycopg2.extras import execute_values
import config


RISK_FREE_RATE = 0.065

# ==========================================================
# POSTGRES
# ==========================================================
DB_CONFIG = config.DB_CONFIG
def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_greeks_rows(strike:int, opt_type:str):
    if strike is None:
        print("No strike price given, exiting....")
        exit()
    r = strike % 50
    strike_price = strike - r
    
    query = """
        SELECT
            sl.nse_ltp,
            sl.symbol,
            sl.expiry_date,
            sl.strike_price,
            sl.option_type,
            sl.ltp,
            sl.delta,
            sl.gamma,
            sl.theta,
            sl.vega,
            sl.iv
        FROM nifty_option_chain sl
        LEFT JOIN symbols s ON s.symbol = sl.symbol
        WHERE sl.strike_price = %s AND sl.option_type =%s

    """

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, (strike_price, opt_type.lower()))
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()

# ============================================
# NORMAL DISTRIBUTION
# ============================================

def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

# ============================================
# BLACK SCHOLES
# ============================================

def black_scholes_call(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    call = ( S * N(d1) - K * math.exp(-r * T) * N(d2) )

    return round(call, 2)

def black_scholes_put(S, K, T, r, sigma):
    d1 = (math.log(S / K) + (r + sigma**2 / 2) * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    put = ( K * math.exp(-r * T) * N(-d2) - S * N(-d1) )

    return round(put, 2)

def prepare_price(strike:int, opt_type:str, gap:float):
    def get_strike(ltp:float):
        if ltp is None:
            print("No LTP given, exiting....")
            exit()
        r = ltp % 50
        strike = ltp - r
        return strike

    
    # spot_l = float(input("OPT Strike : "))
    # spot = get_strike(spot_l)
    # gap = float(input("Gap (+/- Points) : "))
    
    greeks_data = get_greeks_rows(strike=get_strike(strike), opt_type=opt_type)
    # dataframe : symbol, expiry_date, strike_price option_type, ltp, delta, gamma, theta, vega, iv

    for row in greeks_data.itertuples(index=False):
        new_spot = float(row.nse_ltp) + gap
        expiry_date = row.expiry_date
        strike = row.strike_price
        option_type = row.option_type
        ltp = float(row.ltp)
        delta = row.delta
        gamma = row.gamma
        theta = row.theta
        vega = row.vega
        iv = float(row.iv)

        # ============================================
        # DAYS TO EXPIRY - T
        # ============================================
        # expiry_dt = datetime.strptime(expiry_date, "%Y-%m-%d")
        now = datetime.now()
        days = max((expiry_date - now.date()).days, 1)
        T = days / 365

        if option_type == 'ce':
            new_price = black_scholes_call(
                S=new_spot,
                K=strike,
                T=float(T),
                r=RISK_FREE_RATE,
                sigma=iv/100
            )
        else:
            new_price = black_scholes_put(
                S=new_spot,
                K=strike,
                T=float(T),
                r=RISK_FREE_RATE,
                sigma=iv/100
            )
        
        point_chg = round(new_price - ltp, 2)
        print(f'{strike} {option_type.upper()} | {expiry_date} | LTP: {ltp} | Gap : {gap} | New Price: {new_price} | Points Change:{point_chg}')


def run_black_scholes_pricer():
    # Example usage
    gap = -20
    print(prepare_price(23900, 'ce', gap))
    print(prepare_price(24200, 'pe', gap))
    print(prepare_price(24300, 'ce', gap))

run_black_scholes_pricer()    
