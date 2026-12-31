"""Build a standalone offline report from the research outputs."""

from pathlib import Path
import pandas as pd
import json


def build():
    data = {}
    for name in ["results", "regimes", "hedge_results", "stress"]:
        frame = pd.read_csv(name + ".csv", keep_default_na=False)
        data[name] = frame.to_dict("records")
    curve = pd.read_csv("raw/curve", skiprows=9, index_col=0, parse_dates=True)
    cols = [f"SVENY{x:02}" for x in [1, 2, 3, 5, 7, 10]]
    curve = curve.loc["2005":"2025", cols].dropna()
    data["dates"] = curve.index.strftime("%Y-%m-%d").tolist()
    data["curve"] = curve.round(4).values.tolist()
    assert len(curve) == 5253
    template = Path("dashboard.template.html").read_text()
    Path("docs").mkdir(exist_ok=True)
    Path("docs/index.html").write_text(
        template.replace(
            "/*DATA*/", json.dumps(data, separators=(",", ":"), allow_nan=False)
        )
    )


if __name__ == "__main__":
    build()
