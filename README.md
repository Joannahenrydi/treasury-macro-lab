# Treasury Macro Lab

[Earlier rising-rate periods and four-year attribution, 1975–2025](HISTORY.md)

**Working paper** · [From Asset Returns to Balance Sheet Economics](Balance-Sheet-Economics.pdf) · [Figshare DOI](https://doi.org/10.6084/m9.figshare.35537482) · Joannahenrydi · CC BY 4.0

[Exposure boundary results](boundary.csv) · Run `python boundary.py` to repeat the sensitivity test and `python paper.py` to assemble the PDF from the research notes with Pandoc and XeLaTeX.

[A balance sheet frontier for Treasury portfolios](FRONTIER.md)

[When does a Treasury portfolio have to sell? Monte Carlo and reverse stress tests](STRESS_MC.md)

[One trading day to raise cash — liquidity warnings](WARNING.md)

[Cash or repo repayment? The cost of avoiding forced sales](SURVIVAL.md)

[Liquidity spirals, cash buffers and forced deleveraging](LIQUIDITY.md)

[Repo funding, term premia and leverage](REPO.md)

[Forward-looking yield forecasts and entry decisions](FORWARD.md)

[The value of sitting out a funded Treasury trade](PARTICIPATION.md)

[From Asset Returns to Balance Sheet Economics — portfolio allocation study](ALLOCATION.md)

[Balance-sheet costs and maturity rankings](ECONOMICS.md)

[Rolling four-year attribution](ROLLING.md) · [Live dashboard](https://joannahenrydi.github.io/treasury-macro-lab/) · [Earlier working paper DOI](https://doi.org/10.6084/m9.figshare.35528314.v2)

**Joannahenrydi** · [v1.0.0](https://github.com/Joannahenrydi/treasury-macro-lab/releases/tag/v1.0.0) · [PDF report](REPORT.pdf) · [Download offline dashboard](https://github.com/Joannahenrydi/treasury-macro-lab/releases/download/v1.0.0/dashboard.html)

**U.S. Treasury Portfolio · Macro Regimes, P&L Attribution and Dynamic Hedging**

[Research report](REPORT.md) · [Annual results](results.csv) · [Curve PCA](pca.csv) · [Survey vintages](survey.csv)

How much of a funded Treasury loss comes from the curve, and what does reducing duration cost in a rally? Five systematic portfolios, 5,253 daily observations per book, USD 100m initial NAV. Public inputs and simulated positions only.

![Funded portfolio performance](wealth.png)

## Reproduce

Python 3.13 and curl. Run in the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python research.py
python financing.py
python inference.py
python regimes.py
python stress.py
python stress_plot.py
python optimize.py
python dashboard.py
python -m unittest
```

The first run downloads four public files into raw/. Compare sources.txt with the committed SHA-256 list to detect revisions. Upstream revisions may change the results. Retain raw/ for offline runs. The daily ledgers contain signed USD contributions on prior NAV, key rate durations in years, positive long DV01 in USD per bp, gross changes in weights, decimal returns and wealth relative to inception. Tests run after data download. The engine checks full repricing, KRD aggregation and cumulative dollar reconciliation on every run.

Research simulation only. No executable quotes or futures fills.

## Funding and duration controls

[Research note](REPORT.md#funding) · [Matched exposures and break-even rates](controls.csv) · [Pre-2022 weights](frozen.csv) · [Funding scenarios](funding.csv)

Over 2022–25, C gained 10.48 percentage points relative to the eight-year benchmark. A static portfolio with C's realized average key rate durations accounted for 8.32 points. The remaining 2.16 points include trading costs and compounding. These are retrospective diagnostics on an already examined sample.

## Is the timing premium repeatable?

The 2022–25 cumulative gap of +2.16 percentage points has a 95% circular block bootstrap interval of −1.84 to +5.92 points (21 sessions). The annualized three-factor intercept was +0.49% (HAC p = 0.372). Neither result establishes repeatable timing skill. [Methods](REPORT.md#inference) · [Bootstrap](bootstrap.csv) · [Regression](regression.csv)

## Does the timing gap depend on the survey outlook?

[Protocol](REGIME_PLAN.md) · [Findings](REPORT.md#regimes) · [Release calendar](regime_calendar.csv) · [Portfolio results](regimes.csv) · [Pairwise tests](contrasts.csv)

Only two forecast states occurred in 2022–25. The smaller group contained four survey vintages, below the five-release threshold. No early-period contrast survived Holm correction. No trading rule changed.

## Curve shocks and hedge trade-offs

[Stress report](REPORT.md#stress) · [Snapshot](stress.csv) · [Historical distributions](stress_history.csv)

![Curve scenario P&L](stress.png)

## Hedge optimization

[Five objectives](REPORT.md#optimization) · [Results](hedge_results.csv) · [Daily positions](hedge_daily.csv) · [Final exposures](hedge_snapshot.csv) · [Optimizer](optimize.py)

Each rule removes 25% of Strategy C's DV01. In 2022–25 the proportional hedge reduced annual volatility from 4.15% to 3.11%. Risk budgeting reached 3.10%. Minimax limited drawdown to 9.70% but left at least one maturity net short on 53% of days.

## Dashboard and report

Open `docs/index.html` locally to explore the curve, attribution, regimes, hedge frontier and stress scenarios. The HTML includes the observations and needs no server. To rebuild the PDF, install Pandoc and Chrome, set `CHROME` to the browser executable if outside macOS, then run `python render_report.py`.

The research report by Joannahenrydi is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This notice applies to the report only. Third-party data retain their original terms. See [release notes](CHANGELOG.md) and [input hashes](sources.txt).
