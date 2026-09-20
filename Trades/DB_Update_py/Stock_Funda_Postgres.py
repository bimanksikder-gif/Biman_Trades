# Update table stock_fundamentals with stcok's fundamentals from yfinance ticker
# Do run on weekly

import datetime
import time
import psycopg2
import yfinance as yf
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import sys

sys.path.append("d:\\Trade\\Algo-Trade\\Django-app\\trade_venv1\\Biman_Trades\\Trades\\py-codes")
import config

import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

# class Initial:
#     today = datetime.datetime.now()
#     start_day = today - timedelta(days=31)
#     start_str = start_day.strftime("%Y-%m-%d")
#     end_str =  datetime.datetime.now().strftime("%Y-%m-%d")

#     client_code = config.Biman.DHAN_CLIENT_ID
#     #token_id = 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzYxMTE2NDIzLCJpYXQiOjE3NjEwMzAwMjMsInRva2VuQ29uc3VtZXJUeXBlIjoiU0VMRiIsIndlYmhvb2tVcmwiOiIiLCJkaGFuQ2xpZW50SWQiOiIxMTAxMTg1Nzk1In0.SPgvvhMXWjvpSFA-rKj26TKOdVNI2WmNo4IdDFIZ0PW6WWl0g2ypmNpd3HK6p7paZ6KCMM9R3c_VUfpwEqpJdw'
#     token_id = config.Biman.DHAN_ACCESS_TOKEN
#     try:
#         # connection_object = dhanhq.dhanhq(client_code, token_id)  # till dhanhq==2.0.2
#         dhan_context = DhanContext(client_code, token_id)
#         con_obj = dhanhq.dhanhq(dhan_context)
#     except Exception as e:
#         print("Morning Trade # conn_object #", e)

# stock_list = list(set(today_pre_open + active_stocks + biman_kite + biman_dhan + monisha_dhan + monisha_kite))
# stock_list = today_pre_open # + active_stocks + biman_kite + biman_dhan + yf_NIFTY_250))



def get_fiidii(symbol:str):
    fiidii_dict = {}
    fiidii_data = nsy.nse_fiidii(symbol.split('.')[0])
    print("FIIDII Data : ", fiidii_data)
    time.sleep(.8)
    #print("FIIDII Data : ", fiidii_data[1])
    #print("DII Data : ", fiidii_data[0]['netValue'])
    #print("FII Data : ", fiidii_data[1]['netValue'])


