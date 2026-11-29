#!/usr/bin/env python3
"""Batch independent verification: 7 tickers × {annual, TTM} × {5yr, multistage} ×
{bear, base, bull} = 84 combinations.

Independently recomputes FCFF (from drivers), WACC (from market inputs), the 5-year DCF
and the multi-stage DCF (transition + ROIC terminal), and the equity bridge — WITHOUT
importing autoval valuation functions or reusing the engine's computed FCFF/terminal/
intrinsic. Compares to the engine's values and writes evidence/reference_comparison.csv.

Usage: .venv/bin/python evidence/batch_verify.py
"""
from __future__ import annotations
import csv
import json
import math
from collections import Counter
import os
import sys

# allow importing autoval (repo root) when invoked from evidence/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ---- independent math (no autoval) ----
def project_fcff(drivers, base_rev, base_nwc, years=5):
    g = drivers["revenue_growth"]; m = drivers["operating_margin"]
    tax = drivers["normalized_tax_rate"]; dr = drivers["da_ratio"]
    cr = drivers["capex_ratio"]; nr = drivers["nwc_ratio"]
    rev, nwc = base_rev, base_nwc
    rows = []
    for _ in range(years):
        rev = rev * (1 + g)
        ebit = rev * m
        nopat = ebit * (1 - tax)
        da = rev * dr
        capex = rev * cr
        n = rev * nr
        d_nwc = n - nwc
        rows.append({"rev": rev, "nopat": nopat, "fcff": nopat + da - capex - d_nwc,
                     "capex": capex, "da": da, "d_nwc": d_nwc})
        nwc = n
    return rows


def recompute_wacc(inp):
    rf = inp["risk_free_rate"]["value"]; beta = inp["beta"]["value"]
    erp = inp["equity_risk_premium"]["value"]; eq = inp["equity_value"]["value"]
    debt = inp["debt_value"]["value"]; cod = inp["pre_tax_cost_of_debt"]["value"]
    tax = inp["marginal_tax_rate"]["value"]
    coe = rf + beta * erp
    wacc = coe * eq / (eq + debt) + cod * (1 - tax) * debt / (eq + debt)
    return coe, cod, wacc


def discount(stream, wacc, tg):
    pv = sum(cf / (1 + wacc) ** t for t, cf in enumerate(stream, start=1))
    tv = stream[-1] * (1 + tg) / (wacc - tg)
    ev = pv + tv / (1 + wacc) ** len(stream)
    return ev


def five_yr_intrinsic(rows, wacc, tg, net_debt, shares):
    ev = discount([r["fcff"] for r in rows], wacc, tg)
    return (ev - net_debt) / shares


def multistage_intrinsic(rows, drivers, wacc, tg, net_debt, shares, roic=0.12, trans=5):
    """Explicit 5yr + transition + ROIC-consistent terminal (independent)."""
    tax = drivers["normalized_tax_rate"]
    m_explicit = drivers["operating_margin"]
    g_explicit = drivers["revenue_growth"]
    r_sustainable = max(0.0, min(1.0, tg / roic))
    last = rows[-1]
    r_explicit = (last["capex"] - last["da"] + last["d_nwc"]) / last["nopat"] if last["nopat"] else r_sustainable
    r_explicit = max(0.0, min(1.5, r_explicit))
    m_sustainable = m_explicit
    rev = last["rev"]
    stream = [r["fcff"] for r in rows]
    for t in range(trans):
        frac = (t + 1) / trans
        g_t = g_explicit + (tg - g_explicit) * frac
        m_t = m_explicit + (m_sustainable - m_explicit) * frac
        r_t = r_explicit + (r_sustainable - r_explicit) * frac
        rev = rev * (1 + g_t)
        nopat = rev * m_t * (1 - tax)
        stream.append(nopat * (1 - r_t))
    nopat_11 = rev * (1 + tg) * m_sustainable * (1 - tax)
    fcff_terminal = nopat_11 * (1 - r_sustainable)
    tv = fcff_terminal / (wacc - tg)
    pv = sum(cf / (1 + wacc) ** t for t, cf in enumerate(stream, start=1))
    ev = pv + tv / (1 + wacc) ** len(stream)
    return (ev - net_debt) / shares


# ---- snapshot generation (uses autoval; generation only, not verification) ----
def load_snapshot(snap_path):
    """Load a self-contained offline snapshot (no live SEC/market/WACC retrieval)."""
    with open(snap_path, encoding="utf-8") as f:
        snap = json.load(f)
    if not snap.get("_meta", {}).get("offline"):
        raise ValueError(f"Snapshot {snap_path} is not a self-contained offline snapshot")
    return snap


