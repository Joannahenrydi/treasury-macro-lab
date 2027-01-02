"""Monthly portfolio selection. All policies pay identical realized unit costs."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from economics import T, SPREADS
from research import inputs, reprice

W = (
    np.array(
        [(i, j, 10 - i - j) for i in range(9) for j in range(9) if 0 <= 10 - i - j <= 8]
    )
    / 10
)
POLICIES = [
    "Equal",
    "Asset",
    "Funded",
    "Hedged",
    "Economic",
    "Asset capped",
    "Constrained",
]


def choose(hist, cash, elapsed, spread, hurdle, cap, ratio):
    duration = W @ T
    short = duration * ratio / 5
    capital = np.maximum(0.02, 0.01 * (duration - short * 5))
    mean = hist.sum(axis=0) / elapsed.sum()
    rf = cash.sum() / elapsed.sum()
    asset = W @ mean
    net = W.copy()
    net[:, 1] -= short

    def penalty(weights):
        return (
            2 * np.sum((weights @ np.cov(hist, rowvar=False)) * weights, axis=1) * 252
        )

    gross = asset - penalty(W)
    funded = gross - rf - W @ spread
    hedged = asset - rf - W @ spread - short * (mean[1] - rf + 0.0034) - penalty(net)
    economic = hedged - capital * hurdle
    assert (capital <= cap + 1e-12).any()
    return np.vstack(
        [
            np.ones(3) / 3,
            *[
                W[x.argmax()]
                for x in [
                    gross,
                    funded,
                    hedged,
                    economic,
                    np.where(capital <= cap + 1e-12, gross, -np.inf),
                    np.where(capital <= cap + 1e-12, economic, -np.inf),
                ]
            ],
        ]
    )


def simulate(y, r, dt, returns, curve="tiered", hurdle=0.10, cap=0.04, ratio=0.25):
    spread = np.array(SPREADS[curve]) / 10000
    cash = (r * dt).values
    months = y.index.to_period("M")
    start = np.flatnonzero((y.index.year >= 2005) & (months != np.roll(months, 1)))
    prev = np.zeros((len(POLICIES), 3))
    records = []
    for i, j in zip(start, [*start[1:], len(y)]):
        # Return i is earned from close i-1. Only use observations through i-2.
        train = slice(i - 757, i - 1)
        w = choose(
            returns[train], cash[train], dt.values[train], spread, hurdle, cap, ratio
        )
        short = w @ T * ratio / 5
        duration = w @ T * (1 - ratio)
        capital = np.maximum(0.02, 0.01 * duration)
        years = dt.values[i:j].sum()
        change = np.abs(w - prev).sum(axis=1) + abs(short - prev @ T * ratio / 5)
        raw = returns[i:j].sum(axis=0)
        rf = cash[i:j].sum()
        for k, name in enumerate(POLICIES):
            records.append(
                [
                    y.index[i],
                    name,
                    y.index[i - 2],
                    years,
                    *w[k],
                    short[k],
                    duration[k],
                    capital[k],
                    change[k],
                    w[k] @ raw,
                    -rf - years * (w[k] @ spread),
                    short[k] * (rf - raw[1]),
                    -short[k] * 0.0034 * years,
                    -capital[k] * hurdle * years,
                    -change[k] * 0.0001,
                ]
            )
        prev = w
    df = pd.DataFrame(
        records,
        columns="date policy information_date years w2 w5 w10 short5 duration capital turnover asset funding hedge hedge_cost capital_charge trading".split(),
    )
    df["net"] = df.loc[:, "asset":"trading"].sum(axis=1)
    return df


def summarize(df):
    out = []
    for key, part in [
        ("walk", df[df.date.dt.year < 2022]),
        ("test", df[df.date.dt.year >= 2022]),
    ]:
        for name, g in part.groupby("policy", sort=False):
            yr = g.years.sum()
            pnl = g.net.cumsum().to_numpy()
            dd = np.min(pnl - np.maximum.accumulate(pnl.clip(min=0)))
            out.append(
                [
                    key,
                    name,
                    *g[["w2", "w5", "w10", "short5", "duration", "capital"]].mean(),
                    g.capital.max(),
                    g.turnover.sum() / yr,
                    *g.loc[:, "asset":"net"].sum().values * 10000 / yr,
                    100 * dd,
                ]
            )
    return pd.DataFrame(
        out,
        columns="period policy w2 w5 w10 short5 duration capital peak_capital turn asset funding hedge hedge_cost capital_charge trading net drawdown_pct".split(),
    )


def run():
    y, r, _ = inputs()
    _, dt, total, _ = reprice(y)
    base = simulate(y, r, dt, total)
    base.to_csv("allocation_monthly.csv", index=False)
    s = summarize(base)
    s.to_csv("allocation_results.csv", index=False, float_format="%.6f")
    print(
        s[
            [
                "period",
                "policy",
                "w2",
                "w5",
                "w10",
                "duration",
                "peak_capital",
                "net",
                "drawdown_pct",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    rows = []
    for param, values in dict(
        curve=["flat", "tiered", "steep"],
        hurdle=[0, 0.1, 0.15],
        cap=[0.03, 0.04, 0.06],
        ratio=[0, 0.25, 0.5],
    ).items():
        for v in values:
            a = summarize(simulate(y, r, dt, total, **{param: v}))
            a["parameter"] = param
            a["setting"] = v
            rows.append(a)
    pd.concat(rows).to_csv(
        "allocation_sensitivity.csv", index=False, float_format="%.6f"
    )
    fig, axs = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    for ax, period, label in zip(axs, ["walk", "test"], ["2005–2021", "2022–2025"]):
        g = s[s.period == period]
        bars = ax.barh(
            g.policy,
            g.net,
            color=[
                "#9baeb6",
                "#264462",
                "#264462",
                "#264462",
                "#128375",
                "#264462",
                "#bd582c",
            ],
        )
        ax.bar_label(bars, fmt="%.1f", padding=4)
        ax.margins(x=0.22)
        ax.invert_yaxis()
        ax.set_title(label)
        ax.set_xlabel("Annual economic P&L (bp of long market value)")
        ax.spines[["top", "right", "left"]].set_visible(False)
    fig.suptitle(
        "Treasury allocation under a common cost model", weight="bold", fontsize=16
    )
    fig.savefig("allocation.png", dpi=150)


if __name__ == "__main__":
    run()
