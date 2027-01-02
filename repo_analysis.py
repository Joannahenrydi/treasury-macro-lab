"""Ex-post secured funding attribution, fixed market value, continuous zero yields."""

from research import np, pd, plt, reprice, Path, subprocess, hashlib, urls

FILES = {
    "curve": urls["curve"],
    "secured": "https://markets.newyorkfed.org/api/rates/secured/all/search.csv?startDate=2018-04-02&endDate=2025-12-31",
    "acm.xlsx": "https://www.newyorkfed.org/medialibrary/media/research/data_indicators/ACMTermPremium.xlsx",
}


def load():
    Path("raw").mkdir(exist_ok=True)
    with open("repo_sources.txt", "w") as log:
        for key, url in FILES.items():
            path = Path("raw") / key
            if not path.exists():
                subprocess.run(
                    ["curl", "-fsSL", "--retry", "3", url, "-o", str(path) + ".part"],
                    check=True,
                )
                Path(str(path) + ".part").replace(path)
            print(hashlib.sha256(path.read_bytes()).hexdigest(), url, file=log)
    y = (
        pd.read_csv("raw/curve", skiprows=9, index_col=0, parse_dates=True)[
            ["SVENY01", "SVENY02", "SVENY05", "SVENY10"]
        ]
        .dropna()
        .loc["2018-04-02":"2025"]
        / 100
    )
    q = pd.read_csv("raw/secured")
    q["Effective Date"] = pd.to_datetime(q["Effective Date"], format="%m/%d/%Y")
    rates = (
        q.pivot(index="Effective Date", columns="Rate Type", values="Rate (%)")[
            ["SOFR", "TGCR", "BGCR"]
        ].sort_index()
        / 100
    )
    assert rates.notna().all().all()
    a = pd.read_excel("raw/acm.xlsx", sheet_name="ACM Daily", index_col="DATE")[
        ["ACMTP02", "ACMTP05", "ACMTP10"]
    ]
    a.index = pd.to_datetime(a.index, format="%d-%b-%Y")
    return y, rates, a.sort_index()


def accrue(rates, index):
    calendar = pd.date_range(index[0], index[-1])
    x = rates.reindex(calendar, method="ffill", tolerance=pd.Timedelta(days=5))
    assert x.notna().all().all()
    return (x.shift().fillna(0) / 360).cumsum().loc[index].diff()


def stress(t, lev, shock, h0, h1):
    loss = 1 - np.exp(-t * shock / 10000)
    debt = 1 - 1 / lev
    assert debt <= 1 - h0 + 1e-12
    call = max(0, debt - (1 - h1) * (1 - loss))
    return loss, lev * loss, call


def run():
    y, rates, a = load()
    t, dt, raw, p = reprice(y)
    funding = accrue(rates, y.index)
    tp = a.reindex(y.index, method="ffill", tolerance=pd.Timedelta(days=7)).shift()
    rows = []
    groups = []
    for n, tenor in enumerate(t.astype(int)):
        d = pd.DataFrame(
            dict(
                years=dt,
                accrual=p["carry"][:, n],
                roll=p["roll"][:, n],
                price=raw[:, n] - p["carry"][:, n] - p["roll"][:, n],
                asset=raw[:, n],
                tp=tp.iloc[:, n],
            ),
            index=y.index,
        ).iloc[1:]
        d = d.join(funding)
        assert np.isfinite(d.values).all()
        d["net_carry"] = d.accrual + d.roll - d.SOFR
        d["excess"] = d.asset - d.SOFR
        for key, sub in [("all", d), ("2022-25", d.loc["2022":])] + list(
            d.groupby(d.index.year)
        ):
            annual = 10000 / sub.years.sum()
            rows.append(
                [
                    key,
                    tenor,
                    len(sub),
                    *sub[
                        [
                            "accrual",
                            "roll",
                            "price",
                            "asset",
                            "SOFR",
                            "TGCR",
                            "BGCR",
                            "net_carry",
                            "excess",
                        ]
                    ].sum()
                    * annual,
                    100 * (sub.net_carry < 0).mean(),
                    sub.tp.mean() * 100,
                ]
            )
        for sign, sub in d.groupby(d.tp > 0):
            groups.append(
                [
                    tenor,
                    sign,
                    len(sub),
                    sub.net_carry.sum() * 10000 / sub.years.sum(),
                    100 * (sub.net_carry < 0).mean(),
                    sub.excess.sum() * 10000 / sub.years.sum(),
                ]
            )
    df = pd.DataFrame(
        rows,
        columns="period tenor observations accrual roll price asset SOFR TGCR BGCR net_carry excess negative_pct mean_tp_bp".split(),
    )
    df.to_csv("repo_results.csv", index=False, float_format="%.6f")
    pd.DataFrame(
        groups,
        columns="tenor positive_acm observations carry_bp negative_pct excess_bp".split(),
    ).to_csv("repo_premium.csv", index=False, float_format="%.6f")
    leverage = []
    for x in df.itertuples():
        for lev in [2, 5, 10, 20]:
            debt = 1 - 1 / lev
            for spread in [0, 25, 50]:
                equity_bp = lev * (x.asset - debt * (x.SOFR + spread * 365 / 360))
                leverage.append(
                    [x.period, x.tenor, lev, spread, equity_bp, equity_bp - x.SOFR]
                )
    pd.DataFrame(
        leverage,
        columns="period tenor leverage repo_spread_bp equity_bp excess_over_cash_bp".split(),
    ).to_csv("repo_leverage.csv", index=False, float_format="%.6f")
    scenarios = []
    for tenor in t:
        for lev in [2, 5, 10, 20]:
            for shock in [0, 50, 100, 200]:
                for haircut in [0.05, 0.08, 0.12]:
                    loss, eq, call = stress(tenor, lev, shock, 0.05, haircut)
                    scenarios.append(
                        [tenor, lev, shock, haircut, loss * 100, eq * 100, call * 100]
                    )
    pd.DataFrame(
        scenarios,
        columns="tenor leverage shock_bp new_haircut loss_pct equity_loss_pct call_usd_m".split(),
    ).to_csv("repo_stress.csv", index=False, float_format="%.6f")
    print(df[df.period.isin(["all", "2022-25", 2023])].round(2).to_string(index=False))
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), layout="constrained")
    for ax, col, title in zip(
        axes,
        ["net_carry", "excess"],
        ["Accrual + roll less SOFR", "Total return less SOFR, including price changes"],
    ):
        tab = df[df.period.apply(lambda x: isinstance(x, int))].pivot(
            index="period", columns="tenor", values=col
        )
        tab.columns = ["2Y", "5Y", "10Y"]
        tab.plot.bar(ax=ax, color=["#087d72", "#d48842", "#17354b"], rot=0)
        ax.set_title(title, loc="left", weight="bold")
        ax.set_ylabel("Annualized bp")
        ax.set_xlabel("")
        ax.axhline(0, lw=0.7, color="grey")
        ax.legend(ncol=3)
    fig.suptitle(
        "Treasury returns after overnight funding   /   2018 starts April 2",
        fontsize=15,
    )
    fig.savefig("repo.png", dpi=150)


if __name__ == "__main__":
    run()
