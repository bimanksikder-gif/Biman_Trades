# Update nifty_option_chain table to store NSE index options greeks
# Delete table time to time
# Do run everyday


import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import requests
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")

import config

client_code = config.Biman.DHAN_CLIENT_ID
token_id = config.Biman.DHAN_ACCESS_TOKEN

# class Initial:
#     try:
#         # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
#         dhan_context = DhanContext(client_code, token_id)
#         con_obj = dhanhq.dhanhq(dhan_context)
#     except Exception as e:
#         print("Morning Trade # conn_object #", e)
# # End of Initial Class

def expiry():
    url = "https://api.dhan.co/v2/optionchain/expirylist"

    headers = {
        "access-token": token_id,
        "client-id": client_code,
        "Content-Type": "application/json"
    }

    payload =     {
        "UnderlyingScrip":13,
        "UnderlyingSeg":"IDX_I"
    }

    try:
        r = requests.post(url, json=payload, headers=headers, timeout=60)
        r.raise_for_status()
        expiry_list = r.json()

        if expiry_list['status'] != 'success':
            print("Line 24 : No expiry list found")
            exit()
        else:
            return expiry_list['data']
    except Exception as exc:
        print(f"Expiry list error: {exc}")
        return None
# End of expiry()


def get_options(expiry_date):
    url = "https://api.dhan.co/v2/optionchain"

    payload = {
        "UnderlyingScrip":13,
        "UnderlyingSeg":"IDX_I",
        "Expiry": expiry_date
    }

    headers = {
        "access-token": token_id,
        "client-id": client_code,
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
    return data
# End of get_options()

def get_option_chain(expiry_date):
    if not expiry_date:
        print("Line 85 : No expiry date found. Check access token")
        exit()

    # option_chain = Initial.con_obj.option_chain (13, "IDX_I", expiry_date)
    option_chain = get_options(expiry_date)

    #{     "UnderlyingScrip":13, "UnderlyingSeg":"IDX_I", "Expiry":"2024-10-31" }
    if option_chain['status'] != 'success':
        print("Line 93 : No Option Chain data")
        exit()
    nse_ltp = option_chain['data']['last_price']
    r = nse_ltp % 50
    atm = round(nse_ltp - r)

    '''
    Option chain outpput from Dhan API for NIFTY50
    'average_price', 'greeks': {'delta': , 'theta': , 'gamma': , 'vega': }, 'implied_volatility': ,'last_price': , 'oi': , 
    'previous_close_price': , 'previous_oi': , 'previous_volume': , 'security_id': , 'top_ask_price': , 'top_ask_quantity': , 
    'top_bid_price': , 'top_bid_quantity': , 'volume': }, 
    '''
    dt_object = datetime.strptime(expiry_date, "%Y-%m-%d")
    expiry_str = dt_object.strftime("%d %b").upper()

    opt_chain_dict = []
    opt_lst = []

    for i in range(0,16):
        for j in (-1, 1):
            strike = f'{atm+i*j*50}' #.000000'
            for c_p in ('ce', 'pe') :
                #strike_m = f'{atm-i*50}' #.000000'
                opt_str = f'NIFTY {expiry_str} {strike} CALL' if c_p == 'ce' else "-"
                opt_str = f'NIFTY {expiry_str} {strike} PUT' if c_p == 'pe' else opt_str
                #print(f'Line 237:{opt_str}; {c_p}')
                secid = option_chain['data']['oc'][f'{strike}.000000'][c_p]['security_id']
                oi = option_chain['data']['oc'][f'{strike}.000000'][c_p]['oi']
                pre_oi = option_chain['data']['oc'][f'{strike}.000000'][c_p]['previous_oi']
                vol = option_chain['data']['oc'][f'{strike}.000000'][c_p]['volume']
                pre_vol = option_chain['data']['oc'][f'{strike}.000000'][c_p]['previous_volume']
                vol_change = vol - pre_vol
                ltp = option_chain['data']['oc'][f'{strike}.000000'][c_p]['last_price']
                pre_close = option_chain['data']['oc'][f'{strike}.000000'][c_p]['previous_close_price']
                prc_change = round((ltp - pre_close)/ltp * 100, 2)
                delta = option_chain['data']['oc'][f'{strike}.000000'][c_p]['greeks']['delta']
                theta = option_chain['data']['oc'][f'{strike}.000000'][c_p]['greeks']['theta']
                gamma = option_chain['data']['oc'][f'{strike}.000000'][c_p]['greeks']['gamma']
                vega = option_chain['data']['oc'][f'{strike}.000000'][c_p]['greeks']['vega']
                volatility = option_chain['data']['oc'][f'{strike}.000000'][c_p]['implied_volatility']
                top_ask_price = option_chain['data']['oc'][f'{strike}.000000'][c_p]['top_ask_price']
                top_ask_qty = option_chain['data']['oc'][f'{strike}.000000'][c_p]['top_ask_quantity']
                top_bid_price = option_chain['data']['oc'][f'{strike}.000000'][c_p]['top_bid_price']
                top_bid_quantity = option_chain['data']['oc'][f'{strike}.000000'][c_p]['top_bid_quantity']
                
                if secid not in opt_chain_dict:
                    opt_chain_dict = opt_chain_dict + [secid]
                    opt_lst.append(
                    {'nse_ltp':nse_ltp,   
                     'symbol':opt_str, 
                     'dhan_sec_id':secid, 
                     'expiry_date':expiry_date,
                     'strike_price':strike,
                     'option_type':c_p,
                     'ltp':ltp,
                     'pre_close':pre_close,
                     'prc_change':prc_change,
                     'delta':delta,
                     'gamma':gamma,
                     'theta':theta,
                     'vega': vega,
                     'iv':volatility,
                     'oi':oi, 
                     'pre_oi':pre_oi,
                     'oi_change':(oi - pre_oi),
                     'volume':vol, 
                     'pre_vol':pre_vol, 
                     'vol_change':vol_change,
                     'top_ask_price':top_ask_price,
                     'top_ask_qty': top_ask_qty,
                     'top_bid_price':top_bid_price,
                     'top_bid_quantity':top_bid_quantity,
                    }                   
                )
                # opt_lst.append(opt_chain_dict)
    #print(opt_chain_dict.keys())
    # print(opt_lst)
    return opt_lst


# ==========================================================
# POSTGRES
# ==========================================================
DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)


