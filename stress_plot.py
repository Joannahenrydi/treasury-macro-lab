import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from stress import ENDS


def plot():
    frame = pd.read_csv("stress.csv", keep_default_na=False).query("book=='C'")
    grid = (
        frame.pivot(index="hedge", columns="scenario", values="net").loc[
            ["None", "2Y", "5Y", "10Y", "Pro rata"], list(ENDS)
        ]
        / 1e6
    )
    fig, ax = plt.subplots(figsize=(10, 5.4))
    fig.subplots_adjust(left=0.16, right=0.97, top=0.71, bottom=0.14)
    fig.text(
        0.04,
        0.90,
        "Curve strategy   /   Equal DV01 cuts, different outcomes",
        fontsize=17,
        weight="bold",
        color="#17324a",
    )
    fig.text(
        0.04,
        0.835,
        "USD millions per $100m NAV   •   30 Dec 2025 close   •   Each overlay cuts total DV01 by 25%",
        fontsize=11,
    )
    ax.imshow(grid, cmap="BrBG", vmin=-5.5, vmax=5.5, aspect="auto")
    ax.set_xticks(
        range(5),
        [
            "Parallel +100",
            "Bear steepener",
            "Bear flattener",
            "Bull steepener",
            "Bull flattener",
        ],
    )
    ax.xaxis.tick_top()
    ax.set_yticks(
        range(5), ["No overlay", "2Y short", "5Y short", "10Y short", "Pro rata"]
    )
    ax.tick_params(length=0, pad=9)
    for (i, j), v in np.ndenumerate(grid.values):
        ax.text(
            j,
            i,
            f"{v:+.2f}",
            ha="center",
            va="center",
            fontsize=13,
            color="white" if abs(v) > 2.8 else "#142c40",
        )
    for edge in ax.spines.values():
        edge.set_visible(False)
    fig.text(
        0.04,
        0.045,
        "Full repricing after 1 bp entry cost on new shorts. Brown = loss, teal = gain. Instantaneous shocks.",
        fontsize=10,
    )
    fig.savefig("stress.png", dpi=160)


if __name__ == "__main__":
    plot()
