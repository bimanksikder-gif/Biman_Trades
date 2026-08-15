import time
import pandas as pd
import talib
import Indication
import sys
import yfinance as yf
import Stock_List
import logging

logging.basicConfig(filename='./Log/HighROE_Invest.log', level=logging.INFO, filemode='a', format='%(asctime)s - %(levelname)s - %(message)s')

logging.info("Starting High ROE Invest")

# Get list of indicators based on Daily and Weekly chart
# Get Daily chart, get intraday 15 min chart and append open-high-low-close-timestamp-volume to Daily chart
# Get Weekly chart by resample

def create_HighROE_html(lst: list, fname:str):
    title = ""
    if 'High' in fname :
        title = "High-ROE"
    else :
        title = "Next 150"
    f = open(fname, 'w')
    currenttime = time.strftime("%Y-%m-%d %H:%M:%S",time.localtime())

    # the html code which will go in the file GFG.html
    # <meta http-equiv="refresh" content="15">
    head = "<html> <head> <title>" + title + "</title>"
    html_initial = head + """<style>
        table, th, td {
        border: 1px solid black;
        border-collapse: collapse;
        }
        body {
            background-image: url('D:/Photos/Bibhu/D5200/DSC_0310 (3).jpg');
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-size: 100% 100%;
        }
        </style>
    </head> 
    <body> 
    <h2>Welcome To High ROE</h2> 

    <p>Good Fundamentals and High ROE Stocks</p>
    <p style="background-color:violet;"><font color="white">Stock name is highlighted when LTP or EMA crosses <b>200EMA</b></font></p>
    <p>If volume has increased comparing to previous day and also it is above 21 day moving average of volume, it is <font color="green">GREEN</font></p>
    <p>If CPR[difference of top and bottom] narrows below 0.1%, then stockname is green<p/>"""

    html_initial = (html_initial + "<p bgcolor= \"white\"><font color=\"black\"> Latest run at " + currenttime + "</p>" +
                    "<table bgcolor=\"white\">  <tr>   <th>Stock Name</th>  <th>BB Indication</th>  <th>EMA Cross</th> "
                    "<th>LTP Cross</th> <th>RSI MA Cross</th> <th>RSI</th> <th>W-RSI</th> <th>LTP-Chng</th> <th>LTP</th> "
                    "<th>Pre_High_Low</th> <th>Volume Vs 21D-MA</th> "
                    "<th>Daily BB</th> <th>Weekly BB</th> <th>Price-Levels</th> <th>BTST</th> </tr>")

    html_table = ""
    i = 0

    # <td><font color=\"" + frntcol + "\">" + str(lst[i]) + "</font></td>"
    # <td bgcolor=\"" + bgcol + "\"><font color=\"" + frntcol + "\">" + str(lst[i]) + "</font></td>"
    while i < len(lst):
        stock_str = "<td>" + str(lst[i]) + "</td>"
        bb_str = f'<td> {str(lst[i + 1])}</td>'
        ema_cross_str = "<td>" + str(lst[i + 2]) + "</td>"
        ltp_cross_str = f'<td>{str(lst[i + 3])}</td>'
        RSI_cross_str = f'<td> {str(lst[i + 4])}</td>'
        RSI_str = f'<td> {str(lst[i + 5])}</td>'
        w_RSI_str = f'<td> {str(lst[i + 6])}</td>'
        ltp_str = f'<td>{str(lst[i + 7])}</td>'
        ltp_change_str = f'<td><font color="green">{str(lst[i + 8])}</font></td>'
        volume_str = f'<td>{str(lst[i + 9])}</td>'
        CPR_str = "<td>" + str(lst[i + 10]) + "</td>"
        daily_bb_str = f'<td>{str(lst[i+10])} - {str(lst[i+11])}</td>'
        w_bb_str = f'<td>{str(lst[i+12])} - {str(lst[i+13])}</td>'
        Indication_str = f'<td> - </td>'
        btst_str = f'<td> - </td>'
        pre_high_low = f'<td>{str(lst[i + 17])}</td>'


        if "200" in (str(lst[i + 3]) + str(lst[i + 2])):
            stock_str = f'<td bgcolor="violet"><font color="white"> {str(lst[i])} </font></td>'
        if ("2LTP down" in str(lst[i+1])) or ("3LTP down" in str(lst[i+1])):
            bb_str = f'<td><font color="green"> {str(lst[i + 1])} </font></td>'
        if "down" in str(lst[i + 2]) :
            ema_cross_str = "<td><font color=\"red\">" + str(lst[i + 2]) + "</font></td>"
        if ("5p up 10p" in str(lst[i + 2])) or ("5p up 20p" in str(lst[i + 2])):
            ema_cross_str = f'<td bgcolor="green"><font color="white"> {str(lst[i + 2])} </font></td>'
            stock_str = f'<td bgcolor="green"><font color="white"> {str(lst[i])} </font></td>'
        if "LTP up 20p" in str(lst[i + 3]) :
            ltp_cross_str = f'<td><font color="blue"><b> {str(lst[i + 3])} </b></font></td>'
        if "LTP down 200p" in str(lst[i + 3]) :
            ltp_cross_str = f'<td><b><font color="red"> {str(lst[i + 3])} </font></b></td>'
        if ("1RSI up" in str(lst[i + 4])) or ("2RSI up" in str(lst[i + 4])) :
            RSI_cross_str = f'<td><font color="green"> {str(lst[i + 4])}</font></td>'
        if lst[i + 5] < 30 :
            RSI_str = f'<td><b><font color="red">{str(lst[i + 5])}</font></b></td>'
        if lst[i + 5] < 25 :
            RSI_str = f'<td bgcolor="red"><b><font color="white">{str(lst[i + 5])}</font></b></td>'
        # 0+6 w_RSI
        if float(lst[i + 6] < 30) :
            w_RSI_str = f'<td><b><font color="red"> {str(lst[i + 6])} </font></b></td>'
        if float(lst[i + 6] < 25) :
            w_RSI_str = f'<td bgcolor="red"><b><font color="white"> {str(lst[i + 6])} </font></b></td>'
        if float(lst[i + 7]) > 10000.00 :    # 0+7 l_close
            ltp_str = f'<td><b> {str(lst[i + 7])} </b></td>'
        if float(lst[i + 8]) > 3:          # 0+8 ltp_change
            ltp_change_str = f'<td bgcolor="skyblue"><font color="green"><b>{str(lst[i + 8])}</b></font></td>'
        if float(lst[i + 8]) < 0 :
            ltp_change_str = f'<td><font color="red">{str(lst[i + 8])}</font></td>'
            if (lst[i + 8] < -3) :
                ltp_change_str = f'<td bgcolor="plum"><font color="red"><b>{str(lst[i + 8])}</b></font></td>'
        if ("decreased" in lst[i+9]) and ("down" in lst[i+9]) :
            volume_str = f'<td><font color="red">{str(lst[i + 9])}</font></td>'
        if ("increased" in lst[i + 9]) and ("up" in lst[i + 9]):
            volume_str = f'<td><font color="green">{str(lst[i + 9])}</font></td>'
        # 0+10 d_bb_l,   0+11  d_bb_h,   0+12  w_bb_h,  0+13  w_bb_h,
        if ": 0.0" in lst[i + 10]:
            CPR_str = "<td><font color=\"green\"><b>" + str(lst[i + 10]) + "</b></font></td>"
            stock_str = "<td><font color=\"green\"><b>" + str(lst[i]) + "</b></font></td>"
        if float(lst[i + 8]) < 0 and ("decreased" in lst[i+9]):
            Indication_str = f'<td>LTP down, volume down</td>'
        if ("Sell" in lst[i + 16]) :
            btst_str = f'<td bgcolor="plum"><font color="red"><b>{str(lst[i + 16])}</b></font></td>'
            stock_str = (f'<td bgcolor="plum"'
                         f'><font color="red"><b> {str(lst[i])} </b></font></td>')
        if ("Buy" in lst[i + 16]) :
            btst_str = f'<td bgcolor="skyblue"><font color="green"><b>{str(lst[i + 16])}</b></font></td>'
            stock_str = f'<td bgcolor="skyblue"><font color="green"><b> {str(lst[i])} </b></font></td>'

        imp_prc_str = f'<td>{str(lst[i + 18])}</td>'

        html_table = (html_table +
                      "<tr>" + stock_str + bb_str + ema_cross_str + ltp_cross_str + RSI_cross_str + RSI_str +
                      w_RSI_str + ltp_change_str + ltp_str + pre_high_low + volume_str + daily_bb_str + w_bb_str +
                      imp_prc_str + btst_str +
                      "</tr>\n")
        i = i + 19

    html_ending = """
    </table>
    </body> 
    </html> 
    """

    final_html = html_initial + html_table + html_ending
    # writing the code into the file
    f.write(final_html)
    # close the file
    f.close()

