# import yfinance as yf

# d = yf.Ticker("GVKPIL.NS")
# print(d.info)
# print(d.info.get('beta'))
# exit()
import datetime

print(datetime.datetime(2026, 9, 9, 10, 19, 7, 787280))
exit()

kono_dict =  {'symbol': 'GVKPIL', 'dhan_sec_id': '13229', 'nse_index': '-', 'nifty_group': '-', 'Industry': 'Utilities - Independent Power Producers', 'Sector': 'Utilities', 
 'Previous_Close': 2.13, 'Current_Price': 2.17, 'Last_Div_Date': '2006-11-06', 'Last_Div_Value': 0.25, 'ExDivDate': '2006-11-06', 'Dividend_Rate': 0, 'Dividend_Yield': 0, 
 'Payout_Ratio': 0.0, 'Trail_Annual_Div_Rate': 0.0, 'Trail_Annual_Div_Yield': 0.0, 'Five_Year_Avg_Div_Yield': 0, 'Beta': 0, 'Bid_Price': 0.0, 'Bid_Size': 0, 
 'Ask_Price': 0.0, 'Ask_Size': 0, 'PE_Trailing': 0, 'PE_Forward': -1.8083333, 'Volume': 114145, 'Regular_Market_Vol': 114145, 'Avg_Daily_Vol_10d': 1032152, 
 'Avg_Daily_Vol_3m': 737441, 'Market_Cap': 3426886656, 'Non_Dilute_Market_Cap': 3316341840, 'FiftyTwo_Week_High': 4.06, 'FiftyTwo_Week_High_Change': -1.8899999, 
 'FiftyTwo_Week_High_Change_Percentage': -0.46551722, 'FiftyTwo_Week_Low': 2.04, 'FiftyTwo_Week_Low_Change': 0.13000011, 'FiftyTwo_Week_Low_Change_Percentage': 0.063725546, 
 'FiftyTwo_Week_Change': -0.4145658, 'FiftyTwo_Week_Change_Percentage': -41.45658, 'Fifty_D_Avg': 2.3722, 'Fifty_D_Avg_Change': -0.20219994, 
 'Fifty_D_Avg_Change_Percentage': -0.0852373, 'TwoHundred_D_Avg': 2.81375, 'TwoHundred_D_Avg_Change': -0.64374995, 'TwoHundred_D_Avg_Change_Percentage': -0.22878718, 
 'Price_to_Sale_Trail_12m': 'Infinity', 'Enterprise_Value': 21814599680, 'Profit_Margin': 0.0, 'Float_Shares': 686250000, 'Shares_Outstanding': 1579210400, 
 'Implied_Shares_Outstanding': 1579210400, 'Promoter_Holding': 0.5425, 'Institution_Holding': 0.0, 'Book_Value': -9.713, 'Price_To_Book': -0.22341192, 
 'Net_Income_To_Common': -58500000, 'EPS_Trailing': -0.04, 'EPS_CurrentYear': 0, 'EPS_Forward': -1.2, 'PEG_Ratio': 0, 'Enterprise_To_Revenue': 0, 
 'Enterprise_To_Ebitda': -53.936, 'SandP_52Week_Change': 0.18517768, 'Target_High_Price': 0, 'Target_Low_Price': 0, 'Target_Mean_Price': 0, 'Target_Median_Price': 0, 
 'Recommendation_Mean': 0, 'Total_Cash': 775699968, 'Total_Cash_Per_Share': 0.517, 'EBITDA': -404449984, 'Total_Debt': 7005400064, 'Quick_Ratio': 0, 'Current_Ratio': 0, 
 'Total_Revenue': 0, 'Debt_To_Equity': 0, 'Return_On_Equity': 0, 'Gross_Profits': 0, 'Free_CashFlow': 0, 'Operation_CashFlow': 0, 'Revenue_Growth': 0, 'Gross_Margins': 0.0, 
 'EBITDA_Margins': 0.0, 'Operating_Margins': 0.0, 'Earnings_Call_Time': '-', 'Price_EPS_CurrentYear': 0, 'Updated_At': datetime.datetime(2026, 9, 9, 10, 19, 7, 787280)}

print(list(kono_dict.values()))
exit()

dekho = [
'symbol', 'series', 'open_price', 'high_price', 'low_price', 'ltp',
       'prev_price', 'net_price', 'trade_quantity', 'turnover', 'market_type',
       'ca_ex_dt', 'ca_purpose', 'perChange', 'updated_at'
]

def prepare_update_statements(dekho):
    update_statements = []
    for item in dekho:
        update_statement = f"{item}=EXCLUDED.{item}"
        update_statements.append(update_statement)
    print(update_statements)

prepare_update_statements(dekho)
exit()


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
