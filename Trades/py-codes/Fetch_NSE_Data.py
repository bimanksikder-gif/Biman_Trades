"""Fetch NSE volume-gainers and top gainers/losers data as JSON."""

import json
import pandas as pd
import requests


VOLUME_GAINERS_PAGE_URL = "https://www.nseindia.com/market-data/volume-gainers-spurts"
VOLUME_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-volume-gainers?index=SECURITIES_IN_FO"
)
TOP_GAINERS_LOSERS_PAGE_URL = "https://www.nseindia.com/market-data/top-gainers-losers"
TOP_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-variations?index=gainers"
)
TOP_LOSERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-variations?index=loosers"   # not losers
)

INDEX_PERFORMANCE_PAGE_URL = "https://www.nseindia.com/market-data/live-market-indices"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch_json(page_url: str, api_url: str) -> dict:
    """Request an NSE API after visiting the associated webpage for cookies."""
    with requests.Session() as session:
        session.headers.update(HEADERS)
        session.headers["Referer"] = page_url
        session.get(page_url, timeout=15)
        response = session.get(api_url, timeout=15)
        response.raise_for_status()
        return response.json()


def get_volume_gainers() -> dict:
    """Get volume-gainers data from NSE."""
    return fetch_json(VOLUME_GAINERS_PAGE_URL, VOLUME_GAINERS_API_URL)

# Gainers or Losers index - 'NIFTY', 'BANKNIFTY', 'NIFTYNEXT50', 'SecGtr20', 'SecLwr20', 'FOSec', 'allSec'
def get_top_gainers():
    """Get top gainers data from NSE."""
    data = fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_GAINERS_API_URL)
    categories=['NIFTY', 'BANKNIFTY','NIFTYNEXT50','FOSec']   # 'SecGtr20','SecLwr20', ,'allSec'

    df=pd.concat([pd.DataFrame(data[cat]['data']) for cat in categories if cat in data])  # ['symbol','ltp']
    df.drop_duplicates(subset=['symbol'], keep='last', inplace=True)
    df_sorted=df.sort_values('symbol').reset_index(drop=True)
    # print(df_sorted.to_string(index=False))
   
    return df_sorted

def get_top_losers():
    """Get top losers data from NSE."""
    data = fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_LOSERS_API_URL)
    categories=['NIFTY', 'BANKNIFTY','NIFTYNEXT50','FOSec']   # 'SecGtr20','SecLwr20', ,'allSec'

    df=pd.concat([pd.DataFrame(data[cat]['data']) for cat in categories if cat in data])  # ['symbol','ltp']
    df.drop_duplicates(subset=['symbol'], keep='last', inplace=True)
    df_sorted=df.sort_values('symbol').reset_index(drop=True)
    # print(df_sorted.to_string(index=False))
   
    return df_sorted


def main():
    # data = {
    #     # "volume_gainers": get_volume_gainers(),
    #     # "top_gainers_losers": get_top_gainers_losers(),
    # }
    # gainers_df = pd.DataFrame(get_top_gainers())
    # losers_df = pd.DataFrame(get_top_losers())
    # print(json.dumps(data, indent=2))
    # print(gainers_df)
    # print(losers_df)
    volume_gainers_df = pd.DataFrame(get_volume_gainers())
    vol_sob = volume_gainers_df['data']
    print(vol_sob[0])
    # print(volume_gainers_df['data'].head())
    # print(volume_gainers_df.head())
    # print(volume_gainers_df.to_string(index=False))



if __name__ == "__main__":
    main()
