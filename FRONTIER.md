# A balance sheet frontier for Treasury portfolios

**Joannahenrydi · Treasury Macro Lab · Allocation research**

On a fixed $30m equity base, adding a $3m stressed loss budget moved the highest estimated mean P&L from a 50/50 allocation to 2-year zeros alone. Across 15,000 verification paths the change gave up about $15,800 of estimated 20-session mean P&L and cut stressed expected shortfall by $5.45m. The return difference is small relative to simulation uncertainty.

![Feasible portfolios and the estimated efficiency frontier](frontier.png)

## What the budget buys

All 12 design frontier portfolios held $60m of bonds, $5m cash and $35m repo. Bond exposure sits at the lowest tested level. Smaller books and intermediate reserves could change the result. The table reports verification estimates for portfolios selected on the first 5,000 paths.

| 2Y / 10Y | Hedge | Neutral mean P&L | Stress loss ES95 | Stress sale frequency |
|---|---:|---:|---:|---:|
| 100 / 0 | 75% | $69,910 | $0.67m | 4.00% |
| 50 / 50 | 75% | $76,020 | $2.03m | 1.33% |
| 100 / 0 | None | $85,740 | $2.89m | 7.51% |
| 50 / 50 | None | $101,520 | $8.34m | 7.57% |

**Settlement matters.** For the half long, half short-maturity book hedged at 75%, holding all positive daily hedge settlements in non-interest-bearing escrow until the end raised sale frequency from 1.33% to 7.75%. Negative settlements remain immediately payable. This asymmetric sensitivity isolates cash availability. It does not model a particular margin agreement.

## Which limits change the decision?

All limits are research assumptions. Rank by mean neutral economic P&L at each stressed loss budget. A portfolio enters the frontier only when no feasible alternative offers at least as much mean P&L at equal or lower risk with one strict improvement.

- Of 300 candidates, 164 pass a 10% stressed sale probability ceiling, $40,000/bp initial net DV01 ceiling and $5m allocated capital ceiling. All 12 frontier portfolios passed again on the verification draws.
- Removing the sale ceiling admits 240 but leaves the highest-mean choice unchanged. Removing the DV01 ceiling alone admits 178 and raises its 10Y weight to 75%, with design ES95 of $10.94m.
- Capital equals the larger of 2% of bonds and net DV01 times 100 bp. The $5m ceiling is redundant under the DV01 cap. Its cost still enters P&L.
- An illustrative $3m stress ES95 limit leaves 89 candidates. The design winner has $12,000/bp DV01. ES95 averages the worst 5% of terminal economic losses. A negative value means even this tail averaged a gain under the model.

## Construction and limitations

Cross $60m, $80m and $100m bonds with 0–100% 10Y weights and matched hedge ratios in 25-point steps, plus $0m to $15m cash in $5m steps. Remaining bonds are 2Y. Initial repo equals bonds plus cash less $30m. The model resets weights and hedge size daily without separate rebalancing costs.

Use the [paired block simulations](STRESS_MC.md) with independent refusals. Neutral moves subtract the 2019–25 historical daily mean by tenor. Stress adds 10 bp daily to raw moves and raises haircuts from 5% to 15%. Both use the same draws. The verification set checks Monte Carlo variation within this distribution. It shares the historical data and was inspected during development. It cannot establish predictive performance.

Daily zero price returns equal exp(−tenor × yield change) minus one. Annual assumptions on a 252-session basis are 4%/5% bond carry, 3.5% cash yield, 4% repo plus 10/35 bp weighted FTP and 10% cost of allocated capital. The synthetic short offsets the hedged fraction of price returns and pays the corresponding carry above 4% plus 34 bp annually. Full hedging therefore removes modeled price exposure exactly before costs. Real hedge basis, margin timing and contract rolls could materially change rankings.

Settle hedge and capital flows before calls. Fund cash deficits through repo subject to immediate collateral and rollover checks. Apply the existing forced-sale waterfall. Amounts are USD millions except DV01 in dollars per bp. Nearby rankings can switch within sampling error. The design mean standard error of the unrestricted-by-ES winner is about $12,620. No independent economic forecast or live trading claim is implied.

## Reproduce

Run `python frontier.py` then `python -m unittest` with the [project inputs](repo_sources.txt). The grid contains both samples. The frontier pairs each design choice with its verification and escrow results.

[Code](frontier.py) · [Grid](frontier_grid.csv) · [Paired frontier](frontier.csv) · [Tests](test_frontier.py)
