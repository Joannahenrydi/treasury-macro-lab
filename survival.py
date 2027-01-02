"""Allocate a fixed $20m between cash and repo repayment. USD millions."""

from liquidity import simulate, load, accrue, reprice, pd, plt


def select(history, penalty):
    score = history.pnl - history.sales * penalty / 10000
    return score.groupby(history.cash).mean().round(10).idxmax()


def run():
    y, r, _ = load()
    _, _, raw, _ = reprice(y)
    data = pd.DataFrame(
        dict(
            ret=raw[:, 2],
            funding=accrue(r, y.index).SOFR,
            shock=y.iloc[:, 3].diff(20) * 10000,
            days=y.index.to_series().diff().dt.days,
        ),
        index=y.index,
    ).loc["2019":]
    assert data.notna().all().all()
    rows = []
    for year, group in data.groupby(data.index.year):
        frame = list(group.itertuples(name=None))
        for drag in (0, 25, 50, 100):
            for cash in range(21):
                path = list(
                    simulate(
                        frame,
                        cash,
                        "cash",
                        "Feedback",
                        prepayment=20 - cash,
                        cash_drag_bp=drag,
                    )
                )
                assert len(path) == len(frame)
                rows.append(
                    [
                        year,
                        drag,
                        cash,
                        20 - cash,
                        sum(x[6] for x in path),
                        sum(x[7] for x in path),
                        path[-1][-1] - 30,
                    ]
                )
    g = pd.DataFrame(rows, columns="year drag cash prepay sales impact pnl".split())
    g.to_csv("survival.csv", index=False, float_format="%.10f")
    records = []
    for drag, group in g.groupby("drag"):
        for year in range(2020, 2026):
            past = group[group.year < year]
            current = group[group.year == year].set_index("cash")
            for penalty in (0, 100, 500):
                cash = select(past, penalty)
                row = current.loc[cash]
                records.append(
                    [
                        year,
                        drag,
                        penalty,
                        cash,
                        row.sales,
                        row.pnl,
                        row.pnl - current.loc[0].pnl,
                        current.loc[0].sales - row.sales,
                    ]
                )
    w = pd.DataFrame(
        records,
        columns="year drag penalty cash sales pnl delta_pnl avoided_sales".split(),
    )
    w.to_csv("survival_forward.csv", index=False, float_format="%.10f")
    print(w.groupby(["drag", "penalty"])[["delta_pnl", "avoided_sales"]].sum().round(4))
    print(w.query("drag==50 and penalty==500"))
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
    for drag, group in g.groupby("drag"):
        avg = group.groupby("cash").pnl.mean()
        axes[0].plot(avg.index, (avg - avg.iloc[0]) * 1000, label=f"{drag} bp")
    axes[0].legend(ncol=4, title="Cash yield below repo")
    axes[0].set_title(
        "Mean annual P&L vs. full prepayment ($ thousands), 2019–2025", loc="left"
    )
    s = g.query("year==2022 and drag==50")
    print(s.iloc[::5])
    axes[1].bar(s.cash, s.sales, color="#097d77")
    axes[1].set_title(
        "2022 forced sales ($ millions) at a 50 bp cash yield shortfall", loc="left"
    )
    for ax in axes:
        ax.set_xticks(range(0, 21, 2))
        ax.grid(axis="y", alpha=0.2)
    axes[1].set_xlabel("Initial cash ($ millions)   /   Remainder of $20m repays repo")
    fig.suptitle(
        "Cash or debt repayment?   |   $100m Treasuries, $30m equity", fontsize=16
    )
    fig.savefig("survival.png", dpi=160)


if __name__ == "__main__":
    run()
