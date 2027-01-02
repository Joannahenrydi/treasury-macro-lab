# The economics of Treasury carry trades
## Repo funding, term premia and leverage

**Joannahenrydi · Treasury Macro Lab · Working paper supplement**

The simulated 10Y zero lost money relative to overnight funding in both 2022 and 2023 for different reasons. In 2022 price losses overwhelmed positive carry. In 2023 the price rose, but the gain covered less than a third of the financing shortfall.

|10Y annualized bp|2022|2023|
|---|---:|---:|
|Zero accretion|299.40|397.88|
|Roll-down|−0.16|−9.12|
|SOFR expense|−165.03|−506.88|
|Net carry|134.21|−118.12|
|Price change including convexity|−2,204.46|33.87|
|Total excess P&L|−2,070.24|−84.25|

![Annual carry and excess returns](repo.png)

## How much did the funding benchmark matter?

From April 2, 2018 through December 2025, annualized SOFR expense was 263.30 bp, compared with 261.56 for TGCR and 261.58 for BGCR. Switching the reference alone saves less than 2 bp annually on average. These are market benchmarks. A specific bond, counterparty or term transaction could fund at a different rate.

|2022–25 annual bp|2Y|5Y|10Y|
|---|---:|---:|---:|
|Net carry after SOFR|−45.91|−59.50|+7.47|
|Price change|−132.54|−287.97|−608.56|
|Total excess P&L|−178.45|−347.47|−601.09|
|Intervals with negative carry|76.95%|73.65%|51.10%|

The 10Y book produced the most carry but the lowest total return. The annualized mean weights calendar days through accrual. The frequency column counts curve intervals equally.

## Term premium and overnight carry

Group intervals by the prior curve date's [New York Fed ACM estimate](https://www.newyorkfed.org/research/data_indicators/term-premia-tabs) at the corresponding tenor. For 10Y, carry averaged 106.08 bp when the estimate was positive and 61.11 bp otherwise. For 5Y the relationship reversed, at −14.40 and +9.28 bp. The model estimate is a different quantity from short-horizon carry. These are retrospective groups using downloaded estimates with possible revisions, no publication-lag reconstruction and no causal interpretation. [Group counts and returns](repo_premium.csv)

## Leverage and liquidity

For leverage L, debt is (1 − 1/L) times starting market value. [Equity scenarios](repo_leverage.csv) calculate L times asset return less (L − 1) times borrowing expense. At 10x in 2023 the 10Y book earned −3.36% on equity at SOFR, falling to −5.64% at SOFR + 25 bp and −7.92% at SOFR + 50 bp. These arithmetic sensitivity calculations assume constant exposure and replenishable capital. They do not simulate survival or forced sales.

Consider $100m of 10Y collateral financed with $90m of debt. A parallel 100 bp rise cuts collateral to $90.484m under exact exponential repricing. The $9.516m loss consumes 95.16% of opening equity. If the minimum haircut rises from 5% to 8%, allowable debt falls to $83.245m. The borrower needs **$6.755m in cash** to pay down the difference, compared with $4.040m if the haircut stays at 5%. The repayment is a liquidity requirement, not a second P&L loss. Initial equity exceeds the initial minimum haircut in this example.

[144 stress cases](repo_stress.csv) vary tenor, gross leverage, instantaneous yield shock and required haircut. Calls equal max(0, debt − shocked collateral × (1 − new haircut)). No external collateral, financing accrual during the shock, netting or liquidation costs are assumed.

## Replication and limits

Install requirements and run `python repo_analysis.py`. [Input hashes](repo_sources.txt) and [annual results](repo_results.csv) accompany the code. The [NY Fed secured rates file](https://markets.newyorkfed.org/api/rates/secured/all/search.csv?startDate=2018-04-02&endDate=2025-12-31) supplies 1,936 effective dates. Accrue the last effective overnight rate over each calendar day up to, excluding, the next valuation date on ACT/360. Aggregate those days into 1,937 [GSW](https://www.federalreserve.gov/data/nominal-yield-curve.htm) curve intervals. The final rate does not accrue beyond the sample. This is realized financing attribution, not a same-day trading signal.

The base case charges SOFR against the full dollar of long exposure to measure excess return over cash. It excludes haircut capital, trading costs, hedges and FTP overlays. Net carry is zero accretion plus roll less financing. Price P&L is the residual from full repricing after accretion and roll. Annual figures sum daily P&L per fixed dollar of exposure and divide by elapsed ACT/365 years. The 2018 row starts in April. These synthetic constant-maturity zeroes are not individual repo trades.
