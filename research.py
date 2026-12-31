"""Run from the directory containing this file."""

from pathlib import Path
import re, subprocess, hashlib
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/"
urls = {
    "curve": "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv",
    "rate": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFF",
    "dates": base + "spf-release-dates.txt",
    "spf.xlsx": base + "historical-data/medianLevel.xlsx",
}


def inputs():
    Path("raw").mkdir(exist_ok=True)
    with open("sources.txt", "w") as out:
        for k, url in urls.items():
            path = Path("raw") / k
            if not path.exists():
                subprocess.run(
                    ["curl", "-fsSL", "--retry", "3", url, "-o", str(path) + ".tmp"],
                    check=True,
                )
                Path(str(path) + ".tmp").replace(path)
            print(hashlib.sha256(path.read_bytes()).hexdigest(), url, file=out)
    y = (
        pd.read_csv("raw/curve", skiprows=9, index_col=0, parse_dates=True)[
            [f"SVENY{i:02}" for i in [1, 2, 5, 10]]
        ]
        .dropna()
        .loc["2000":"2025"]
        / 100
    )
    rate = pd.read_csv("raw/rate", index_col=0, parse_dates=True).iloc[:, 0] / 100
    dates = {}
    for line in Path("raw/dates").read_text(errors="ignore").splitlines():
        m = re.match(r"^(\d{4})?\s+Q([1-4])", line)
        if m:
            year = int(m[1] or year)
            if 2000 <= year <= 2025:
                dates[year, int(m[2])] = pd.to_datetime(
                    re.findall(r"\d+/\d+/\d+", line)[-1], format="%m/%d/%y"
                )
    assert len(dates) == 104
    sheets = pd.read_excel("raw/spf.xlsx", sheet_name=["CPI", "UNEMP", "TBILL"])
    s = (
        pd.concat(
            [
                v.set_index(["YEAR", "QUARTER"])[[k + "2", k + "6"]]
                for k, v in sheets.items()
            ],
            axis=1,
        )
        .loc[sorted(dates)]
        .astype(float)
    )
    s.index = pd.DatetimeIndex([dates[i] for i in s.index])
    assert s.index.is_monotonic_increasing and not s.isna().any().any()
    s.to_csv("survey.csv")
    return y, rate.reindex(y.index).shift(1), s.reindex(y.index, method="ffill")


def signals(y, s):
    short, mid, long = y.iloc[:, 1:].T.values
    slope = y.iloc[:, 3] - y.iloc[:, 1]
    spread = y.iloc[:, 3] - s.TBILL6 / 100

    def z(x):
        hist = x.expanding(756)
        return ((x - hist.mean()) / hist.std()).clip(-2, 2)

    macro = (
        np.sign(s.UNEMP6 - s.UNEMP2)
        - np.sign(s.CPI6 - 2.5)
        - np.sign(s.TBILL6 - s.TBILL2)
    ) / 3
    trend = -np.sign(y.iloc[:, 3].diff(63))
    curve = (z(slope) + z(spread)) / 4
    mix = (macro + trend + curve) / 3
    d = pd.DataFrame(
        dict(
            Benchmark=8,
            A=6 + 4 * trend,
            B=6 + 4 * macro,
            C=6 + 4 * curve,
            D=6 + 4 * mix,
        )
    )
    cap = 0.06 / (y.iloc[:, 3].diff().rolling(63).std() * np.sqrt(252))
    hedge = (d.D - cap).clip(lower=0) / 10
    # Close t information -> trade t+1 -> earn t+1 to t+2
    return d.shift(2), hedge.shift(2)


def reprice(y):
    t = np.array([2.0, 5.0, 10.0])
    dt = y.index.to_series().diff().dt.days / 365
    u = t - dt.values[:, None]
    prev = y.shift().values[:, 1:]

    def aged(v):
        return v[:, 1:] - dt.values[:, None] * np.diff(v, axis=1) / np.array([1, 3, 5])

    old, new = aged(y.shift().values), aged(y.values)
    carry = np.expm1(dt.values[:, None] * prev)
    flat = np.exp(t * prev - u * old)
    shock = -u * (new - old)
    total = np.expm1(t * prev - u * new)
    parts = dict(
        carry=carry,
        roll=flat - 1 - carry,
        curve=flat * shock,
        convexity=flat * shock**2 / 2,
    )
    parts["residual"] = total - sum(parts.values())
    return t, dt, total, parts


