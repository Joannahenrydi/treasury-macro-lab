# Does the Treasury maturity ranking survive balance-sheet costs?

**Joannahenrydi · Working paper supplement**

For 2022–25, yes, on equal long market value. The 2Y book ranked first at every stage, but all three lost money after financing. In 2023 alone, the leader changed from 10Y to 2Y. The original instantaneous hedge stress test addressed protection against shocks. This separate exercise measures funded holding economics.

![Return bridge](economics.png)

## Annualized P&L in basis points of long market value, 2022–25

|Maturity|Asset|After funding|Hedge P&L|Hedge expense|After hedge|Capital charge|Economic P&L|
|---|---:|---:|---:|---:|---:|---:|---:|
|2Y|227.86|−183.77|34.28|3.40|−152.89|20.00|−172.89|
|5Y|58.84|−362.79|85.70|8.50|−285.59|37.50|−323.09|
|10Y|−194.78|−631.41|171.40|17.00|−477.01|75.00|−552.01|

The long end benefited most from short hedge gains. Its asset loss and funding bill still dominated. At $100 million of constant long market value, one annualized basis point equals $10,000 per year.

**2023 illustrates the mechanism.** The 10Y asset beat the 2Y by 2.98 bp. The 25 bp incremental funding spread erased that lead. After hedging, 10Y led by just 0.47 bp. A 55 bp incremental capital charge left 2Y ahead by 54.53 bp. The baseline leader changed in three of 21 calendar years, from 10Y to 5Y in 2015 and from 10Y to 2Y in 2016 and 2023.

## Assumptions and sensitivity

- Reprice constant-maturity synthetic zeroes with [GSW curves](https://www.federalreserve.gov/data/nominal-yield-curve.htm). Sum daily P&L per dollar of constant exposure and divide by elapsed ACT/365 years. These are arithmetic rates, distinct from the main study's compounded strategy returns. Initial and long roll costs are excluded.
- Fund the entire long position at lagged [DFF](https://fred.stlouisfed.org/series/DFF) plus illustrative 10/20/35 bp tenor spreads. This simplified FTP proxy is not an observed repo curve or a bank policy. See the [Federal Reserve FTP guidance](https://www.federalreserve.gov/supervisionreg/srletters/sr1603.htm) for context only.
- Short 5Y zeroes equal to 10%, 25% or 50% of long value respectively, removing 25% of each book's DV01. Cash earns DFF. Deduct 10 bp annual borrow and 24 bp annual execution per short dollar, assuming monthly two-way replacement at 1 bp per side. This stylized overlay allows cross-tenor risk and separate gross legs even for 5Y. Actual netting, collateral and execution may differ.
- Allocate the larger of 2% of assets or the first-order loss on a parallel 100 bp rise after hedging. Charge 10% on this proxy as an incremental hurdle above funding. This is a stress budget, not regulatory capital. No balance-sheet netting, taxes or internal liquidity limits are modeled.
- The denominator matters. Hedged P&L before capital charges divided by allocated capital gives −76.44%, −76.16% and −63.60% respectively in 2022–25. The 10Y loss looks smallest on this basis because it receives more capital. This ratio is not a bank-calibrated RAROC.

[54 settings per period](economics_grid.csv) combine spreads of 10/10/10, 10/20/35 or 10/35/70 bp, DV01 cuts of 0/25/50%, incremental hurdles of 0/10/15% and borrow fees of 10/50 bp. With zero hedge, borrow assumptions coincide. All 54 kept 2Y ahead of 5Y and 10Y in 2022–25. Across 2005–25, 10Y led in 50 settings and 5Y in four. These are sensitivity counts, not probabilities.

Run `python economics.py` after the main study. [Annual and pooled results](economics.csv) include the separate cost components.
