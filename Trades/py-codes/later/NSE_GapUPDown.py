import dhanhq as dh
from dhanhq import DhanContext
import talib as ta
#import numpy as np
import pandas as pd
import datetime as dt
from datetime import timedelta
import Stock_List
#import Indication


class Initial :
    curr_date = dt.datetime.now()
    curr_date_str = curr_date.strftime("%Y-%m-%d")
    start_date = curr_date - timedelta(days=6000)
    start_date_str = start_date.strftime("%Y-%m-%d")

    client_id = "1101185795"
    #token_id = ""
    token_id = Stock_List.Dhan_access.token_id

    try :
        dhan_context = DhanContext(client_id, token_id)
        con_obj = dh.dhanhq(dhan_context)
    except Exception as e:
        print(f'NSE_GapUpDown # Connection problem : ',e)

# ----------------------------------------------------------------
def candle(open:float, high:float, low:float, close:float):
    percentage = round(((close - open)/close)*100,2)
    day_h_l_perc = round(((high - low)/low)*100,2)
    body = abs(close - open)
    close_str=f"Close-Low {round((close-low)/body*100,2)}%" if close<open else f"High-Close {round((high-close)/body*100,2)}%" if close>open else ""
    open_h_l = "Open=High" if open == high else "Open=Low" if open == low else ""
    upwick = (high - close) if percentage>0 else (high - open)
    lowwick = (open - low) if percentage>0 else (close - low)
    wick_str = "BigWICKS" if (upwick*2>body and lowwick*2>body) else "BigUpWick" if upwick*2>body else "BigLowWick" if lowwick*2>body else ""
    upwick_perc = upwick/body
    lowwick_perc = lowwick/body
    candle_color = "GREEN" if close > open else "RED" if close < open else "DOJI" if abs(percentage) < 0.01 else ""
    candle_color = f'Big {candle_color}' if upwick_perc<0.1 and lowwick_perc<0.1 else candle_color

    candle_str = f'{candle_color}; Day_Move:{percentage}%; Day_H_L:{day_h_l_perc}%; {close_str}; {open_h_l}; {wick_str}'

    return f'{candle_str}'
# ----------------------------------------------------------------
def ema_patha(ema1:float, open:float, close:float):
    ema_round = round(ema1,2)
    if close>ema1 and open<ema1:
        ema_crs = f'Crossed ABOVE EMA'
    elif close<ema1 and open>ema1:
        ema_crs = f'Croseed BELOW EMA'
    else:
        ema_crs = ""
    ema_str = "Close UP EMA" if close>ema1 else "Close DOWN EMA" if close<ema1 else ""
    ema_str = f'{ema_round}, {ema_str} - {ema_crs}'

    return ema_str
# ----------------------------------------------------------------
def rsi_patha(rsi1:float, rsi2:float, rsima1:float, rsima2:float):
    rsi1_round = round(rsi1,2)
    if rsi2>rsima2 and rsi1<rsima1 :
        rsi_crs = f'Crossed DOWN'
    elif rsi2<rsima2 and rsi1>rsima1 :
        rsi_crs = f'Crossed UP'
    else:
        rsi_crs = ""

    return f'{rsi1_round}; {rsi_crs}'
# ----------------------------------------------------------------
def bb_patha(bb_h1:float, bb_l1:float, open:float, close:float):
    bb_str = f'Close Above BB_H' if close > bb_h1 else f'Close Below BB_L' if close < bb_l1 else ""
    if open>bb_h1 and close<bb_h1:
        bb_str = f'Crossed DOWN BB_H'
    elif open<bb_h1 and close>bb_h1:
        bb_str = f'Crossed UP BB_H'
    elif open>bb_l1 and close<bb_l1:
        bb_str = f'Crossed DOWN BB_L'
    elif open<bb_l1 and close>bb_l1:
        bb_str = f'Crossed UP BB_L'
    else:
        bb_str = bb_str

    return bb_str
# ----------------------------------------------------------------
def cpr_perc(high:float, low:float, close:float):
    pivot = (high + low + close)/3
    bottom_central = (high + low)/2
    top_central = 2*pivot - bottom_central

    top_to_bottom_diff = top_central - bottom_central
    range_perc = (top_to_bottom_diff / close) * 100

    return f'{round(range_perc,2)}%; {round(top_to_bottom_diff,2)}'
# ----------------------------------------------------------------