def run():
    y, r, s = inputs()
    d, h = signals(y, s)
    t, dt, total, parts = reprice(y)
    rows = []
    for year in range(2005, 2026):
        train = y.loc[: str(year - 1)].diff().dropna()
        val, vec = np.linalg.eigh(train.cov())
        for j in [3, 2, 1]:
            rows.append([year, 4 - j, val[j] / val.sum(), *vec[:, j]])
    pd.DataFrame(rows, columns="year factor share y1 y2 y5 y10".split()).to_csv(
        "pca.csv", index=False
    )
    returns = {}
    stats = []
    for name, target in d.items():
        w = np.column_stack(
            [
                ((5 - target) / 3).clip(lower=0),
                target * 0,
                ((target - 5) / 5).clip(lower=0),
            ]
        )
        w[:, 1] = 1 - w.sum(axis=1)
        short = h if name == "D" else h * 0
        net = w.copy()
        net[:, 2] -= short
        pnl = pd.DataFrame(
            {k: (v * w).sum(axis=1) for k, v in parts.items()}, index=y.index
        )
        pnl["hedge"] = -short * (total[:, 2] - r * dt)
        pnl["funding"] = -(r + 0.001) * dt
        turn = pd.DataFrame(w).diff().abs().sum(axis=1).values + short.diff().abs()
        turn.loc[turn.loc["2005":].index[0]] = 1 + short.loc["2005":].iloc[0]
        pnl["cost"] = -turn * 0.0001
        gross = (total * w).sum(axis=1)
        ret = (gross + pnl.hedge + pnl.funding + pnl.cost).loc["2005":]
        pnl = pnl.loc["2005":]
        assert np.isfinite(pnl.values).all() and np.allclose(
            pnl.sum(axis=1), ret, atol=1e-13, rtol=0
        )
        krd = pd.DataFrame(
            net * t, index=y.index, columns=["KRD2", "KRD5", "KRD10"]
        ).loc["2005":]
        assert np.allclose(krd.sum(axis=1), (target - 10 * short).loc["2005":])
        nav = (1 + ret).cumprod()
        ledger = pnl.mul(nav.shift(fill_value=1) * 1e8, axis=0)
        assert abs(ledger.values.sum() - 1e8 * (nav.iloc[-1] - 1)) < 0.01
        ledger.join(krd).assign(
            DV01=krd.sum(axis=1) * nav.shift(fill_value=1) * 10000,
            turnover=turn,
            net_return=ret,
            nav=nav,
        ).to_csv(f"daily_{name}.csv")
        returns[name] = ret
        for label, a, b in [("walk", "2005", "2021"), ("test", "2022", "2025")] + [
            (str(i), str(i), str(i)) for i in range(2005, 2026)
        ]:
            x = ret.loc[a:b]
            n = (1 + x).cumprod()
            annual = 252 / len(x)
            contribution = pnl.loc[a:b].mul(n.shift(fill_value=1), axis=0).sum()
            stats.append(
                [
                    label,
                    name,
                    100 * (n.iloc[-1] - 1),
                    100 * (n.iloc[-1] ** annual - 1),
                    x.mean() / x.std() * np.sqrt(252),
                    100 * (n / n.cummax().clip(lower=1) - 1).min(),
                    -100 * x[x <= x.quantile(0.025)].mean(),
                    turn.loc[a:b].sum() * annual,
                    -pnl.funding.loc[a:b].sum() * annual * 100,
                    krd.loc[a:b].sum(axis=1).mean(),
                    *contribution * 100,
                ]
            )
    table = pd.DataFrame(
        stats,
        columns=[
            "period",
            "book",
            "net%",
            "ann%",
            "Sharpe",
            "MDD%",
            "ES%",
            "turn",
            "fund%",
            "duration",
            *pnl.columns,
        ],
    )
    table.to_csv("results.csv", index=False, float_format="%.6f")
    print(table.query("period in ['test','2022']").round(3).to_string(index=False))
    fig, axes = plt.subplots(2, 1, figsize=(11, 7), layout="constrained")
    for ax, x, title in zip(
        axes,
        [pd.DataFrame(returns).loc[:"2021"], pd.DataFrame(returns).loc["2022":]],
        ["Walk-forward   /   2005–2021", "Held out   /   2022–2025"],
    ):
        ((1 + x).cumprod() * 100).plot(
            ax=ax, color=["#162645", "#ec7733", "#7863ac", "#85a64b", "#008989"], lw=1.4
        )
        ax.set_title(title, loc="left", weight="bold")
        ax.set_ylabel("Funded wealth · start 100")
        ax.grid(alpha=0.18)
        ax.legend(ncol=5, fontsize=8)
    fig.savefig("wealth.png", dpi=150)


if __name__ == "__main__":
    run()
