# Does the curve strategy travel back to the 1970s?

**Joannahenrydi · Treasury Macro Lab**

Adding earlier years weakens the case for a stable timing advantage. Keeping the original December 2025 anchor gives 12 disjoint four-year blocks. Just two ended with higher 10Y zero yields. Lower average duration helped in both, but the residual changed sign.

| Period | Change in 10Y zero (bp) | Exposure (pp) | Remainder (pp) |
|---|---:|---:|---:|
| 1976–79 | +232 | +3.25 | +5.67 |
| 1978–81 | +583 | +14.37 | −1.78 |
| 1994 alone | +174 | +0.48 | −0.72 |
| 1991–94 | −41 | +1.26 | +3.73 |
| 2022–25 | +267 | +8.21 | +0.43 |

The first two rows overlap. The 1994 selloff sits inside a four-year fall in yields. Counting that year as a separate rising four-year block would reverse its classification.

![Historical matched return differences](history_curve.png)

## Sensitivity to the calendar

| Last December | Rising blocks ending in | Positive remainders |
|---|---|---:|
|2025|1981, 2025|1/2|
|2024|1980, 2016, 2024|2/3|
|2023|1979, 1983, 1999, 2015, 2023|4/5|
|2022|1978, 1982, 1990, 2006, 2018, 2022|5/6|

Blocks are disjoint within each row only. Across 565 overlapping monthly endpoints, median exposure was +1.36 pp when yields rose and −1.15 pp when they fell. Median remainders were +0.88 and +0.72 pp respectively. Of 185 rising windows, 124 had positive remainders. Using only the 10Y minus 2Y slope gave 121. These counts share observations and cannot establish alpha.

## What changed from the original study?

The archived [Federal Reserve fitted curves](https://www.federalreserve.gov/data/nominal-yield-curve.htm) include all four required nodes from August 1971. The original [Philadelphia Fed survey](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/survey-of-professional-forecasters) TBILL6 field first has data in 1981. To avoid splicing rules, substitute the 1Y zero yield for that forecast throughout. The original [Strategy C attribution](ROLLING.md) remains unchanged. Across 205 shared month ends the remainder correlation is 0.92, yet the 2022–25 proxy remainder is +0.43 pp versus +2.16 pp originally.

Target duration equals six plus the expanding standardized 10Y–2Y and 10Y–1Y slopes, each clipped at ±2 after 756 observations. The alternative doubles the first score. Lag targets two closes and interpolate between adjacent 2Y, 5Y and 10Y synthetic zeros. Reprice aged bonds daily using the original engine. Deduct lagged [DFF](https://fred.stlouisfed.org/series/DFF) plus 10 bp and 1 bp per unit of weight turnover. Use continuous positions with no fresh entry fee at window boundaries. Returns begin January 1975.

Compound each ledger separately. Exposure equals the return on the window's hindsight mean weights less the eight-year benchmark. The remainder equals dynamic less matched return and includes costs and path effects. Fitted historical curves are current-vintage estimates. No observed bond trades or real-time forecasts are claimed.

Run `python history_curve.py` after `python research.py` and `python rolling.py`. [Results](history_curve.csv) include both rules, all month-end four-year windows and calendar years. [Source](history_curve.py)