def ashol_func():
    nse_whole = Initial.con_obj.historical_daily_data('13',"IDX_I", "INDEX", Initial.start_date_str, Initial.curr_date_str)
    vix_whole = Initial.con_obj.historical_daily_data('21',"IDX_I", "INDEX", Initial.start_date_str, Initial.curr_date_str)

    if nse_whole['status'] == 'success':
        nse_data = nse_whole['data']
    else:
        nse_data = {}
    if vix_whole['status'] == 'success':
        vix_data = vix_whole['data']
    else:
        vix_data = {}

    nse_opens = nse_data['open']
    nse_highs = nse_data['high']
    nse_lows = nse_data['low']
    nse_closes = nse_data['close']

    # Check close near high/ low  # ----------------------------------------
    def check_close_near_high_low():
        suc_count = 0
        unsuc_count = 0
        for i in range (2,len(nse_closes)):
            body = abs(nse_closes[-i] - nse_opens[-i])
            if body == 0 :
                continue
            if nse_closes[-i] > nse_opens[-i] :
                near_close_perc = (nse_highs[-i-1] - nse_closes[-i]) / body
            else:
                near_close_perc = (nse_closes[-i] - nse_lows[-i]) / body
            gap_perc = abs(nse_opens[-i+1] - nse_closes[-i]) / nse_closes[-i]*100
            if near_close_perc < 0.05 and abs(gap_perc) > 0.38:
                suc_count += 1
            elif near_close_perc < 0.05 and abs(gap_perc) <= 0.38:
                unsuc_count += 1
            else:
                pass
        print(f'Success count : {suc_count}; Unsuccessful count : {unsuc_count}')
        #Success count : 415; Unsuccessful count : 877    with condition [near_close_perc < 0.1 and abs(gap_perc) > 0.38]
        #Success count : 365; Unsuccessful count : 789    with condition [near_close_perc < 0.045 and abs(gap_perc) > 0.38]
        #Success count : 361; Unsuccessful count : 776    with condition [near_close_perc < 0.01 and abs(gap_perc) > 0.38]
        #exit()
    #check_close_near_high_low()  # ----------------------------------------

    # Check DOJI type Candle  # ----------------------------------------
    def check_doji():
        suc_count = 0
        unsuc_count = 0
        for i in range(2, len(nse_closes)):
            open, high, low, close = nse_opens[-i], nse_highs[-i], nse_lows[-i], nse_closes[-i]
            body = abs(close - open)
            upper_wick = (high - close) if close > open else (high - open)
            lower_wick = (open - low) if close > open else (close - low)
            body_wick_perc = body/(upper_wick + lower_wick)*100
            gap_perc = abs(nse_opens[-i + 1] - nse_closes[-i]) / nse_closes[-i] * 100
            if body_wick_perc < 10 :
                if gap_perc >= 0.38:
                    suc_count += 1
                elif gap_perc < 0.38:
                    unsuc_count += 1
                else:
                    pass
        print(f'Success count : {suc_count}; Unsuccessful count : {unsuc_count}')
        # Success count : 50; Unsuccessful count : 111      with condition body_wick_perc < 5
        # Success count : 106; Unsuccessful count : 221     with condition body_wick_perc < 10
        #exit()
    check_doji()  # ----------------------------------------

    # Check Open==High or Open==Low  # ----------------------------------------
    def check_high_low():
        suc_count = 0
        unsuc_count = 0
        for i in range (2,len(nse_closes)):
            if nse_highs[-i] == nse_opens[-i] or nse_lows[-i] == nse_opens[-i]:
                #kobe = dt.datetime.fromtimestamp(nse_data['timestamp'][-i]).strftime("%Y-%m-%d %a")
                gap = nse_opens[-i+1] - nse_closes[-i]
                gap_perc = gap/nse_closes[-i]*100
                #print(f'{kobe} -> {round(gap,2)}; {round(gap_perc,2)}%')
                if abs(gap_perc) > 0.38 :
                    suc_count += 1
                else :
                    unsuc_count += 1
        print(f'Success count : {suc_count}; Unsuccessful count : {unsuc_count}')
        # Success count : 46; Unsuccessful count : 151  with condition  Open=Low or Open=High
        #exit()
    #check_high_low() # ----------------------------------------

    nse_close_np = pd.Series(nse_closes).to_numpy()
    #nse_highs = pd.Series(nse_data['high']).to_numpy()
    #nse_lows = pd.Series(nse_data['low']).to_numpy()

    nse_ema_30 = ta.EMA(nse_close_np, timeperiod=30)
    nse_bb_21_h, nse_ema_21, nse_bb_21_l = ta.BBANDS(nse_close_np, timeperiod=21, matype=1)
    nse_rsi_14 = ta.RSI(nse_close_np, timeperiod=14)
    nse_rsi_ma = ta.SMA(nse_rsi_14, timeperiod=21)

    # Check LTP cross EMA  # ----------------------------------------
    def check_LTP_cross() :
        nse_ema_11 = ta.EMA(nse_close_np, timeperiod=5)
        success_21gap = 0
        unsuccessful_21gap = 0
        success_30gap = 0
        unsuccessful_30gap = 0
        for i in range(2, len(nse_closes)):
            if nse_closes[-i - 1] < nse_ema_21[-i - 1] and nse_opens[-i - 1] > nse_ema_21[-i - 1]:
                ltp_crs = "LTP crossed DOWN EMA21"
            elif nse_closes[-i - 1] < nse_ema_11[-i - 1] and nse_opens[-i - 1] > nse_ema_11[-i - 1]:
                ltp_crs = "LTP crossed DOWN EMA11"
            elif nse_closes[-i - 1] > nse_ema_21[-i - 1] and nse_opens[-i - 1] < nse_ema_21[-i - 1]:
                ltp_crs = "LTP crossed UP EMA21"
            elif nse_closes[-i - 1] > nse_ema_11[-i - 1] and nse_opens[-i - 1] < nse_ema_11[-i - 1]:
                ltp_crs = "LTP crossed UP EMA11"
            else:
                ltp_crs = ""
                continue
            kobe = dt.datetime.fromtimestamp(nse_data['timestamp'][-i]).strftime("%Y-%m-%d %a")
            gap = nse_opens[-i + 1] - nse_closes[-i]
            gap_perc = gap / nse_closes[-i] * 100
            #if abs(gap_perc) > 0.38 and "EMA21" in ltp_crs:
            #   success_21gap = success_21gap + 1
            #else:
            #    unsuccessful_21gap = unsuccessful_21gap + 1
            if abs(gap_perc) > 0.38 and "EMA11" in ltp_crs:
                success_30gap = success_30gap + 1
            else:
                unsuccessful_30gap = unsuccessful_30gap + 1
            #print(f'{kobe} -> {round(gap, 2)}; {round(gap_perc, 2)}%; {ltp_crs}')
        print(f'EMA21 # Success : {success_21gap} ; Unsuccessful : {unsuccessful_21gap}')
        print(f'EMA30 # Success : {success_30gap} ; Unsuccessful : {unsuccessful_30gap}')
        # EMA5 # Success : 314 ; Unsuccessful : 1112;  28.23%
        # EMA10 # Success : 161 ; Unsuccessful : 781;  20.61%
        # EMA21 # Success : 0 ; Unsuccessful : 434;    0%
        # EMA30 # Success : 49 ; Unsuccessful : 513;   9.55%
        # EMA50  # Success : 62 ; Unsuccessful : 527;  11.76%
        # exit()
    #check_LTP_cross()  # ----------------------------------------

    # Check EMA cross EMA  # ----------------------------------------
    def check_ema_cross():
        suc_count = 0
        unsuc_count = 0
        ema_5 = ta.EMA(nse_close_np, timeperiod=5)
        ema_10 = ta.EMA(nse_close_np, timeperiod=10)
        ema_crs = ""
        for i in range(2, len(nse_closes)):
            if ema_5[-i] > ema_10[-i] and ema_5[-i-1] < ema_10[-i-1]:
                ema_crs = "5EMA crossed UP 10EMA"
            elif ema_5[-i] < ema_10[-i] and ema_5[-i-1] > ema_10[-i-1]:
                ema_crs = "5EMA crossed DOWN 10EMA"
            else :
                ema_crs = ""
            gap = nse_opens[-i + 1] - nse_closes[-i]
            gap_perc = gap / nse_closes[-i] * 100
            if abs(gap_perc) > 0.38 and ema_crs != "" :
                suc_count = suc_count + 1
            else:
                unsuc_count = unsuc_count + 1
        print(f'EMA Cross # Success : {suc_count} ; Unsuccessful : {unsuc_count}')
        #exit()
        #5EMA cross 10EMA # Success : 116 ; Unsuccessful : 3958
    #check_ema_cross()  # ----------------------------------------

    #'Tarikh':[], 'Tarikh-bar':[], 'Tarikh-Candle':[]
    final_dict = {'NSE_LTP':[], 'GAP_Up_Down':[], 'GAP_Points':[], 'GAP_Perc':[], 'Tarikh':[], 'Bar':[],
                  'Colour':[], 'Day_Move%':[],  'Day_H_L%':[], 'Close-H/L':[], 'Close-H/L%':[], 'Open_H_L':[], 'Wick':[], 'EMA':[],
                  'RSI':[], 'BB':[], 'CPR%':[], 'VIX':[], 'Next_Bar':[], 'Next_Candle':[], 'Next_D_Change%':[]
                  }
    kotodin = max(80,(len(nse_closes)-22))
    #print(kotodin)

    for i in range(1, kotodin) :
        gap = round((nse_opens[-i] - nse_closes[-i - 1]), 2)
        gap_perc = round((gap / nse_closes[-i-1]) * 100,2)
        if gap_perc > 0.38 or gap_perc < -0.38 :
            open_1, high_1, low_1, close_1 = nse_opens[-i - 1], nse_highs[-i - 1], nse_lows[-i - 1], nse_closes[-i - 1]

            up_down = f"UP" if gap>0 else f"DOWN" if gap<0 else f""
            kobe = dt.datetime.fromtimestamp(nse_data['timestamp'][-i]).strftime("%Y-%m-%d %a")
            pre_day = dt.datetime.fromtimestamp(nse_data['timestamp'][-i-1]).strftime("%Y-%m-%d %a")
            ki_bar = kobe.split(" ")[-1]
            ager_bar = pre_day.split(" ")[-1]
            this_candle = candle(nse_opens[-i], nse_highs[-i], nse_lows[-i], nse_closes[-i])
            pre_candle = candle(open_1, high_1, low_1, close_1)  #f'{candle_color}; Day_Move:{percentage}%; Day_H_L:{day_h_l_perc}%; {close_str}; {open_h_l}; {wick_str}'
            colour = pre_candle.split(";")[0]
            day_change_perc = pre_candle.split(";")[1].split(":")[-1]
            day_h_l = pre_candle.split(";")[2].split(":")[-1]
            close_str = pre_candle.split(";")[3]
            open_h_l = pre_candle.split(";")[4]
            wick_str = pre_candle.split(";")[5]
            ema_21 = ema_patha(nse_ema_21[-i-1], open_1, close_1)
            ema_30 = ema_patha(nse_ema_30[-i-1], open_1, close_1)
            rsi_1, rsi_2 = round(nse_rsi_14[-i-1],2), round(nse_rsi_14[-i-2],2)
            rsi_ma1, rsi_ma2 = nse_rsi_ma[-i-1], nse_rsi_ma[-i-2]
            rsi = rsi_patha(rsi_1, rsi_2, rsi_ma1, rsi_ma2)
            bb_str = bb_patha(nse_bb_21_h[-i-1], nse_bb_21_l[-i-1], open_1, close_1)
            cpr = cpr_perc(nse_highs[-i-2], nse_lows[-i-2], nse_closes[-i-2])
            final_dict['NSE_LTP'].append(round(nse_closes[-i-1],2))
            final_dict['GAP_Up_Down'].append(up_down)
            final_dict['GAP_Points'].append(gap)
            final_dict['GAP_Perc'].append(gap_perc)
            final_dict['Tarikh'].append(pre_day.split(" ")[0])
            final_dict['Bar'].append(ager_bar)
            final_dict['Colour'].append(colour)
            final_dict['Day_Move%'].append(day_change_perc)
            final_dict['Day_H_L%'].append(day_h_l)
            final_dict['Close-H/L'].append(close_str.split(" ")[-2])
            final_dict['Close-H/L%'].append(close_str.split(" ")[-1])
            final_dict['Open_H_L'].append(open_h_l)
            final_dict['Wick'].append(wick_str)
            final_dict['EMA'].append(f'[21_EMA:{ema_21}]; [30_EMA:{ema_30}]')
            final_dict['RSI'].append(rsi)
            final_dict['BB'].append(bb_str)
            final_dict['CPR%'].append(cpr)
            final_dict['VIX'].append(vix_data['close'][-i-1])
            final_dict['Next_Bar'].append(ki_bar)
            final_dict['Next_Candle'].append(this_candle)
            final_dict['Next_D_Change%'].append(round((nse_closes[-i]-nse_opens[-i])/nse_closes[-1]*100, 2))

            #print(f'{up_down}; {kobe.split(" ")[0]}; {ki_bar};{ema_30};{rsi}, {bb_str}; {cpr}')
    df = pd.DataFrame(final_dict)
    df.to_csv(f"D:/Trade/Algo-Trade/CodeBase/Data/NSE_GapUPDown_{Initial.curr_date_str}.csv")
    #print(pd.DataFrame(final_dict))
ashol_func()