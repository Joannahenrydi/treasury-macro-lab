# What drove Treasury losses, and which hedges helped?

**Joannahenrydi** · Treasury Macro Lab · v1.0.0 · 31 December 2026 · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

**Duration exposure explains most of the curve strategy's advantage.** From 2022 through 2025, Strategy C lost 9.01% after financing and trading costs. The eight-year benchmark lost 19.48%. Matching C's average exposures at three maturities explains 8.32 of the 10.48 percentage points separating them. The remaining 2.16 points are too uncertain to establish repeatable timing skill.

[Portfolio design](#design) · [Funding](#funding) · [Timing tests](#inference) · [Survey regimes](#regimes) · [Stress tests](#stress) · [Hedge optimization](#optimization)

## Where the losses came from

In 2022 the benchmark lost **$16.31 million per $100 million of opening capital**. First-order yield changes cost $17.95 million. Accretion added $2.64 million, roll-down $0.02 million and convexity $0.50 million. Financing absorbed $1.53 million. The attribution resets capital at the start of the year. Rounding accounts for small differences.

### Evaluation window, 2022–2025

|Strategy|Total %|CAGR %|Sharpe|Max drawdown %|Daily ES %|Turnover|Duration|
|---|---:|---:|---:|---:|---:|---:|---:|
|Benchmark|−19.48|−5.33|−0.59|−24.45|1.28|0|8.00|
|A Trend|−21.51|−5.93|−0.96|−22.73|1.25|28.79|5.16|
|B Macro|−14.51|−3.88|−0.46|−19.99|1.29|2.48|7.43|
|C Curve|−9.01|−2.35|−0.55|−12.95|0.69|10.27|3.83|
|D Combined|−12.90|−3.43|−0.65|−15.73|0.79|21.02|4.92|

All five books lost money. D cut drawdown relative to the benchmark, but its Sharpe ratio fell. Its short overlay contributed 2.64 points and total trading costs consumed 0.74 points. Annualized long financing averaged 4.16% across books. Short cash income is included in hedge P&L.

![Funded wealth by window](wealth.png)

### What protection cost during rallies

|Calendar return %|Benchmark|A|B|C|D|
|---|---:|---:|---:|---:|---:|
|2008|17.18|9.33|16.12|20.27|9.32|
|2013|−6.30|−5.31|−3.81|−4.81|−4.49|
|2020|10.16|8.55|11.45|5.44|7.86|
|2022|−16.31|−11.41|−10.40|−8.96|−9.72|
|2023|−1.39|−2.93|−1.29|−0.43|−1.12|

D saved 6.59 points in 2022 but gave up 7.86 in 2008. Calendar returns include days outside each crisis. Over 2005–21 the benchmark and D earned annualized returns of 3.91% and 2.75%, with Sharpe ratios of 0.59 and 0.63. [All years and attribution](results.csv)

<a name="design"></a>
## Portfolio design and data

We start with $100 million in simulated capital. Data from 2000 onward warm up the signals. Daily evaluation covers 5,253 observations in 2005–25. The initial study reserved 2022–25 for evaluation. Subsequent analyses reuse this history and are exploratory. Prospective validation remains outstanding.

**Pricing.** We interpolate continuously compounded [Federal Reserve GSW zero yields](https://www.federalreserve.gov/data/nominal-yield-curve.htm) linearly in maturity. Adjacent 2Y, 5Y and 10Y nodes receive market weights that deliver target duration. For remaining maturity u = T − Δ, the return is exp(T × old yield at T − u × new yield at u) − 1. We first accrue at the original yield, then roll along the old curve. On that rolled value, the first two price terms are −uΔy and (uΔy)²/2. Higher orders enter the residual. Opening net weight times maturity gives key rate duration (KRD).

For an illustrative $100 million book with duration 8 and convexity 75, DV01 is $80,000 per bp. A 50 bp rise gives −$4 million plus $93,750, or −$3,906,250. The actual benchmark holds 40% in 5Y and 60% in 10Y zeroes. Its convexity is 70 and the engine reprices it fully.

**Information set.** We use 104 archived [Philadelphia Fed SPF surveys](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/median-forecasts) from their [publication dates](https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/spf-release-dates.txt). Columns ending in 2 and 6 refer to the current quarter and four quarters ahead. A signal at close t trades at close t+1 and first contributes to the return dated t+2. GSW and [effective federal funds rates](https://fred.stlouisfed.org/series/DFF) use downloaded vintages, so revisions and publication delays remain a limitation. [Annual PCA](pca.csv) fits changes in 1Y, 2Y, 5Y and 10Y yields through the prior December. Component signs are arbitrary. PCA is diagnostic only.

**Allocation.** A, B and C target six years plus four times their signal.

- A takes the negative sign of the 63-session change in the 10Y yield.
- B averages three signs. Higher projected unemployment, four-quarter-ahead CPI inflation below 2.5%, and lower projected bill rates each favor duration.
- C standardizes the 10Y minus 2Y yield and the 10Y yield minus the four-quarter-ahead bill forecast using expanding windows of at least 756 observations. Clip each z-score to ±2 and divide their sum by four. The second spread includes policy expectations and cannot isolate an ACM term premium.
- D applies the same duration mapping to the mean signal, then shorts synthetic 10Y zeroes to cap duration at 6% divided by annualized 63-session volatility of daily 10Y yield changes. This cap addresses parallel risk.

**Costs and metrics.** Long exposure costs prior-observation DFF plus 10 bp on ACT/365. Short proceeds earn DFF. Initial purchases and absolute changes in target weights cost 1 bp per dollar. Constant-maturity rolls, drift, security borrowing, margin and futures basis are omitted. Returns measure funded P&L on risk capital. Annualization uses 252 sessions. Sharpe uses the funded daily mean divided by daily volatility times √252. ES is mean loss in the worst 2.5% of days. Turnover counts both sides. In results.csv, carry through cost are contributions in percentage points of starting capital and fund% is annualized financing expense.

<a name="funding"></a>
## Funding and duration matching

|Book|Mean duration|Matched return %|Active gap (pp)|Flat break-even %|Spread vs DFF (bp)|
|---|---:|---:|---:|---:|---:|
|Benchmark|8.00|−19.48|0.00|−1.30|−531|
|A|5.16|−13.59|−7.92|−1.93|−595|
|B|7.43|−18.31|+3.79|0.20|−382|
|C|3.83|−11.17|+2.16|1.76|−226|
|D|4.92|−13.25|+0.35|0.67|−335|

C's static comparator lost 11.168%. The gap from the benchmark to that comparator was 8.316 points, about 79% of the total advantage. C added another 2.163 points after costs. B had the largest active gap. D added only 0.35 points, leaving little room for additional friction.

[Matched controls](controls.csv) hold each window's average net node weights and average short fraction constant. This matches average KRD at each maturity. The static book pays initial entry costs only at inception. Each window starts at unit wealth with existing positions carried in. The active gap includes compounding, timing and costs. The reported cost drag is a separate counterfactual and should not be subtracted again.

[Pre-2022 weights](frozen.csv) use 2005–21 averages throughout 2022–25. C's frozen comparator had duration 5.61 and lost 14.77%. The 5.77-point dynamic advantage includes the change in average duration between windows. It overlaps with the earlier comparison.

### Financing sensitivity

The [805 scenarios](funding.csv) vary only the long borrowing spread. Short income and trades remain fixed. Columns show total spreads relative to DFF. The original assumption is +10 bp.

|C vs DFF|−50bp|0bp|+10bp|+25bp|+50bp|+100bp|+200bp|
|---|---:|---:|---:|---:|---:|---:|---:|
|Net %|−6.79|−8.64|−9.01|−9.55|−10.45|−12.23|−15.67|
|Max drawdown %|−11.35|−12.69|−12.95|−13.35|−14.00|−15.30|−17.84|

For daily returns g after fees but before long financing, solve ∏(1 + g − fΔ) = 1 by bisection using ACT/365 fractions Δ. Solve separately for constant f and for a constant spread over lagged DFF. A negative flat threshold means even zero-cost borrowing leaves a loss. These are historical break-even levels, not market quotes.

|Year|C net %|Break-even annual rate %|
|---|---:|---:|
|2008|20.27|20.45|
|2013|−4.81|−4.72|
|2020|5.44|5.76|
|2022|−8.96|−7.63|
|2023|−0.43|4.69|

Free borrowing would still have left C underwater in 2022. In 2023 a fixed rate below 4.69% would have produced a gain.

<a name="inference"></a>
## Can the timing premium be repeated?

|Period|Gap (pp)|95% interval (pp)|Annual mean|Mean p|Annual intercept [95% CI]|Intercept p|
|---|---:|---:|---:|---:|---:|---:|
|2005–2021|+23.82|[−4.27, 74.41]|+0.89%|0.101|+0.82% [−0.09%, 1.73%]|0.078|
|2022–2025|+2.16|[−1.84, 5.92]|+0.60%|0.279|+0.49% [−0.59%, 1.58%]|0.372|

The 998 later observations support outcomes ranging from a 1.84-point shortfall to a 5.92-point gain at the 21-session block length. The cumulative gap compares terminal wealth. Daily means and intercepts are annualized arithmetically. The later regression explains 8.14% of daily active return variance. Its intercept is about 0.11 percentage points below the annualized active mean.

### Sensitivity to block length and HAC lag, 2022–25

|Days|95% gap interval (pp)|Mean p|Annual intercept 95% CI|Intercept p|
|---|---:|---:|---:|---:|
|5|[−2.14, 6.41]|0.311|[−0.66%, 1.65%]|0.404|
|21|[−1.84, 5.92]|0.279|[−0.59%, 1.58%]|0.372|
|63|[−1.33, 5.76]|0.238|[−0.56%, 1.55%]|0.361|

[Bootstrap](bootstrap.csv) uses 10,000 circular draws per window and block length. We jointly sample returns, weights, node returns and funding, re-estimating the static weights on each draw. The interval uses the 2.5th and 97.5th percentiles of the compounded gap. The two-sided mean test compares absolute centered bootstrap deviations with the absolute observed daily mean, using a plus-one correction.

[Factor regressions](regression.csv) explain C minus the matched return in daily bp. Level is the mean change across 2Y, 5Y and 10Y yields. Slope is the change in 10Y minus 2Y. Curvature is the change in twice 5Y minus 2Y and 10Y. OLS uses an intercept, Bartlett Newey–West errors, n/(n−k) correction and normal inference conditional on the fitted control. Static betas capture linear exposures only.

We chose C after seeing historical results. These tests do not correct for strategy selection. Block boundaries do not regenerate trades, and regimes may not be exchangeable. Do not budget positive timing returns on this evidence alone.

<a name="regimes"></a>
## Does the survey outlook matter?

|2022–25 outlook|Days|Releases|Spells|Annual active mean|Gap contribution (pp)|
|---|---:|---:|---:|---:|---:|
|Goldilocks|781|13|2|+1.056%|+2.993|
|Reflation|0|0|0|—|—|
|Stagflation|0|0|0|—|—|
|Slowdown|217|4|2|−1.035%|−0.830|

All of C's later advantage arose during forecasts of faster growth and non-rising inflation. C still earned an annualized arithmetic −1.65% in that group versus −2.71% for its control. The annualized active means differed by 2.09 points across observed groups, but Slowdown had just four releases. All six later comparisons failed the [minimum sample rule](REGIME_PLAN.md). Blanks indicate unavailable tests. Counts include the prior year's release in force at the start of the window. Forecasts overlap.

|2005–21 outlook|Releases|Spells|Annual active mean|
|---|---:|---:|---:|
|Goldilocks|14|6|+0.851%|
|Reflation|21|11|+0.876%|
|Stagflation|20|9|+1.520%|
|Slowdown|14|4|+0.013%|

The largest earlier contrast was Stagflation minus Slowdown at 1.507 points per year, with raw p = 0.236. All six adjusted p-values were 1.000. We kept the trading rules unchanged.

[Survey calendar](regime_calendar.csv) compares fourth versus first future quarter CPI forecasts (CPI6 against CPI3) and annualized real GDP growth implied by median levels, using (RGDP6/RGDP5)⁴ − 1 and (RGDP3/RGDP2)⁴ − 1. Ties count as non-rising. Rising growth with non-rising or rising inflation maps to Goldilocks or Reflation. Non-rising growth with rising or non-rising inflation maps to Stagflation or Slowdown. These are forecast directions. In November 2025, for example, projected inflation eased from 2.6% to 2.5% while growth rose from 1.57% to 1.69%. We carry releases forward with the same two-observation delay.

[Conditional results](regimes.csv) use one matched portfolio per window. Contributions sum daily changes in the wealth gap, preserving compounding. [Pairwise tests](contrasts.csv) aggregate signed, demeaned daily scores divided by group size at each release. We use one-release Bartlett HAC errors, a two-sided normal approximation, at least five releases per side and Holm correction across twelve slots, assigning skipped tests p = 1 internally. Sparse histories and prior strategy selection limit inference.

<a name="stress"></a>
## Curve shocks and hedge trade-offs

![Equal DV01 reductions under five shocks](stress.png)

The snapshot uses opening weights for the return dated December 31, 2025, measured at the December 30 close. Each book has $100 million of capital. P&L below is in USD millions before any new hedge. D retains its existing overlay.

|Book|Parallel up|Bear steepener|Bear flattener|Bull steepener|Bull flattener|
|---|---:|---:|---:|---:|---:|
|Benchmark|−7.66|−6.76|−2.89|+2.98|+7.39|
|A|−9.52|−9.52|−2.47|+2.53|+10.52|
|B|−7.04|−5.84|−3.03|+3.13|+6.34|
|C|−5.37|−3.35|−3.42|+3.54|+3.52|
|D|−7.31|−6.24|−2.97|+3.07|+6.79|

The 2Y and 10Y shocks in column order are (+100,+100), (+25,+100), (+100,+25), (−100,−25) and (−25,−100) bp. Linear interpolation gives 5Y changes of +100, +53.125, +71.875, −71.875 and −53.125 bp.

C's DV01 was $55,308 per bp. A parallel 100 bp rise produced −$5.531 million from duration, +$164,814 from convexity and −$3,565 from higher orders. Full losses were $4.359 million at 5Y and $1.010 million at 10Y. No exposure sat at 2Y.

### The price of protection

Each overlay removes $13,827 per bp. All dollar columns below use units of $10,000. Scenario entries show changes in P&L relative to C after opening costs. Negative numbers measure gains surrendered in a rally.

|Short|Market value|Bear steepener|Bear flattener|Bull steepener|Bull flattener|
|---|---:|---:|---:|---:|---:|
|2Y|6,914|+33.79|+136.21|−140.35|−35.35|
|5Y|2,765|+72.21|+97.34|−101.47|−74.72|
|10Y|1,383|+131.44|+34.00|−35.14|−145.56|
|Pro rata|2,500|+83.58|+85.18|−88.73|−88.32|

A 2Y hedge creates −$13,827 per bp at the short end. The 10Y hedge takes that node to −$3,210 per bp. Pro rata scaling preserves the original curve profile and limits the larger of the two bearish twist losses to $2.566 million. A 10Y short offers the strongest bear-steepener protection. Including the parallel scenario favors the 2Y short on maximum loss, but it needs the most capital in short positions.

[Historical shocks](stress_history.csv) apply each shock separately to 5,253 opening portfolios. For C in 2022–25, the median bear-steepener loss was $1.703 million and the largest was $3.629 million. With a 10Y hedge these fell to $0.823 million and $2.267 million. The distribution reflects changing exposures, not scenario probabilities.

[Node detail](stress.csv) recovers market weights as KRD divided by maturity T. Dollar P&L is market value times [exp(−TΔy) − 1]. Net P&L deducts 1 bp of new short market value. The shocks are instantaneous and exclude financing, margin and borrow constraints.

<a name="optimization"></a>
## Can optimization improve on proportional hedging?

**The simple hedge captured most of the volatility reduction.** In 2022–25 proportional hedging reduced C's annualized volatility from 4.146% to 3.109%. The lowest realized volatility, 3.098% under the risk budget, improved on that by just 0.012 percentage points using unrounded data. Minimax delivered the smallest drawdown and loss, but required average shorts of almost 48% of capital and created a net short at one or more nodes on 53% of days.

|Overlay on C|Total return %|Annual vol %|Daily ES %|Max drawdown %|Annual hedge fee (bp)|Mean short % of NAV|Days with a net short node %|
|---|---:|---:|---:|---:|---:|---:|---:|
|None|−9.005|4.146|0.692|−12.951|0.00|0.00|0.0|
|Pro rata|−7.056|3.109|0.519|−10.061|2.57|25.00|0.0|
|Minimum variance|−7.163|3.118|0.523|−10.192|2.44|24.80|3.0|
|Minimum CVaR|−6.751|3.123|0.519|−9.794|3.17|28.73|3.5|
|Minimax|−6.312|3.196|0.522|−9.700|2.12|47.93|53.0|
|Cost aware|−7.076|3.124|0.524|−10.109|1.44|24.29|11.3|
|Risk budget|−7.045|3.098|0.519|−10.078|2.82|23.64|0.0|

The cost-aware rule cut annual hedge fees by 1.13 bp versus proportional hedging. During 2005–21 C gained 81.61% without protection, compared with 55.65% pro rata and 54.50% under minimax. Minimax also incurred 15.17 bp of annual hedge fees in that earlier window. A choice based only on the later drawdown would miss the cost of protection during rallies.

### Daily selection and execution

For each return dated t, the existing C weights are known at t−2. We estimate risk from 252 daily node returns through t−2, net of cash interest, and trade at the t−1 close. All overlays remove 25% of opening DV01. Pro rata shorts one quarter of each position. The other rules exhaustively evaluate 66 ways of splitting the DV01 reduction across 2Y, 5Y and 10Y in ten-percentage-point steps. Divide each assigned duration reduction by its maturity to obtain a positive short market weight. Grid optima are conditional on this resolution. Net short nodes are permitted. No gross leverage cap is imposed.

- **Minimum variance** minimizes estimated daily variance of net positions.
- **Minimum CVaR** minimizes the empirical mean loss in the worst 2.5% of the estimation sample, weighting the seventh loss by 0.3 for 252 days.
- **Minimax** minimizes the largest instantaneous loss across all five shocks before trading costs. The parallel increase can dominate this objective.
- **Cost aware** minimizes estimated daily standard deviation plus one day's rebalancing expense, using a unit penalty on fees.
- **Risk budget** minimizes squared deviations of the three signed variance shares from one third each. For net weights v and covariance S, node i contributes vᵢ(Sv)ᵢ divided by vᵀSv. Equal contributions need not be attainable.

The [daily ledger](hedge_daily.csv) starts from C's funded net return, subtracts short positions times node returns in excess of lagged DFF cash interest, then deducts 1 bp of absolute short weight changes including entry. We carry positions across the window boundary. The [comparison](hedge_results.csv) reports annualized hedge turnover, incremental fees and realized daily ES using the same quantile convention as the original study. The [final snapshot](hedge_snapshot.csv) shows short weights as fractions of NAV, remaining DV01 in USD per bp on $100 million, and instantaneous scenario returns in percent before new fees. Unlike the one-off stress comparison, the daily ledger pays only for changes in existing hedges.

On the final date, four rules selected a 5Y short worth 27.65% of NAV. Minimax selected a 2Y short worth 69.14%. This is a historical simulation using synthetic zeroes. The exercise reuses known periods, omits execution constraints and provides no evidence of live trading performance.
