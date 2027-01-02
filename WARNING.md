# One trading day to raise cash

**Joannahenrydi · Treasury Macro Lab · Liquidity research**

A 6 bp daily volatility trigger cut simulated 2022 forced sales by 64%. At 7 bp the benefit vanished. Only one calendar year required sales under the baseline, and the stress mechanism itself depends on yield moves. This retrospective experiment offers weak evidence for forecasting independent funding shocks.

![Sales and cumulative P&L](warning.png)

## The September 2022 decision

On Friday September 23, the lagged volatility reading was 6.85 bp. The desk could still borrow $5m against collateral after settlement. On Monday September 26 the model imposed a partial rollover refusal. The curve rule was active that Monday but had no cash available before settlement. The volatility rule had about $5m. Neither eliminated forced sales.

| Rule | Active days of 1,750 | Forced sales ($m) | P&L change ($k) |
|---|---:|---:|---:|
| No reserve | 0 | 7.052 | 0 |
| Always target $5m | 1,750 | 2.551 | −152.6 |
| Yield volatility | 655 | 2.551 | −53.0 |
| Curve | 395 | 7.053 | −73.1 |
| Funding spread | 361 | 7.052 | −101.4 |
| At least one | 986 | 2.551 | −136.0 |
| At least two | 372 | 7.053 | −67.8 |

Totals across independent 2019–2025 annual simulations at a 1 bp draw fee. P&L is relative to no reserve and includes changes in market exposure after sales. Volatility targeting saved about $99,600 versus always targeting cash. At 5 bp per draw its shortfall versus no reserve grew to $118,800. Combining signals increased turnover, with $645m of gross borrowing for the any-signal rule versus $160m for volatility alone at 1 bp.

## Timing and assumptions

Each year starts with $100m synthetic 10-year Treasuries, $70m repo and zero cash, as in the [full prepayment benchmark](SURVIVAL.md). Cash earns SOFR less 50 bp. Apply the [daily feedback model](LIQUIDITY.md) before trading. After calls and forced sales, draw toward $5m when active, subject to the current haircut and a fee deducted from proceeds. Repay excess cash when inactive. On rollover refusal days block new draws and sweep residual cash into repayment. Fresh borrowing on subsequent days assumes lenders accept eligible collateral again. This access may disappear during real stress.

Use the previous curve observation for both yield rules. Funding uses two curve observations of lag to allow for publication. Historical files may contain revisions.

- Volatility measures the sample standard deviation of 20 daily changes in the 10-year zero yield, at least 6 bp, without annualization.
- Curve requires an absolute 20-session change in the 10Y minus 2Y spread of at least 20 bp.
- Funding requires SOFR minus TGCR of at least 3 bp.

Thresholds are illustrative and the sample was already studied. At 1 bp draw fees all integer volatility thresholds from 4 through 6 bp reduced sales, while 7 through 10 bp missed the window. The 6 bp rule was active on 200 days in 2022. Its broad coverage limits claims about precise timing.

## Reproduce

Run `python warning.py` then `python -m unittest` using the [repo inputs](repo_sources.txt). Amounts are USD millions. In the daily log, opening cash includes accrual before calls and P&L is year to date.

[Signals and market inputs](warning_inputs.csv) · [Daily decisions at 1 bp](warning_daily.csv) · [Annual fee scenarios](warning.csv) · [Threshold sweep](warning_thresholds.csv) · [Code](warning.py)
