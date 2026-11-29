#!/usr/bin/env python3
"""Optional future live rerun on the historical five-company evaluation cohort.

Not an offline or frozen-data rerun. This script records proposals, not approved/applied
or independently benchmark-confirmed recoveries. The original records are preserved.
Paid LLM calls require an explicit --allow-paid-llm switch; no calls by default.
"""
from __future__ import annotations
import argparse
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from autoval.sec import get_sec_financials, sec_lookup, fetch_json, FACTS_URL
from autoval.forecast_data import retrieve_history
from autoval.reconciliation import detect_issues, investigate
from autoval.reconciliation import retrieve as _retrieve
from autoval.reconciliation import filing as _filing

UNSEEN = ("MRK", "ABBV", "CVX", "TMO", "VZ")
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unseen_ai_rerun.csv")


def benchmark(ticker, ua, asof):
    """Independent ground-truth debt facts from the original filing's inline XBRL."""
    cik, name = sec_lookup(ticker, ua)
    facts = fetch_json(FACTS_URL.format(cik=cik), ua)
    filing = _retrieve.latest_periodic(cik, ua)
    if not filing:
        return {}
    url = _retrieve.filing_url(filing["cik"], filing["accession"], filing["primary_document"])
    tags = ("LongTermDebtNoncurrent", "LongTermDebt", "DebtLongtermAndShorttermCombinedAmount",
            "ShortTermBorrowings", "CommercialPaper", "DebtCurrent", "LongTermDebtCurrent",
            "FinanceLeaseLiability", "FinanceLeaseLiabilityNoncurrent",
            "FinanceLeaseLiabilityCurrent", "CashAndCashEquivalentsAtCarryingValue",
            "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents")
    ev = _filing.filing_evidence(url, ua, tags, period=asof)
    return {"asof": asof, "filing_url": url, "facts": ev.get("facts"),
            "missing_tags": ev.get("missing_tags")}


def classify(proposal, forecast_ok, has_issue, debt_available):
    """Classify proposal-stage evidence conservatively; no recovery without application."""
    if not has_issue:
        if not debt_available:
            return "unresolved_no_detected_debt_issue"
        return "debt_abstention" if forecast_ok else "debt_abstention_forecast_unresolved"
    validation = proposal.get("deterministic_validation") or {}
    status = validation.get("status")
    error = str(validation.get("error") or "").lower()
    if "timeout" in error or "timed out" in error:
        return "unresolved_timeout"
    if status == "validated":
        return "validated_proposal_not_recovered"
    if status == "rejected":
        return "unresolved_rejected"
    return "unresolved"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-paid-llm", action="store_true",
                        help="Explicitly authorize up to one investigation per company.")
    args = parser.parse_args(argv)
    if not args.allow_paid_llm:
        print("Not executed: paid LLM calls require explicit --allow-paid-llm.")
        return 2
    if os.path.exists(CSV):
        print(f"Refusing to overwrite prior rerun evidence: {CSV}")
        return 2
    ua = os.environ.get("SEC_USER_AGENT", "").strip()
    if not ua or "@" not in ua:
        print("Set SEC_USER_AGENT")
        return 1
    rows = []
    for t in UNSEEN:
        row = {"ticker": t, "extraction": None, "benchmark": None, "proposal": None,
               "validation": None, "outcome": None, "elapsed_s": None,
               "forecast_ok": None, "benchmark_confirmed": "not_evaluated",
               "applied_recovery": "not_demonstrated"}
        try:
            ext = get_sec_financials(t, ua)
            row["extraction"] = "ok" if ext.get("debt_available") else "debt_blocked"
        except Exception as exc:
            row["extraction"] = f"failed: {type(exc).__name__}"
            row["outcome"] = "unresolved_extraction_error"
            rows.append(row); continue
        forecast_ok = True
        try:
            retrieve_history(t, ua)
        except Exception:
            forecast_ok = False
        row["forecast_ok"] = forecast_ok
        issues = detect_issues(ext)
        issue = issues[0] if issues else None
        asof = ext.get("balance_sheet_asof")
        # independent benchmark (not fed to the agent)
        try:
            bench = benchmark(t, ua, asof)
            row["benchmark"] = bench.get("facts") or {}
        except Exception as exc:
            row["benchmark"] = {"error": type(exc).__name__}
        start = time.time()
        try:
            proposal = investigate(ext, ua, issue=issue) if issues else {}
            row["proposal"] = proposal.get("proposed_financial_value")
            row["validation"] = (proposal.get("deterministic_validation") or {}).get("status")
            row["outcome"] = classify(proposal, forecast_ok, bool(issues), bool(ext.get("debt_available")))
        except Exception as exc:
            row["validation"] = f"error: {type(exc).__name__}"
            row["outcome"] = ("unresolved_timeout" if "timeout" in str(exc).lower() or
                              "timed out" in str(exc).lower() else "unresolved_error")
        row["elapsed_s"] = round(time.time() - start, 1)
        rows.append(row)
    with open(CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['ticker']:5} extraction={r['extraction']:12} validation={str(r['validation']):10} "
              f"outcome={r['outcome']} elapsed={r['elapsed_s']}s")
    print(f"\nwrote {CSV}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
