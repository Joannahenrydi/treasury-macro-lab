# Treasury Macro Lab
**U.S. Treasury Portfolio · Macro Regimes, P&L Attribution and Dynamic Hedging**

[中文研究报告](REPORT.md) · [Annual results](results.csv) · [Curve PCA](pca.csv) · [Survey vintages](survey.csv)

How much of a funded Treasury loss comes from the curve, and what does reducing duration cost in a rally? Five systematic portfolios, 5,253 daily observations per book, USD 100m initial NAV. Public inputs and simulated positions only.

![Funded portfolio performance](wealth.png)

## Reproduce

Python 3.13 and curl. Run in the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python research.py
python -m unittest
```

The first run downloads four public files into raw/. Compare sources.txt with the committed SHA-256 list to detect revisions. Upstream revisions may change the results. Retain raw/ for offline runs. The daily ledgers contain signed USD contributions on prior NAV, key rate durations in years, positive long DV01 in USD per bp, gross changes in weights, decimal returns and wealth relative to inception. Tests run after data download. The engine checks full repricing, KRD aggregation and cumulative dollar reconciliation on every run.

Research simulation only. No executable quotes or futures fills.
