# Snapshot Consistency Report

Branch `release-v1` · baseline commit `026949c` (359 tests).

## Problem

Under the TTM valuation basis, three consumers disagreed with the TTM headline DCF:

1. **Sensitivity centre** — `analysis["sensitivity"]` was computed only for the annual basis
   (`analyze_driver_valuation` builds `sensitivity` from the annual FCFF stream; the TTM block
   never built a `ttm["sensitivity"]`). `apply_basis` swapped scenarios/forecast/multi-stage but
   **not** sensitivity, so the WACC × terminal-growth grid still showed annual values under TTM.
2. **AI Research** — `render_tables` reads `a["sensitivity"]`, so the report's deterministic
   sensitivity table was annual while the narrative/headline was TTM.
3. **Cached research valuation** — the research cache key (`research_cache_key`) included
   `snapshot` (run_utc) + `basis` + `drivers`, but not the sensitivity grid numbers, so a
   sensitivity change alone could not invalidate a cached report.

## Root causes and fixes

### 1. TTM sensitivity was never computed (`autoval/finance.py`)
Added `ttm["sensitivity"]` — the same WACC × terminal-growth grid, but discounted on the TTM
FCFF stream (`ttm_forecasts["base"]["rows"]`). The annual `capex_sensitivity` is intentionally
left FY-level (the persistent-high-CapEx case is defined at the fiscal-year level).

### 2. `apply_basis` did not swap sensitivity (`app.py`)
`apply_basis("ttm")` now also swaps `new_analysis["sensitivity"] = ttm["sensitivity"]`.

### 3. No deterministic snapshot fingerprint (`autoval/research.py`)
Added `snapshot_fingerprint(result)` — a SHA-1 over the snapshot identity **and** the valuation
numbers (scenarios, sensitivity grid, drivers, basis, market/WACC mode). It is embedded in
`research_cache_key` and checked by `validate_research_cache_match`, so a cached report from a
different snapshot (or a different basis/numbers) can never be mistaken for a match.

## Acceptance

- `tests/test_basis.py::SnapshotConsistencyTests` asserts the sensitivity centre matches its own
  base-case DCF within $0.01 for **both** annual and TTM.
- `tests/test_research.py` asserts the fingerprint changes on a sensitivity change and differs
  annual vs TTM.
- Full suite: **364 passed, 32 subtests passed** (after this work).

## Remaining scope

The Excel (formula-driven) and PDF (recomputed-from-selected-forecast) sensitivity exports were
already basis-consistent; no change was required there.

## No-API release candidate follow-up

The legacy public Markdown renderer still used ticker-only matching at baseline `665f614`. The candidate labels all legacy Markdown as historical (no verified metadata), never as matching the active snapshot; the active deterministic Q&A remains available. TTM sensitivity also fails closed when a legacy snapshot lacks its TTM grid rather than falling back to the FY grid. Actual deployed-site acceptance remains pending.
