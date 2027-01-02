"""Paired 20-session Treasury stress experiments. USD millions."""

from liquidity import load, np, pd, plt

N = 20000
SEED = 73109


def scenarios(y, n=N):
    rng = np.random.default_rng(SEED)
    dy = y[["SVENY02", "SVENY10"]].diff().loc["2019":"2025"].values
    starts = rng.integers(len(dy) - 4, size=(n, 4))
    moves = dy[(starts[:, :, None] + np.arange(5)).reshape(n, 20)]
    event = rng.random(n) < 0.2
    day = rng.integers(20, size=n)
    size = rng.uniform(0.05, 0.20, n)
    withdrawal = np.zeros((n, 20))
    withdrawal[np.arange(n), day] = event * size
    return moves, withdrawal


def liquidate(v, d, c, h, w, k):
    limit = d * (1 - w)
    call = np.maximum.reduce([d - limit, d - (1 - h) * v, np.zeros_like(v)])
    paid = np.minimum(c, call)
    d = d - paid
    gap = call - paid
    sale = np.zeros_like(v)
    i = gap > 1e-10
    a = v[i]
    lo = np.zeros_like(a)
    hi = a.copy()
    for _ in range(36):
        mid = (lo + hi) / 2
        frac = mid / a
        left = (a - mid) * (1 - k * frac)
        short = d[i] - mid * (0.9999 - k * frac / 2) > np.minimum(
            limit[i], (1 - h) * left
        )
        lo = np.where(short, mid, lo)
        hi = np.where(short, hi, mid)
    sale[i] = hi
    f = np.divide(sale, v, out=np.zeros_like(v), where=v > 0)
    left = (v - sale) * (1 - k * f)
    debt = d - sale * (0.9999 - k * f / 2)
    return left, debt, c - paid, sale, gap


def simulate(moves, w, cash, drift, h, k, short=0):
    n = len(w)
    v = np.full(n, 100.0)
    d = np.full(n, 70.0 + cash)
    c = np.full(n, float(cash))
    sales = np.zeros(n)
    peak = np.zeros(n)
    for j in range(20):
        v *= (1 - short) * np.exp(
            -10 * (moves[:, j, 1] + drift / 200000)
        ) + short * np.exp(-2 * (moves[:, j, 0] + drift / 200000))
        v, d, c, s, g = liquidate(v, d, c, h, w[:, j], k)
        sales += s
        peak = np.maximum(peak, g)
        assert np.all((d <= (1 - h) * v + 1e-7) | (v < 1e-8))
    return sales, peak, v + c - d


def es(x):
    return np.sort(x)[-int(np.ceil(len(x) * 0.05)) :].mean()


def run():
    y, _, _ = load()
    moves, w = scenarios(y)
    rows = []
    for name, drift, h, k in [
        ("Ordinary", 0, 0.05, 0.005),
        ("Rate shock", 200, 0.05, 0.005),
        ("Haircut jump", 0, 0.15, 0.005),
        ("Combined", 200, 0.15, 0.005),
        ("Illiquid", 200, 0.15, 0.025),
        ("Combined mix", 200, 0.15, 0.005),
    ]:
        for cash in [0, 5, 10, 15, 20]:
            sales, gap, equity = simulate(
                moves, w, cash, drift, h, k, 0.5 if name == "Combined mix" else 0
            )
            for label, mask in [
                ("All", np.ones(N, bool)),
                ("Withdrawal", w.sum(1) > 0),
                ("No withdrawal", w.sum(1) == 0),
            ]:
                x = sales[mask]
                p = (x > 1e-8).mean()
                rows.append(
                    [
                        name,
                        cash,
                        label,
                        len(x),
                        p,
                        np.sqrt(p * (1 - p) / len(x)),
                        x.mean(),
                        es(x),
                        es(gap[mask]),
                        (equity[mask] <= 0).mean(),
                    ]
                )
    df = pd.DataFrame(
        rows,
        columns="scenario cash group n sale_prob mc_se mean_sales sales_es95 peak_gap_es95 nonpositive_equity".split(),
    )
    df.to_csv("stress_mc.csv", index=False, float_format="%.8f")
    rev = pd.DataFrame(
        [
            [b, h, 100 * b / (70 + b), 1000 * np.log((1 - h) * 100 / 70)]
            for b in range(0, 21, 5)
            for h in [0.05, 0.1, 0.15, 0.2, 0.25, 0.3]
        ],
        columns="cash haircut withdrawal_pct yield_bp".split(),
    )
    rev.to_csv("stress_reverse.csv", index=False, float_format="%.6f")
    allpaths = df[df.group == "All"]
    print(allpaths[allpaths.cash.isin([0, 10, 20])].round(4).to_string(index=False))
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout="constrained")
    for name, g in allpaths.groupby("scenario", sort=False):
        for ax, x in zip(axes, [100 * g.sale_prob, g.sales_es95]):
            ax.plot(
                g.cash,
                x,
                marker="o",
                label=name,
                linestyle=(
                    "--"
                    if name in ("Illiquid", "Combined mix", "Haircut jump")
                    else "-"
                ),
            )
    for ax, title in zip(
        axes,
        ["Probability of forced sales (%)", "Mean sales in worst 5% of paths ($m)"],
    ):
        ax.set_title(title, loc="left")
        ax.set_xticks(range(0, 21, 5))
        ax.set_xlabel("Initial reserve ($m)")
        ax.grid(alpha=0.2)
    axes[1].legend(fontsize=8)
    fig.suptitle(
        "Treasury liquidity stress   /   20 sessions, $30m fixed equity", fontsize=15
    )
    fig.savefig("stress_mc.png", dpi=160)


if __name__ == "__main__":
    run()
