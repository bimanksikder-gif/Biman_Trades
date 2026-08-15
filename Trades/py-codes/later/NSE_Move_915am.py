import time
import datetime
from datetime import timedelta
import talib as ta
import pandas as pd
#import xlwings
import dhanhq
from dhanhq import DhanContext
from Stock_List import *
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)
'''
This is to extract 1m data for 90 days
Find out how much did NSE move at 9:15 am
Find starttime - How much moved - DayName - IndiaVix
'''

client_code = "1101185795"
#token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzY3NjY4NTc5LCJpYXQiOjE3Njc1ODIxNzksInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.9M9v7n-ues3r6SjwGTgc4u99qelAg49uWIV0osk5Opv8ePuu9vzfIRptDf-bueEa0axYVjJjc6hsK7jFkYOShQ'
token_id = Dhan_access.token_id

class Initial:
    today = datetime.datetime.now()
    predayfor5min = (today - timedelta(days=4)).strftime("%Y-%m-%d")
    predayfor15min = (today - timedelta(days=6)).strftime("%Y-%m-%d")
    predayfor60min = (today - timedelta(days=10)).strftime("%Y-%m-%d")
    start_day = today - timedelta(days=90)
    start_str = start_day.strftime("%Y-%m-%d")
    end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        con_obj = dhanhq.dhanhq(dhan_context)
    except Exception as e:
        print("Morning Trade # conn_object #", e)
# End of Initial Class

def ashol_fucn():
    whole_data_1m = Initial.con_obj.intraday_minute_data('13', "IDX_I", "INDEX", Initial.start_str, Initial.end_str, 1)
    data_1 = whole_data_1m['data']

    IndVix_1m = Initial.con_obj.intraday_minute_data('21', "IDX_I", "INDEX", Initial.start_str, Initial.end_str,1)

    sob_hiseb = {'candle':[], 'date':[], 'time':[], 'day':[], 'gap':[], 'open-close':[], 'open-high':[], 'open-low':[], 'IndVix':[]} #

    len1 = len(data_1['open'])-1 if data_1['open'] !=[] else 0
    # len5 = len(data_5['open'])-1 if data_5['open'] !=[] else 0

    for i in range(len1):
        tarikh = datetime.datetime.fromtimestamp(data_1['timestamp'][i]).strftime("%Y-%m-%d %H:%M %a")  #"%Y-%m-%d %H:%M %a")

        if tarikh.split(" ")[1] != "09:15" :
            continue

        if i > 1 :
            pre_close = data_1['close'][i-1]
            gap = round((data_1['open'][i] - pre_close) / pre_close*100, 2)
        else :
            pre_close = 0
            gap = 0

        move = (data_1['close'][i] - data_1['open'][i])
        open_high = (data_1['high'][i] - data_1['open'][i])
        open_low = (data_1['open'][i] - data_1['low'][i])

        sob_hiseb['candle'].append(f'1min')
        sob_hiseb['date'].append(tarikh.split(" ")[0])
        sob_hiseb['time'].append(tarikh.split(" ")[1])
        sob_hiseb['day'].append(tarikh.split(" ")[2])
        sob_hiseb['gap'].append(f'{gap}%')
        sob_hiseb['open-close'].append(f'{move}')
        sob_hiseb['open-high'].append(f'{open_high}')
        sob_hiseb['open-low'].append(f'{open_low}')
        sob_hiseb['IndVix'].append(IndVix_1m['data']['close'][i])

    filename = f"D:/Trade/Algo-Trade/CodeBase/NSE_move_0915am_{Initial.end_str}.csv"
    data_df = pd.DataFrame(sob_hiseb)  # , index=[0])

    # print("\nLength of DF-Open :", data_df.keys())
    # exit()
    data_df.to_csv(filename, mode='w', index=False)

    #Initial.con_obj.convert_to_date_time(data_5['starttime'])

ashol_fucn()