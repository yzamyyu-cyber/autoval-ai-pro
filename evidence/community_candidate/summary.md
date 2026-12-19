# AutoVal AI — DEMO (demo)

> Fictional Example Holdings (synthetic data, NOT a real stock)

Data mode: **demo** · Market-data mode: **missing** · Price as of: 2026-10-30 · Financial FY: 2025-12-31

Latest available market close: **$145.00** per share (not necessarily real-time).

| DCF case | Intrinsic per share (USD) | Upside vs close | WACC | FCFF growth | Terminal g |
|---|---:|---:|---:|---:|---:|
| Bear | $93.40 | -35.6% | 11.0% | 0.9% | 1.5% |
| Base | $139.85 | -3.6% | 10.0% | 5.9% | 2.0% |
| Bull | $215.17 | +48.4% | 9.0% | 10.9% | 2.5% |

## Technical backtest (illustrative, in-sample)

- SMA20 > SMA50: cash_next_bar
- Strategy: +1.71%
- Buy-and-hold (same period): +10.63%
- Cost: 10 basis points per position change

## Source and caveats

- Financial source: Synthetic classroom example, manually constructed
- Financial URL: synthetic example
- Market source: Synthetic deterministic series
- WACC assumption: Illustrative fixed policy WACC (11%/10%/9%); NOT market-calibrated company WACC

This output is a reproducible educational model, **not an investment recommendation**. Check `analysis.json` for complete assumptions, dates, source tags and limitations.
