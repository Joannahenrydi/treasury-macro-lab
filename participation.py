"""Conditional deployment of a funded Treasury risk budget."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from allocation import W, T, SPREADS
from research import inputs, reprice

MIX = W[(W @ T) * 0.0075 <= 0.04 + 1e-12]
BOOK = np.vstack([np.zeros(3), *(v * MIX for v in [0.25, 0.5, 0.75, 1])])
USED = BOOK.sum(axis=1)
SHORT = BOOK @ T * 0.05
CAP = np.maximum(0.02 * USED, 0.0075 * (BOOK @ T))
NET = BOOK.copy()
NET[:, 1] -= SHORT
SPREAD = np.array(SPREADS["tiered"]) / 10000
COST = BOOK @ SPREAD + SHORT * 0.0034 + CAP * 0.10
TURN = np.abs(BOOK[:, None] - BOOK).sum(axis=2) + abs(SHORT[:, None] - SHORT)
RULES = {
    "Always": (-1, 0),
    "Flexible": (0, 0),
    "Hurdle": (25, 0),
    "Buffered": (25, 1),
    "Idle": (0, -1),
}


def scores(raw, cash, years):
    mean = NET @ (raw.sum(axis=0) / years) - (USED - SHORT) * cash.sum() / years - COST
    variance = (NET @ np.cov(raw, rowvar=False) * NET).sum(axis=1) * 252
    return mean - 2 * variance


def pick(score, old, hurdle, buffer):
    if buffer < 0:
        return 0
    if hurdle < 0:
        return len(BOOK) - len(MIX) + score[-len(MIX) :].argmax()
    value = score - hurdle * 0.0001 * USED
    best = value.argmax()
    if buffer and (value[best] - value[old]) / 12 <= buffer * 0.0001 * TURN[old, best]:
        return old
    return best


def run():
    y, r, _ = inputs()
    _, dt, raw, _ = reprice(y)
    cash = (r * dt).values
    months = y.index.to_period("M")
    starts = np.flatnonzero((y.index.year >= 2005) & (months != np.roll(months, 1)))
    rules = {
        **RULES,
        **{f"h{h}_b{b}": (h, b) for h in [0, 25, 50, 100] for b in [0, 1, 2]},
    }
    prev = dict.fromkeys(rules, 0)
    rows = []
    for i, j in zip(starts, [*starts[1:], len(y)]):
        train = slice(i - 757, i - 1)
        score = scores(raw[train], cash[train], dt.values[train].sum())
        years = dt.values[i:j].sum()
        gross = (
            NET @ raw[i:j].sum(axis=0) - (USED - SHORT) * cash[i:j].sum() - COST * years
        )
        for name, (h, b) in rules.items():
            old = prev[name]
            k = pick(score, old, h, b)
            turnover = TURN[old, k]
            rows.append(
                [
                    y.index[i],
                    y.index[i - 2],
                    name,
                    years,
                    *BOOK[k],
                    SHORT[k],
                    CAP[k],
                    USED[k],
                    score[k],
                    turnover,
                    gross[k] - turnover * 0.0001,
                ]
            )
            prev[name] = k
    d = pd.DataFrame(
        rows,
        columns="date cutoff policy years w2 w5 w10 short5 capital used score turnover net".split(),
    )
    core = d[d.policy.isin(RULES)]
    base = pd.read_csv("allocation_monthly.csv").query("policy=='Constrained'")
    np.testing.assert_allclose(core.query("policy=='Always'").net, base.net, atol=1e-12)
    core.to_csv("participation_monthly.csv", index=False)
    stats = []
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    for ax, (period, a, z) in zip(axes, [("walk", 2005, 2021), ("test", 2022, 2025)]):
        sub = d[d.date.dt.year.between(a, z)]
        ref = sub[sub.policy == "Always"].net.to_numpy()
        for name, g in sub.groupby("policy", sort=False):
            years = g.years.sum()
            pnl = g.net.cumsum().to_numpy()
            used = np.average(g.used, weights=g.years)
            matched = used * ref.sum() * 10000 / years
            annual = pnl[-1] * 10000 / years
            stats.append(
                [
                    period,
                    name,
                    used,
                    (g.used == 0).sum(),
                    (g.turnover > 1e-10).sum(),
                    g.turnover.sum() / years,
                    annual,
                    matched,
                    annual - matched,
                    100 * (pnl - np.maximum.accumulate(pnl.clip(min=0))).min(),
                ]
            )
            if name in RULES:
                ax.plot(
                    g.date.dt.to_period("M").dt.to_timestamp("M"),
                    pnl * 100,
                    label=name,
                    lw=2,
                    ls="--" if name == "Idle" else "-",
                )
        ax.set_title(f"{a}–{z}", weight="bold")
        ax.set_ylabel("Cumulative economic P&L ($m per $100m budget)")
        ax.grid(alpha=0.2)
        ax.legend(fontsize=9)
    fig.suptitle(
        "The cost of sitting out   /   Funded Treasury portfolios", fontsize=16
    )
    fig.savefig("participation.png", dpi=150)
    out = pd.DataFrame(
        stats,
        columns="period policy deployed idle_months traded_months turnover annual_bp matched_bp difference_bp drawdown_pct".split(),
    )
    out.to_csv("participation.csv", index=False, float_format="%.6f")
    print(out[out.policy.isin(RULES)].round(3).to_string(index=False))


if __name__ == "__main__":
    run()
