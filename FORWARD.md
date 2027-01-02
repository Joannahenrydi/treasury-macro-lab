# Does a forward-looking Treasury model improve the decision to invest?

**Joannahenrydi · Treasury Macro Lab · Working paper supplement**

The macro rule stayed fully invested until October 2022. The trailing rule exited after March. On $100 million of capacity, those two portfolios lost $8.33 million and $3.99 million respectively in 2022, including closing costs. Neither returned to the market through December 2025. The later window measures one difficult exit and prolonged inactivity.

![Cumulative economic P&L by decision rule](forward.png)

## Portfolio outcomes

Annual economic P&L in bp of fixed capacity. Drawdowns use monthly cumulative dollar P&L. RMSE pools one-month yield changes across the three nodes, in bp.

|Rule|2005–21 annual bp|2022–25 annual bp|Later deployment|Later drawdown|Later yield RMSE|
|---|---:|---:|---:|---:|---:|
|Trailing|70.30|−99.60|6.16%|−3.99%|—|
|Carry|79.96|−146.15|22.86%|−6.27%|32.52|
|Curve|76.42|−156.29|20.81%|−6.26%|32.59|
|Macro|94.18|−208.05|20.81%|−8.33%|32.89|

Adding SPF forecasts to the curve model gained 17.76 bp annually in the earlier window and lost 51.76 bp annually in the later one. Curve and Macro had the same later average deployment. The macro forecasts also had slightly higher yield RMSE than a zero-change forecast in both periods. The earlier P&L improvement alone cannot establish forecasting skill.

## Why did the models stay out?

For 34 of the 36 months in 2023–25, even the highest estimated economic return among nonzero Macro candidates was nonpositive before the variance penalty and entry hurdle. The 25 bp hurdle blocked one more month and the trading buffer blocked the other. Carry, Curve and Trailing encountered nonpositive economics in all 36 months. Lowering the hurdle alone cannot resolve this behavior. Idle capital earns zero incremental P&L under the unborrowed-capacity convention.

## Forecast construction

- Trailing replicates the [buffered rule](PARTICIPATION.md) month by month. Carry holds yields unchanged in expectation. Curve regresses monthly 2Y, 5Y and 10Y changes on the 10Y–2Y slope, twice 5Y minus 2Y and 10Y, and the 63-session 10Y change. Macro adds the SPF four-quarter-ahead minus current bill forecast, forward CPI inflation minus 2.5%, and the change in projected unemployment over four quarters.
- Fit expanding ridge regressions to completed calendar months only. Standardize predictors within each training window, use no intercept and set the ridge penalty to the training count. Signals for the first return dated t use observations through t−2. The prior month's final close is still unknown at that cutoff, so its label is excluded. Trade at t−1. The archive uses dated surveys and downloaded yield vintages.
- Use a 1/12-year horizon. For a zero with maturity T, let u = T − 1/12 and F = exp(T y(T) − u y(u)). Carry plus roll equals F − 1. Add F times [−uμ + ½u²(σ² + μ²)], with μ the predicted node change and σ² the trailing 252-session daily yield change variance times 21. This approximates the aged maturity shock by its original node. Forecasts use a single holding period while realized returns use daily constant-maturity repricing.
- Annualize by twelve and apply net node weights including the synthetic short. Use the lagged cash rate available at cutoff for projected funding. All rules share the previous FTP, capital and hedge costs, trailing 756-day portfolio variance penalty, 25 bp hurdle, switching buffer and realized cost conventions. Comparing Trailing with Carry changes both funding and asset forecasts. Comparing Curve with Macro isolates the added predictors within the specified rules.

This is a retrospective model comparison on previously examined samples. No settings were tuned to the later window. A useful next test would compare the implied funding hurdle with actual quoted financing and alternative cash opportunities.

Run `python forward.py` after `python participation.py`. Inspect [summary](forward_results.csv), [monthly positions](forward_monthly.csv), [forecast components](forward_nodes.csv) and [entry diagnostics](forward_decisions.csv). Diagnostic maxima exclude idle and may refer to different portfolios. Candidate weights maximize the score after the hurdle among nonzero books. Monthly net and annual expected returns are decimals.
