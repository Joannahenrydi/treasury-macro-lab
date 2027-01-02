# From Asset Returns to Balance Sheet Economics
## A Funding-, Hedging- and Capital-Adjusted Framework for Treasury Portfolio Allocation

**Joannahenrydi · Working paper supplement · Treasury Macro Lab**

A 4% capital budget did most of the work in 2022–25. Starting with an asset-based selection rule, imposing the cap reduced annual losses by 68.01 bp. Including the full cost model in selection under that same cap saved another 4.32 bp, or about $43,200 annually per $100 million of constant long exposure. In 2005–21 that second step cost 14.64 bp annually. The case for explicit risk limits is stronger in the later sample than the case for a more elaborate ranking rule.

![Annualized economic results by policy](allocation.png)

## Compare selection rules on the same accounting basis

Every portfolio pays the same unit costs and executes the same proportional DV01 hedge. Only the information in the objective and the feasible set change. Results are annualized arithmetic bp of long market value. Drawdown measures the worst monthly decline from peak cumulative dollar P&L as a percentage of fixed long value.

|Selection rule|2005–21 bp|2022–25 bp|Later drawdown|Later net duration|
|---|---:|---:|---:|---:|
|Equal weights|138.72|−347.66|−15.46%|4.25|
|Asset|129.61|−335.08|−14.33%|2.39|
|Funded|129.98|−323.70|−13.83%|2.36|
|Hedged|121.54|−331.82|−14.25%|2.39|
|Economic|90.49|−288.08|−12.38%|2.29|
|Asset capped|92.82|−267.07|−11.61%|2.16|
|Constrained|78.18|−262.75|−11.36%|2.12|

The split depends on the order of changes. Adding cost awareness first improved the later result by 47.00 bp, then imposing the cap added 25.33 bp. Averaging the two orderings assigns 46.67 bp to the cap and 25.66 bp to the objective. These are comparisons of simulated policies, not causal effects.

## Where the capital went

|2022–25 monthly averages|2Y|5Y|10Y|5Y short overlay|Peak capital allocation|
|---|---:|---:|---:|---:|---:|
|Asset|73.13%|19.38%|7.50%|15.91%|6.75%|
|Asset capped|75.83%|21.04%|3.13%|14.41%|3.98%|
|Constrained|76.46%|21.25%|2.29%|14.10%|3.98%|

The constrained book earned 109.59 bp on assets and 69.22 bp on the short overlay including cash interest. Funding consumed 414.31 bp, hedge friction 4.79 bp, capital 21.58 bp and rebalancing 0.89 bp. All seven books lost money in this period. A fully invested mandate prevents the model from declining the trade.

## Reproducible design

1. Each month choose among 57 long-only 2Y/5Y/10Y zero-coupon allocations in ten-point increments, with at most 80% per node. The equal-weight reference sits outside the grid. Maintain constant target weights until the next monthly decision. Use 756 daily observations ending two trading observations before the first return, execute at the preceding close and carry positions across the sample split.
2. Estimate expected returns from trailing arithmetic P&L divided by elapsed ACT/365 years. Penalize annualized variance by a factor of two, using daily node covariance times 252. Asset uses gross weights. Funded deducts lagged DFF and 10/20/35 bp spreads. Hedged also includes 5Y short returns, DFF income and annual friction of 34 bp per short dollar, and uses net weights for risk. Economic also deducts a 10% incremental hurdle on allocated capital. Each model pays 1 bp on absolute long and short target changes including opening, outside the optimizer.
3. The short equals 25% of long duration divided by five. Capital is the larger of 2% and post-hedge duration times 1%, evaluated at portfolio level. Asset capped and Constrained enforce a 4% ceiling with Asset and Economic objectives respectively. This proxy effectively caps net duration at four years. It does not model regulatory capital, basis risk or internal bank transfer prices.
4. [Sensitivity runs](allocation_sensitivity.csv) change one assumption at a time and reselect weights. In 2022–25 the constrained result ranged from −230.85 bp at a 3% cap to −285.07 bp at 6%. Removing the hedge yielded −289.04 bp and a 50% hedge yielded −222.83 bp. Changes in the hedge also change feasible portfolios. No settings were selected for deployment.

The periods were previously examined. The exercise uses synthetic positions, current-vintage yield data and illustrative financing. Trailing means can be unstable. Constant-maturity drift, collateral, live execution, taxes and liquidity limits are outside scope.

Run `python allocation.py` after the original data download. [Monthly decisions](allocation_monthly.csv) include the information cutoff, weights, charges and signed P&L in decimal units. [Summary](allocation_results.csv) reports weights as fractions and economic contributions in annual bp. See the [single-maturity study](ECONOMICS.md) and [original paper](https://doi.org/10.6084/m9.figshare.35528314.v2).
