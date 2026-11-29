# Agent Ablation Study

Isolates the contribution of the deterministic extraction vs the AI-assisted workflow for the
five original holdout companies (PFE, INTC, DE, PEP, CSCO).

## Methods

- **Method A (original deterministic)** — extraction at the frozen holdout commit `3723bbe`.
- **Method A′ (improved deterministic)** — current extraction with the generalizable fixes
  below (no LLM, no hardcoded values).
- **Method B/C (AI-assisted)** — the reconciliation agent + LLM (results from `holdout_results.csv`,
  Phase 2F; re-running incurs paid LLM calls and requires authorization).

## Deterministic improvements applied (no LLM, no company-specific values)

1. **Cash-interest-only issuers** (`autoval/sec.py`): `interest.get(end)` instead of
   `interest[end]` in the annual-record builder. Fixes a `KeyError` for issuers (e.g. BA, HON)
   that report cash interest paid (`InterestPaidNet`) but no interest-expense tag.
2. **Negative-capex/interest years** (`autoval/sec.py`): the FCFF cross-check now skips a year
   whose capex/interest is non-positive (asset disposals, net interest income) instead of
   aborting the whole extraction; the skip is recorded in `disclosure_warnings`.
3. **Missing noncurrent long-term debt** (`autoval/sec.py`): a missing noncurrent LT-debt tag is
   now a recoverable `debt_blocked` state (with a diagnostic) rather than a hard `ValueError`,
   so the AI agent can retrieve it from the original filing.
4. **Missing historical history diagnostic** (`autoval/forecast_data.py`): the "insufficient
   history" error now reports each series' year coverage (revenue / operating income / capex)
   instead of a bare "0 matched years".

## Original holdout — before vs after (deterministic only)

| Ticker | Method A (frozen) | Method A′ (improved) | Change |
|---|---|---|---|
| PFE | ok (forecast fail) | ok (forecast fail, diagnosable) | diagnostic |
| INTC | debt blocked | debt blocked | — (AI recovered, $50.134B) |
| DE | **raises** | **debt blocked** (recoverable) | hard-fail → recoverable |
| PEP | debt blocked | debt blocked | — (AI correctly unresolved) |
| CSCO | debt blocked | debt blocked | — (AI partial, $8.424B) |

## Development-informed regression / convenience checks (MMM, BA, GE, HON, LMT)

BA, GE and HON informed the fixes; MMM and LMT were convenience checks, not pre-frozen.
The 4/5 extraction result is regression/convenience evidence, not holdout generalization.
See `DATA_LEAKAGE_AUDIT.md` and `HOLDOUT_EVALUATION_V2.md`.

## Later frozen company cohort (MRK, ABBV, CVX, TMO, VZ)

| Ticker | Improved deterministic baseline | AI-assisted proposal-stage outcome |
|---|---|---|
| MRK | Debt available; forecast fails | Debt-specific abstention; forecast unresolved |
| ABBV | Extraction + forecast available; lease warning | Validated proposal; no applied recovery shown |
| CVX | Debt blocked; forecast fails | Unresolved timeout |
| TMO | Debt blocked; forecast available | Rejected proposal; unresolved |
| VZ | Debt blocked; forecast available | Rejected proposal; unresolved |

The improved deterministic baseline and later AI evaluation concern the same company cohort;
identical frozen input bytes across both runs have not been independently established. The original deterministic version was not rerun on this cohort. This is therefore a limited comparative evaluation, not a fully controlled three-arm ablation. Four historical LLM calls yielded zero full debt recoveries across the three debt-blocked cases. No additional paid calls were made for the classification correction. See `UNSEEN_AI_EVALUATION.md`.

## Conclusion

The deterministic fixes improve error handling on regression cases. The earlier historical holdout reports one complete and one partial recovery; the later cohort does not demonstrate incremental full recovery. Do not infer broad agent superiority, benchmark-confirmed recovery, or data accuracy from arithmetic consistency. Future evaluation requires a larger pre-specified dataset, identical input evidence, independent accounting benchmarks and recorded approved application.
