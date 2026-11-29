# Holdout Evaluation V2

Re-evaluation of the original five holdout companies (PFE, INTC, DE, PEP, CSCO) plus a development/convenience dataset (MMM, BA, GE, HON, LMT) against the improved deterministic baseline.

Machine-readable results: `evidence/holdout_results_v2.csv`.

## Original holdout (PFE, INTC, DE, PEP, CSCO)

| Ticker | Extraction (improved) | Debt | Forecast | Prior AI result |
|---|---|---|---|---|
| PFE | ok | ok | **fail** (0 matched years; now diagnosable) | n/a (no debt issue) |
| INTC | debt blocked | stale borrowings | ok (6y) | ✅ recovered $50.134B |
| DE | debt blocked (was hard-fail) | missing noncurrent LT debt | ok (6y) | unrecovered (now recoverable) |
| PEP | debt blocked | stale noncurrent debt | ok (6y) | ✅ correctly unresolved |
| CSCO | debt blocked | stale borrowings | ok (6y) | ⚠️ partial $8.424B |

## Development-informed regression and convenience dataset (MMM, BA, GE, HON, LMT)

| Ticker | Extraction | Debt | Forecast |
|---|---|---|---|
| MMM | ok | ok | ok (6y) |
| BA | debt blocked | stale | ok (6y) |
| GE | ok (was ValueError) | ok | ok (6y) |
| HON | ok (was KeyError) | ok | ok (4y) |
| LMT | ok | ok | ok (6y) |

## Recovery accounting (deterministic only, no LLM)

- Original holdout: PFE has debt available but forecast fails; four are debt-blocked.
- Regression/convenience dataset: 4/5 extraction with forecast (MMM, GE, HON, LMT), 1/5 debt-blocked (BA).
- Three hard failures eliminated without hardcoding: GE (`ValueError` → ok), HON (`KeyError` →
  ok), DE (`raises` → recoverable `debt_blocked`).

## Honest limitations

- PFE forecast still fails (0 matched annual years) because its operating-income tag migration
  leaves no common fiscal years; the improved diagnostic pinpoints it as an operating-income
  gap, which is outside debt reconciliation and remains unresolved.
- BA/PEP/CSCO/DE still require the AI agent (or a human) to read the current-period debt from
  the original filing; the deterministic extractor deliberately does not substitute stale values.
- No LLM calls were made for V2 (re-running the AI-assisted workflow requires authorization and
  paid LLM costs). The AI column above reuses the Phase 2F results.

Do not interpret successful arithmetic as proof the forecast is economically reasonable.

The later frozen cohort (MRK, ABBV, CVX, TMO, VZ) is documented in `DATA_LEAKAGE_AUDIT.md` and `UNSEEN_AI_EVALUATION.md`.