# ==========================================================
# UPSERT
# ==========================================================

def upsert_option_chain():
    expiry_date = expiry()
    value0=get_option_chain(expiry_date[0])
    value1=get_option_chain(expiry_date[1])
    print(f"Option chain records for {expiry_date[0]}: {len(value0)}")
    print(f"Option chain records for {expiry_date[1]}: {len(value1)}")
 
    rows = [*value0, *value1]
    print(f"Total option chain records to upsert: {len(rows)}")

    # rows = list(value_all.values())

    conn = get_connection()

    cur = conn.cursor()

    sql = """
    --delete from nifty_option_chain;
    INSERT INTO nifty_option_chain(
        nse_ltp,
        symbol,
        dhan_sec_id,
        expiry_date,
        strike_price,
        option_type,
        ltp,
        pre_close,
        prc_change,
        delta,
        gamma,
        theta,
        vega,
        iv,
        oi,
        pre_oi,
        oi_change,
        volume,
        pre_vol,
        vol_change,
        top_ask_price,
        top_ask_qty,
        top_bid_price,
        top_bid_quantity,
        updated_at
    )
    VALUES %s
    ON CONFLICT(symbol, expiry_date)
    DO UPDATE SET
        nse_ltp=EXCLUDED.nse_ltp,
        symbol=EXCLUDED.symbol,
        dhan_sec_id=EXCLUDED.dhan_sec_id,
        expiry_date=EXCLUDED.expiry_date,
        strike_price=EXCLUDED.strike_price,
        option_type=EXCLUDED.option_type,
        ltp=EXCLUDED.ltp,
        pre_close=EXCLUDED.pre_close,
        prc_change=EXCLUDED.prc_change,
        delta=EXCLUDED.delta,
        gamma=EXCLUDED.gamma,
        theta=EXCLUDED.theta,
        vega=EXCLUDED.vega,
        iv=EXCLUDED.iv,
        oi=EXCLUDED.oi,
        pre_oi=EXCLUDED.pre_oi,
        oi_change=EXCLUDED.oi_change,
        volume=EXCLUDED.volume,
        pre_vol=EXCLUDED.pre_vol,
        vol_change=EXCLUDED.vol_change,
        top_ask_price=EXCLUDED.top_ask_price,
        top_ask_qty=EXCLUDED.top_ask_qty,
        top_bid_price=EXCLUDED.top_bid_price,
        top_bid_quantity=EXCLUDED.top_bid_quantity,
        updated_at=NOW()
    """

    values = [
        tuple(list(r.values()) + [datetime.now()])
        for r in rows
    ]
    values = set(values)  # Remove duplicates based on all fields

    execute_values(cur, sql, values)

    conn.commit()
    cur.close()
    conn.close()

upsert_option_chain()