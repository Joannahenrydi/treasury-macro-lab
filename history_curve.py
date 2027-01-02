"""Historical proxy for Strategy C. Run after rolling.py."""

from research import pd, np, reprice, plt


def run():
    y = (
        pd.read_csv("raw/curve", skiprows=9, index_col=0, parse_dates=True)[
            ["SVENY01", "SVENY02", "SVENY05", "SVENY10"]
        ]
        .dropna()
        .loc[:"2025"]
        / 100
    )
    r = (
        pd.read_csv("raw/rate", index_col=0, parse_dates=True)
        .iloc[:, 0]
        .reindex(y.index)
        .shift()
        / 100
    )
    _, dt, nodes, _ = reprice(y)

    def z(s):
        a = s.expanding(756)
        return ((s - a.mean()) / a.std()).clip(-2, 2)

    slope = z(y.SVENY10 - y.SVENY02)
    rows = []
    months = y.groupby(y.index.to_period("M")).tail(1).index
    for rule, target in {
        "proxy": 6 + slope + z(y.SVENY10 - y.SVENY01),
        "slope": 6 + 2 * slope,
    }.items():
        d = target.shift(2).values
        a = np.maximum((5 - d) / 3, 0)
        b = np.maximum((d - 5) / 5, 0)
        w = np.column_stack([a, 1 - a - b, b])
        cost = np.abs(np.diff(w, axis=0, prepend=w[:1])).sum(axis=1) * 0.0001
        fee = ((r + 0.001) * dt).values
        bench = nodes @ np.array([0, 0.4, 0.6]) - fee
        actual = (nodes * w).sum(axis=1) - fee - cost
        for end in months[months.year >= 1975]:
            for length in ([4, 1] if end.month == 12 else [4]):
                start = end.to_period("M") - 12 * length + 1
                if start.year < 1975:
                    continue
                i = y.index.searchsorted(start.start_time)
                j = y.index.get_loc(end)
                sl = slice(i, j + 1)
                match = nodes[sl] @ w[sl].mean(axis=0) - fee[sl]
                x, m, h = [
                    100 * (np.prod(1 + v) - 1) for v in (actual[sl], match, bench[sl])
                ]
                rows.append(
                    [
                        rule,
                        length,
                        y.index[i],
                        end,
                        10000 * (y.SVENY10.iloc[j] - y.SVENY10.iloc[i - 1]),
                        h,
                        x,
                        m,
                        m - h,
                        x - m,
                        x - h,
                    ]
                )
    g = pd.DataFrame(
        rows,
        columns="rule years start end bp10 benchmark curve matched exposure remainder gap".split(),
    )
    assert np.isfinite(g.iloc[:, 4:]).all().all()
    np.testing.assert_allclose(g.exposure + g.remainder, g.gap, atol=1e-10)
    g.to_csv("history_curve.csv", index=False, float_format="%.8f")
    x = g[(g.years == 4) & (g.rule == "proxy")]
    blocks = x[(x.end.dt.month == 12) & ((2025 - x.end.dt.year) % 4 == 0)]
    print(blocks[["end", "bp10", "exposure", "remainder"]].round(2))
    print(
        g[(g.end.dt.month == 12) & (g.end.dt.year.isin([1979, 1994, 2025]))][
            ["rule", "years", "end", "bp10", "exposure", "remainder"]
        ].round(2)
    )
    for _, p in g[g.years == 4].groupby("rule"):
        for up in [True, False]:
            s = p[(p.bp10 > 0) == up]
            print(
                _,
                up,
                len(s),
                (s.remainder > 0).sum(),
                s.remainder.median(),
                s.exposure.median(),
            )
    old = pd.read_csv("rolling.csv", index_col="end", parse_dates=True)
    overlap = x.set_index("end").loc["2008-12":].join(old[["remainder_pp"]])
    print(len(overlap), overlap.remainder.corr(overlap.remainder_pp))
    fig, ax = plt.subplots(figsize=(11, 5), layout="constrained")
    ax.axhline(0, color="gray", lw=0.8)
    ax.plot(x.end, x.remainder, color="#12645f", lw=1.5, label="All month ends")
    rising = blocks[blocks.bp10 > 0]
    ax.scatter(
        rising.end,
        rising.remainder,
        color="#cb5318",
        s=55,
        zorder=4,
        label="Rising yields in disjoint blocks ending every fourth December from 2025",
    )
    ax.set_title(
        "Four-year proxy return minus matched portfolio (percentage points)", loc="left"
    )
    ax.legend()
    fig.savefig("history_curve.png", dpi=155)


if __name__ == "__main__":
    run()
