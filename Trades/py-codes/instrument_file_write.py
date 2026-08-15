import pandas as pd
import os
import time
import datetime
from datetime import timedelta
import warnings
import dhanhq
from dhanhq import DhanContext
import sys
import config

#from Examine_Nifty import expiry
from Stock_List import *

warnings.filterwarnings("ignore", category=FutureWarning)

class Instrument_file:

    instrument_file : pd.core.frame.DataFrame
    instrument_df   : pd.core.frame.DataFrame
    def write_instrument_file(arguments="noneed"):
        current_date = time.strftime("%Y-%m-%d")
        expected_file = 'all_instrument ' + str(current_date) + '.csv'
        nseexcel = 'all_instrument ' + str(current_date) + '_NSE.xlsx'
        nsecsv = 'all_instrument ' + str(current_date) + '_NSE.csv'

        for item in os.listdir("Dependencies"):
            path = os.path.join(item)

            if (item.startswith('all_instrument')) and (current_date not in item.split(" ")[1]):
                if os.path.isfile("Dependencies\\" + path):
                    os.remove("Dependencies\\" + path)

        if expected_file in os.listdir("Dependencies"):
            try:
                print(f"reading existing file {expected_file}")
                instrument_df = pd.read_csv("Dependencies\\" + expected_file, low_memory=False)
            except Exception as e:
                print(
                    "This BOT Is Instrument file is not generated completely, Picking New File from Dhan Again")
                instrument_df = pd.read_csv("https://images.dhan.co/api-data/api-scrip-master.csv", low_memory=False, usecols=[0,2,3,5,6,7])
                instrument_df.to_csv("Dependencies\\" + expected_file)
        else:
            # this will fetch instrument_df file from Dhan
            print("This BOT Is Picking New File From Dhan")
            instrument_df = pd.read_csv("https://images.dhan.co/api-data/api-scrip-master.csv", low_memory=False, usecols=[0,2,3,5,6,7])
            instrument_df.to_csv("Dependencies\\" + expected_file)

        instrument_df2 = instrument_df[(instrument_df["SEM_EXM_EXCH_ID"] == "NSE") & ((instrument_df["SEM_INSTRUMENT_NAME"] == "EQUITY")|(instrument_df["SEM_INSTRUMENT_NAME"] == "INDEX")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTFUT")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTIDX"))]
        #instrument_df2 = instrument_df[(instrument_df["SEM_EXM_EXCH_ID"] == "NSE") & ((instrument_df["SEM_INSTRUMENT_NAME"] == "EQUITY")|(instrument_df["SEM_INSTRUMENT_NAME"] == "INDEX")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTFUT")|(instrument_df["SEM_INSTRUMENT_NAME"] == "OPTIDX"))]
        instrument_df2.to_excel("Dependencies\\" + nseexcel)
        instrument_df2.to_csv("Dependencies\\" + nsecsv)

        return instrument_df2

    def get_sec_id(tradingsymbols:list):
        inst_df = Instrument_file.write_instrument_file()
        #print("Trading Symbols : ", tradingsymbols)
        #print(inst_df['SEM_TRADING_SYMBOL'].iloc[16805:16820])
        #exit()
        for i in range(0, len(tradingsymbols)) :
            #print(tradingsymbols[i])
            #continue
            sec_id = inst_df[(inst_df['SEM_TRADING_SYMBOL'] == tradingsymbols[i])|(inst_df['SEM_CUSTOM_SYMBOL'] == tradingsymbols[i])].iloc[-1]['SEM_SMST_SECURITY_ID']
            #print(f"\'{tradingsymbols[i]}\':\'{sec_id}\',", " ", end="")
            print(f"\'{tradingsymbols[i]}\':\'{sec_id}\', ", end="")
            if ((i+1)%4 == 0) and (i != 1) :
                print("\n", end="")


client_code = "1101185795"
#token_id = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzcwMzE0MTI1LCJpYXQiOjE3NzAyMjc3MjUsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.lsjlfP6UcQbkETpu7Bzie66K-jve-AoZBd7ppT_TUsnSPZXWxeEM5eJkvurSG5z_iYUi7N88_bfLqhnjLve-eg"
# token_id = Dhan_access.token_id
# token_id = API_calls.token_id
token_id = config.Biman.DHAN_ACCESS_TOKEN

