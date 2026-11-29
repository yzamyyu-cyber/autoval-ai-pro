# AI-Assisted Evaluation — Frozen Unseen Dataset

Frozen unseen dataset: **MRK, ABBV, CVX, TMO, VZ**. Deterministic baseline was run first
(`evidence/unseen_results.csv`); benchmarks were established independently from the original
filings' inline XBRL and were **never fed to the agent**.

## Results (4 LLM calls; within the 10-call budget)

| Ticker | Extraction | Detected issue | Agent validation | Proposed | Outcome |
|---|---|---|---|---|---|
| MRK | ok | none | — (no LLM) | — | **debt-specific abstention; forecast unresolved** |
| ABBV | ok | finance-lease stale ($41M @2025) | validated | $80.903B | **validated proposal; no recovery demonstrated** |
| CVX | debt blocked | missing noncurrent LT debt | unresolved (timeout 300s) | — | **unresolved** |
| TMO | debt blocked | stale ST borrowings ($693M @2018) | rejected | $0 | **unresolved** (no-correction rejected) |
| VZ | debt blocked | stale ST borrowings ($441M @2025) | rejected | $0 | **unresolved** (no-correction rejected) |

## Interpretation (classification corrected without new LLM calls)

- MRK: no detected debt issue; its historical operating-income forecast remains unavailable.
- ABBV: validated a proposal on an already available debt figure ($80.903B), not a demonstrated recovery. No independent benchmark match or approved recalculation is established by these records.
- CVX: unresolved timeout. TMO and VZ: rejected no-correction proposals, debt unresolved.
- No full debt recovery was demonstrated among three debt-blocked cases (0/3). No incorrect-accepted proposal was reported, but the available records do not independently establish the accuracy of the validated ABBV proposal or universal safety.

The deterministic baseline had one extraction with forecast history available (ABBV), one partial case (MRK), and three debt-blocked cases. The later AI experiment did not demonstrate an incremental full recovery. Historical case studies show possible value in specific exceptions, not generalized superiority. Independent benchmark facts were recorded but the evaluation script did not implement a complete benchmark-to-proposal reconciliation or demonstrate approved application and revaluation. The historical CSV is preserved as `unseen_ai_results_raw_665f614.csv`; `unseen_ai_results.csv` corrects outcome labels, retains the original proposal/validation/time fields and explicitly marks benchmark confirmation and applied recovery as not established. No fresh calls were made.

## Measurement

| Metric | Value |
|---|---|
| LLM calls | 4 (MRK abstained with 0) |
| Execution time | MRK 0.0s · ABBV 123.8s · CVX 300.2s (timeout) · TMO 247.9s · VZ 120.5s |
| Token usage | not metered by the endpoint (provider-side billing only) |

## Benchmark facts (established independently, not fed to the agent)

Captured in `evidence/unseen_ai_results.csv` `benchmark` column (inline-XBRL facts per tag,
period, scale, sign). E.g. CVX `LongTermDebt` = $22.8B at 2026-09-30; TMO `LongTermDebt` =
$41.108B + `DebtCurrent` $2.262B at 2026-09-26; VZ `LongTermDebtCurrent` = $23.889B at
2026-09-30.
