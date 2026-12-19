---
name: autoval-equity-research
description: Run and independently verify a ticker-only U.S. equity valuation — automatic SEC retrieval, driver-based five-year FCFF DCF, company-specific WACC, investment-adjusted equity bridge, P/E and EV/EBITDA relative valuation, technical indicators, reverse DCF, and Decimal-based independent verification. No trading or investment advice.
---

# AutoVal Equity Research — Regular WorkSwarm Skill

**Required AutoVal software version: 1.0.1** (proposed release tag `v1.0.1`; see release acceptance). This Skill is not a standalone Python application.

## Overview

A reproducible, ticker-only equity-research pipeline for U.S.-listed **nonfinancial** SEC
filers. Enter a ticker; the workflow retrieves filings and market data, then produces a
multi-method valuation with source dates and assumptions kept visible. All valuation math
is deterministic Python; the model must not invent figures.

## Capabilities

1. **SEC retrieval** — annual + quarterly XBRL facts (revenue, operating income, D&A,
   capex, debt, cash, leases, shares, diluted shares, interest, taxes).
2. **Driver-based DCF** — five-year forecast `Revenue → EBIT → NOPAT → FCFF`
   (`NOPAT + D&A − CapEx − ΔNWC`), Bear/Base/Bull scenarios, plus a CapEx-intensity
   sensitivity and a WACC×terminal-growth sensitivity grid.
3. **Company-specific WACC** — `rf + β·ERP` (FRED/`^TNX` risk-free, 5-yr weekly beta vs SPY,
   Damodaran implied ERP), debt-weighted, with a documented marginal-tax baseline.
4. **Enterprise-to-equity bridge** — `EV = mcap + gross debt + finance leases + preferred +
   minority − cash`, with eligible nonoperating securities reported as a
   conservative/upper (and note-verified reconciled) range.
5. **Relative valuation** — GAAP trailing P/E and EV/EBITDA peer comparison (median/P25/P75
   and implied price ranges) for configured peer groups.
6. **Technical indicators** — SMA 20/50/200 and a next-bar SMA-cross backtest vs buy-and-hold.
7. **Independent verification** — `verify_output.py` checks the saved five-year DCF with Decimal arithmetic; `evidence/batch_verify.py` checks the independent 91-comparison fixture matrix including WACC and multi-stage DCF.
8. **Reverse DCF** — `reverse_dcf.py` uses a saved `analysis.json` to solve for the constant
   FCFF growth from year 2 onward that matches a share price under the original base assumptions.
9. **Valuation quality** — `autoval/quality.py` classifies each result as
   `available` / `low_confidence` / `unavailable`, separates data-quality concerns (which
   lower confidence) from model-risk warnings (negative first-year FCFF, non-positive
   growth, terminal value > 80% of EV), and stamps `result["quality"]` into every export.
   Raw mechanical estimates are always preserved for audit; unavailable values are never
   replaced with zero; the market-price gap is never used as a signal.
10. **Multi-stage DCF** — `autoval/multistage.py` is an optional, additive model that keeps
    the five-year DCF unchanged: years 1–5 explicit, years 6–10 linear transition of
    growth/margin/reinvestment, year 11+ ROIC-consistent terminal
    (reinvestment rate = g ÷ mature incremental ROIC; terminal FCFF = NOPAT × (1 − g/ROIC)).
    The 12% mature ROIC is an assumed parameter (not market-calibrated); a separate
    `assess_multistage_quality` inherits source-data limitations. Finance-lease liabilities
    are included exactly once across DCF, WACC and relative valuation, and economic CapEx
    includes finance-lease-funded additions.

## Inputs

- **Project root** — absolute path on the WorkSwarm host to the complete v1.0.1 repository, containing `run_analysis.py`, `verify_output.py`, `autoval/`, `examples/` and `evidence/`. Ask the user if unknown; never infer it from the imported Skill folder.
- **Mode/ticker** — `--mode demo --ticker DEMO` (synthetic self-check) or
  `--mode live --ticker <TICKER>`.
- **`SEC_USER_AGENT`** (live, required) — a descriptive app name + real contact email;
  never expose it in generated reports.
- **`RESTRICTED_IN_SHORT_TERM_USD`** (optional) — a note-verified restricted-investment
  amount for the bridge "reconciled" case; when unset the bridge reports a
  conservative-to-upper range.
- **Peer mapping** (optional, config) — `autoval/peers.py` maps an industry to candidate
  peer groups; other tickers default to no peers (see Failure handling).

## Installation and project root

1. On the host that executes WorkSwarm terminal commands, clone the tagged release
   (after publication) and install dependencies into an isolated environment:

```bash
git clone --branch v1.0.1 --depth 1 https://github.com/yzamyyu-cyber/autoval-ai-pro.git autoval-ai-pro-v1.0.1
cd autoval-ai-pro-v1.0.1
export AUTOVAL_PROJECT_ROOT="$(pwd -P)"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c 'import autoval; assert autoval.__version__ == "1.0.1"; print(autoval.__version__)'
git rev-parse HEAD
```

2. In WorkSwarm's Skills page import the regular Skill directory at
   `$AUTOVAL_PROJECT_ROOT/skills/autoval-equity-research` (or extract this Skill's ZIP and
   import its `autoval-equity-research` directory). Confirm the installed Skill is enabled.
   The full repository must remain accessible separately. The installed Skill directory
   itself does not contain the valuation scripts.
