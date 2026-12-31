"""Instantaneous shocks on opening exposures, normalized to USD 100m."""

import numpy as np
import pandas as pd

NAV = 100_000_000
T = np.array([2.0, 5.0, 10.0])
BOOKS = ["Benchmark", "A", "B", "C", "D"]
ENDS = {
    "Parallel up": (100, 100),
    "Bear steepener": (25, 100),
    "Bear flattener": (100, 25),
    "Bull steepener": (-100, -25),
    "Bull flattener": (-25, -100),
}


def shocks(ends):
    return np.interp(T, T[[0, 2]], ends)


def attribution(krd, bp):
    change = -T * bp / 10000
    market = NAV * krd / T
    return market * np.expm1(change), market * change, market * change**2 / 2


def overlays(krd, ratio=0.25):
    yield "None", np.zeros_like(krd)
    for i, tenor in enumerate(T):
        yield f"{tenor:g}Y", -ratio * krd.sum(axis=-1, keepdims=True) * np.eye(3)[i]
    yield "Pro rata", -ratio * krd


def run():
    snapshot = []
    history = []
    for book in BOOKS:
        ledger = pd.read_csv(f"daily_{book}.csv", index_col=0, parse_dates=True)
        assert ledger.index.is_monotonic_increasing and ledger.index.is_unique
        risk = ledger[["KRD2", "KRD5", "KRD10"]].to_numpy()
        np.testing.assert_allclose(
            risk.sum(axis=1) * NAV / 10000 * ledger.nav.shift(fill_value=1),
            ledger.DV01,
            atol=1e-6,
        )
        for hedge, overlay in overlays(risk):
            net = risk + overlay
            size = -NAV * (overlay / T).sum(axis=1)
            fee = size * 0.0001
            for scenario, ends in ENDS.items():
                bp = shocks(ends)
                exact, linear, convex = attribution(net, bp)
                total = exact.sum(axis=1)
                pnl = total - fee
                original = attribution(risk, bp)[0].sum(axis=1)
                np.testing.assert_allclose(
                    total, original + attribution(overlay, bp)[0].sum(axis=1), atol=1e-7
                )
                snapshot.append(
                    [
                        ledger.index[-1],
                        book,
                        hedge,
                        scenario,
                        *bp,
                        size[-1],
                        fee[-1],
                        *(net[-1] * NAV / 10000),
                        *exact[-1],
                        linear[-1].sum(),
                        convex[-1].sum(),
                        (exact[-1] - linear[-1] - convex[-1]).sum(),
                        total[-1],
                        pnl[-1],
                        pnl[-1] - original[-1],
                    ]
                )
                for window, mask in [
                    ("walk", ledger.index.year < 2022),
                    ("test", ledger.index.year >= 2022),
                ]:
                    values = pnl[mask]
                    history.append(
                        [
                            window,
                            book,
                            hedge,
                            scenario,
                            len(values),
                            *np.percentile(values, [0, 5, 50, 95]),
                            ledger.index[mask][values.argmin()],
                        ]
                    )
    for path, rows, cols in [
        (
            "stress.csv",
            snapshot,
            "return_date book hedge scenario bp2 bp5 bp10 short_usd fee dv01_2 dv01_5 dv01_10 pnl2 pnl5 pnl10 linear convex residual exact net change_vs_none",
        ),
        (
            "stress_history.csv",
            history,
            "period book hedge scenario days min_usd p05_usd median_usd p95_usd min_return_date",
        ),
    ]:
        out = pd.DataFrame(rows, columns=cols.split())
        out.to_csv(path, index=False, float_format="%.4f")
        if path == "stress.csv":
            print(
                (
                    out.pivot(index=["book", "hedge"], columns="scenario", values="net")
                    / 1e6
                )
                .round(4)
                .to_string()
            )


if __name__ == "__main__":
    run()
