"""Daily discrete hedge selection for Strategy C, with lagged estimation."""

import numpy as np
import pandas as pd
from research import inputs, reprice
from stress import ENDS, shocks, T

GRID = np.array([(i, j, 10 - i - j) for i in range(11) for j in range(11 - i)]) / 10
SCENARIOS = np.expm1(-np.array([shocks(pair) for pair in ENDS.values()]) * T / 10000)
METHODS = [
    "Unhedged",
    "Pro rata",
    "Minimum variance",
    "Minimum CVaR",
    "Minimax",
    "Cost aware",
    "Risk budget",
]
FEE = 0.0001


def select(w, history, previous):
    """Return positive short market weights, in METHODS order."""
    cut = 0.25 * (w @ T)
    shorts = cut * GRID / T
    net = w - shorts
    cov = np.cov(history, rowvar=False)
    marginal = net @ cov
    variance = (net * marginal).sum(axis=1)
    rc = net * marginal / variance[:, None]
    budget = ((rc - 1 / 3) ** 2).sum(axis=1)
    turnover = np.abs(shorts - previous).sum(axis=1)
    cost = np.sqrt(variance) + FEE * turnover
    scenario = (net @ SCENARIOS.T).min(axis=1)
    losses = -(net @ history.T)
    # Exact empirical 2.5% tail including fractional boundary mass.
    mass = len(history) * 0.025
    k = int(mass)
    tail = np.partition(losses, len(history) - k - 1, axis=1)
    es = (tail[:, -k:].sum(axis=1) + (mass - k) * tail[:, -k - 1]) / mass
    best = [
        variance.argmin(),
        es.argmin(),
        scenario.argmax(),
        cost.argmin(),
        budget.argmin(),
    ]
    return np.vstack([np.zeros(3), 0.25 * w, shorts[best]])


def path(weights, excess, positions):
    prev = np.zeros((len(METHODS), 3))
    for w, i in zip(weights, positions, strict=True):
        # Last training return ends at t-2. Trade at t-1 close.
        if i < 253:
            raise ValueError("Insufficient history")
        h = select(w, excess[i - 253 : i - 1], prev[-2])
        turn = np.abs(h - prev).sum(axis=1)
        yield h, turn
        prev = h


def run():
    y, r, _ = inputs()
    _, dt, total, _ = reprice(y)
    excess = total - (r * dt).to_numpy()[:, None]
    c = pd.read_csv("daily_C.csv", index_col=0, parse_dates=True)
    pos = y.index.get_indexer(c.index)
    w = c[["KRD2", "KRD5", "KRD10"]].to_numpy() / T
    np.testing.assert_allclose(w.sum(axis=1), 1)
    assert np.isfinite(excess[pos.min() - 253 : pos.max() + 1]).all()
    orders, turn = map(np.stack, zip(*path(w, excess, pos)))
    assert (orders >= -1e-12).all()
    np.testing.assert_allclose((orders[:, 1:] @ T) / (w @ T)[:, None], 0.25)
    ret = (
        c.net_return.to_numpy()[:, None]
        - np.einsum("ijk,ik->ij", orders, excess[pos])
        - FEE * turn
    )
    assert np.isfinite(ret).all()
    np.testing.assert_allclose(ret[:, 0], c.net_return)
    stats = []
    snapshot = []
    logs = []
    for j, name in enumerate(METHODS):
        h = orders[:, j]
        logs.append(
            pd.DataFrame(
                dict(
                    method=name,
                    short2=h[:, 0],
                    short5=h[:, 1],
                    short10=h[:, 2],
                    turnover=turn[:, j],
                    net_return=ret[:, j],
                ),
                index=c.index,
            )
        )
        snapshot.append(
            [
                name,
                *h[-1],
                *((w[-1] - h[-1]) * T * 10000),
                *(SCENARIOS @ (w[-1] - h[-1]) * 100),
            ]
        )
        for label, mask in [
            ("walk", c.index.year < 2022),
            ("test", c.index.year >= 2022),
        ]:
            x = ret[mask, j]
            nav = np.cumprod(1 + x)
            annual = 252 / len(x)
            stats.append(
                [
                    label,
                    name,
                    100 * (nav[-1] - 1),
                    100 * np.std(x, ddof=1) * np.sqrt(252),
                    -100 * x[x <= np.quantile(x, 0.025)].mean(),
                    100 * (nav / np.maximum.accumulate(nav.clip(min=1)) - 1).min(),
                    annual * turn[mask, j].sum(),
                    annual * turn[mask, j].sum() * FEE * 10000,
                    100 * h[mask].sum(axis=1).mean(),
                    100 * ((w[mask] - h[mask]) < -1e-9).any(axis=1).mean(),
                ]
            )
    pd.concat(logs).to_csv("hedge_daily.csv", float_format="%.10f")
    summary = pd.DataFrame(
        stats,
        columns="period method net_pct vol_pct es_pct mdd_pct turn fee_bp short_pct negative_node_days_pct".split(),
    )
    summary.to_csv("hedge_results.csv", index=False, float_format="%.6f")
    snap = pd.DataFrame(
        snapshot,
        columns=[
            "method",
            "short2",
            "short5",
            "short10",
            "dv01_2",
            "dv01_5",
            "dv01_10",
            *ENDS,
        ],
    )
    snap.to_csv("hedge_snapshot.csv", index=False, float_format="%.6f")
    print(summary.round(3).to_string(index=False))
    print(snap.round(3).to_string(index=False))


if __name__ == "__main__":
    run()
