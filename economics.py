"""Equal opening dollars, annualized arithmetic P&L in bp of long market value."""

from itertools import product
import numpy as np
import pandas as pd
from research import inputs, reprice
import matplotlib.pyplot as plt

T = np.array([2.0, 5.0, 10.0])
SPREADS = {"flat": [10, 10, 10], "tiered": [10, 20, 35], "steep": [10, 35, 70]}


def bridge(asset, cash, spread, ratio, hurdle, borrow):
    short = ratio * T / 5
    funding = cash + np.array(spread)
    financed = asset - funding
    hedge = short * (cash - asset[1])
    friction = short * (borrow + 12 * 2)
    hedged = financed + hedge - friction
    capital = np.maximum(0.02, 0.01 * T * (1 - ratio))
    charge = capital * hurdle * 10000
    return dict(
        asset=asset,
        funding=funding,
        financed=financed,
        short_fraction=short,
        hedge_pnl=hedge,
        hedge_cost=friction,
        hedged=hedged,
        capital_fraction=capital,
        capital_cost=charge,
        economic=hedged - charge,
        return_on_capital_pct=hedged / (100 * capital),
    )


def order(x):
    return " > ".join(f"{int(T[i])}Y" for i in np.argsort(-x))


def run():
    y, r, _ = inputs()
    t, dt, total, _ = reprice(y)
    np.testing.assert_equal(t, T)
    rows = []
    grid = []
    for name, a, b in [
        ("full", 2005, 2025),
        ("walk", 2005, 2021),
        ("test", 2022, 2025),
    ] + [(str(i), i, i) for i in range(2005, 2026)]:
        m = (y.index.year >= a) & (y.index.year <= b)
        years = dt[m].sum()
        asset = 10000 * total[m].sum(axis=0) / years
        cash = 10000 * (r[m] * dt[m]).sum() / years
        for curve, ratio, hurdle, borrow in product(
            SPREADS, [0, 0.25, 0.5], [0, 0.1, 0.15], [10, 50]
        ):
            d = bridge(asset, cash, SPREADS[curve], ratio, hurdle, borrow)
            grid.append(
                [
                    name,
                    curve,
                    ratio,
                    hurdle,
                    borrow,
                    order(asset),
                    order(d["economic"]),
                    *d["economic"],
                ]
            )
            if (curve, ratio, hurdle, borrow) == ("tiered", 0.25, 0.1, 10):
                for i in range(3):
                    rows.append([name, int(t[i]), cash, *[v[i] for v in d.values()]])
    df = pd.DataFrame(rows, columns=["period", "tenor", "cash", *d])
    g = pd.DataFrame(
        grid,
        columns="period curve ratio hurdle borrow_bp asset_order economic_order bp2 bp5 bp10".split(),
    )
    df.to_csv("economics.csv", index=False, float_format="%.6f")
    g.to_csv("economics_grid.csv", index=False, float_format="%.6f")
    print(df.head(9).round(2).to_string(index=False))
    for name in ["full", "walk", "test"]:
        print(name, g[g.period == name].economic_order.value_counts())
    by = df.iloc[9:].pivot(
        index="period", columns="tenor", values=["asset", "economic"]
    )
    for k in ["asset", "economic"]:
        print(k, by[k].idxmax(axis=1).to_list())
    fig, axes = plt.subplots(1, 3, figsize=(12, 5), layout="constrained")
    for ax, (name, title) in zip(
        axes, [("full", "2005–2025"), ("walk", "2005–2021"), ("test", "2022–2025")]
    ):
        for (_, row), color in zip(
            df[df.period == name].iterrows(), ["#00796B", "#C55C28", "#193856"]
        ):
            ax.plot(
                ["Asset", "Funded", "Hedged", "Economic"],
                row[["asset", "financed", "hedged", "economic"]].astype(float),
                marker="o",
                color=color,
                label=f"{row.tenor}Y",
                lw=2.5,
            )
        ax.set_title(title, weight="bold")
        ax.axhline(0, color="grey", lw=0.7)
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(ncol=3, fontsize=9)
    axes[0].set_ylabel("Annualized P&L (bp of long market value)")
    fig.suptitle(
        "Treasury maturity rankings under illustrative funding, hedge and capital charges",
        fontsize=15,
    )
    fig.savefig("economics.png", dpi=150)


if __name__ == "__main__":
    run()
