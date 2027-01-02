"""Check the lower exposure boundary and the cash grid in the working paper."""

from frontier import load, scenarios, book, es, pd

y, _, _ = load()
m, w = scenarios(y)
neutral = m - y[["SVENY02", "SVENY10"]].diff().loc["2019":"2025"].mean().values
rows = []
for a in [30, 40, 50, 60, 80, 100]:
    for b in [0, 2.5, 5, 7.5, 10, 15]:
        for q, z in [(0, 0), (0.5, 0), (0.5, 0.75)]:
            x, _ = book(neutral, w, a, q, b, z, False)
            loss, sales = book(m + 0.001, w, a, q, b, z, True)
            for label, i in [("Design", slice(0, 5000)), ("Check", slice(5000, None))]:
                rows.append(
                    [
                        label,
                        a,
                        b,
                        q,
                        z,
                        x[i].mean(),
                        es(-loss[i]),
                        (sales[i] > 1e-8).mean(),
                        a * (2 + 8 * q) * (1 - z) * 100,
                    ]
                )
pd.DataFrame(
    rows,
    columns="sample bonds cash ten_weight hedge mean_pnl loss_es sale_prob dv01_usd".split(),
).to_csv("boundary.csv", index=False, float_format="%.10f")