def get_funda(stock_symbol:str, dhan_sec_id:str, nse_index:str, nifty_group:str):
    symbol_str = stock_symbol + ".NS" if not stock_symbol.endswith(".NS") else stock_symbol
    funda_dict = {}
    # yf.Ticker(stock_symbol).info -> gives preopen market changes if it is executed before 9:15 AM

     # Get fundamentals from yfinance
     # Ex-Dividend Date, Sector, Market Cap, Average Volume 10 Days, 50 Day Average, 200 Day Average
     # PE Ratio, PB Ratio, Dividend Yield, 52 Week High, 52 Week Low
     # 'exDividendDate', 'sector', 'marketCap', 'averageVolume10days', 'fiftyDayAverage',
     # 'twoHundredDayAverage', 'trailingPE', 'priceToBook', 'dividendYield', 'fiftyTwoWeekHigh', 'fiftyTwoWeekLow'
    try:
        funda = yf.Ticker(symbol_str)
        #print(funda.info)
        info = funda.info
        # print(info)
        # exit()
        xdivdate = info.get('exDividendDate', '-') # if info.get('exDividendDate', '-') != '-' else '-'
        xdiv_ist = datetime.datetime.fromtimestamp(xdivdate).strftime('%Y-%m-%d') if xdivdate != '-' else '-'
        #xdivdate = info.get('exDividendDate', '-') # if info.get('exDividendDate', '-') != '-' else '-'
        lastdivdate = info.get('lastDividendDate', '-') # if info.get('exDividendDate', '-') != '-' else '-'
        lastdiv_ist = datetime.datetime.fromtimestamp(lastdivdate).strftime('%Y-%m-%d') if lastdivdate != '-' else '-'

        earning_time = info.get('earningsCallTimestampEnd', '-') # if info.get('exDividendDate', '-') != '-' else '-'
        earning_time_ist = datetime.datetime.fromtimestamp(earning_time).strftime('%Y-%m-%d') if earning_time != '-' else '-'


        funda_dict.update({"symbol":stock_symbol})
        funda_dict.update({"dhan_sec_id":dhan_sec_id})
        funda_dict.update({"nse_index":nse_index})
        funda_dict.update({"nifty_group":nifty_group})
        funda_dict.update({"Industry":info.get('industry', '-')})
        funda_dict.update({"Sector":info.get('sector', '-')})
        funda_dict.update({"Previous_Close":info.get('regularMarketPreviousClose', 0)})
        funda_dict.update({"Current_Price":info.get('currentPrice', 0)})   # same as 'regularMarketPrice'
        funda_dict.update({"Last_Div_Date":str(lastdiv_ist)})
        funda_dict.update({"Last_Div_Value":info.get('lastDividendValue', 0)})
        funda_dict.update({"ExDivDate":str(xdiv_ist)})
        funda_dict.update({"Dividend_Rate":info.get('dividendRate', 0)})
        funda_dict.update({"Dividend_Yield":info.get('dividendYield', 0)})
        funda_dict.update({"Payout_Ratio":info.get('payoutRatio', 0)})
        funda_dict.update({"Trail_Annual_Div_Rate":info.get('trailingAnnualDividendRate', 0)})
        funda_dict.update({"Trail_Annual_Div_Yield":info.get('trailingAnnualDividendYield', 0)})
        funda_dict.update({"Five_Year_Avg_Div_Yield":info.get('fiveYearAvgDividendYield', 0)})
        beta_value = str(info.get('beta', 0))
        if isinstance(beta_value,(str)):
            beta_value = 0
        funda_dict.update({"Beta":beta_value})
        funda_dict.update({"Bid_Price":info.get('bid', 0)})
        funda_dict.update({"Bid_Size":info.get('bidSize', 0)})
        funda_dict.update({"Ask_Price":info.get('ask', 0)}) 
        funda_dict.update({"Ask_Size":info.get('askSize', 0)})
        trail_pe = info.get('trailingPE', 0)
        if isinstance(trail_pe,(str)):     # some values are appearing as 'Infinity'; INDOWIND.NS : Trail PE= Infinity
            trail_pe = 0      
        funda_dict.update({"PE_Trailing":trail_pe})
        funda_dict.update({"PE_Forward":info.get('forwardPE', 0)})
        funda_dict.update({"Volume":info.get('volume', 0)})
        funda_dict.update({"Regular_Market_Vol":info.get('regularMarketVolume', 0)})
        funda_dict.update({"Avg_Daily_Vol_10d":info.get('averageVolume10days', 0)})
        funda_dict.update({"Avg_Daily_Vol_3m":info.get('averageDailyVolume3Month', 0)})
        funda_dict.update({"Market_Cap":info.get('marketCap', 0)})
        funda_dict.update({"Non_Dilute_Market_Cap":info.get('nonDilutedMarketCap', 0)})
        funda_dict.update({"FiftyTwo_Week_High":info.get('fiftyTwoWeekHigh', 0)})
        funda_dict.update({"FiftyTwo_Week_High_Change":info.get('fiftyTwoWeekHighChange', 0)})
        funda_dict.update({"FiftyTwo_Week_High_Change_Percentage":info.get('fiftyTwoWeekHighChangePercent', 0)})
        funda_dict.update({"FiftyTwo_Week_Low":info.get('fiftyTwoWeekLow', 0)})
        funda_dict.update({"FiftyTwo_Week_Low_Change":info.get('fiftyTwoWeekLowChange', 0)})
        funda_dict.update({"FiftyTwo_Week_Low_Change_Percentage":info.get('fiftyTwoWeekLowChangePercent', 0)})
        funda_dict.update({"FiftyTwo_Week_Change":info.get('52WeekChange', 0)})
        funda_dict.update({"FiftyTwo_Week_Change_Percentage":info.get('fiftyTwoWeekChangePercent', 0)})
        funda_dict.update({"Fifty_D_Avg":info.get('fiftyDayAverage', 0)})
        funda_dict.update({"Fifty_D_Avg_Change":info.get('fiftyDayAverageChange', 0)})
        funda_dict.update({"Fifty_D_Avg_Change_Percentage":info.get('fiftyDayAverageChangePercent', 0)})
        funda_dict.update({"TwoHundred_D_Avg":info.get('twoHundredDayAverage', 0)})
        funda_dict.update({"TwoHundred_D_Avg_Change":info.get('twoHundredDayAverageChange', 0)})
        funda_dict.update({"TwoHundred_D_Avg_Change_Percentage":info.get('twoHundredDayAverageChangePercent', 0)})
        price_to_sale_trail_12m = info.get('priceToSalesTrailing12Months', 0)
        if isinstance(price_to_sale_trail_12m,(str)):     # some values are appearing as 'Infinity'; GVKPIL.NS : 'priceToSalesTrailing12Months': 'Infinity'
            price_to_sale_trail_12m = 0
        funda_dict.update({"Price_to_Sale_Trail_12m":info.get('priceToSalesTrailing12Months', 0)})
        funda_dict.update({"Enterprise_Value":info.get('enterpriseValue', 0)})
        funda_dict.update({"Profit_Margin":info.get('profitMargins', 0)})
        funda_dict.update({"Float_Shares":info.get('floatShares', 0)})
        funda_dict.update({"Shares_Outstanding":info.get('sharesOutstanding', 0)})
        funda_dict.update({"Implied_Shares_Outstanding":info.get('impliedSharesOutstanding', 0)})
        funda_dict.update({"Promoter_Holding":info.get('heldPercentInsiders', 0)})
        funda_dict.update({"Institution_Holding":info.get('heldPercentInstitutions', 0)})
        funda_dict.update({"Book_Value":info.get('bookValue', 0)})
        funda_dict.update({"Price_To_Book":info.get('priceToBook', 0)})
        funda_dict.update({"Net_Income_To_Common":info.get('netIncomeToCommon', 0)})
        funda_dict.update({"EPS_Trailing":info.get('trailingEps', 0)})
        funda_dict.update({"EPS_CurrentYear":info.get('epsCurrentYear', 0)})
        funda_dict.update({"EPS_Forward":info.get('forwardEps', 0)})
        funda_dict.update({"PEG_Ratio":info.get('pegRatio', 0)})
        funda_dict.update({"Enterprise_To_Revenue":info.get('enterpriseToRevenue', 0)})
        funda_dict.update({"Enterprise_To_Ebitda":info.get('enterpriseToEbitda', 0)})
        funda_dict.update({"SandP_52Week_Change":info.get('SandP52WeekChange', 0)})
        funda_dict.update({"Target_High_Price":info.get('targetHighPrice', 0)})
        funda_dict.update({"Target_Low_Price":info.get('targetLowPrice', 0)})
        funda_dict.update({"Target_Mean_Price":info.get('targetMeanPrice', 0)})
        funda_dict.update({"Target_Median_Price":info.get('targetMedianPrice', 0)})
        funda_dict.update({"Recommendation_Mean":info.get('recommendationMean', 0)})
        funda_dict.update({"Total_Cash":info.get('totalCash', 0)})
        funda_dict.update({"Total_Cash_Per_Share":info.get('totalCashPerShare', 0)})
        funda_dict.update({"EBITDA":info.get('ebitda', 0)})
        funda_dict.update({"Total_Debt":info.get('totalDebt', 0)})
        funda_dict.update({"Quick_Ratio":info.get('quickRatio', 0)})
        funda_dict.update({"Current_Ratio":info.get('currentRatio', 0)})
        funda_dict.update({"Total_Revenue":info.get('totalRevenue', 0)})
        funda_dict.update({"Debt_To_Equity":info.get('debtToEquity', 0)})
        funda_dict.update({"Return_On_Equity":info.get('returnOnEquity', 0)})
        funda_dict.update({"Gross_Profits":info.get('grossProfits', 0)})
        funda_dict.update({"Free_CashFlow":info.get('freeCashflow', 0)})
        funda_dict.update({"Operation_CashFlow":info.get('operatingCashflow', 0)})
        funda_dict.update({"Revenue_Growth":info.get('revenueGrowth', 0)})
        funda_dict.update({"Gross_Margins":info.get('grossMargins', 0)})
        funda_dict.update({"EBITDA_Margins":info.get('ebitdaMargins', 0)})
        funda_dict.update({"Operating_Margins":info.get('operatingMargins', 0)})
        funda_dict.update({"Earnings_Call_Time":earning_time_ist})
        funda_dict.update({"Price_EPS_CurrentYear":info.get('priceEpsCurrentYear', 0)})
        funda_dict.update({"Updated_At":datetime.datetime.now()})

    except Exception as e:
        print(f"Error fetching fundamentals for {stock_symbol}: {e}")
    # print(f"Fundamentals for {stock_symbol}: {funda_dict}")
    # print(funda_dict.keys())
    # exit()
    # print(symbol_str, ": Trail PE=", funda_dict['PE_Trailing'])
    return funda_dict
