"""Run after research.py and financing.py."""

from itertools import combinations
from math import erfc
import pandas as pd
import numpy as np
from research import inputs, reprice

STATES = ["Goldilocks", "Reflation", "Stagflation", "Slowdown"]


def classify(inflation, growth):
    return np.select(
        [(growth > 0) & (inflation <= 0), (growth > 0), inflation > 0],
        STATES[:3],
        default=STATES[3],
    )


def calendar():
    release = pd.read_csv("survey.csv", index_col=0, parse_dates=True)
    data = pd.read_excel("raw/spf.xlsx", sheet_name=["RGDP", "CPI"])
    frame = pd.concat([v.set_index(["YEAR", "QUARTER"]) for v in data.values()], axis=1)
    ix = pd.MultiIndex.from_product([range(2000, 2026), range(1, 5)])
    f = frame.loc[ix, ["RGDP2", "RGDP3", "RGDP5", "RGDP6", "CPI3", "CPI6"]].astype(
        float
    )
    assert np.isfinite(f.values).all()
    f.index = release.index
    np.testing.assert_allclose(f.CPI6, release.CPI6)
    f["growth_near"] = 100 * ((f.RGDP3 / f.RGDP2) ** 4 - 1)
    f["growth_far"] = 100 * ((f.RGDP6 / f.RGDP5) ** 4 - 1)
    f["state"] = classify(f.CPI6 - f.CPI3, f.growth_far - f.growth_near)
    return f


def align(f, index):
    return f.assign(release=f.index).reindex(index, method="ffill").shift(2)


def holm(p):
    order = np.argsort(p)
    ranked = np.array(p)[order] * np.arange(len(p), 0, -1)
    return np.minimum(1, np.maximum.accumulate(ranked))[np.argsort(order)]


def contrast(frame, a, b):
    scores = pd.Series(0.0, index=frame.index)
    diff = 0.0
    for state, sign in [(a, 1), (b, -1)]:
        sub = frame[frame.state == state]
        if sub.release.nunique() < 5:
            return np.nan, np.nan, np.nan
        x = sub.active
        diff += sign * x.mean()
        scores.loc[sub.index] = sign * (x - x.mean()) / len(x)
    u = scores.groupby(frame.release).sum().to_numpy()
    se = np.sqrt(u @ u + u[1:] @ u[:-1])
    return diff * 25200, se * 25200, erfc(abs(diff / se) / np.sqrt(2)) if se else np.nan


def run():
    y, r, _ = inputs()
    t, dt, total, _ = reprice(y)
    f = calendar()
    f.to_csv("regime_calendar.csv", index_label="release")
    daily = align(f, y.index).loc["2005":, ["release", "state"]]
    books = ["Benchmark", "A", "B", "C", "D"]
    for name in books:
        ledger = pd.read_csv(f"daily_{name}.csv", index_col=0, parse_dates=True)
        assert daily.index.equals(ledger.index)
        daily[name] = ledger.net_return
        if name == "C":
            weights = ledger[["KRD2", "KRD5", "KRD10"]] / t
    assert not daily.isna().any().any()
    controls = pd.read_csv("controls.csv").query("book=='C'").set_index("period")
    rows = []
    tests = []
    for period, a, b in [("walk", "2005", "2021"), ("test", "2022", "2025")]:
        z = daily.loc[a:b].copy()
        fixed = (
            pd.Series(total @ weights.loc[a:b].mean().values, index=y.index)
            - (r + 0.001) * dt
        )
        z["matched"] = fixed.loc[z.index]
        if period == "walk":
            z.loc[z.index[0], "matched"] -= 0.0001
        np.testing.assert_allclose(
            100 * ((1 + z.C).prod() - (1 + z.matched).prod()),
            controls.loc[period, "active_pp"],
            atol=1e-6,
            rtol=0,
        )
        z["active"] = z.C - z.matched
        gap = (1 + z.C).cumprod() - (1 + z.matched).cumprod()
        z["contribution"] = gap - gap.shift(fill_value=0)
        for state in STATES:
            sub = z[z.state == state]
            episodes = ((z.state == state) & (z.state.shift() != state)).sum()
            rows.append(
                [
                    period,
                    state,
                    len(sub),
                    sub.release.nunique(),
                    episodes,
                    *(sub[books + ["matched", "active"]].mean() * 25200),
                    sub.contribution.sum(min_count=1) * 100,
                ]
            )
        for i, j in combinations(STATES, 2):
            tests.append([period, i, j, *contrast(z, i, j)])
    summary = pd.DataFrame(
        rows,
        columns="period state days releases episodes Benchmark A B C D matched active gap_contribution_pp".split(),
    )
    results = pd.DataFrame(tests, columns="period first second diff_pp se_pp p".split())
    results["holm"] = np.where(results.p.isna(), np.nan, holm(results.p.fillna(1)))
    for name, v in [("regimes", summary), ("contrasts", results)]:
        v.to_csv(name + ".csv", index=False, float_format="%.7f")
        print(v.round(3).to_string(index=False))


if __name__ == "__main__":
    run()