def support_price(prices:dict) :
    prices_str = ""
    key_lst = list(prices.keys())
    value_lst = list(prices.values())
    l = len(key_lst)
    prices_str = "<b><font color=\"blue\">" + str(key_lst[-1]) +  "</font></b>->" + str(value_lst[-1])

    for i in range(l-1):
        prices_str = prices_str + "; " + str(key_lst[-i-2]) + "->" + str(value_lst[-i-2])
        if (i==5) or (i==(l-2)) :
            break
    #prices_str = prices_str + "; " + str(key_lst[7]) + "->" + str(value_lst[7])
    prices.clear()
    return prices_str


yf_highROE_stock = [
    'NESTLEIND.NS', 'COLPAL.NS', 'PGHH.NS', 'COALINDIA.NS', 'CASTROLIND.NS', 'BRITANNIA.NS', 'PAGEIND.NS', 'LLOYDSME.NS', 'TCS.NS', 'IEX.NS',
    'MARICO.NS', 'IRCTC.NS', 'GILLETTE.NS', 'GLAXO.NS', 'TATAELXSI.NS', 'ADANIPOWER.NS', 'AIIL.NS', 'HINDZINC.NS', 'ABBOTINDIA.NS', 'CRISIL.NS',
    'HDFCAMC.NS', 'INFY.NS', 'SOLARINDS.NS', 'BLS.NS', 'LTIM.NS', 'TITAN.NS', 'OFSS.NS', 'CDSL.NS', 'DIXON.NS', 'HAL.NS', 'MAZDOCK.NS', 'ITC.NS',
    'HINDUNILVR.NS', 'KPITTECH.NS', 'NAM-INDIA.NS', 'TVSMOTOR.NS', 'VBL.NS', 'INDUSTOWER.NS', 'PETRONET.NS', 'BEL.NS', 'HCLTECH.NS',
    'COROMANDEL.NS', 'NMDC.NS', 'SUPREMEIND.NS', 'PIDILITIND.NS', 'PIIND.NS', 'APLAPOLLO.NS', 'NH.NS', 'LALPATHLAB.NS', 'VEDL.NS',
    'BAJAJ-AUTO.NS', 'ATGL.NS', 'AJANTPHARM.NS', 'BPCL.NS', 'MUTHOOTFIN.NS', 'KPRMILL.NS', 'PERSISTENT.NS', 'TORNTPHARM.NS', 'SBICARD.NS',
    'COFORGE.NS', 'CUMMINSIND.NS', 'DABUR.NS', 'ASTRAZEN.NS', 'TIINDIA.NS', 'POLYCAB.NS', 'EICHERMOT.NS', 'PFC.NS', 'HEROMOTOCO.NS', 'IGL.NS',
    'RECLTD.NS', 'ZYDUSLIFE.NS', 'JSL.NS', 'MPHASIS.NS', 'BAJFINANCE.NS', 'BLUESTARCO.NS', 'SONACOMS.NS', 'CHOLAFIN.NS', 'UNITDSPR.NS',
    'HAVELLS.NS', 'GRSE.NS', 'LICI.NS', 'HYUNDAI.NS', 'CGPOWER.NS', 'WAAREEENER.NS', 'PREMIERENE.NS', 'NPST.NS', 'AFSL.NS'
]
yf_101to250_stock = [
    '3MINDIA.NS', 'ABBOTINDIA.NS', 'ABCAPITAL.NS', 'ABFRL.NS', 'ACC.NS', 'AIAENG.NS', 'AJANTPHARM.NS', 'ALKEM.NS', 'APLAPOLLO.NS', 'APOLLOTYRE.NS',
    'ASHOKLEY.NS', 'ASTRAL.NS', 'AUBANK.NS', 'AUROPHARMA.NS', 'AWL.NS', 'BALKRISIND.NS', 'BANDHANBNK.NS', 'BANKINDIA.NS', 'BDL.NS', 'BHARATFORG.NS',
    'BAYERCROP.NS', 'BERGEPAINT.NS', 'CARBORUNIV.NS', 'COROMANDEL.NS', 'CRISIL.NS', 'BHARTIHEXA.NS', 'BIOCON.NS', 'BSE.NS', 'CGPOWER.NS',
    'COCHINSHIP.NS', 'COFORGE.NS', 'COLPAL.NS', 'CONCOR.NS', 'CUMMINSIND.NS', 'DELHIVERY.NS', 'DALBHARAT.NS', 'DEEPAKNTR.NS', 'EMAMILTD.NS',
    'ENDURANCE.NS', 'FLUOROCHEM.NS', 'DIXON.NS', 'ESCORTS.NS', 'EXIDEIND.NS', 'FACT.NS', 'FEDERALBNK.NS', 'FORTIS.NS', 'GICRE.NS', 'GLAND.NS',
    'GLAXO.NS', 'GODREJIND.NS', 'GRINDWELL.NS', 'GMRAIRPORT.NS', 'GODREJPROP.NS', 'HDFCAMC.NS', 'HINDPETRO.NS', 'HINDZINC.NS', 'GUJGASLTD.NS',
    'HONAUT.NS', 'IPCALAB.NS', 'JKCEMENT.NS', 'JSL.NS', 'KEI.NS', 'HUDCO.NS', 'IDBI.NS', 'IDEA.NS', 'IDFCFIRSTB.NS', 'IGL.NS', 'INDHOTEL.NS', 'INDIANB.NS',
    'INDUSTOWER.NS', 'IOB.NS', 'IRB.NS', 'IREDA.NS', 'JSWINFRA.NS', 'JUBLFOOD.NS', 'KALYANKJIL.NS', 'KPITTECH.NS', 'LICHSGFIN.NS', 'LTF.NS', 'KPRMILL.NS',
    'LINDEINDIA.NS', 'LLOYDSME.NS', 'LTTS.NS', 'MEDANTA.NS', 'LUPIN.NS', 'MAHABANK.NS', 'MANKIND.NS', 'MARICO.NS', 'MAXHEALTH.NS', 'MAZDOCK.NS',
    'MFSL.NS', 'MPHASIS.NS', 'MRF.NS', 'MRPL.NS', 'METROBRAND.NS', 'MSUMI.NS', 'NAM-INDIA.NS', 'NIACL.NS', 'PGHH.NS', 'MUTHOOTFIN.NS', 'NLCINDIA.NS',
    'NMDC.NS', 'NYKAA.NS', 'OBEROIRLTY.NS', 'OFSS.NS', 'OIL.NS', 'PAGEIND.NS', 'PATANJALI.NS', 'PAYTM.NS', 'PERSISTENT.NS', 'PETRONET.NS',
    'PHOENIXLTD.NS', 'PIIND.NS', 'POLICYBZR.NS', 'POLYCAB.NS', 'POONAWALLA.NS', 'PRESTIGE.NS', 'RVNL.NS', 'SAIL.NS', 'POWERINDIA.NS', 'SCHAEFFLER.NS',
    'SKFINDIA.NS', 'STARHEALTH.NS', 'SUNDRMFAST.NS', 'SBICARD.NS', 'SJVN.NS', 'SOLARINDS.NS', 'SONACOMS.NS', 'SRF.NS', 'SUNDARMFIN.NS',
    'SUPREMEIND.NS', 'SUZLON.NS', 'TATACHEM.NS', 'TATACOMM.NS', 'SUNTV.NS', 'SYNGENE.NS', 'TATAINVEST.NS', 'THERMAX.NS', 'TIMKEN.NS',
    'TATAELXSI.NS', 'TATATECH.NS', 'TIINDIA.NS', 'TORNTPOWER.NS', 'UPL.NS', 'UBL.NS', 'UNOMINDA.NS', 'ZFCVINDIA.NS', 'VOLTAS.NS', 'YESBANK.NS'
]

