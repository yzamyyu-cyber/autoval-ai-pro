#!/usr/bin/env python3
"""Genuinely-unseen dataset evaluation (deterministic baseline only; no LLM).

Freezes a dataset of companies that have NEVER been used in development (source, evidence,
fixtures or prior cases): MRK, ABBV, CVX, TMO, VZ. Runs the current deterministic extraction +
forecast retrieval and records status. This is the leak-free holdout; the AI-assisted
comparison is estimated separately and requires authorization.

Usage:
    SEC_USER_AGENT="App contact@example.com" .venv/bin/python evidence/unseen_eval.py
"""
from __future__ import annotations
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from autoval.sec import get_sec_financials
from autoval.forecast_data import retrieve_history

UNSEEN = ("MRK", "ABBV", "CVX", "TMO", "VZ")
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unseen_results.csv")


def main():
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua or "@" not in ua:
        print("Set SEC_USER_AGENT")
        return 1
    rows = []
    for t in UNSEEN:
        row = {"ticker": t, "extraction": None, "debt_available": None,
               "net_debt": None, "total_debt": None, "forecast_history": None,
               "notes": None}
        try:
            ext = get_sec_financials(t, ua)
            row["extraction"] = "ok" if ext.get("debt_available") else "debt_blocked"
            row["debt_available"] = ext.get("debt_available")
            row["net_debt"] = ext.get("net_debt")
            row["total_debt"] = ext.get("total_debt")
            row["notes"] = "; ".join((ext.get("source") or {}).get("disclosure_warnings") or [])[:200]
        except Exception as exc:
            row["extraction"] = f"failed: {type(exc).__name__}"
        if row["extraction"] == "ok" or row["extraction"] == "debt_blocked":
            try:
                h = retrieve_history(t, ua)
                row["forecast_history"] = f"ok ({len(h['fiscal_years'])}y)"
            except Exception as exc:
                row["forecast_history"] = f"fail ({type(exc).__name__})"
        rows.append(row)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['ticker']:5} extraction={r['extraction']:20} debt_avail={r['debt_available']} "
              f"forecast={r['forecast_history']}")
    print(f"\nwrote {CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
