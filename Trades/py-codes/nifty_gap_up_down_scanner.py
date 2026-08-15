import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import dhanhq
from dhanhq import DhanContext

# Make sure config.py is importable from this folder
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import config

CLIENT_ID = config.Biman.DHAN_CLIENT_ID
ACCESS_TOKEN = config.Biman.DHAN_ACCESS_TOKEN

# NIFTY underlying security details
# You can change these if your Dhan account uses a different security id.
UNDERLYING_SECURITY_ID = 13  #1333
UNDERLYING_EXCHANGE_SEGMENT = "NSE_FNO"

# Optional: use a specific expiry; if empty, the script will try the nearest expiry.
EXPIRY = None

# Gap threshold in points for the underlying index
GAP_THRESHOLD = 100

# Greeks scoring weights (simple heuristic)
WEIGHTS = {
    "delta": 0.60,
    "gamma": 0.10,
    "vega": 0.10,
    "theta": 0.10,
    "rho": 0.10,
}


class DhanOptionScanner:
    def __init__(self):
        self.dhan_context = DhanContext(CLIENT_ID, ACCESS_TOKEN)
        self.client = dhanhq.dhanhq(self.dhan_context)

    def get_expiry_list(self):
        try:
            result = self.client.expiry_list(UNDERLYING_SECURITY_ID, UNDERLYING_EXCHANGE_SEGMENT)
            if isinstance(result, dict):
                payload = result.get("data") or result.get("ExpiryList") or result.get("expiryList") or []
                if isinstance(payload, list):
                    return [str(x) for x in payload]
                if isinstance(payload, dict):
                    return [str(v) for v in payload.values()]
            return []
        except Exception as exc:
            print(f"Expiry list error: {exc}")
            return []

    def get_option_chain(self, expiry):
        try:
            result = self.client.option_chain(UNDERLYING_SECURITY_ID, UNDERLYING_EXCHANGE_SEGMENT, expiry)
            if isinstance(result, dict):
                # Some Dhan responses wrap data under "data" or "Data"
                for key in ("data", "Data", "optionChain", "OptionChain"):
                    if isinstance(result.get(key), dict):
                        return result[key]
                return result
            return {}
        except Exception as exc:
            print(f"Option chain error for {expiry}: {exc}")
            return {}

    def normalize_option_rows(self, raw_data):
        rows = []
        if not isinstance(raw_data, dict):
            return rows

        # Dhan may return a list under one of these keys.
        for key in ("records", "data", "Data", "optionChain", "OptionChain"):
            if isinstance(raw_data.get(key), list):
                raw_items = raw_data[key]
                break
            if isinstance(raw_data.get(key), dict):
                raw_items = [raw_data[key]]
                break
        else:
            raw_items = []

        for item in raw_items:
            if not isinstance(item, dict):
                continue
            rows.append(item)
        return rows

    def score_option(self, opt):
        # Extract Greeks if present and convert to float
        def safe_float(val):
            try:
                return float(val)
            except (TypeError, ValueError):
                return None

        delta = safe_float(opt.get("delta") or opt.get("Delta"))
        gamma = safe_float(opt.get("gamma") or opt.get("Gamma"))
        vega = safe_float(opt.get("vega") or opt.get("Vega"))
        theta = safe_float(opt.get("theta") or opt.get("Theta"))
        rho = safe_float(opt.get("rho") or opt.get("Rho"))

        score = 0.0
        if delta is not None:
            score += abs(delta) * WEIGHTS["delta"]
        if gamma is not None:
            score += abs(gamma) * WEIGHTS["gamma"]
        if vega is not None:
            score += abs(vega) * WEIGHTS["vega"]
        if theta is not None:
            score += abs(theta) * WEIGHTS["theta"]
        if rho is not None:
            score += abs(rho) * WEIGHTS["rho"]
        return score

    def rank_options(self, raw_data):
        rows = self.normalize_option_rows(raw_data)
        scored = []
        for opt in rows:
            try:
                strike = opt.get("strike") or opt.get("Strike") or opt.get("strikePrice") or opt.get("StrikePrice")
                option_type = opt.get("optionType") or opt.get("OptionType") or opt.get("instrumentType") or opt.get("InstrumentType")
                ltp = opt.get("ltp") or opt.get("LTP") or opt.get("lastTradedPrice") or opt.get("LastTradedPrice")
                oi = opt.get("oi") or opt.get("OI") or opt.get("openInterest") or opt.get("OpenInterest")
                volume = opt.get("volume") or opt.get("Volume")
                score = self.score_option(opt)
                if strike is None:
                    continue
                scored.append({
                    "strike": strike,
                    "option_type": option_type,
                    "ltp": ltp,
                    "oi": oi,
                    "volume": volume,
                    "score": score,
                    "greeks": opt,
                })
            except Exception:
                continue

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored


def find_gap_candidates(rows, gap_threshold=100):
    """Very simple heuristic: rank options with highest Greeks / OI and flag likely gap zones."""
    if not rows:
        return []

    ranked = []
    for row in rows:
        try:
            strike = float(row["strike"])
        except Exception:
            continue
        ranked.append((strike, row))

    ranked.sort(key=lambda x: x[0])
    candidates = []
    for strike, row in ranked:
        if row.get("oi") is None:
            continue
        candidates.append({
            "strike": strike,
            "option_type": row.get("option_type"),
            "ltp": row.get("ltp"),
            "oi": row.get("oi"),
            "volume": row.get("volume"),
            "score": row.get("score"),
            "greeks": row.get("greeks"),
        })

    # Keep the top 10 by score and around ATM-ish strikes, then print them.
    candidates = sorted(candidates, key=lambda x: x["score"], reverse=True)[:10]
    return candidates


def main():
    scanner = DhanOptionScanner()

    expiries = scanner.get_expiry_list()
    if not expiries:
        print("No expiries found. Check your Dhan credentials or security id.")
        return

    chosen_expiry = EXPIRY or expiries[0]
    print(f"Using expiry: {chosen_expiry}")

    raw_chain = scanner.get_option_chain(chosen_expiry)
    ranked = scanner.rank_options(raw_chain)
    candidates = find_gap_candidates(ranked, GAP_THRESHOLD)

    print("\nTop option candidates for gap-up/down bias:")
    for item in candidates:
        print("-" * 80)
        print(f"Strike: {item['strike']} | Type: {item['option_type']} | LTP: {item['ltp']} | OI: {item['oi']} | Volume: {item['volume']} | Score: {item['score']:.2f}")
        greeks = item.get("greeks", {})
        for key in ("delta", "gamma", "vega", "theta", "rho", "iv", "impliedVolatility"):
            if key in greeks:
                print(f"  {key}: {greeks[key]}")

    print("\nHeuristic: If you see strong OI + high Greeks around ATM strikes, it often points to a large next-day gap move.")


if __name__ == "__main__":
    main()
