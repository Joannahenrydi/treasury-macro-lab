"""Monthly Treasury economics with expanding, strictly lagged yield forecasts."""

from participation import (
    T,
    NET,
    BOOK,
    USED,
    SHORT,
    COST,
    TURN,
    scores,
    pick,
    inputs,
    reprice,
    np,
    pd,
    plt,
)


def ridge(features, changes, latest):
    sd = features.std(axis=0)
    sd[sd == 0] = 1
    center = features.mean(axis=0)
    x = (features - center) / sd
    # Penalize slopes, with zero as the prior for expected yield changes.
    return ((latest - center) / sd) @ np.linalg.solve(
        x.T @ x + len(x) * np.eye(x.shape[1]), x.T @ changes
    )


def components(curve, mu, var):
    u = T - 1 / 12
    aged = curve[1:] - np.diff(curve) / np.diff(np.r_[1, T]) / 12
    carry = np.expm1(curve[1:] / 12)
    flat = np.exp(T * curve[1:] - u * aged)
    return np.array(
        [carry, flat - 1 - carry, -flat * u * mu, 0.5 * flat * u * u * (var + mu**2)]
    )


def run():
    y, r, s = inputs()
    _, dt, raw, _ = reprice(y)
    cash = (r * dt).values
    months = y.index.to_period("M")
    starts = np.flatnonzero(months != np.roll(months, 1))
    starts = starts[starts >= 65]
    z = y.values
    features = np.column_stack(
        [
            z[:, 3] - z[:, 1],
            2 * z[:, 2] - z[:, 1] - z[:, 3],
            y.iloc[:, 3].diff(63),
            s.TBILL6 - s.TBILL2,
            s.CPI6 - 2.5,
            s.UNEMP6 - s.UNEMP2,
        ]
    )
    cuts = starts - 2
    rows = []
    fc = []
    diag = []
    prev = {}
    for n, i in enumerate(starts):
        if y.index[i].year < 2005:
            continue
        j = starts[n + 1] if n + 1 < len(starts) else len(y)
        k = i - 2
        train = slice(i - 757, i - 1)
        hist = raw[train]
        variance = (NET @ np.cov(hist, rowvar=False) * NET).sum(axis=1) * 252
        # Only completed calendar months whose closing yields are known at k.
        idx = np.flatnonzero(starts[1:] - 1 <= k)
        delta = z[starts[idx + 1] - 1, 1:] - z[starts[idx] - 1, 1:]
        X = features[cuts[idx]]
        assert len(idx) >= 48 and np.isfinite(X).all()
        var = np.var(np.diff(z[k - 252 : k + 1, 1:], axis=0), axis=0, ddof=1) * 21
        years = dt.values[i:j].sum()
        actual = (
            NET @ raw[i:j].sum(axis=0) - (USED - SHORT) * cash[i:j].sum() - COST * years
        )
        realized = z[j - 1, 1:] - z[i - 1, 1:]
        for name, p in [("Trailing", -1), ("Carry", 0), ("Curve", 3), ("Macro", 6)]:
            if p < 0:
                score = scores(hist, cash[train], dt.values[train].sum())
                expected = score + 2 * variance
            else:
                mu = ridge(X[:, :p], delta, features[k, :p]) if p else np.zeros(3)
                parts = components(z[k], mu, var)
                expected = (
                    12 * NET @ parts.sum(axis=0) - (USED - SHORT) * r.iloc[k] - COST
                )
                score = expected - 2 * variance
                for m, t in enumerate(T):
                    fc.append(
                        [
                            y.index[i],
                            name,
                            int(t),
                            len(idx),
                            y.index[starts[idx[-1] + 1] - 1],
                            mu[m] * 1e4,
                            realized[m] * 1e4,
                            *parts[:, m] * 1e4,
                        ]
                    )
            old = prev.get(name, 0)
            b = pick(score, old, 25, 1)
            turn = TURN[old, b]
            rows.append(
                [
                    y.index[i],
                    y.index[k],
                    name,
                    years,
                    *BOOK[b],
                    SHORT[b],
                    USED[b],
                    turn,
                    expected[b],
                    score[b],
                    actual[b] - turn * 0.0001,
                ]
            )
            best = 1 + np.argmax((score - 0.0025 * USED)[1:])
            cause = (
                "invested"
                if b
                else (
                    "negative economics"
                    if max(expected[1:]) <= 0
                    else (
                        "risk penalty"
                        if max(score[1:]) <= 0
                        else (
                            "hurdle" if score[best] <= 0.0025 * USED[best] else "buffer"
                        )
                    )
                )
            )
            diag.append(
                [
                    y.index[i],
                    name,
                    cause,
                    *BOOK[best],
                    max(expected[1:]) * 10000,
                    max(score[1:]) * 10000,
                    (score[best] - 0.0025 * USED[best]) * 10000,
                ]
            )
            prev[name] = b
    d = pd.DataFrame(
        rows,
        columns="date cutoff rule years w2 w5 w10 short5 deployed turnover expected_annual score net".split(),
    )
    f = pd.DataFrame(
        fc,
        columns="date rule tenor training_months last_label forecast_bp realized_bp carry_bp roll_bp duration_bp convexity_bp".split(),
    )
    assert np.isfinite(d.net).all() and (d.cutoff < d.date).all()
    base = pd.read_csv("participation_monthly.csv").query("policy=='Buffered'")
    np.testing.assert_allclose(d.query("rule=='Trailing'").net, base.net, atol=1e-12)
    pd.DataFrame(
        diag,
        columns="date rule reason candidate2 candidate5 candidate10 max_economic_bp max_score_bp max_after_hurdle_bp".split(),
    ).to_csv("forward_decisions.csv", index=False)
    d.to_csv("forward_monthly.csv", index=False)
    f.to_csv("forward_nodes.csv", index=False)
    result = []
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    for ax, (a, b) in zip(axes, [(2005, 2021), (2022, 2025)]):
        for name, g in d[d.date.dt.year.between(a, b)].groupby("rule", sort=False):
            rate = g.net.sum() / g.years.sum() * 1e4
            pnl = g.net.cumsum().values * 100
            e = f[f.date.dt.year.between(a, b) & (f.rule == name)]
            rmse = np.sqrt(((e.forecast_bp - e.realized_bp) ** 2).mean())
            result.append(
                [
                    a,
                    name,
                    rate,
                    np.average(g.deployed, weights=g.years),
                    sum(g.deployed == 0),
                    g.turnover.sum() / g.years.sum(),
                    min(pnl - np.maximum.accumulate(pnl.clip(min=0))),
                    rmse,
                ]
            )
            ax.plot(
                g.date.dt.to_period("M").dt.to_timestamp("M"), pnl, label=name, lw=2
            )
        ax.set_title(f"{a}–{b}")
        ax.legend()
        ax.grid(alpha=0.2)
        ax.set_ylabel("Economic P&L ($m per $100m budget)")
    fig.suptitle("Does a yield forecast improve Treasury allocation?", fontsize=17)
    fig.savefig("forward.png", dpi=150)
    summary = pd.DataFrame(
        result,
        columns="start rule annual_bp deployed idle_months turnover drawdown_pct yield_rmse_bp".split(),
    )
    print(summary.round(3).to_string(index=False))
    summary.to_csv("forward_results.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    run()
