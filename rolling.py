"""Four calendar years through each trading close, with a fresh static match."""

import numpy as np
import pandas as pd
from research import inputs, reprice
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run():
    y, r, _ = inputs()
    t, dt, nodes, _ = reprice(y)
    c, b = [
        pd.read_csv("daily_" + name + ".csv", index_col=0, parse_dates=True)
        for name in ["C", "Benchmark"]
    ]
    dates = c.index
    assert dates.equals(b.index)
    pos = y.index.get_indexer(dates)
    assert np.all(np.diff(pos) == 1)
    weights = c[["KRD2", "KRD5", "KRD10"]].values / t
    fees = ((r + 0.001) * dt).loc[dates].to_numpy(copy=True)
    fees[0] += 0.0001
    rows = []
    for j in range(dates.searchsorted("2008-12-31"), len(dates)):
        end = dates[j]
        boundary = end - pd.DateOffset(years=4)
        if end.is_month_end or (j + 1 < len(dates) and dates[j + 1].month != end.month):
            boundary = boundary + pd.offsets.MonthEnd(0)
        i = dates.searchsorted(boundary, side="right")
        sl = slice(i, j + 1)
        w = weights[sl].mean(axis=0)
        static = nodes[pos[sl]] @ w - fees[sl]
        bench, actual, match = [
            100 * (np.prod(1 + x) - 1)
            for x in [b.net_return.values[sl], c.net_return.values[sl], static]
        ]
        dy = (y.values[pos[j]] - y.values[pos[i] - 1]) * 10000
        rows.append(
            [
                dates[i],
                end,
                *dy[1:],
                w @ t,
                bench,
                actual,
                match,
                match - bench,
                actual - match,
                actual - bench,
            ]
        )
    df = pd.DataFrame(
        rows,
        columns="start end bp2 bp5 bp10 duration benchmark_pct curve_pct matched_pct exposure_pp remainder_pp gap_pp".split(),
    ).set_index("end")
    assert np.isfinite(df.iloc[:, 1:].values).all()
    np.testing.assert_allclose(df.exposure_pp + df.remainder_pp, df.gap_pp)
    np.testing.assert_allclose(
        df.iloc[-1][["exposure_pp", "remainder_pp"]].astype(float),
        [8.316, 2.163],
        atol=0.001,
    )
    df.to_csv("rolling.csv", float_format="%.6f")
    m = df.groupby(df.index.to_period("M")).tail(1)
    a = m[m.index.month == 12]
    assert len(m) == 205 and len(a) == 18
    for subset in [df, m, a, a.iloc[1::4]]:
        print(
            len(subset),
            (subset.remainder_pp > 0).sum(),
            subset.remainder_pp.median(),
            subset.remainder_pp.min(),
            subset.remainder_pp.max(),
        )
        for up, g in subset.groupby(subset.bp10 > 0):
            print(
                up,
                len(g),
                (g.exposure_pp > 0).sum(),
                (g.remainder_pp > 0).sum(),
                g.exposure_pp.median(),
                g.remainder_pp.median(),
            )
    print(a[["bp10", "exposure_pp", "remainder_pp"]].round(2))
    fig, axs = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    fig.subplots_adjust(top=0.81, bottom=0.14, left=0.1, right=0.96, hspace=0.25)
    fig.text(
        0.1,
        0.925,
        "Treasury timing across four-year windows",
        fontsize=23,
        weight="bold",
        color="#10283c",
    )
    fig.text(
        0.1,
        0.865,
        "Strategy C vs. eight-year benchmark   /   205 overlapping month ends   /   2008–2025",
        fontsize=12,
    )
    for ax, k, title in zip(
        axs,
        ["exposure_pp", "remainder_pp"],
        ["Average exposure contribution", "Dynamic return minus matched static return"],
    ):
        ax.axhline(0, color="#647584", lw=0.9)
        ax.plot(m.index, m[k], color="#17354b", lw=2)
        ax.fill_between(
            m.index, 0, m[k], where=m[k] >= 0, color="#90d5c6", interpolate=True
        )
        ax.fill_between(
            m.index, 0, m[k], where=m[k] < 0, color="#f4b59c", interpolate=True
        )
        ax.set_title(title, loc="left", fontsize=12, weight="bold")
        ax.set_ylabel("Percentage points")
        ax.spines[["top", "right", "left"]].set_visible(False)
    fig.text(
        0.1,
        0.036,
        "Joannahenrydi    /    Treasury Macro Lab    •    Simulated returns after costs. Each window uses its own realized mean exposures.",
        fontsize=10,
    )
    fig.savefig("rolling.png", dpi=160)


if __name__ == "__main__":
    run()
