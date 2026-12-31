"""Funded returns and exposure controls. Run after research.py."""

import numpy as np
import pandas as pd
from research import inputs, reprice, signals


def wealth(x):
    return np.expm1(np.log1p(x).sum())


def threshold(before, dt):
    lo, hi = -1.0, 1.0
    assert wealth(before - lo * dt) > 0 > wealth(before - hi * dt)
    for _ in range(55):
        mid = (lo + hi) / 2
        if wealth(before - mid * dt) > 0:
            lo = mid
        else:
            hi = mid
    assert abs(wealth(before - mid * dt)) < 1e-10
    return mid


def run():
    y, r, s = inputs()
    _, h = signals(y, s)
    t, dt, total, _ = reprice(y)
    idx = y.loc["2005":].index
    prices = pd.DataFrame(total, index=y.index).loc[idx]
    rows = []
    frozen = []
    stress = []
    periods = {"walk": ("2005", "2021"), "test": ("2022", "2025")}
    periods.update({str(i): (str(i), str(i)) for i in range(2005, 2026)})
    for book in ["Benchmark", "A", "B", "C", "D"]:
        ledger = pd.read_csv(f"daily_{book}.csv", index_col=0, parse_dates=True)
        assert ledger.index.equals(idx)
        short = h.loc[idx] if book == "D" else h.loc[idx] * 0
        w = ledger[["KRD2", "KRD5", "KRD10"]].to_numpy() / t
        assert np.allclose(w.sum(axis=1) + short, 1)
        gross = (prices * w).sum(axis=1) + short * r * dt
        tc = ledger.turnover * 0.0001
        ret = gross - tc - (r + 0.001) * dt
        np.testing.assert_allclose(ret.loc[idx], ledger.net_return, atol=1e-13, rtol=0)
        weights = pd.DataFrame(w, index=idx)
        for label, (a, b) in periods.items():
            ix = ledger.loc[a:b].index
            days = dt.loc[ix].to_numpy()
            cash = r.loc[ix].to_numpy() * days
            pre = (gross - tc).loc[ix].to_numpy()
            base = pre - cash - 0.001 * days
            for bp in [-50, 0, 10, 25, 50, 100, 200]:
                x = pre - cash - bp / 10000 * days
                nav = np.cumprod(1 + x)
                peak = np.maximum.accumulate(np.maximum(nav, 1))
                stress.append(
                    [
                        label,
                        book,
                        bp,
                        100 * wealth(x),
                        100 * (wealth(x) - wealth(base)),
                        100 * (nav / peak - 1).min(),
                    ]
                )
            average = weights.loc[ix].mean().to_numpy()
            fixed = (
                prices.loc[ix].to_numpy() @ average
                + short.loc[ix].mean() * cash
                - cash
                - 0.001 * days
            )
            if ix[0] == idx[0]:
                fixed[0] -= 0.0001 * (1 + short.loc[ix].mean())
            net = wealth(base)
            passive = wealth(fixed)
            no_cost = wealth(base + tc.loc[ix].to_numpy())
            if label == "test":
                prior = weights.loc[:"2021"].mean().to_numpy()
                prior_short = short.loc[:"2021"].mean()
                control = (
                    prices.loc[ix].to_numpy() @ prior
                    + prior_short * cash
                    - cash
                    - 0.001 * days
                )
                frozen.append(
                    [
                        book,
                        prior @ t,
                        *(prior * t),
                        100 * wealth(control),
                        100 * (net - wealth(control)),
                    ]
                )
            rows.append(
                [
                    label,
                    book,
                    average @ t,
                    *(average * t),
                    100 * net,
                    100 * passive,
                    100 * (net - passive),
                    100 * (no_cost - net),
                    100 * threshold(pre, days),
                    10000 * threshold(pre - cash, days),
                ]
            )
    pd.DataFrame(
        frozen, columns="book years KRD2 KRD5 KRD10 frozen_pct difference_pp".split()
    ).to_csv("frozen.csv", index=False, float_format="%.6f")
    df = pd.DataFrame(
        rows,
        columns="period book years KRD2 KRD5 KRD10 net_pct matched_pct active_pp cost_drag_pp flat_rate_pct spread_bp".split(),
    )
    df["exposure_pp"] = df.matched_pct - df.period.map(
        df[df.book == "Benchmark"].set_index("period").net_pct
    )
    assert df.loc[df.book == "Benchmark", "active_pp"].abs().max() < 1e-9
    df.to_csv("controls.csv", float_format="%.6f", index=False)
    pd.DataFrame(
        stress, columns="period book spread_bp net_pct delta_pp mdd_pct".split()
    ).to_csv("funding.csv", float_format="%.6f", index=False)
    print(
        df.query(
            "period=='test' or (book=='C' and period in ['walk','2008','2013','2020','2022','2023'])"
        )
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    run()
