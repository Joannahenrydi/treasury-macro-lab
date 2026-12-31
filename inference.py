"""Post-hoc inference for C. Decimal returns internally."""

import numpy as np
import pandas as pd
from research import inputs, reprice


def hac(active, factors, lag):
    """OLS with Bartlett Newey-West sandwich and n/(n-k) correction."""
    n = len(active)
    X = np.column_stack([np.ones(n), factors])
    beta = np.linalg.lstsq(X, active, rcond=None)[0]
    residual = active - X @ beta
    scores = X * residual[:, None]
    S = scores.T @ scores
    for j in range(1, lag + 1):
        cross = scores[j:].T @ scores[:-j]
        S += (1 - j / (lag + 1)) * (cross + cross.T)
    bread = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(bread @ S @ bread) * n / (n - X.shape[1]))
    return beta, se, 1 - residual @ residual / np.sum((active - active.mean()) ** 2)


def sample(n, length, count, rng):
    starts = rng.integers(n, size=(count, (n + length - 1) // length))
    return ((starts[:, :, None] + np.arange(length)) % n).reshape(count, -1)[:, :n]


def simulate(net, weights, nodes, fees, length, reps=10000):
    """Jointly resample complete days and re-estimate mean weights per draw."""
    rng = np.random.default_rng(20260501 + length)
    n = len(net)
    out = []
    for start in range(0, reps, 100):
        ix = sample(n, length, min(100, reps - start), rng)
        fixed = np.einsum("bti,bi->bt", nodes[ix], weights[ix].mean(axis=1)) - fees[ix]
        x = net[ix]
        out.append(
            np.column_stack(
                [
                    np.prod(1 + x, axis=1) - np.prod(1 + fixed, axis=1),
                    (x - fixed).mean(axis=1),
                ]
            )
        )
    return np.concatenate(out)


def run():
    from math import erfc

    y, r, _ = inputs()
    tenors, dt, returns, _ = reprice(y)
    ledger = pd.read_csv("daily_C.csv", index_col=0, parse_dates=True)
    controls = pd.read_csv("controls.csv").query("book=='C'").set_index("period")
    rates = y.iloc[:, 1:].diff() * 10000
    factors = np.column_stack(
        [
            rates.mean(axis=1),
            rates.iloc[:, 2] - rates.iloc[:, 0],
            2 * rates.iloc[:, 1] - rates.iloc[:, 0] - rates.iloc[:, 2],
        ]
    )
    boot, reg = [], []
    for period, a, b in [("test", "2022", "2025"), ("walk", "2005", "2021")]:
        frame = ledger.loc[a:b]
        ix = y.index.get_indexer(frame.index)
        assert (ix >= 0).all()
        x = frame.net_return.to_numpy()
        weights = frame[["KRD2", "KRD5", "KRD10"]].to_numpy() / tenors
        fees = ((r + 0.001) * dt).iloc[ix].to_numpy(copy=True)
        # Both portfolios pay the initial 1bp at inception.
        if period == "walk":
            fees[0] += 0.0001
        nodes = returns[ix]
        fixed = nodes @ weights.mean(axis=0) - fees
        active = x - fixed
        gap = np.prod(1 + x) - np.prod(1 + fixed)
        np.testing.assert_allclose(
            gap * 100, controls.loc[period, "active_pp"], atol=1e-6, rtol=0
        )
        for length in [5, 21, 63]:
            draws = simulate(x, weights, nodes, fees, length)
            lo, hi = np.percentile(draws[:, 0], [2.5, 97.5])
            # Two-sided centered bootstrap for the daily arithmetic mean.
            extreme = np.abs(draws[:, 1] - active.mean()) >= abs(active.mean())
            boot.append(
                [
                    period,
                    len(x),
                    length,
                    100 * gap,
                    100 * lo,
                    100 * hi,
                    25200 * active.mean(),
                    (1 + extreme.sum()) / (1 + len(draws)),
                ]
            )
            beta, se, r2 = hac(active * 10000, factors[ix], length)
            alpha = beta[0] * 2.52
            radius = 1.96 * se[0] * 2.52
            reg.append(
                [
                    period,
                    length,
                    alpha,
                    alpha - radius,
                    alpha + radius,
                    erfc(abs(beta[0] / se[0]) / np.sqrt(2)),
                    *beta[1:],
                    r2,
                ]
            )
    for data, cols, path in [
        (
            boot,
            "period days block gap_pp low_pp high_pp annual_mean_pct p_mean",
            "bootstrap.csv",
        ),
        (
            reg,
            "period lag alpha_pct low_pct high_pct p_alpha level slope curvature R2",
            "regression.csv",
        ),
    ]:
        df = pd.DataFrame(data, columns=cols.split())
        df.to_csv(path, index=False, float_format="%.7f")
        print(df.round(5).to_string(index=False))


if __name__ == "__main__":
    run()
