# The value of sitting out a funded Treasury trade

**Joannahenrydi · Treasury Macro Lab · Working paper supplement**

A trader allowed to leave capital unused lost less than the fully invested book in 2022–25. The trade dates were poor, however. The buffered rule committed all its risk budget in January through March 2022 and then sat out 45 months. Its loss was $3.99 million per $100 million of capacity, including $12,600 to unwind in April.

![Cumulative economic P&L](participation.png)

## How much protection came from lower exposure?

|Rule|2005–21 annual bp|2022–25 annual bp|Later deployment|Later idle months|Later drawdown|
|---|---:|---:|---:|---:|---:|
|Always invested|78.18|−262.75|100%|0|−11.36%|
|Flexible size|60.50|−102.74|6.66%|44|−4.11%|
|25 bp hurdle|63.79|−89.99|6.16%|45|−3.60%|
|Hurdle plus buffer|70.30|−99.60|6.16%|45|−3.99%|
|Always idle|0|0|0%|48|0%|

Scale the always-invested policy to the buffered rule's time-weighted average deployment in each window. In 2022–25 that comparison lost just 16.19 bp a year. Lower deployment therefore improved the result by 246.56 bp relative to full size, while the remaining difference cost 83.41 bp. Net improvement was 163.15 bp per year. This retrospective control matches dollars deployed, not maturity weights or DV01. The difference includes timing, composition and transaction costs.

In 2005–21 the buffered book deployed 74.02% on average and earned 12.43 bp more per year than its scaled control. It gave up 7.88 bp per year versus full size. Adding the buffer cut trading months from 63 to 22 in that window but cost 9.61 bp per year versus the hurdle alone in 2022–25.

## Decision rules

Idle means declining to borrow and invest. Unused capacity earns zero incremental P&L and incurs no financing or capital charges. An investor holding interest-bearing cash would need a different benchmark.

- Start from the [capital-constrained selector](ALLOCATION.md). Keep its eligible maturity mixes, 25% DV01 hedge, 4% capital limit, 756-observation trailing estimates and two-observation signal lag. Restrict the mix before scaling to avoid introducing new long-duration choices. Check the full-size ledger against the original every month.
- Evaluate 0%, 25%, 50%, 75% and 100% deployment monthly. Expected economic P&L, the 2% capital floor and costs scale with funded size. The variance penalty scales quadratically. The hurdle subtracts 25 annual bp per deployed dollar from the selection score only.
- The buffered rule holds its prior weights unless the best score improvement divided by twelve exceeds 1 bp times absolute long and short weight changes. Actual trades always cost 1 bp per dollar changed. Positions carry across the sample split. Monthly drawdowns use cumulative economic P&L on a fixed budget. Annual figures divide summed P&L by elapsed ACT/365 years.
- [Sensitivity results](participation.csv) combine hurdles of 0, 25, 50 and 100 bp with switching thresholds of 0, 1 and 2 times modeled costs. Labels h25_b1 and Buffered denote the same run. The higher thresholds are scenarios, not recommendations.

The later window contains only one exit under the buffered rule. Its 45 inactive months cannot establish repeatable forecasting skill. All samples were previously reviewed. Costs are hypothetical and no bank-specific capital model is used.

Run `python participation.py` after `python allocation.py`. [Monthly ledger](participation_monthly.csv) reports weights and signed net returns in decimals. Dates denote the first return date of each month.
