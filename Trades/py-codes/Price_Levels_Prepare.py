from pathlib import Path

import requests
from datetime import datetime, timedelta
import pandas as pd
import sys
sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

DHAN_CLIENT_ID = config.Biman.DHAN_CLIENT_ID
DHAN_ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

def collect_daily_data(ex_seg="NSE_EQ", security_id="7358"):   # SBIN=3045, DATAPATTNS=7358
    file_path = Path("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes\\config.py")
    epoch_time = file_path.stat().st_mtime
    file_time = datetime.fromtimestamp(epoch_time)
    to_date = datetime.today()
    if (to_date - file_time).days > 0 :
        print("Access token is expired. Please update the access token in config.py")
        exit()

    from_date = to_date - timedelta(days=1200)
    
    if ex_seg.split("_")[-1] == "EQ" :
        instrument = "EQUITY"

    url = "https://api.dhan.co/v2/charts/historical"

    payload = {
        "securityId": str(security_id),
        "exchangeSegment": ex_seg,
        "instrument": instrument,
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

    try :
        r = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=60
        )
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f"Error occurred while fetching data for security ID: {security_id}. Error: {e}")
        return None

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

# End of collect_daily_data(security_id="3045")   # SBIN


def create_resampled_df(df, freq):
    return (
        df
        .set_index("date")
        .resample(freq)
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

def important_levels(all_prices_round:dict):
    count_dict={}

    for price in all_prices_round : 
        c = all_prices_round.count(price)
        count_dict.update({price:c})

    temp_set = {}
    final_prices = {}

    for itemkey, itemvalue in count_dict.items() :
        if temp_set == {} :
            temp_set.update({itemkey:itemvalue})                               # initializing the subset of nearby prices
            continue
        tempkey = list(temp_set.keys())[-1]
        tempvalue = list(temp_set.values())[-1]

        if (itemkey - tempkey) / tempkey <= 0.004 :
            if itemvalue > tempvalue :
                temp_set.clear
                temp_set.update({itemkey:itemvalue})                # replacing previous price with the price of higher count
            elif itemvalue < tempvalue :
                temp_set[tempkey] = tempvalue + itemvalue
            else:
                continue
        else:
            final_prices.update({tempkey:tempvalue})            # collecting prices of highest count
            temp_set.update({itemkey:itemvalue})                # resetting subset with latest price:count

    # end of for loop of all the price:count

    # print(final_prices)
    return final_prices

# End of important_levels(all_prices_round:dict)

def prices_near_ltp(prices:list, ltp:float):
    three_supports = [0,0,0]
    three_resistance = [0,0,0]
    n = len(prices)
    
    for i in range (2,n-2):
        if ltp >= prices[i] and ltp <= prices[i+1] :
            three_supports[0] = prices[i]
            three_resistance[0] = prices[i+1]
            three_supports[1] = prices[i-1]
            if i+2 <= n-1 :
                three_resistance[1] = prices[i+2]
            if i-2 >= 0 :
                three_supports[2] = prices[i-2]
            if i+3 <= n-1 :
                three_resistance[2] = prices[i+3]
            break
        else:
            continue

    return three_supports, three_resistance
# End of prices_near_ltp()

def common_levels(daily_imp_prices:dict, weekly_imp_prices:dict, monthly_imp_prices:dict):
    daily_weekly = list(daily_imp_prices.keys() & weekly_imp_prices.keys())
    daily_weekly_dict = {key:daily_imp_prices[key]+weekly_imp_prices[key] for key in daily_weekly}
    strong_daily_weekly = tuple(sorted(daily_weekly_dict.items(), key=lambda item: item[1], reverse=True))
    head_daily_weekly = dict(strong_daily_weekly[0:14]) if len(strong_daily_weekly) > 14 else dict(strong_daily_weekly)
    
    daily_weekly_monthly = list(daily_imp_prices.keys() & weekly_imp_prices.keys() & monthly_imp_prices.keys())
    daily_weekly_monthly_dict = {key:daily_imp_prices[key]+weekly_imp_prices[key]+monthly_imp_prices[key] for key in daily_weekly_monthly}
    strong_daily_weekly_monthly = tuple(sorted(daily_weekly_monthly_dict.items(), key=lambda item: item[1], reverse=True))
    head_daily_weekly_monthly = dict(strong_daily_weekly_monthly[0:14]) if len(strong_daily_weekly_monthly) > 14 else dict(strong_daily_weekly_monthly)

    return head_daily_weekly, head_daily_weekly_monthly
# End of common_levels(daily_imp_prices:dict, weekly_imp_prices:dict, monthly_imp_prices:dict):

def strong_levels(data:dict):
    strong_levels = tuple(sorted(data.items(), key=lambda item: item[1], reverse=True))
    strong_levels = dict(strong_levels[0:10]) if len(strong_levels) > 10 else dict(strong_levels)
    return strong_levels
# End of strong_levels(data:dict)

def main_func(input:list):
    ex_seg = input[0]
    sec_id = input[-1]

    daily_data = collect_daily_data(ex_seg=ex_seg, security_id=sec_id)
    if daily_data is None or daily_data.empty:
        print(f"No data available for security ID: {sec_id} in exchange segment: {ex_seg}")
        return None
    # exit()
    weekly_data = create_resampled_df(daily_data, 'W')
    monthly_data = create_resampled_df(daily_data, 'ME')
    ltp = daily_data['close'].iloc[-1]
    daily_prices = [*daily_data['high'], *daily_data['low'], *daily_data['close']]            #*daily_data['open'],
    weekly_prices = [*weekly_data['high'], *weekly_data['low'], *weekly_data['close']]        #*weekly_data['open'],
    monthly_prices = [*monthly_data['high'], *monthly_data['low'], *monthly_data['close']]    #*monthly_data['open'],

    daily_prices_round = list(round(price) for price in daily_prices)
    daily_prices_round.sort()
    weekly_prices_round = list(round(price) for price in weekly_prices)
    weekly_prices_round.sort()
    monthly_prices_round = list(round(price) for price in monthly_prices)
    monthly_prices_round.sort()

    daily_imp_prices = important_levels(daily_prices_round)
    daily_imp_prices = {key:val for key, val in daily_imp_prices.items() if val!=1}
    weekly_imp_prices = important_levels(weekly_prices_round)
    monthly_imp_prices = important_levels(monthly_prices_round)

    daily_weekly, daily_weekly_monthly = common_levels(daily_imp_prices, weekly_imp_prices, monthly_imp_prices)
    
    daily_3_supp, daily_3_resis = prices_near_ltp(list(daily_imp_prices.keys()), ltp)
    weekly_3_supp, weekly_3_resis = prices_near_ltp(list(weekly_imp_prices.keys()), ltp)
    monthly_3_supp, monthly_3_resis = prices_near_ltp(list(monthly_imp_prices.keys()), ltp)

    # daily_sorted = dict(sorted(daily_imp_prices.items(), key=lambda item: item[1], reverse=True))  # Sort dictionary on values
    strong_daily = strong_levels(daily_imp_prices)
    strong_weekly = strong_levels(weekly_imp_prices)
    strong_monthly = strong_levels(monthly_imp_prices)

    # ==========================================================
    # Prepare output
    # ==========================================================
    supp_resis = {}
    supp_resis.update({"LTP":float(ltp)})
    supp_resis.update({"Daily_Supp1":daily_3_supp[0]})
    supp_resis.update({"Daily_Supp2":daily_3_supp[1]})
    supp_resis.update({"Daily_Supp3":daily_3_supp[2]})
    supp_resis.update({"Daily_Resis1":daily_3_resis[0]})
    supp_resis.update({"Daily_Resis2":daily_3_resis[1]})
    supp_resis.update({"Daily_Resis3":daily_3_resis[2]})
    supp_resis.update({"Weekly_Supp1":weekly_3_supp[0]})
    supp_resis.update({"Weekly_Supp2":weekly_3_supp[1]})
    supp_resis.update({"Weekly_Supp3":weekly_3_supp[2]})
    supp_resis.update({"Weekly_Resis1":weekly_3_resis[0]})
    supp_resis.update({"Weekly_Resis2":weekly_3_resis[1]})
    supp_resis.update({"Weekly_Resis3":weekly_3_resis[2]})
    supp_resis.update({"Monthly_Supp1":monthly_3_supp[0]})
    supp_resis.update({"Monthly_Supp2":monthly_3_supp[1]})
    supp_resis.update({"Monthly_Resis1":monthly_3_resis[0]})
    supp_resis.update({"Monthly_Resis2":monthly_3_resis[1]})
    supp_resis.update({"Daily_Weekly_Common":daily_weekly})
    supp_resis.update({"Daily_Weekly_Monthly_Common":daily_weekly_monthly})
    supp_resis.update({"Strong_Daily":strong_daily})
    supp_resis.update({"Strong_Weekly":strong_weekly})
    supp_resis.update({"Strong_Monthly":strong_monthly})
    
    return supp_resis

# print(main_func(['NSE_EQ', '7358']))

# "17388"	"ADANIPOWER"
# "7358"	"DATAPATTNS"

