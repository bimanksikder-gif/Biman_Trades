import yfinance as yf

d = yf.Ticker("AMAGI.NS")
print(d.info)
exit()

dekho = [
'symbol',
'key',
'price',
'high-low',
'trend',
'volume',
'volume_pre',
'volume_nxt',
'volume_ma',
'distance_ema',
'distance_ema_pre',
'distance_ema_nxt',
'distance_macd',
'distance_macd_pre',
'distance_macd_nxt',
'distance_bb',
'distance_bb_pre',
'distance_bb_nxt',
'rsi',
'UPDATED_AT'
]

def prepare_update_statements(dekho):
    update_statements = []
    for item in dekho:
        update_statement = f"{item}=EXCLUDED.{item}"
        update_statements.append(update_statement)
    print(update_statements)

# prepare_update_statements(dekho)
# exit()


# Install the library if you haven't already
# pip install nsepython

# import pandas as pd
# from nsepython import *

# # Fetch the data using the nse_fiidii function
# fiidii_data = nse_fiidii()
# # Convert to Pandas DataFrame for a clean view
# df = pd.DataFrame(fiidii_data)
# print(df)

# # Fetch pre-open data for Nifty 50 stocks as a Pandas DataFrame
# pre_open_df = nse_preopen("ALL") 

# '''   Preopen 
# 'symbol', 'identifier', 'series', 'purpose', 'lastPrice', 'change',
#        'pChange', 'previousClose', 'finalQuantity', 'totalTurnover',
#        'marketCap', 'yearHigh', 'yearLow', 'iep'
# '''

# # Display the top rows
# print(pre_open_df.keys())
# print(pre_open_df.head())

from nsepython import *
def nse_large_deals() :
    # For bulk deals
    # print(nse_largedeals("bulk_deals"))

    # block_orders = get_blockdeals()
    # print(block_orders)
    # print("----------------------------------------------")
    # # For block deals
    # print(nse_largedeals("block_deals"))

    # For short selling
    # print(nse_largedeals("short_deals"))

    # syntax: nse_largedeals_historical(from_date, to_date, mode)
    # start_date = "01-07-2026"
    # end_date = "15-07-2026"

    # Fetching bulk deals historically
    # bulk_history = nse_largedeals_historical(start_date, end_date, mode="short_deals")
    # print(bulk_history)
    # print(indiavix())
    # print(nse_index())
    # print(nse_fno('RELIANCE'))
    # print(fnolist())
    # print(nse_circular())
    print(nse_get_top_gainers())
    print(nse_get_top_losers())

# nse_large_deals()

import requests
import json


headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "en-US,en;q=0.9,en-IN;q=0.8,en-GB;q=0.7",
            "cache-control": "max-age=0",
            "priority": "u=0, i",
            "sec-ch-ua": '"Microsoft Edge";v="129", "Not=A?Brand";v="8", "Chromium";v="129"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0"
        }

# payload = "https://www.nseindia.com/market-data/volume-gainers-spurts"
# payload = "https://www.nseindia.com/market-data/top-gainers-losers"
# payload = "https://www.nseindia.com/market-data/volume-gainers-spurts"
payload = "https://www.nseindia.com/market-data/index-performances"

def nsefetch(payload):

    try:
        s = requests.Session()
        s.get("https://www.nseindia.com", headers=headers, timeout=10)
        s.get("https://www.nseindia.com/option-chain", headers=headers, timeout=10)
        output = s.get(payload, headers=headers, timeout=10) #.json()
    except ValueError as f:
        print("value error :", f)
        output = {}
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        output = {}
    print(output)

nsefetch(payload)


# def test_concept() :
#     a = [3, 4, 5, 9]
#     b = [10, 14, 16]

#     c= [*a, *b]
#     print(c)

# test_concept()
