# When does a Treasury portfolio have to sell?

**Joannahenrydi · Treasury Macro Lab · Monte Carlo and reverse stress tests**

Under a 200 bp upward rate overlay and a 15% repo haircut, doubling cash from $10m to $20m reduced forced sales frequency from 67.55% to 66.94%. Keeping $10m cash and switching half the 10-year exposure to 2-year zeros reduced it to 11.57%. The mix cuts initial duration from ten to six years. This is a risk reduction experiment with no claim about relative returns.

![Forced sales frequency and tail volume](stress_mc.png)

## What binds first?

Start with $100m bonds, cash C, debt $70m + C and equity $30m. Holding extra cash here means forgoing debt repayment. At a single settlement with haircut h, marked bonds V and fraction w of repo refused, the call is the larger of the collateral shortfall and refused debt, floored at zero. Sales begin when either condition holds:

- **Rollover** — w exceeds C / (70 + C). With $10m cash, the boundary is 12.5%. With $20m it rises to 22.22%.
- **Collateral** — (1 − h)V falls below $70m. For the 10-year zero, the upward shock boundary in bp is 1,000 × ln[100(1 − h)/70]. It falls from 305.38 bp at a 5% haircut to 194.16 bp at 15%. Extra debt-funded cash cancels out of this test.

These boundaries apply before any previous calls. In a sequence, collateral calls can use up cash before a lender withdraws. Among 16,002 combined paths without a withdrawal, exactly the same 62.50% triggered sales at every reserve level. The combined shock pushes the portfolio past a threshold that either isolated stress seldom crosses.

## Results with $10m cash

| Scenario | Paths with sales | Mean sales ($m) | Sales ES95 ($m) | Peak gap ES95 ($m) |
|---|---:|---:|---:|---:|
| Historical blocks | 9.86% | 0.30 | 4.51 | 4.51 |
| Add 200 bp | 10.20% | 0.33 | 4.85 | 4.80 |
| Raise haircut to 15% | 9.88% | 0.30 | 4.51 | 4.51 |
| Both shocks | 67.55% | 6.65 | 24.35 | 8.84 |
| Both plus higher impact | 67.55% | 7.36 | 26.86 | 8.82 |
| Both, equal 2Y/10Y weights | 11.57% | 0.42 | 5.77 | 5.77 |

ES95 averages the largest 1,000 observations of each metric separately. Sales measure cumulative volume at pre-sale marks. Peak gap measures the largest daily call left after cash, before selling. Selling collateral reduces borrowing capacity, so sales can far exceed the gap. Higher market impact affects execution after the first breach and leaves its frequency unchanged. Neither tail measure is a portfolio loss.

## Simulation design and limits

- Seed 73109. Reuse 20,000 paths across all 30 configurations. Each concatenates four independently sampled five-session blocks of paired 2Y and 10Y daily GSW zero yield changes from 2019–2025. Blocks preserve short-run co-movement but break dependence across joins.
- Overlay 10 bp per session on both yields for rate stress. Reprice by exp(−tenor × yield change) at constant tenor. The mix resets to equal weights each session without rebalancing costs. Exclude carry, cash interest, funding accrual and discretionary new draws to isolate collateral mechanics.
- Independently assign a 20% chance of one refusal per path, uniform session and uniform 5–20% of outstanding debt. The draw produced 3,998 events. All scenarios include this risk. Haircuts are fixed from session one at 5% or 15%.
- Apply the [liquidation waterfall](LIQUIDITY.md) daily with a 1 bp fee and impact coefficient 0.005, rising to 0.025 in the illiquid case. Full liquidation can leave unpaid debt. No simulated terminal equity was nonpositive.
- Frequencies are conditional on illustrative assumptions. The combined $10m estimate has a Monte Carlo standard error of 0.33 percentage points. This excludes uncertainty about shock sizes, lender behavior and the historical sample. Independent withdrawals omit possible clustering with market stress. Zero observations do not establish safety.

## Replication

Run `python stress_mc.py` and `python -m unittest` from the repository root using the [existing inputs](repo_sources.txt). CSV amounts are USD millions. Probabilities are fractions. Reverse test withdrawal levels are percentages.

[Simulation](stress_mc.py) · [Results by withdrawal status](stress_mc.csv) · [Reverse boundaries](stress_reverse.csv) · [Tests](test_stress_mc.py)
