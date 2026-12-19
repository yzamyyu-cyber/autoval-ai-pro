# No-API release candidate verification

> Historical course-project record; not the v1.0.1 community release acceptance. See [current checklist](FINAL_ACCEPTANCE_CHECKLIST.md) and [community reproduction](COMMUNITY_REPRODUCTION.md).

Source baseline: uploaded Git archive `665f6143489f3817f828ff05c3917f7933852348`. This is a local patch, not a new public Git commit. Software version is unchanged (0.1.0); academic report version is 1.0.0.

## Executed checks

- Standard-library numerical verification: `total=91 passed=91 failed=0 unavailable=0 max_diff=0.000000`, exit 0. Seven fixture-based snapshots; this verifies same-input arithmetic, not the truth of live financial inputs.
- Fault injection on temporary copies, using the CLI: missing MSFT TTM -> 85 PASS + 6 UNAVAILABLE, exit 1; missing MSFT snapshot -> 78 PASS + 13 UNAVAILABLE, exit 1; perturb a stored base DCF value by $1 -> 90 PASS + 1 FAIL, exit 1. All 91 rows remain accounted for.
- Targeted pytest run: 129 passed. Command: `python -m pytest -o addopts='' -q tests/test_offline_verify.py tests/test_unseen_ai_classification.py tests/test_finance.py tests/test_forecast.py tests/test_multistage.py tests/test_wacc.py tests/test_sec.py tests/test_reference_calc.py`.
- Two isolated checks of the actual `app.py` functions using mocked UI: historical same-company Markdown cannot claim current-snapshot matching; absent TTM sensitivity does not fall back to annual sensitivity. These checks are not browser/Streamlit integration tests. Added normal app-level tests in `tests/test_basis.py` and `tests/test_research.py` to run in the project environment.
- No paid LLM calls; no live financial-data retrieval; no publication or deployment.

## Changes

- Require the exact expected 91 keys (seven WACC and 84 DCF comparisons), mark missing/invalid inputs explicitly, reject duplicates and non-finite results, and use portable paths. CI runs the offline verifier.
- In the no-API public research view, archived Markdown lacking verified identity is always historical. Active deterministic Q&A remains available. Missing TTM sensitivity is unavailable rather than silently annual.
- Preserve raw unseen experiment CSV; correct outcome labels without changing reported proposal amounts, elapsed times or original validation results. Separate a validated proposal from a benchmark-confirmed, approved and applied recovery. Future live reruns require explicit opt-in and cannot overwrite the historical CSV.
- Synchronize current acceptance and evaluation documentation; preserve historical logs as historical. No new valuation models or changes to the valuation formulas, agent, or historical export snapshots.

## Not executed / remaining

- Complete post-patch regression and browser suites (Streamlit, Altair and yfinance unavailable in the local review environment). The 367 tests + 32 subtests count applies to the pre-patch WorkSwarm report, not this candidate.
- Exact public commit, source ZIP-to-public-commit equivalence, clean public checkout and fresh WorkSwarm Skill execution.
- Actual deployed public website and current Excel/PDF download checks, final recording and report update.
- Final public-release privacy/security review. Original provider calls and SEC benchmarks were not independently rerun or verified.
