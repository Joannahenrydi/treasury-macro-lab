"""Lagged liquidity warnings and collateral-constrained repo draws."""

from liquidity import load, accrue, reprice, pd, plt, settle


def signals(y, r):
    ten = y.SVENY10
    gap = (r.SOFR - r.TGCR).reindex(y.index, method="ffill")
    x = pd.DataFrame(
        dict(
            vol=ten.diff().rolling(20).std() * 10000,
            slope=(ten - y.SVENY02).diff(20).abs() * 10000,
            funding_gap=gap.shift(1) * 10000,
        )
    )
    flags = x.ge([6, 20, 3], axis=1)
    flags["any_signal"] = flags.any(axis=1)
    flags["two_signals"] = flags.iloc[:, :3].sum(axis=1) >= 2
    return pd.concat([x.add_suffix("_bp"), flags], axis=1).shift(1)


def rebalance(v, d, c, h, target, fee):
    draw = min(max(0, target - c), max(0, (1 - h) * v - d))
    repay = min(d, max(0, c - target))
    return d + draw - repay, c + draw * (1 - fee) - repay, draw


def path(group, rule, fee):
    v, d, c = 100.0, 70.0, 0.0
    fired = False
    for t in group.itertuples():
        prior = v + c - d
        income = v * t.ret + (c - d) * t.rate - c * t.days * 50 / 3600000
        v *= 1 + t.ret
        d *= 1 + t.rate
        c *= 1 + t.rate - t.days * 50 / 3600000
        h = 0.12 if t.shock >= 75 else 0.08 if t.shock >= 40 else 0.05
        hit = h == 0.12 and not fired
        fired |= hit
        opening = c
        v, d, c, _, _, _, sale, loss = settle(v, d, c, h, 0.9 if hit else 1)
        active = getattr(t, rule)
        d, c, draw = rebalance(v, d, c, h, 5 if active and not hit else 0, fee)
        equity = v + c - d
        assert abs(equity - prior - income + loss + draw * fee) < 1e-8
        assert c >= -1e-8 and d <= (1 - h) * v + 1e-8 and equity > 0
        yield t.Index, active, opening, hit, sale, draw, c, equity - 30


def run():
    y, r, _ = load()
    _, _, raw, _ = reprice(y)
    data = (
        signals(y, r)
        .assign(
            ret=raw[:, 2],
            rate=accrue(r, y.index).SOFR,
            days=y.index.to_series().diff().dt.days,
            shock=y.SVENY10.diff(20) * 10000,
            never=False,
            always=True,
        )
        .loc["2019":]
    )
    assert data.notna().all().all()
    data.to_csv("warning_inputs.csv", float_format="%.10f")
    rows = []
    logs = []
    for year, g in data.groupby(data.index.year):
        for fee in [0, 1, 5]:
            for rule in [
                "never",
                "always",
                "vol",
                "slope",
                "funding_gap",
                "any_signal",
                "two_signals",
            ]:
                p = pd.DataFrame(
                    path(g, rule, fee / 10000),
                    columns="date active opening rollover sales draw cash pnl".split(),
                )
                if fee == 1:
                    logs.append(p.assign(rule=rule))
                rows.append(
                    [
                        year,
                        fee,
                        rule,
                        p.active.sum(),
                        p.draw.sum(),
                        p.sales.sum(),
                        p.pnl.iloc[-1],
                    ]
                )
    a = pd.DataFrame(rows, columns="year fee_bp rule days draws sales pnl".split())
    a["delta"] = a.pnl - a.groupby(["year", "fee_bp"]).pnl.transform("first")
    a.to_csv("warning.csv", index=False, float_format="%.10f")
    daily = pd.concat(logs)
    daily.to_csv("warning_daily.csv", index=False, float_format="%.8f")
    sweep = []
    for cutoff in range(4, 11):
        for year, g in data.groupby(data.index.year):
            records = list(
                path(g.assign(trigger=g.vol_bp >= cutoff), "trigger", 0.0001)
            )
            sweep.append(
                [
                    cutoff,
                    year,
                    sum(x[1] for x in records),
                    sum(x[4] for x in records),
                    records[-1][-1],
                ]
            )
    pd.DataFrame(sweep, columns="cutoff year days sales pnl".split()).to_csv(
        "warning_thresholds.csv", index=False, float_format="%.10f"
    )
    print(
        a.groupby(["fee_bp", "rule"])[["days", "draws", "sales", "delta"]]
        .sum()
        .round(4)
    )
    print(
        daily.query("rollover and date.dt.year==2022", engine="python").to_string(
            index=False
        )
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
    z = a.query("fee_bp==1").groupby("rule", sort=False).sum()
    for ax, x, title in zip(
        axes,
        [z.sales, z.delta * 1000],
        ["Forced sales ($m)", "P&L vs. no draw ($ thousands)"],
    ):
        ax.barh(
            [
                "Never",
                "Always",
                "Volatility",
                "Curve",
                "Funding",
                "Any signal",
                "Two or more",
            ],
            x,
            color="#147b79",
        )
        ax.invert_yaxis()
        ax.set_title(title, loc="left")
        ax.axvline(0, color="grey", lw=0.8)
    fig.suptitle(
        "Treasury liquidity warnings   /   2019–2025 totals, 1 bp draw fee", fontsize=15
    )
    fig.savefig("warning.png", dpi=160)


if __name__ == "__main__":
    run()
