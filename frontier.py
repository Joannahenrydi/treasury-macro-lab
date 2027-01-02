"""Fixed equity Treasury grid. USD millions unless labeled."""

from stress_mc import load, scenarios, liquidate, es, np, pd, plt


def book(moves, w, a, q, b, z, stress, locked=False):
    duration = 2 + 8 * q
    capital = a * max(0.02, 0.01 * duration * (1 - z))
    v = np.full(len(w), float(a))
    d = np.full(len(w), float(a + b - 30))
    c = np.full(len(w), float(b))
    sales = np.zeros(len(w))
    escrow = np.zeros(len(w))
    h = 0.15 if stress else 0.05
    for j in range(20):
        dy2, dy10 = moves[:, j, :].T
        r2 = np.exp(-2 * dy2) - 1
        r10 = np.exp(-10 * dy10) - 1
        v0 = v.copy()
        v *= 1 + (1 - q) * (r2 + 0.04 / 252) + q * (r10 + 0.05 / 252)
        d *= 1 + (0.04 + 0.001 + 0.0025 * q) / 252
        c *= 1 + 0.035 / 252
        hedge = -v0 * z * ((1 - q) * r2 + q * (r10 + 0.01 / 252))
        held = np.maximum(hedge, 0) if locked else 0
        escrow += held
        c += hedge - held - v0 * z * 0.0034 / 252 - capital * 0.10 / 252
        d += np.maximum(-c, 0)
        c = np.maximum(c, 0)
        v, d, c, s, _ = liquidate(v, d, c, h, w[:, j], 0.005)
        sales += s
        assert np.all((d <= (1 - h) * v + 1e-7) | (v < 1e-8))
    return v + c + escrow - d - 30, sales


def eligible(g):
    return (g.sale_prob <= 0.10) & (g.capital <= 5) & (g.dv01_usd <= 40000)


def frontier(g):
    x = g[eligible(g)].sort_values(["loss_es", "mean_pnl"], ascending=[True, False])
    return x[x.mean_pnl > x.mean_pnl.cummax().shift(fill_value=-np.inf)]


def run():
    y, _, _ = load()
    m, w = scenarios(y)
    neutral = m - y[["SVENY02", "SVENY10"]].diff().loc["2019":"2025"].mean().values
    rows = []
    for a in [60, 80, 100]:
        for q in [0, 0.25, 0.5, 0.75, 1]:
            for b in [0, 5, 10, 15]:
                for z in [0, 0.25, 0.5, 0.75, 1]:
                    dv = a * (2 + 8 * q) * (1 - z) * 100
                    pnl, _ = book(neutral, w, a, q, b, z, False)
                    bad, sales = book(m + 0.001, w, a, q, b, z, True)
                    for label, i in [
                        ("Design", slice(0, 5000)),
                        ("Check", slice(5000, None)),
                    ]:
                        rows.append(
                            [
                                label,
                                a,
                                q,
                                b,
                                z,
                                a + b - 30,
                                dv,
                                max(0.02 * a, dv / 10000),
                                pnl[i].mean(),
                                pnl[i].std() / np.sqrt(len(pnl[i])),
                                (sales[i] > 1e-8).mean(),
                                es(-bad[i]),
                            ]
                        )
    g = pd.DataFrame(
        rows,
        columns="sample bonds ten_weight cash hedge repo dv01_usd capital mean_pnl mc_se sale_prob loss_es".split(),
    )
    g["eligible"] = eligible(g)
    g.to_csv("frontier_grid.csv", index=False, float_format="%.10f")
    design = g[g["sample"] == "Design"]
    check = g[g["sample"] == "Check"]
    f = frontier(design)
    print(len(f), design.eligible.sum())
    keys = ["bonds", "ten_weight", "cash", "hedge"]
    paired = f.merge(check, on=keys, suffixes=("", "_check"))
    restricted = []
    for r in f.itertuples():
        _, s = book(
            m[5000:] + 0.001,
            w[5000:],
            r.bonds,
            r.ten_weight,
            r.cash,
            r.hedge,
            True,
            locked=True,
        )
        restricted.append((s > 1e-8).mean())
    paired["locked_sale_prob_check"] = restricted
    paired.to_csv("frontier.csv", index=False, float_format="%.10f")
    print(
        paired[
            [
                "bonds",
                "ten_weight",
                "cash",
                "hedge",
                "mean_pnl",
                "mc_se",
                "sale_prob",
                "loss_es",
                "mean_pnl_check",
                "sale_prob_check",
                "loss_es_check",
            ]
        ]
        .round(5)
        .tail(12)
        .to_string(index=False)
    )
    fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
    for label, x, color in [
        ("Outside limits", design[~design.eligible], "#c8ced6"),
        ("Within limits", design[design.eligible], "#4088ac"),
    ]:
        ax.scatter(x.loss_es, x.mean_pnl * 1000, c=color, label=label, alpha=0.7)
    ax.plot(
        f.loss_es, f.mean_pnl * 1000, "o-", color="#006246", label="Design frontier"
    )
    ax.scatter(
        paired.loss_es_check,
        paired.mean_pnl_check * 1000,
        marker="x",
        color="#cc5218",
        label="Same portfolios, fresh draws",
    )
    ax.set(
        xlabel="Stressed 95% expected shortfall of economic loss ($m)",
        ylabel="Neutral mean economic P&L ($ thousands)",
    )
    ax.set_title(
        "Treasury allocation frontier   /   20 sessions, $30m fixed equity",
        loc="left",
        fontsize=15,
    )
    ax.legend()
    ax.grid(alpha=0.16)
    fig.savefig("frontier.png", dpi=160)


if __name__ == "__main__":
    run()
