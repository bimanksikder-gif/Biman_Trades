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
This is to extract 1m and 5min data for 90 days
Find out which candle has moved more than 12 points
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
    interval = 5
    point_diff = 41
    whole_data_1m = Initial.con_obj.intraday_minute_data('13', "IDX_I", "INDEX", Initial.start_str, Initial.end_str, interval)
    data_1 = whole_data_1m['data']
    # whole_data_5m = Initial.con_obj.intraday_minute_data('13', "IDX_I", "INDEX", Initial.start_str, Initial.end_str, 5)
    # data_5 = whole_data_5m['data']

    IndVix_1m = Initial.con_obj.intraday_minute_data('21', "IDX_I", "INDEX", Initial.start_str, Initial.end_str,interval)
    #df_indvix = pd.DataFrame(IndVix_1m['data'])
    # print(df_indvix.keys())
    # exit()
    # IndVix_5m = Initial.con_obj.intraday_minute_data('21', "IDX_I", "INDEX", Initial.start_str, Initial.end_str,5)

    sob_hiseb = {'candle':[], 'date':[], 'time':[], 'day':[], 'move':[], 'pre-HL-crossed':[], 'IndVix':[]} #

    # print('data_1: ', data_1)
    # exit()
    len1 = len(data_1['open'])-1 if data_1['open'] !=[] else 0
    # len5 = len(data_5['open'])-1 if data_5['open'] !=[] else 0

    for i in range(1, len1):
        move = data_1['close'][i] - data_1['open'][i]
        if abs(move) < point_diff :
            continue
        hl_crossed = ""
        if move < 0 :
            if data_1['high'][i] > data_1['high'][i-1]:
                high_diff_perc = (data_1['high'][i] - data_1['high'][i-1])/data_1['high'][i-1] * 100
                hl_crossed = f'Pre-High-Hit : {round(high_diff_perc,2)}%'
            else :
                hl_crossed = ""
        if move > 0 :
            if data_1['low'][i] < data_1['low'][i-1]:
                high_diff_perc = (data_1['low'][i] - data_1['low'][i-1])/data_1['low'][i-1] * 100
                hl_crossed = f'Pre-Low-Hit : {round(high_diff_perc,2)}%'
            else :
                hl_crossed = ""

        # print('date and time : ', data_1['timestamp'][i])
        # exit()
        #tarikh = Initial.con_obj.convert_to_date_time(data_1['timestamp'][i]).strftime("%Y-%m-%d %H:%M %a")
        tarikh = datetime.datetime.fromtimestamp(data_1['timestamp'][i]).strftime("%Y-%m-%d %H:%M %a")   #, "%Y-%m-%d %H:%M %a")
        sob_hiseb['candle'].append(f'{interval}min')
        sob_hiseb['date'].append(tarikh.split(" ")[0])
        sob_hiseb['time'].append(tarikh.split(" ")[1])
        sob_hiseb['day'].append(tarikh.split(" ")[2])
        sob_hiseb['move'].append(f'{move}')
        sob_hiseb['pre-HL-crossed'].append(hl_crossed)
        sob_hiseb['IndVix'].append(IndVix_1m['data']['close'][i])

        filename = f"D:/Trade/Algo-Trade/CodeBase/Data/NSE_move_{interval}min_{point_diff}pt_{Initial.end_str}.csv"
        data_df = pd.DataFrame(sob_hiseb)  # , index=[0])

        # print("\nLength of DF-Open :", data_df.keys())
        # exit()
        data_df.to_csv(filename, mode='w', index=False)

    #Initial.con_obj.convert_to_date_time(data_5['starttime'])

ashol_fucn()