def conn_object():
    try:
        # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
        dhan_context = DhanContext(client_code, token_id)
        connection_object = dhanhq.dhanhq(dhan_context)
        return connection_object
    except Exception as e:
        print("Instrument_file_write # conn_object #", e)

class Thurs_day :

    Thus_holiday = ["2025-04-10", "2025-05-01", "2025-10-02", "2025-12-25"]
    currenttime = datetime.datetime.now()
    weekdaynum = currenttime.weekday()

    daydiff = (1 - weekdaynum) % 7
    daydiff = daydiff or 7

    thisthursday = currenttime + timedelta(days=(daydiff))  # calculate next Thursday
    nextthursday = thisthursday + timedelta(days=7)


    if nextthursday in Thus_holiday:
        nextthursday = nextthursday - timedelta(days=1)

    def this_Thurs(argument="noneed"):
        day = Thurs_day.thisthursday.strftime("%d %b").upper()
        return (day)

    def next_Thurs(argument="noneed"):
        day = Thurs_day.nextthursday.strftime("%d %b").upper()
        return (day)

#print(Thurs_day.this_Thurs())
#print(Thurs_day.next_Thurs())

class NSE_Strike :

    # NIFTY 13 FEB 23900 PUT
    yes_date = (Thurs_day.currenttime - timedelta(days=3)).strftime("%Y-%m-%d")
    to_date = Thurs_day.currenttime.strftime("%Y-%m-%d")
    #NSE_chart = conn_object().intraday_minute_data("13", "IDX_I", "INDEX", to_date, to_date, 15)
    #NSE_chart = conn_object().historical_daily_data("13", "IDX_I", "INDEX", yes_date, to_date, 0)
    NSE_chart = conn_object().intraday_minute_data('13', 'IDX_I', 'INDEX', yes_date, to_date, 1)
    #VIX_chart = conn_object().intraday_minute_data("21", "IDX_I", "INDEX", to_date, to_date, 15)
    if NSE_chart['status'] == "failure" :
        print("Line 120: Intraday_Base # NSE_Strike : ", NSE_chart['remarks'])
        exit()
    #VIX_latest = VIX_chart['data']['close'][-1]
    strike = round((NSE_chart['data']['close'][-1] / 50), 0) * 50
    strike = int(strike)
    currendate = datetime.datetime.now()

    def expiry(argument="noneed"):
        holiday_list = ["2026-03-31", "2026-04-03", "2026-04-14", "2026-05-01", "2026-05-28", "2026-06-26", "2026-09-14",
                    "2026-10-02", "2026-10-20", "2026-11-10", "2026-11-24", "2026-12-25"]
        weekdaynum = NSE_Strike.currendate.weekday()
        expirydiff = 8 - weekdaynum
        expiry_date = NSE_Strike.currendate + datetime.timedelta(days=expirydiff)
        # print(f'Line 118: Daynum:{weekdaynum}, expiry_date:{expiry_date}')
        # exit()
        if expiry_date.strftime("%Y-%m-%d") in holiday_list:  # ("%Y-%m-%d")
            print("date found in list")
            # expiry_date = Initial.today + datetime.timedelta(days=(8 - weekdaynum))
            expiry_date = expiry_date - datetime.timedelta(days=1)

        expiry_str = expiry_date.strftime("%d %b").upper()
        return expiry_str

    def nse_opt_id_lst(argument="noneed"):
        exp_date = NSE_Strike.expiry()
        if len(sys.argv) > 1 :
            exp_date = NSE_Strike.expiry()

        opt_list = []
        for i in range(12):
            opt_call1 = f'NIFTY {exp_date} {NSE_Strike.strike + i*50} CALL'
            opt_put1 = f'NIFTY {exp_date} {NSE_Strike.strike + i*50} PUT'
            opt_list.append(opt_call1)
            opt_list.append(opt_put1)
            if i == 0:
                continue
            opt_call2 = f'NIFTY {exp_date} {NSE_Strike.strike - i*50} CALL'
            opt_put2 = f'NIFTY {exp_date} {NSE_Strike.strike - i*50} PUT'
            opt_list.append(opt_call2)
            opt_list.append(opt_put2)

        opt_list.sort()
        #opt_id_list = [Instrument_file.get_sec_id(opt) for opt in opt_list ]
        sec_id_list = []
        sec_id_list = Instrument_file.get_sec_id(opt_list)
        print(sec_id_list)
        exit()
        final_dict = {}
        for opt in opt_list:
            sec_id = Instrument_file.get_sec_id(opt)
            #final_dict.update{f'"{opt}"':f'"{sec_id}"'}
            final_dict.update({opt:sec_id})
            print(opt)
        print("Option lists : ", opt_list)
        print("Option lists : ", final_dict)

    #print("Intraday Base # last price : ", NSE_chart['data']['close'][-1], " == strike price :", strike)
    #print("Intraday Base # opt_call ", opt_call, " == opt_put :", opt_put)
    #print("Intraday Base # opt_call ", opt_call, "secid=", id_call, "== opt_put :", opt_put, "secid=",id_put)
    #return (opt_call, opt_put, str(id_call), str(id_put))


