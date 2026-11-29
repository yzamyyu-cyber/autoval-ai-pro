#!/usr/bin/env python3
"""Holdout V2 — deterministic baseline re-evaluation (no LLM calls).

Re-runs the current deterministic extraction (Method A) + forecast-history retrieval on the
original five holdout companies and a development-informed regression/convenience dataset, to measure the improved
deterministic baseline. Records extraction/debt/forecast status and key metrics.

Usage:
    SEC_USER_AGENT="App contact@example.com" .venv/bin/python evidence/holdout_v2.py
"""
from __future__ import annotations
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from autoval.sec import get_sec_financials
from autoval.forecast_data import retrieve_history

ORIGINAL = ("PFE", "INTC", "DE", "PEP", "CSCO")
REGRESSION = ("MMM", "BA", "GE", "HON", "LMT")
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "holdout_results_v2.csv")


def method_a(ticker, ua):
    try:
        ext = get_sec_financials(ticker, ua)
        return {"status": "ok" if ext.get("debt_available") else "debt_blocked",
                "net_debt": ext.get("net_debt"), "total_debt": ext.get("total_debt"),
                "shares": ext.get("shares"), "balance_sheet_asof": ext.get("balance_sheet_asof"),
                "extraction": ext}
    except Exception as exc:
        return {"status": f"failed: {type(exc).__name__}", "extraction": None}


def forecast(ticker, ua):
    try:
        h = retrieve_history(ticker, ua)
        return f"ok ({len(h['fiscal_years'])}y)"
    except Exception as exc:
        return f"fail ({type(exc).__name__})"


def main():
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua or "@" not in ua:
        print("Set SEC_USER_AGENT")
        return 1
    rows = []
    for dataset, tickers in (("original", ORIGINAL), ("regression_convenience", REGRESSION)):
        for t in tickers:
            a = method_a(t, ua)
            row = {
                "dataset": dataset, "ticker": t, "extraction": a["status"],
                "debt_available": (a.get("extraction") or {}).get("debt_available"),
                "net_debt": a.get("net_debt"), "total_debt": a.get("total_debt"),
                "shares": a.get("shares"), "balance_sheet_asof": a.get("balance_sheet_asof"),
                "forecast_history": None,
            }
            if a.get("extraction") is not None:
                row["forecast_history"] = forecast(t, ua)
            rows.append(row)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['dataset']:9} {r['ticker']:5} extraction={r['extraction']:22} "
              f"debt_avail={r['debt_available']} forecast={r['forecast_history']}")
    print(f"\nwrote {CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
