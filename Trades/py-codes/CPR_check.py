import dhanhq
from dhanhq import DhanContext
import requests
from Stock_List import *
import datetime
from datetime import timedelta
# import ctypes
import tkinter as tk
import config

def cpr_perc(high:float, low:float, close:float):
    pivot = (high + low + close)/3
    bottom_central = (high + low)/2
    top_central = 2*pivot - bottom_central

    top_to_bottom_diff = top_central - bottom_central
    range_perc = (top_to_bottom_diff / close) * 100

    return f'{round(range_perc,2)}%;      {round(top_to_bottom_diff,2)}'


client_code = config.Biman.DHAN_CLIENT_ID
token_id = config.Biman.DHAN_TOKEN_ID

class Initial:
    today = datetime.datetime.now()
    start_day = today - timedelta(days=7)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)

def get_historical_data(security_id):
    to_date = datetime.today()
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
        "access-token": config.Biman.DHAN_ACCESS_TOKEN,
        "client-id": config.Biman.DHAN_CLIENT_ID,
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
today_str = datetime.datetime.now().strftime("%Y-%m-%d")
pre_whole = Initial.con_obj.historical_daily_data('13', 'IDX_I', 'INDEX', Initial.start_str, Initial.end_str)
pre_data = pre_whole['data']
pre_high = pre_data['high'][-1]
pre_low = pre_data['low'][-1]
pre_close = pre_data['close'][-1]

intra_data = Initial.con_obj.intraday_minute_data('13', 'IDX_I', 'INDEX', today_str, today_str, 1)
only_data = intra_data['data']

if only_data['high'] != [] :
    high = max(only_data['high']) #[-1]
    low = min(only_data['low']) #[-1]
    close = only_data['close'][-1]
else:
    high = pre_high
    low = pre_low
    close = pre_close

today_cpr = cpr_perc(high, low, close)
today_close = f'High-Close={round(high-close,2)};        Close-Low={round(close-low,2)}'
print('3 days back : ', cpr_perc(pre_data['high'][-3], pre_data['low'][-3], pre_data['close'][-3]))
print('2 days back : ', cpr_perc(pre_data['high'][-2], pre_data['low'][-2], pre_data['close'][-2]))
print('-'*20)
print('Yesterday : ', cpr_perc(pre_data['high'][-1], pre_data['low'][-1], pre_data['close'][-1]))
print('-'*20)
print('Today : ', today_cpr)
print(today_close)

# ctypes.windll.user32.MessageBoxW(0, str("ki message"), 1)
#ctypes.windll.user32.MessageBoxW(0, f"{today_cpr}\n{today_close}", 1)

root = tk.Tk()
root.title("CPR Check")
root.geometry("300x150")

label = tk.Label(root, text=f"Today CPR : {today_cpr}; \n\n{today_close}")
label.pack(pady=30)

button = tk.Button(root, text="Close", command=root.destroy)
button.pack()

root.mainloop()
