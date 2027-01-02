# Liquidity spirals and forced deleveraging in Treasury repo

**Joannahenrydi · Treasury Macro Lab · Working paper supplement**

The worst prior year would have suggested a $6m reserve entering 2022. In the combined stress simulation this forced $76.29m of sales over 17 days. Avoiding sales required $23m on the tested grid. This is a hindsight threshold for one path, not a recommended buffer.

![2022 collateral and cumulative liquidation paths](liquidity.png)

## When does the buffer fail?

Start each calendar year with $100m of synthetic constant-maturity 10Y zeroes and $90m of repo. Add a cash reserve from $0m to $35m in $1m steps. Minimize initial cash subject to no forced sale. All amounts below are USD millions.

|Year|Fixed haircut|Dynamic haircut|Add rollover shock|Add market impact|Prior peak budget|Sales using prior peak|
|---|---:|---:|---:|---:|---:|---:|
|2019|0|0|0|0|—|—|
|2020|0|0|0|0|0|0|
|2021|3|6|6|6|0|60.30|
|2022|17|20|23|23|6|76.29|
|2023|7|10|10|10|23|0|
|2024|3|6|6|6|23|0|
|2025|0|1|1|1|23|0|

The prior peak policy uses the largest combined-stress threshold from completed years only. It failed twice in six evaluations and subsequently held excess cash. The stress design itself was chosen retrospectively. Market impact cannot change a zero-sale threshold because it starts only when a sale occurs.

## The 2022 cash waterfall

With $22m in initial cash, the book still sold $335,101 on September 26. The $23m book met all calls in cash, including the largest single call of $7.57m. It finished with $13.93m of its initial $33m equity. Preserving the bond position did not preserve equity.

At the same $30m starting equity, holding $20m cash against $90m debt produced $2.35m of forced sales versus $7.05m after prepaying $20m of debt. Cash could meet the discrete rollover requirement. Without that shock and with identical cash and debt rates the two structures have the same net financing. Comparing different reserve sizes changes starting equity and effective leverage.

Without a reserve the combined scenario forced $87.48m of sales and $0.387m of modeled execution and impact losses. Sale volume is measured at pre-sale marks. Principal repayment is not a P&L expense.

## Daily mechanics and assumptions

1. Reprice surviving inventory with [GSW zero returns and SOFR accrual](REPO.md). Cash and debt accrue at the same effective overnight benchmark over actual calendar days on ACT/360. No new borrowing, purchases, outside deposits or discretionary trades occur. Each January starts a fresh path.
2. The base haircut is 5%. In dynamic scenarios a 20-observation increase in the 10Y zero yield of at least 40 bp raises it to 8%, and at least 75 bp to 12%. It can fall again. On the first 12% day each year, the rollover scenario denies renewal of 10% of debt once. These are assumed lender responses, not observed margin notices.
3. Required repayment is the larger of the collateral deficiency and the refinancing shortfall. Spend cash first. A sale lowers debt but also removes collateral. At 5% haircut and 1 bp execution cost, a $1m collateral deficiency alone requires about $20.04m of sales absent price impact.
4. For fraction f sold, execution costs 1 bp plus an average 25f bp in the feedback scenario. Retained inventory takes a 50f bp markdown, carried into subsequent returns without recovery. Solve by bisection for the smallest sale satisfying both constraints. Stop at exhaustion or nonpositive equity. This represents own-book feedback only. It does not estimate market-wide contagion.
5. The grid contains 2,016 paths including matched-equity prepayment controls and identical zero-buffer cases. No actual dealer haircuts, cash opportunity costs, intraday calls, coupons or repo specialness are modeled. A minimum feasible cash amount does not maximize expected profit.

Run `python liquidity.py` after installing requirements. [Scenario grid](liquidity_grid.csv) · [Selected daily paths](liquidity_daily.csv) · [Annual budgets](liquidity_budget.csv) · [Implementation](liquidity.py). Daily margin is the collateral deficiency, call is total required repayment before cash, and impact includes execution costs. Annual balances reset, so do not compound across years.