3. Start a new conversation, supply the actual absolute project-root path, and request the
   offline example. If the shell does not inherit the environment variable, set it explicitly
   to that user-confirmed path. Never run relative commands from the Skill installation path.
   Windows users should substitute `.venv\Scripts\python.exe` for the interpreter and use
   their corresponding shell syntax.

## Invocation

From the confirmed project root, validate the version before executing:

```bash
cd "$AUTOVAL_PROJECT_ROOT"
.venv/bin/python -c 'import autoval; assert autoval.__version__ == "1.0.1"'
git rev-parse HEAD

# Offline synthetic example and independent check (no paid API or live data).
.venv/bin/python evidence/offline_run.py run_analysis.py --mode demo --ticker DEMO --output outputs/workswarm_v101
.venv/bin/python evidence/offline_run.py verify_output.py --analysis outputs/workswarm_v101/analysis.json
.venv/bin/python evidence/offline_run.py evidence/batch_verify.py

# Optional regression suite and reverse DCF
.venv/bin/python evidence/offline_run.py -m pytest -o addopts='' -q
.venv/bin/python evidence/offline_run.py reverse_dcf.py --analysis outputs/workswarm_v101/analysis.json --output outputs/workswarm_v101/reverse_dcf.json

# Live ticker only if explicitly requested; provider access and SEC contact are required.
export SEC_USER_AGENT="AutoValStudentResearch you@example.edu"
.venv/bin/python run_analysis.py --mode live --ticker TICKER --output outputs/ticker_live
.venv/bin/python verify_output.py --analysis outputs/ticker_live/analysis.json
```

Use a new output directory for each reproduction. Do not report expected values as actual
until the commands complete and files have been inspected. Do not switch to live mode
if the offline example fails. Do not perform live LLM calls for the offline reproduction.

## Outputs (per run)

`analysis.json`, `summary.md`, `technical.csv`, `forecast.csv` (driver runs),
`peer_comparison.csv` + `relative_valuation.json` (when peers configured),
`verification.json`, `reverse_dcf.json` (if requested), `DATA_AUDIT.md` / `RECORD.md` (when written).

## Dependencies

`requirements.txt` (streamlit, pandas, numpy, requests, yfinance, pytest). Install all declared requirements (including beautifulsoup4, altair, python-dotenv, openpyxl and reportlab). Live prices, SEC data and beta require provider network access; offline demonstration does not. Python 3.11+.

## Failure handling (per component — never blocks the core)

- **WACC inputs unavailable** (e.g. FRED/Damodaran down) → WACC marked unavailable; the
  run still shows price/financials/technical, and intrinsic values use the **illustrative**
  WACC with an explicit label (not presented as company-specific).
- **Peer group unavailable** (industry not configured, or <3 valid peers) → relative
  valuation is marked unavailable/limited; the **DCF/WACC/forecast result still succeeds**.
- **Missing SEC tags / stale data / provider blocks** → the run stops with an informative
  error rather than substituting synthetic figures.

## Verification

- `verify_output.py` recomputes DCF independently (Decimal) to within $0.01/share.
- For reverse DCF, report the target, solved growth, fixed inputs, and repriced value.
  For the synthetic $145 case, expect about 6.98% annual FCFF growth and less than
  $0.01 per share of repricing error. If the tool rejects a target, record the reported
  limitation with the input that produced it.
- Candidate regression suite: 379 passed + 32 subtests passed; 91/91 independent fixture comparisons; offline demo and CLI verifier passed (Python 3.12, fresh Linux virtual environment). Peer-discovery calls are mocked; the Python-level offline guard records attempted external socket/DNS access. Full tagged release and imported WorkSwarm execution are separate checks.
- Open the actual files; a bare "done" message does not count as evidence.

## Limitations

- U.S. nonfinancial SEC filers only (banks/insurers need different methods).
- The synthetic demo verifies numerical consistency, not market accuracy. The historical
  later holdout did not achieve full recovery in any of the three debt-blocked cases.
  No new live-data or AI-recovery result is claimed for this release candidate.
- Driver assumptions are trailing-3-year rules + a 21% normalized-tax baseline — not
  forward guidance.
- Small peer samples make quartiles coarse; P/E is more reliable than EV/EBITDA (debt and
  D&A XBRL tags vary by issuer).
- Market prices are delayed closes, never real-time. No trading or investment advice.
- The valuation-quality thresholds (terminal value > 80% of EV, minimum fiscal years,
  non-positive growth) are configurable review heuristics, not financial formulas; they
  surface model risk without suppressing the mechanical estimate.

## Cross-company tag handling

XBRL tag names vary by issuer. The extractors support alternative standard tags and fall
back (never summing overlapping tags): CapEx `PaymentsToAcquirePropertyPlantAndEquipment`
→ `PaymentsToAcquireProductiveAssets`; long-term debt `LongTermDebtNoncurrent` →
`LongTermDebtAndCapitalLeaseObligations` → `LongTermDebt`; current debt `LongTermDebtCurrent`
→ `LongTermDebtAndCapitalLeaseObligationsCurrent`; short-term `ShortTermBorrowings` →
`CommercialPaper`. Lease-inclusive debt tags already contain finance leases, which are
therefore **not** added again to enterprise value.

## Reuse evidence

After import, run the offline DEMO in a fresh output folder in a new conversation. Record
the tag, exact commit, WorkSwarm version, Python and dependency versions, actual commands,
exit statuses, saved files, verifier results and screenshots. The earlier Home Depot
run in repository `submission/WORKSWARM_EVIDENCE.md` is historical only.
Follow `evidence/COMMUNITY_REPRODUCTION.md` in the full repository and the local
`references/methodology.md`.
