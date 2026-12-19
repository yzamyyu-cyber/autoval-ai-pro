# Final Reproducibility Report

> Historical course-project record; not the v1.0.1 community release acceptance. See [current checklist](FINAL_ACCEPTANCE_CHECKLIST.md) and [community reproduction](COMMUNITY_REPRODUCTION.md).

## Uploaded baseline and release candidate

- **Uploaded baseline**: `665f6143489f3817f828ff05c3917f7933852348` (archive metadata). Subsequent no-API changes are uncommitted in the candidate; no new public SHA is claimed.
- **Software version**: `0.1.0` (`autoval/__init__.py`); academic report version `1.0.0` is a separate document label.
- **Candidate archive**: local patched source; generate the final Git archive only after the final commit is published.

## Offline numerical verification (reproducibility fix)

`evidence/batch_verify.py` was previously network-dependent: it re-fetched SEC financials and
history live and read snapshots from absolute Mac paths (`/Users/yumin/...`) and gitignored
`outputs/` directories. This is now fixed:

- **`evidence/build_offline_snapshots.py`** builds **7 self-contained snapshots**
  (`evidence/snapshots/{MSFT,AMZN,AAPL,HD,GOOGL,TSLA,NVDA}.json`) from the deterministic
  fixtures. Each snapshot captures the financial inputs (`stock`), forecast drivers (`history`),
  full WACC inputs (`rf, beta, erp, equity_value, debt_value, pre_tax_cost_of_debt,
  marginal_tax_rate`) and the engine's reference analysis output (`analysis`).
- **`evidence/batch_verify.py`** now loads these snapshots **offline** (no `SEC_USER_AGENT`, no
  live SEC/market/WACC retrieval) and independently recomputes WACC, five-year DCF and
  multi-stage DCF, comparing to the engine's stored values.
- All snapshot paths are **portable relative** paths (`evidence/snapshots/…`).
- The script returns a **nonzero exit code** when any required check FAILs or is UNAVAILABLE; it now requires the exact 91 comparison identifiers and explicitly records missing sections.

Result (offline, no live data, no credentials):

```
total=91 passed=91 failed=0 unavailable=0 max_diff=0.000000   (exit 0)
```

## Execution commands

```bash
.venv/bin/python evidence/build_offline_snapshots.py   # build 7 offline snapshots
.venv/bin/python evidence/batch_verify.py              # offline 91/91 check (no network)
.venv/bin/python -m pytest                             # full regression suite
.venv/bin/python evidence/release_browser_test.py      # fresh screenshots
# Historical unseen experiment is preserved; do not rerun with current data or spend credits.
# Future live reruns (if separately authorized) require --allow-paid-llm and write separate evidence.
```

## Historical WorkSwarm environment (uploaded baseline)

- Platform: macOS (darwin), Python 3.13 in `.venv`.
- Streamlit 1.67, reportlab, openpyxl, playwright, requests.

## Holdout classification (corrected)

- **Original holdout (Phase 2F, frozen)**: PFE, INTC, DE, PEP, CSCO.
- **Regression cases (development-informed)**: BA, HON, GE (and MMM, LMT as convenience checks).
- **Genuinely-unseen (frozen, never touched)**: MRK, ABBV, CVX, TMO, VZ.

See `DATA_LEAKAGE_AUDIT.md` and `HOLDOUT_EVALUATION_V2.md`.

## Remaining limitations

1. PFE/MRK/CVX forecast gap: operating-income tag migration (`OperatingIncomeLoss`/`GrossProfit`
   absent; would need `CostOfGoodsAndServicesSold`-based reconstruction) — not recovered.
2. INTC/DE/PEP/CSCO/BA/CVX/TMO/VZ debt is `debt_blocked` (stale/absent current-period tags);
   recovery may require additional source-supported investigation or human review; the new AI experiment did not demonstrate recovery.
3. No new valuation models, no hardcoded company values, no market-price tuning, no push/merge.

## Publication handover

- Candidate is not yet committed or deployed. Full post-patch suite, clean public checkout, fresh Skill run and actual deployed-site checks remain pending.
- Prior commits and historical outputs are preserved.
- Nothing was pushed or merged.
