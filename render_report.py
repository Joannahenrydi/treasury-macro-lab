"""Print REPORT.md with Pandoc and a local Chrome installation."""

from pathlib import Path
import re
import subprocess
import tempfile
import os


def render():
    root = Path(__file__).resolve().parent
    body = subprocess.check_output(
        ["pandoc", "-f", "gfm", "-t", "html5", "REPORT.md"], cwd=root, text=True
    )
    body = re.sub(
        r'<p><a name="([^"]+)"></a></p>\s*<h2 id="[^"]+">', r'<h2 id="\1">', body
    )
    body = re.sub(
        r'href="([^"]+\.csv)"',
        r'href="https://github.com/Joannahenrydi/treasury-macro-lab/blob/main/\1"',
        body,
    )
    chrome = os.getenv(
        "CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    )
    with tempfile.TemporaryDirectory() as profile, tempfile.NamedTemporaryFile(
        dir=root, suffix=".html", mode="w"
    ) as f:
        f.write(
            '<!doctype html><html lang="en"><meta charset="utf-8"><title>Treasury Macro Lab | Research report</title><style>'
            + (root / "report.css").read_text()
            + "</style>"
            + body
            + "</html>"
        )
        f.flush()
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--disable-background-networking",
                "--no-first-run",
                "--user-data-dir=" + profile,
                "--no-pdf-header-footer",
                "--print-to-pdf=" + str(root / "REPORT.pdf"),
                Path(f.name).as_uri(),
            ],
            check=True,
        )


if __name__ == "__main__":
    render()
