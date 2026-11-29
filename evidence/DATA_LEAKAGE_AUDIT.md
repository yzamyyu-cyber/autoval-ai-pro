# Holdout Data-Leakage Audit & Genuinely-Unseen Re-evaluation

## Audit finding (honest)

In the prior "new unseen dataset" (MMM, BA, GE, HON, LMT), three companies — **BA, HON, GE** —
were discovered and diagnosed *during development*: BA/HON raised a `KeyError` (cash-interest
fallback) and GE raised a `ValueError` (non-positive interest/capex year), and those specific
failures directly motivated the `interest.get(end)` and FCFF-skip fixes. Those three are
therefore **development-informed regression cases**, not holdout cases. Reporting them as
"unseen" would overstate the recovery rate.

**Reclassification**
- **Regression cases (development-informed)**: BA, HON, GE — exercise the fixes directly; they
  are locked in as regression tests (`tests/test_sec.py::test_cash_interest_only_does_not_crash`,
  the FCFF-skip behaviour).
- **MMM, LMT**: passed the deterministic baseline without any development work, but were not
  pre-frozen either, so they are retained as *convenience* checks only, not holdout evidence.

## Genuinely-unseen dataset (pre-frozen, never touched)

Confirmed zero prior references in source, tests, evidence, fixtures or peer lists:
**MRK, ABBV, CVX, TMO, VZ**.

Deterministic baseline (no LLM) — `evidence/unseen_results.csv`:

| Ticker | Extraction | Debt | Forecast | Failure class |
|---|---|---|---|---|
| MRK | ok | ok | **fail** | operating-income tag migration (no `OperatingIncomeLoss`/`GrossProfit`) |
| ABBV | ok | ok | ok (6y) | — |
| CVX | debt blocked | missing noncurrent LT debt | **fail** | same operating-income migration + long-debt tag |
| TMO | debt blocked | stale short-term borrowings | ok (6y) | stale debt |
| VZ | debt blocked | stale short-term borrowings | ok (6y) | stale debt |

Result (deterministic, leak-free): **1/5 full extraction** (ABBV), 1/5 partial (MRK, debt ok but
forecast fail), 3/5 debt-blocked (CVX/TMO/VZ). This is the honest baseline the AI-assisted
workflow is meant to improve on.

## AI-assisted comparison — cost estimate (before authorization)

The AI-assisted workflow requires one LLM investigation per company with a filing-retrieval
prompt. Estimated usage:

| Item | Estimate |
|---|---|
| Companies | 5 (MRK, ABBV, CVX, TMO, VZ) |
| LLM calls | ~5 (1 per company; possibly 1 retry each → ≤10) |
| Input tokens/call | ~3,000–6,000 (prompt + inline-XBRL + note excerpts) |
| Output tokens/call | ~500–1,500 (structured JSON proposal) |
| Cost | metered by the provider (`deepseek-v4-pro-0813`); per-token pricing is not exposed by the endpoint |

**Historical pre-authorization estimate.** At the time of this audit no calls had been made. Four calls were later reported; see `UNSEEN_AI_EVALUATION.md`. No new paid calls were made for the no-API release candidate.

## What is NOT re-used

The Phase 2F AI results (INTC/CSCO/PEP) are for the *original* holdout and are not presented as
new AI-evaluation results for the unseen dataset.
