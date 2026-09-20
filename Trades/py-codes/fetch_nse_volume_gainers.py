"""Fetch NSE volume-gainers and top gainers/losers data as JSON."""

import json
import pandas as pd
import requests


VOLUME_GAINERS_PAGE_URL = "https://www.nseindia.com/market-data/volume-gainers-spurts"
VOLUME_GAINERS_API_URL = (
    "https://www.nseindia.com/api/live-analysis-volume-gainers?index=SECURITIES_IN_FO"
)
TOP_GAINERS_LOSERS_PAGE_URL = "https://www.nseindia.com/market-data/top-gainers-losers"
TOP_GAINERS_API_URL = "https://www.nseindia.com/api/live-analysis-variations?index=gainers"
TOP_LOSERS_API_URL = "https://www.nseindia.com/api/live-analysis-variations?index=loosers"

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
    json_response = fetch_json(VOLUME_GAINERS_PAGE_URL, VOLUME_GAINERS_API_URL)
    dict_data = json_response['data'] if json_response is not None else []
    df = pd.DataFrame(dict_data)
    return df


def get_top_gainers_losers() -> dict:
    """Get top gainers and losers data from NSE."""
    return {
        "gainers": fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_GAINERS_API_URL),
        # NSE's API parameter is spelled "loosers".
        "losers": fetch_json(TOP_GAINERS_LOSERS_PAGE_URL, TOP_LOSERS_API_URL),
    }


def main() -> None:
    # data = {
    #     "volume_gainers": get_volume_gainers(),
    #     "top_gainers_losers": get_top_gainers_losers(),
    # }
    # print(json.dumps(data, indent=2))

    vol_df = get_volume_gainers()
    print(vol_df)


main()