fno_list = ['NIFTY', 'NIFTY 10 FEB 25800 CALL', 'NIFTY 10 FEB 25900 PUT', 'NIFTY 10 FEB 25800 CALL', 'NIFTY 10 FEB 25900 PUT',
            'NIFTY 10 FEB 25900 CALL', 'NIFTY 10 FEB 26000 PUT', 'NIFTY 10 FEB 25700 CALL', 'NIFTY 10 FEB 25800 PUT', 'NIFTY 10 FEB 26000 CALL',
            'NIFTY 10 FEB 26100 PUT', 'NIFTY 10 FEB 25600 CALL', 'NIFTY 10 FEB 25700 PUT', 'NIFTY 10 FEB 26100 CALL', 'NIFTY 10 FEB 26200 PUT',
            'NIFTY 10 FEB 25500 CALL', 'NIFTY 10 FEB 25600 PUT', 'NIFTY 10 FEB 26200 CALL', 'NIFTY 10 FEB 26300 PUT', 'NIFTY 10 FEB 25400 CALL',
            'NIFTY 10 FEB 25500 PUT', 'NIFTY 10 FEB 26300 CALL', 'NIFTY 10 FEB 26400 PUT', 'NIFTY 10 FEB 25300 CALL', 'NIFTY 10 FEB 25400 PUT',
            'NIFTY 10 FEB 26400 CALL', 'NIFTY 10 FEB 26500 PUT', 'NIFTY 10 FEB 25200 CALL', 'NIFTY 10 FEB 25300 PUT', 'NIFTY 10 FEB 26500 CALL',
            'NIFTY 10 FEB 26600 PUT', 'NIFTY 10 FEB 25100 CALL', 'NIFTY 10 FEB 25200 PUT', 'NIFTY 10 FEB 26600 CALL', 'NIFTY 10 FEB 26700 PUT',
            'NIFTY 10 FEB 25000 CALL', 'NIFTY 10 FEB 25100 PUT', 'NIFTY 10 FEB 26700 CALL', 'NIFTY 10 FEB 26800 PUT', 'NIFTY 10 FEB 24900 CALL',
            'NIFTY 10 FEB 25000 PUT']


#NSE_Strike.nse_opt_id_lst()
# Instrument_file.write_instrument_file()
#Instrument_file.get_sec_id(['NIFTY','NIFTY 10 FEB 25800 CALL', 'NIFTY 10 FEB 25900 PUT', 'NIFTY 10 FEB 25800 CALL', 'NIFTY 10 FEB 25900 PUT'])
#Instrument_file.get_sec_id(fno_list)
#Instrument_file.get_sec_id(['HDFCBANK', 'KOTAKBANK', 'ICICIBANK','BAJFINANCE','SBIN', 'AXISBANK', 'JIOFIN', 'SHRIRAMFIN', 'HDFCAMC'])
#Instrument_file.get_sec_id(('PPL','GRINDWELL','ETERNAL', 'PARAS', 'PGHH','RECLTD','CHOLAFIN','MUTHOOTFIN','ICICIGI','LICHSGFIN','ICICIPRULI'))
#for item in fno_list:
 #   Instrument_file.get_sec_id(item)
Instrument_file.get_sec_id(('AMAGI',
'AMDIND',
'DICIND',
'JUBLCPL',
'KANPRPLA',
'LINCOLN',
'LPDC',
'MUNJALAU',
'OMAXE',
'PRUDENT',
'PVTBANKADD ',
'REGENCERAM'))
#Instrument_file.get_sec_id(('ASTRAMICRO')) # for single symbol does not work
#exit()
# NSE_Strike.nse_opt_id_lst()