def get_chart(data:dict, stck):

    open_d = data['Open'][stck].values.tolist()
    high_d = data['High'][stck].values.tolist()
    low_d = data['Low'][stck].values.tolist()
    close_d = data['Close'][stck].values.tolist()
    volume_v = data['Volume'][stck].values.tolist()
    chart = {'open': open_d, 'high': high_d, 'low': low_d, 'close': close_d, 'volume': volume_v}
    #print(chart)
    chart_df = pd.DataFrame(chart)
    return chart_df

def stocks_in_lower_price():
    logging.exception("If any Exception occurs, check log file")

    row_list = []
    row_btst = []
    row_list_prio1 = []
    row_list_prio2 = []
    row_ema= []
    row_sell = []
    stk_lst = []
    filename = ""
    if len(sys.argv) > 1 :
        stk_lst = Stock_List.yf_NIFTY_250
        filename = "D:/Trade/Algo-Trade/Biman_CodeBase/Next150-Opportunity.html"
    else :
        stk_lst = Stock_List.yf_NIFTY_250
        filename = "D:/Trade/Algo-Trade/Biman_CodeBase/HighROE-Invest.html"

    logging.warning("YF Warning: ", FutureWarning)
    data_1d = yf.download(stk_lst, period='210d', interval='1d', rounding=True, ignore_tz=True)
    data_w = yf.download(stk_lst, period='350d', interval='1wk', rounding=True, ignore_tz=True)

    for stock in stk_lst:
        l_hist_data_df = get_chart(data_1d, stock)
        l_hist_data_df.dropna(inplace=True)
        weeklychart_df = get_chart(data_w, stock)
        weeklychart_df.dropna(inplace=True)

        vol_str = ""
        if len(l_hist_data_df) > 21 :
            volume_l = l_hist_data_df["volume"].iloc[-1]
            vol_21_sum = sum(l_hist_data_df["volume"].iloc[-21:-1])
            volume_ma = round((vol_21_sum / 21), 2)
            if volume_l > l_hist_data_df["volume"].iloc[-2]:
                vol_str = "increased "
            else:
                vol_str = "decreased "
            if volume_l > volume_ma :
                vol_str = vol_str + str(round(volume_l)) + " up " + str(volume_ma)
            else:
                vol_str = vol_str + str(round(volume_l)) + " down " + str(volume_ma)

        if len(l_hist_data_df) == 0:
            print("HigherROE_Invest # Stockname : ", stock, " - Error : ", l_hist_data_df)
            continue

        l_open = l_hist_data_df['open'].iloc[-1]
        l_high = l_hist_data_df['high'].iloc[-1]
        l_low = l_hist_data_df['low'].iloc[-1]
        l_close = l_hist_data_df['close'].iloc[-1]
        p_high = round(l_hist_data_df['high'].iloc[-2],2)
        p_low = round(l_hist_data_df['low'].iloc[-2],2)
        p_close = round(l_hist_data_df['close'].iloc[-2],2)

        pre_high_low = str(p_high) + " - " + str(p_low)

        btst = ""
        if (l_close > p_close and l_close > l_open and ((l_high - l_close)/(l_close-l_open)) < 0.1) :
            btst = "Buy at EOD"
        if (l_close < p_close and l_close < l_open and ((l_close - l_low)/(l_open-l_close)) < 0.1) :
            btst = "Sell cautiously"

        weeklychart_df_series = pd.Series(weeklychart_df['close'])
        l_hist_365_D_data_series = pd.Series(l_hist_data_df['close'])
        weeklychart_df_numpy = weeklychart_df_series.to_numpy()
        l_hist_data_df_numpy = l_hist_365_D_data_series.to_numpy()

        prev_close = l_hist_data_df['close'].iloc[-2]
        l_close = l_hist_data_df['close'].iloc[-1]
        ltp_chng_percentage = round(((l_close - prev_close)*100/prev_close),2)

        #bb_s_high, bb_s_mid, bb_s_low = talib.stream_BBANDS(l_hist_data_df_numpy, timeperiod=21)
        #w_bb_h, w_bb_l, w_bb_indication = Indication.BB_touch_bar(weeklychart_df)
        supp_dict = {}
        supp_dict = Indication.find_support(l_hist_data_df)
        w_bb_h, w_bb_m, w_bb_l = talib.BBANDS(weeklychart_df_numpy)
        bb_bar_h, bb_bar_l, bb_bar_indication = Indication.BB_touch_bar(l_hist_data_df)
        RSI, RSI_chng, RSI_ma_cross = Indication.RSI_indicator((l_hist_data_df_numpy))
        ema_5p, ema_10p, ema_20p, ema_50, ema_200, ltp_crs, ema_crs = Indication.ema_crossed(l_hist_data_df_numpy)
        w_RSI = talib.RSI(weeklychart_df_numpy)

        prev_CPR, cur_CPR = Indication.CPR_levels(l_hist_data_df)

        rnd_RSI = round(RSI,2)
        rnd_w_RSI = round(w_RSI[-1], 2)
        rnd_LTP = round(l_close,2)
        rnd_w_bb_l = round(w_bb_l[-1], 2)
        rnd_w_bb_h = round(w_bb_h[-1], 2)
        imp_prc = support_price(supp_dict)

        inter_lst = [stock, bb_bar_indication, ema_crs, ltp_crs, RSI_ma_cross,  rnd_RSI, rnd_w_RSI, rnd_LTP,
                                 ltp_chng_percentage, vol_str, str(bb_bar_l), str(bb_bar_h), rnd_w_bb_l, rnd_w_bb_h, cur_CPR, prev_CPR, btst, pre_high_low, imp_prc]

        if ("Buy" in btst) :
            row_btst = row_btst + inter_lst
            print(stock.split(".")[0], " -> ", "BTST-", btst, " - D_RSI:", rnd_RSI, "; W_RSI:", rnd_w_RSI)
        elif ("5p up 20p" in ema_crs or "5p up 10p" in ema_crs) :
            row_ema = row_ema + inter_lst
            print(stock.split(".")[0], " -> ", "EMA Cross:", ema_crs, " - D_RSI:", rnd_RSI, "; W_RSI:", rnd_w_RSI)
        elif ("2LTP down" in bb_bar_indication) or ("3LTP down" in bb_bar_indication):
            row_list_prio1 = row_list_prio1 + inter_lst
            print(".", end="")
        elif ("5p up 200p" in ema_crs or RSI_ma_cross=="2RSI up MA" or RSI_ma_cross=="3RSI up MA" or RSI_ma_cross=="4RSI up MA") :
            row_list_prio2 = row_list_prio2 + inter_lst
            print(".", end="")
        elif ("Sell" in btst):
            row_sell = row_sell + inter_lst
            print(".", end="")
        else:
            row_list = row_list + inter_lst
            print(".", end="")

        del inter_lst
        #print("Len:", len(stock_lst), "lst6", stock_lst[6], "lst7", stock_lst[7], "lst8", stock_lst[8], "lst9", stock_lst[9])

    row_list = row_btst + row_ema + row_list_prio1 + row_list_prio2 + row_sell + row_list
    create_HighROE_html(row_list, filename)

    del row_btst
    del row_ema
    del row_list_prio1
    del row_list_prio2
    del row_list
    del data_1d
    del data_w
    del l_hist_data_df
    del weeklychart_df
    del l_hist_data_df_numpy
    del weeklychart_df_numpy
    del supp_dict

stocks_in_lower_price()