# end of
# get_funda("SBIN", "nifty500", "Nifty 500")


DB_CONFIG = config.DB_CONFIG
def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def get_symbols():
    query = """
        SELECT
            sl.symbol,
            sl.dhan_sec_id,
            sl.nse_index,
            sl.tag1
        FROM symbols_extended sl
        WHERE sl.instrument = 'EQUITY' -- AND TAG1='NIFTY50'
        ORDER BY sl.symbol
    """

    query1 = """
        SELECT
            dh.sem_trading_symbol as symbol,
            dh.sem_smst_security_id as dhan_sec_id,
            '-' as nse_index,
            '-' as tag1
        FROM DHAN_ID dh
        WHERE dh.sem_instrument_name = 'EQUITY'
        ORDER BY dh.sem_trading_symbol
    """

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query1)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()


# ==========================================================
# UPSERT
# ==========================================================

def upsert_stock_fundamentals(rows):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO stock_fundamentals(
        symbol,
        dhan_sec_id,
        nse_index,
        nifty_group,
        industry,
        sector,
        previous_close,
        current_price,
        last_div_date,
        last_div_value,
        ex_div_date,
        dividend_rate,
        dividend_yield,
        payout_ratio,
        trail_annual_div_rate,
        trail_annual_div_yield,
        five_year_avg_div_yield,
        beta,
        bid_price,
        bid_size,
        ask_price,
        ask_size,
        pe_trailing,
        pe_forward,
        volume,
        regular_market_vol,
        avg_daily_vol_10d,
        avg_daily_vol_3m,
        market_cap,
        non_dilute_market_cap,
        fiftytwo_week_high,
        fiftytwo_week_high_change,
        fiftytwo_week_high_change_percentage,
        fiftytwo_week_low,
        fiftytwo_week_low_change,
        fiftytwo_week_low_change_percentage,
        fiftytwo_week_change,
        fiftytwo_week_change_percentage,
        fifty_d_avg,
        fifty_d_avg_change,
        fifty_d_avg_change_percentage,
        twohundred_d_avg,
        twohundred_d_avg_change,
        twohundred_d_avg_change_percentage,
        price_to_sale_trail_12m,
        enterprise_value,
        profit_margin,
        float_shares,
        shares_outstanding,
        implied_shares_outstanding,
        promoter_holding,
        institution_holding,
        book_value,
        price_to_book,
        net_income_to_common,
        eps_trailing,
        eps_current_year,
        eps_forward,
        peg_ratio,
        enterprise_to_revenue,
        enterprise_to_ebitda,
        sandp_52week_change,
        target_high_price,
        target_low_price,
        target_mean_price,
        target_median_price,
        recommendation_mean,
        total_cash,
        total_cash_per_share,
        ebitda,
        total_debt,
        quick_ratio,
        current_ratio,
        total_revenue,
        debt_to_equity,
        return_on_equity,
        gross_profits,
        free_cashflow,
        operation_cashflow,
        revenue_growth,
        gross_margins,
        ebitda_margins,
        operating_margins,
        earnings_call_time,
        price_eps_current_year,
        updated_at
    )
    VALUES %s
    ON CONFLICT(symbol)
    DO UPDATE SET
        symbol=EXCLUDED.symbol,
        dhan_sec_id=EXCLUDED.dhan_sec_id,
        nse_index=EXCLUDED.nse_index,
        nifty_group=EXCLUDED.nifty_group,
        industry=EXCLUDED.industry,
        sector=EXCLUDED.sector,
        previous_close=EXCLUDED.previous_close,
        current_price=EXCLUDED.current_price,
        last_div_date=EXCLUDED.last_div_date,
        last_div_value=EXCLUDED.last_div_value,
        ex_div_date=EXCLUDED.ex_div_date,
        dividend_rate=EXCLUDED.dividend_rate,
        dividend_yield=EXCLUDED.dividend_yield,
        payout_ratio=EXCLUDED.payout_ratio,
        trail_annual_div_rate=EXCLUDED.trail_annual_div_rate,
        trail_annual_div_yield=EXCLUDED.trail_annual_div_yield,
        five_year_avg_div_yield=EXCLUDED.five_year_avg_div_yield,
        beta=EXCLUDED.beta,
        bid_price=EXCLUDED.bid_price,
        bid_size=EXCLUDED.bid_size,
        ask_price=EXCLUDED.ask_price,
        ask_size=EXCLUDED.ask_size,
        pe_trailing=EXCLUDED.pe_trailing,
        pe_forward=EXCLUDED.pe_forward,
        volume=EXCLUDED.volume,
        regular_market_vol=EXCLUDED.regular_market_vol,
        avg_daily_vol_10d=EXCLUDED.avg_daily_vol_10d,
        avg_daily_vol_3m=EXCLUDED.avg_daily_vol_3m,
        market_cap=EXCLUDED.market_cap,
        non_dilute_market_cap=EXCLUDED.non_dilute_market_cap,
        fiftytwo_week_high=EXCLUDED.fiftytwo_week_high,
        fiftytwo_week_high_change=EXCLUDED.fiftytwo_week_high_change,
        fiftytwo_week_high_change_percentage=EXCLUDED.fiftytwo_week_high_change_percentage,
        fiftytwo_week_low=EXCLUDED.fiftytwo_week_low,
        fiftytwo_week_low_change=EXCLUDED.fiftytwo_week_low_change,
        fiftytwo_week_low_change_percentage=EXCLUDED.fiftytwo_week_low_change_percentage,
        fiftytwo_week_change=EXCLUDED.fiftytwo_week_change,
        fiftytwo_week_change_percentage=EXCLUDED.fiftytwo_week_change_percentage,
        fifty_d_avg=EXCLUDED.fifty_d_avg,
        fifty_d_avg_change=EXCLUDED.fifty_d_avg_change,
        fifty_d_avg_change_percentage=EXCLUDED.fifty_d_avg_change_percentage,
        twohundred_d_avg=EXCLUDED.twohundred_d_avg,
        twohundred_d_avg_change=EXCLUDED.twohundred_d_avg_change,
        twohundred_d_avg_change_percentage=EXCLUDED.twohundred_d_avg_change_percentage,
        price_to_sale_trail_12m=EXCLUDED.price_to_sale_trail_12m,
        enterprise_value=EXCLUDED.enterprise_value,
        profit_margin=EXCLUDED.profit_margin,
        float_shares=EXCLUDED.float_shares,
        shares_outstanding=EXCLUDED.shares_outstanding,
        implied_shares_outstanding=EXCLUDED.implied_shares_outstanding,
        promoter_holding=EXCLUDED.promoter_holding,
        institution_holding=EXCLUDED.institution_holding,
        book_value=EXCLUDED.book_value,
        price_to_book=EXCLUDED.price_to_book,
        net_income_to_common=EXCLUDED.net_income_to_common,
        eps_trailing=EXCLUDED.eps_trailing,
        eps_current_year=EXCLUDED.eps_current_year,
        eps_forward=EXCLUDED.eps_forward,
        peg_ratio=EXCLUDED.peg_ratio,
        enterprise_to_revenue=EXCLUDED.enterprise_to_revenue,
        enterprise_to_ebitda=EXCLUDED.enterprise_to_ebitda,
        sandp_52week_change=EXCLUDED.sandp_52week_change,
        target_high_price=EXCLUDED.target_high_price,
        target_low_price=EXCLUDED.target_low_price,
        target_mean_price=EXCLUDED.target_mean_price,
        target_median_price=EXCLUDED.target_median_price,
        recommendation_mean=EXCLUDED.recommendation_mean,
        total_cash=EXCLUDED.total_cash,
        total_cash_per_share=EXCLUDED.total_cash_per_share,
        ebitda=EXCLUDED.ebitda,
        total_debt=EXCLUDED.total_debt,
        quick_ratio=EXCLUDED.quick_ratio,
        current_ratio=EXCLUDED.current_ratio,
        total_revenue=EXCLUDED.total_revenue,
        debt_to_equity=EXCLUDED.debt_to_equity,
        return_on_equity=EXCLUDED.return_on_equity,
        gross_profits=EXCLUDED.gross_profits,
        free_cashflow=EXCLUDED.free_cashflow,
        operation_cashflow=EXCLUDED.operation_cashflow,
        revenue_growth=EXCLUDED.revenue_growth,
        gross_margins=EXCLUDED.gross_margins,
        ebitda_margins=EXCLUDED.ebitda_margins,
        operating_margins=EXCLUDED.operating_margins,
        earnings_call_time=EXCLUDED.earnings_call_time,
        price_eps_current_year=EXCLUDED.price_eps_current_year,
        updated_at=EXCLUDED.updated_at
    """

    # values = [
    #     tuple(list(r.values()) + [datetime.datetime.now()])
    #     for r in rows
    # ]

    # values = [tuple(r) for r in rows]
    # print(rows)
    # exit()

    execute_values(cur, sql, rows)

    conn.commit()
    cur.close()
    conn.close()

# End of upsert_stock_fundamentals(rows)


def upsert_postgres_data():
    df = get_symbols()
    rows = []

    for _, row in df.iterrows():
        symbol = row.get("symbol")
        dhan_sec_id = row.get("dhan_sec_id")
        nse_index = row.get("nse_index")
        nifty_group = row.get("tag1")
        # rows.append(get_funda(symbol, nse_index, nifty_group))
        row = get_funda(symbol, dhan_sec_id, nse_index, nifty_group)
        print("Processing : ", symbol)
        # print(row)
        # exit()
        try :
            upsert_stock_fundamentals([tuple(row.values())])
        except Exception as e:
            print(f"Error occurred while processing {symbol}: {e}")
            print(row)
            print("================================")
        # rows.append(tuple(row.values()))
    # upsert_stock_fundamentals(rows)
    
    # upsert_stock_fundamentals(rows)


upsert_postgres_data()
# print(get_symbols().head())
