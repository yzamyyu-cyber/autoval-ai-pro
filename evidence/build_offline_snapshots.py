#!/usr/bin/env python3
"""Build complete, self-contained offline verification snapshots for the 7 tickers.

Each snapshot captures the deterministic fixture's financial inputs, forecast drivers, WACC
inputs and the engine's reference analysis output, so `batch_verify.py` can recompute and
compare WITHOUT any live SEC/market/WACC retrieval. No network, no LLM.

Usage:
    .venv/bin/python evidence/build_offline_snapshots.py
"""
from __future__ import annotations
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests"))

from autoval.finance import analyze_driver_valuation
from autoval.wacc import compute_wacc

FIXTURE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests", "fixtures")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshots")
TICKERS = ("MSFT", "AMZN", "AAPL", "HD", "GOOGL", "TSLA", "NVDA")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for ticker in TICKERS:
        fx = json.load(open(os.path.join(FIXTURE_DIR, f"{ticker}.json")))
        stock = fx["stock"]
        history = fx["history"]
        wacc = fx["wacc"]
        wi = fx["wacc_inputs"]
        analysis = analyze_driver_valuation(stock, history, wacc)
        pre_tax_cod = wi["interest"] / wi["debt"]
        calc = compute_wacc(wi["rf"], wi["beta"], wi["erp"], wi["equity_value"],
                            wi["debt"], pre_tax_cod, wi["tax"])
        snap = {
            "_meta": {
                "offline": True,
                "source": f"deterministic fixture tests/fixtures/{ticker}.json",
                "generated_utc": datetime.now(timezone.utc).isoformat(),
                "note": "Self-contained snapshot for offline numerical verification.",
            },
            "ticker": ticker,
            "company": stock.get("company"),
            "market_price": stock.get("market_price"),
            "price_date": stock.get("price_date"),
            "analysis": analysis,
            "wacc": {
                "available": True,
                "wacc": wacc,
                "calculation": calc,
                "inputs": {
                    "risk_free_rate": {"value": wi["rf"]},
                    "beta": {"value": wi["beta"]},
                    "equity_risk_premium": {"value": wi["erp"]},
                    "equity_value": {"value": wi["equity_value"]},
                    "debt_value": {"value": wi["debt"]},
                    "pre_tax_cost_of_debt": {"value": pre_tax_cod},
                    "marginal_tax_rate": {"value": wi["tax"]},
                },
            },
            "forecast_history": history,
            "stock": stock,
        }
        path = os.path.join(OUT_DIR, f"{ticker}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snap, f, indent=2, default=str)
        print(f"{ticker}: wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
