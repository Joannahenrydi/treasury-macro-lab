# Cash or repo repayment? The cost of avoiding forced sales

**Joannahenrydi · Treasury Macro Lab · Research note**

At a 50 bp annual spread between repo and cash yields, holding $5m in cash reduced forced sales by $4.51m in 2022 and improved that year's P&L by $11,250. Holding the same reserve every year cost $145,104 in aggregate relative to full prepayment over 2019–2025. Each year starts from a fresh balance sheet.

![Annual P&L and stressed sales](survival.png)

## Fixed equity experiment

Start with $100m in synthetic 10-year Treasuries, $90m in repo and $20m available. Keep C in cash and repay $20m minus C. Debt starts at $70m plus C, so equity always equals $30m. Test 21 cash amounts in $1m steps and four annual cash yield discounts to SOFR (0, 25, 50 and 100 bp, ACT/360, no floor). Only outstanding cash incurs this drag. Repo accrues at SOFR.

Use the [daily feedback scenario](LIQUIDITY.md), including a one-time refusal to renew 10% of outstanding repo in a severe shock. Cash can meet that call directly. Prepayment reduces the size of the call but leaves less cash available to settle it. Sales change subsequent bond exposure, so P&L differences include subsequent market moves alongside carry and execution effects.

## 2022 in hindsight, 50 bp discount

| Cash ($m) | Repayment ($m) | Forced sales ($m) | P&L vs. full repayment of the available $20m |
|---:|---:|---:|---:|
| 0 | 20 | 7.052 | $0 |
| 5 | 15 | 2.537 | +$11,250 |
| 6 | 14 | 2.372 | +$8,632 |
| 20 | 0 | 2.393 | −$12,295 |

The highest P&L occurred at $5m cash, while $6m minimized sales. Every allocation still required sales and lost over $19m. Sales measure turnover at pre-sale marks. They are distinct from losses.

## Could a manager have selected the reserve in advance?

For each year from 2020 through 2025, select the cash amount maximizing mean annual P&L less a penalty on gross forced sales using only completed years since 2019. Test penalties of 0, 100 and 500 bp per dollar sold. This hypothetical preference for avoiding liquidation affects selection only. Report realized P&L without the penalty. Ties after rounding scores to ten decimals in millions favor less cash.

All 12 combinations selected zero cash for 2022. None reduced cumulative sales versus prepayment over the six evaluation years. At a 50 bp yield discount and 500 bp penalty, the rule switched to $5m cash in 2023 and kept it through 2025, costing $79,763 across those three years without avoiding any sales.

The training years before 2022 contained no forced sales at this equity level. The tie convention matters at zero spread. One binding stress year cannot establish a stable reserve target or estimate future crisis probabilities. The rollover shock, execution model and cash discounts are illustrative. The walk-forward exercise reuses historical data examined during research.

## Replication

Run `python survival.py` and `python -m unittest` from the repository root with the project dependencies. Inputs follow the [repo data manifest](repo_sources.txt).

- [588 annual paths](survival.csv) in USD millions, drag in bp
- [72 forward decisions](survival_forward.csv) with incremental P&L and sales avoided relative to prepayment
- [Simulation](survival.py) and [regression tests](test_survival.py)
