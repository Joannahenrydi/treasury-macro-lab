"""Assemble the working paper with Pandoc and XeLaTeX."""

from pathlib import Path
import re
import subprocess

url = "https://github.com/Joannahenrydi/treasury-macro-lab"
s = r"""---
geometry: margin=20mm
papersize: a4
fontsize: 11pt
colorlinks: true
urlcolor: teal
header-includes:
 - \usepackage{fancyhdr}
 - \usepackage{float}
 - \floatplacement{figure}{H}
 - \pagestyle{fancy}
 - \fancyhf{}
 - \fancyhead[L]{\small\textcolor{teal}{TREASURY MACRO LAB}}
 - \fancyhead[R]{\small Joannahenrydi}
 - \fancyfoot[L]{\small Working paper · CC BY 4.0}
 - \fancyfoot[R]{\thepage}
 - \AtBeginEnvironment{longtable}{\small}
 - \AtBeginDocument{\hypersetup{pdfauthor={Joannahenrydi},pdftitle={From Asset Returns to Balance Sheet Economics}}}
---

```{=latex}
\vspace*{6mm}
{\Huge\bfseries From Asset Returns to\\[3pt] Balance Sheet Economics\par}
\vspace{6mm}
{\Large\color{teal} A Funding-, Hedging- and Capital-Adjusted Framework for Treasury Portfolio Allocation\par}
\vspace{5mm}
```

**Joannahenrydi**  ·  Treasury Macro Lab  ·  Working paper

## Abstract

How much of a Treasury allocation decision survives the cost of financing the position and the need to meet a cash call? This paper compares synthetic portfolios on a common economic ledger, then separates refinancing risk from collateral risk. During 2022–25, adding a capital ceiling to an asset-based rule reduced annual losses by 68.01 basis points. Ranking securities by economic return under the same ceiling saved a further 4.32 basis points. The latter gain reversed in 2005–21.

In paired stress simulations, cash raised through additional repo helps meet withdrawal requests but leaves the initial collateral boundary unchanged. For an equal-weight 2Y/10Y book hedged at 75%, restricting access to positive hedge settlements raises simulated sale frequency from 1.33% to 7.75%. Extending the allocation grid below $60 million changes the preferred exposure. These results depend on modeled financing and settlement terms.

## Research design

Sections 1–4 examine historical attribution and selection. Sections 5–7 trace daily cash calls. Sections 8–10 test counterfactual shocks, portfolio constraints and the search boundary. The historical ledgers measure costs per unit of exposure. Fixed-equity experiments instead compare dollar outcomes for a common equity base. They answer different questions and should not be compounded into a single track record.

**Keywords**   Treasury repo, duration, liquidity risk, capital allocation, forced sales
"""
names = [
    "Return attribution across four-year windows",
    "Maturity rankings after financing and capital",
    "Capital limits and portfolio selection",
    "The option to leave capital unused",
    "Collateral calls and forced deleveraging",
    "Cash reserves versus debt repayment",
    "Liquidity warnings and settlement timing",
    "Reverse stress tests and simulated sales",
    "The constrained portfolio frontier",
]
for n, key in enumerate(
    "ROLLING ECONOMICS ALLOCATION PARTICIPATION LIQUIDITY SURVIVAL WARNING STRESS_MC FRONTIER".split(),
    1,
):
    x = Path(key + ".md").read_text().split("**Joannahenrydi")[1].split("**", 1)[1]
    x = re.sub(
        r"(?<!!)\[([^\]]+)\]\((?!http)([^)]+)\)", r"[\1](" + url + r"/blob/main/\2)", x
    )
    x = re.sub(r"(!\[.*?\]\(.*?png\))", r"\1{width=87%}", x)
    s += (
        (r"\clearpage" if n == 1 else "")
        + "\n\n# "
        + str(n)
        + "  "
        + names[n - 1]
        + "\n\n"
        + x
    )
s += r"""

# 10  Does the lower exposure bound matter?

The original frontier stops at twice equity in bonds. To test this boundary I repeat the paired experiment at six exposure levels from $30m to $100m, including two finer reserve choices of $2.5m and $7.5m. The restricted menu includes unhedged 2Y, an unhedged equal mix and the same mix hedged at 75%. Within each exposure level I select the highest design mean subject to the original limits and a $3m stress ES95 budget. The table gives verification results for the four smallest books.

|Bonds / cash|2Y weight|Mean P&L|Loss ES95|Sale frequency|
|---|---:|---:|---:|---:|
|$30m / $2.5m|100%|$91,880|$1.40m|0.00%|
|$40m / $2.5m|100%|$90,360|$1.89m|0.03%|
|$50m / $5m|100%|$87,670|$2.39m|0.03%|
|$60m / $5m|100%|$85,740|$2.89m|7.51%|

The preferred exposure again falls at the lower bound. In the short book an extra dollar earns 4% carry, costs 4.1% to borrow and incurs an additional capital charge. The objective rewards less borrowing. The $30m book still finances its $2.5m cash reserve with repo. No forced sales appeared on its verification paths. That observation cannot rule out losses under other withdrawal sizes or joint shocks.

## Interpretation and limitations

The analysis separates the decision to take exposure from the decision to fund it. A reserve can absorb a rollover refusal, yet extra borrowing against the same collateral can leave a margin shortfall unchanged. A hedge can reduce that shortfall only if the protection reaches the account in time. For an investment committee, the operational question is which account receives cash before each settlement deadline.

The extended grid covers three policies and reuses the scenario distribution. It cannot establish a global optimum. Further tests would require independent financing quotes, contractual margin terms and unseen market data. Historical simulations and hypothetical scenarios here use public inputs and fictitious positions.

## Data and replication

[Federal Reserve zero curves](https://www.federalreserve.gov/data/nominal-yield-curve.htm) · [Federal funds rate](https://fred.stlouisfed.org/series/DFF) · [New York Fed secured rates](https://www.newyorkfed.org/markets/reference-rates/sofr)

[Earlier working paper](https://doi.org/10.6084/m9.figshare.35528314.v2) · [Code and inputs](https://github.com/Joannahenrydi/treasury-macro-lab) · [Boundary experiment](https://github.com/Joannahenrydi/treasury-macro-lab/blob/main/boundary.py) · [Results](https://github.com/Joannahenrydi/treasury-macro-lab/blob/main/boundary.csv)
"""
subprocess.run(
    [
        "pandoc",
        "-f",
        "markdown-tex_math_dollars",
        "--pdf-engine=xelatex",
        "-o",
        "Balance-Sheet-Economics.pdf",
    ],
    input=s,
    text=True,
    check=True,
)
