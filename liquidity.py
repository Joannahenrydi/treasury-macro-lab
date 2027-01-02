"""Daily repo waterfall. Dollars in millions. Independent calendar-year paths."""

from repo_analysis import load, accrue, reprice, np, pd, plt


def settle(value, debt, cash, haircut, roll=1.0, impact=0.005):
    limit = roll * debt
    margin = max(0.0, debt - (1 - haircut) * value)
    call = max(margin, debt - limit)
    paid = min(cash, call)
    cash -= paid
    debt -= paid

    def balance(sale):
        # Execution discount rises with sale fraction. Mark retained inventory too.
        fraction = sale / value if value else 0.0
        proceeds = sale * (1 - 0.0001 - impact * fraction / 2)
        left = (value - sale) * (1 - impact * fraction)
        return debt - proceeds - min(limit, (1 - haircut) * left), left, proceeds

    sale = 0.0
    if balance(0)[0] > 1e-10:
        lo, hi = 0.0, value
        for _ in range(48):
            mid = (lo + hi) / 2
            if balance(mid)[0] > 0:
                lo = mid
            else:
                hi = mid
        sale = hi
    _, left, proceeds = balance(sale)
    loss = value - left - proceeds
    debt -= proceeds
    cash += max(-debt, 0)
    debt = max(0.0, debt)
    return left, debt, cash, margin, call, paid, sale, loss


def simulate(frame, buffer, mode, scenario, *, prepayment=0, cash_drag_bp=0):
    v = 100.0
    d = 90.0 - prepayment - (buffer if mode == "prepay" else 0.0)
    c = buffer if mode == "cash" else 0.0
    fired = False
    for date, ret, funding, shock, *days in frame:
        cash_rate = funding - (cash_drag_bp * days[0] / 3600000 if cash_drag_bp else 0)
        prior = v + c - d
        income = v * ret + c * cash_rate - d * funding
        v *= 1 + ret
        d *= 1 + funding
        c *= 1 + cash_rate
        h = (
            0.05
            if scenario == "Base"
            else 0.12 if shock >= 75 else 0.08 if shock >= 40 else 0.05
        )
        hit = scenario in ("Rollover", "Feedback") and h == 0.12 and not fired
        fired |= hit
        v, d, c, margin, call, paid, sale, loss = settle(
            v, d, c, h, 0.90 if hit else 1.0, 0.005 if scenario == "Feedback" else 0.0
        )
        equity = v + c - d
        assert abs(equity - prior - income + loss) < 1e-8
        assert d <= (1 - h) * v + 1e-8 or v < 1e-8
        yield [date, h, hit, margin, call, paid, sale, loss, v, d, c, equity]
        if equity <= 0 or v < 1e-8:
            break


def run():
    y, r, _ = load()
    _, _, raw, _ = reprice(y)
    data = pd.DataFrame(
        dict(
            ret=raw[:, 2],
            funding=accrue(r, y.index).SOFR,
            shock=y.iloc[:, 3].diff(20) * 10000,
        ),
        index=y.index,
    ).loc["2019":]
    assert np.isfinite(data.values).all()
    stats = []
    logs = []
    for year, g in data.groupby(data.index.year):
        frame = list(g.itertuples(name=None))
        for scenario in ["Base", "Haircut", "Rollover", "Feedback"]:
            for mode in ["cash", "prepay"]:
                for b in range(0, 36):
                    path = pd.DataFrame(
                        simulate(frame, b, mode, scenario),
                        columns="date haircut rollover margin call paid sale impact assets debt cash equity".split(),
                    )
                    sales = path[path.sale > 1e-8]
                    stats.append(
                        [
                            year,
                            scenario,
                            mode,
                            b,
                            len(sales),
                            sales.date.min(),
                            path.sale.sum(),
                            path.call.max(),
                            path.paid.sum(),
                            path.impact.sum(),
                            path.equity.iloc[-1],
                            path.equity.min(),
                            path.assets.iloc[-1],
                        ]
                    )
                    if (
                        scenario == "Feedback"
                        and b in (0, 5, 10, 20)
                        and (mode == "cash" or b)
                    ):
                        logs.append(path.assign(mode=mode, buffer=b))
    df = pd.DataFrame(
        stats,
        columns="year scenario mode buffer sale_days first_sale sales peak_call cash_used impact end_equity min_equity end_assets".split(),
    )
    df.to_csv("liquidity_grid.csv", index=False, float_format="%.8f")
    log = pd.concat(logs)
    log.to_csv("liquidity_daily.csv", index=False, float_format="%.8f")
    mins = (
        df.query("sale_days==0 and mode=='cash'")
        .groupby(["year", "scenario"])
        .buffer.min()
        .unstack()
    )
    assert mins.shape == (7, 4) and not mins.isna().any().any()
    mins["prior_max"] = mins.Feedback.cummax().shift()
    actual = df.query("mode=='cash' and scenario=='Feedback'").set_index(
        ["year", "buffer"]
    )
    for year, b in mins.prior_max.dropna().items():
        for field in ["sales", "sale_days", "impact"]:
            mins.loc[year, "prior_" + field] = actual.loc[(year, b), field]
    mins.to_csv("liquidity_budget.csv", float_format="%.6f")
    print(mins)
    print(
        df.query(
            "year==2022 and (buffer==0 and mode=='cash' or scenario=='Feedback' and buffer in [5,10,20])"
        )
        .round(3)
        .to_string(index=False)
    )
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), layout="constrained")
    for b, g in log[(log.date.dt.year == 2022) & (log["mode"] == "cash")].groupby(
        "buffer"
    ):
        axes[0].plot(g.date, g.assets, label=f"USD {b}m reserve")
        axes[1].plot(g.date, g.sale.cumsum())
    for ax, title in zip(
        axes,
        [
            "Remaining bond market value ($m)",
            "Cumulative forced sales at pre-sale marks ($m)",
        ],
    ):
        ax.set_title(title, loc="left")
        ax.grid(alpha=0.2)
    axes[0].legend(ncol=4)
    fig.suptitle(
        "2022 Treasury liquidity stress   /   USD 100m initial bonds and USD 90m repo",
        fontsize=15,
    )
    fig.savefig("liquidity.png", dpi=150)


if __name__ == "__main__":
    run()
