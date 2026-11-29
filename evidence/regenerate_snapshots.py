#!/usr/bin/env python3
"""Regenerate the AAPL/GOOGL/TSLA numerical-verification snapshots.

The original snapshots lived under /tmp and were cleaned. This regenerates them from live
SEC + market + WACC data and stores them PERSISTENTLY under evidence/snapshots/, marking
each as regenerated so original vs regenerated snapshots are distinguishable.

No LLM is used. Requires SEC_USER_AGENT and network access.

Usage:
    SEC_USER_AGENT="App contact@example.com" .venv/bin/python evidence/regenerate_snapshots.py
"""
from __future__ import annotations
import json
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from autoval.sec import get_sec_financials
from autoval.market import fetch_market
from autoval.wacc_data import build_company_wacc

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshots")
TICKERS = ("AAPL", "GOOGL", "TSLA")


def main():
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua or "@" not in ua:
        print("Set SEC_USER_AGENT")
        return 1
    os.makedirs(OUT_DIR, exist_ok=True)
    for ticker in TICKERS:
        try:
            stock = get_sec_financials(ticker, ua)
            # yfinance rate-limits rapid successive calls; retry with backoff.
            market = None
            for attempt in range(4):
                try:
                    market = fetch_market(ticker)
                    break
                except Exception:
                    time.sleep(6)
            if market is None:
                print(f"{ticker}: market fetch failed after retries")
                continue
            # build_company_wacc computes equity value = market price × point-in-time shares,
            # so inject the freshly retrieved market price before building WACC.
            stock["market_price"] = market["market_price"]
            stock["price_date"] = market["price_date"]
            wacc = build_company_wacc(ticker, stock, ua)
            snap = {
                "_meta": {
                    "regenerated": True,
                    "regenerated_utc": datetime.now(timezone.utc).isoformat(),
                    "note": ("Regenerated snapshot (original /tmp snapshot was lost). "
                             "Market price/WACC calibration are freshly retrieved."),
                },
                "analysis": {
                    "market_price": market["market_price"],
                    "price_date": market["price_date"],
                },
                "wacc": wacc,
            }
            path = os.path.join(OUT_DIR, f"{ticker}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(snap, f, indent=2, default=str)
            print(f"{ticker}: wrote {path} (wacc_avail={wacc.get('available')})")
        except Exception as exc:
            print(f"{ticker}: FAILED {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