TICKERS = ("MSFT", "AMZN", "AAPL", "HD", "GOOGL", "TSLA", "NVDA")
BASES = ("annual", "ttm")
MODELS = ("5yr", "multistage")
CASES = ("bear", "base", "bull")
EXPECTED_KEYS = {(t, "n/a", "wacc", "n/a") for t in TICKERS} | {
    (t, b, m, c) for t in TICKERS for b in BASES for m in MODELS for c in CASES
}
HEADER = ["ticker", "basis", "model", "scenario", "autoval_value", "independent_value",
          "absolute_difference", "status", "reason"]
SNAPSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshots")
SNAPSHOTS = {t: os.path.join(SNAPSHOT_DIR, f"{t}.json") for t in TICKERS}
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference_comparison.csv")


def _unavailable(rows, key, reason):
    rows.append([*key, "", "", "", "UNAVAILABLE", str(reason)])


def _record(rows, t, basis, model, case, eng, indep):
    if not (math.isfinite(eng) and math.isfinite(indep)):
        raise ValueError("non-finite numerical result")
    diff = abs(eng - indep)
    tol = 1e-9 if model == "wacc" else 0.01
    status = "PASS" if diff < tol else "FAIL"
    rows.append([t, basis, model, case, eng, indep, diff, status, ""])


def verify_ticker(snapshot, rows, expected_ticker=None):
    """Record every required check, including missing/invalid sections, not just available ones."""
    t = expected_ticker or snapshot["ticker"]
    keys = sorted(k for k in EXPECTED_KEYS if k[0] == t)
    a = snapshot.get("analysis") or {}
    if snapshot.get("ticker") != t or not isinstance(a, dict) or a.get("ticker") != t:
        for key in keys:
            _unavailable(rows, key, "snapshot/analysis ticker mismatch or missing analysis")
        return
    for key in keys:
        _, basis, model, case = key
        try:
            if model == "wacc":
                _, _, independent = recompute_wacc(snapshot["wacc"]["inputs"])
                engine = a["scenarios"]["base"]["wacc"]
            else:
                selected = a if basis == "annual" else a["ttm"]
                forecast = selected["forecast"][case]
                projected = project_fcff(forecast["drivers"], forecast["base_revenue"], forecast["base_nwc"])
                if model == "5yr":
                    sc = selected["scenarios"][case] if basis == "annual" else selected[case]
                    independent = five_yr_intrinsic(projected, sc["wacc"], sc["terminal_growth"],
                                                    sc["net_debt_usd"], sc["shares"])
                else:
                    sc = selected["multistage"][case]
                    independent = multistage_intrinsic(projected, forecast["drivers"], sc["wacc"],
                                                        sc["terminal_growth"], sc["net_debt_usd"], sc["shares"])
                engine = sc["intrinsic_per_share_usd"]
            _record(rows, *key, engine, independent)
        except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as exc:
            _unavailable(rows, key, f"{type(exc).__name__}: {exc}")


def run_checks(snapshots=None):
    """Use the fixed expected matrix even if a snapshot or mapping entry is absent."""
    snapshots = SNAPSHOTS if snapshots is None else snapshots
    rows = [HEADER[:]]
    for t in TICKERS:
        try:
            snap = load_snapshot(snapshots[t])
        except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
            for key in sorted(k for k in EXPECTED_KEYS if k[0] == t):
                _unavailable(rows, key, f"snapshot load failed: {exc}")
            continue
        verify_ticker(snap, rows, expected_ticker=t)
    return rows


def complete_matrix(rows):
    return Counter(tuple(r[:4]) for r in rows[1:]) == Counter(EXPECTED_KEYS)


def main():
    rows = run_checks()
    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    total = len(rows) - 1
    passed = sum(1 for r in rows[1:] if r[7] == "PASS")
    failed = sum(1 for r in rows[1:] if r[7] == "FAIL")
    unav = sum(1 for r in rows[1:] if r[7] == "UNAVAILABLE")
    maxdiff = max((r[6] for r in rows[1:] if r[7] in ("PASS", "FAIL")), default=0.0)
    print(f"total={total} passed={passed} failed={failed} unavailable={unav} max_diff={maxdiff:.6f}")
    complete = complete_matrix(rows)
    if not complete:
        print("ERROR: missing, duplicate, or unexpected comparison identifiers", file=sys.stderr)
    return 0 if complete and passed == len(EXPECTED_KEYS) and not failed and not unav else 1


if __name__ == "__main__":
    sys.exit(main())
