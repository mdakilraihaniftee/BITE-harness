"""Regenerate the anonymous LaTeX body from docs/icaps2027/capacity_phase4/MANUSCRIPT_DRAFT.md (needs pandoc).

    python scripts/capacity4_latex.py [--figure RUN/figures/w01_figure.pdf]

Writes latex/body.tex (abstract section -> abstract environment, section numbers stripped) and copies the
figure.  Compiling main.tex additionally needs a LaTeX engine and the official AAAI-27 Author Kit, neither
of which is shipped here.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs/icaps2027/capacity_phase4"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure", type=Path)
    a = ap.parse_args(argv)
    body = DOCS / "latex/body.tex"
    subprocess.run(["pandoc", str(DOCS / "MANUSCRIPT_DRAFT.md"), "-f", "markdown", "-t", "latex",
                    "--top-level-division=section", "-o", str(body)], check=True)
    s = body.read_text()
    s = re.sub(r"\\section\{(\d+) ", r"\\section{", s)
    s = s.replace("\\section{Abstract}\\label{abstract}", "\\begin{abstract}", 1)
    i = s.index("\\section{", s.index("\\begin{abstract}"))
    body.write_text(s[:i] + "\\end{abstract}\n\n" + s[i:])
    if a.figure:
        shutil.copy(a.figure, DOCS / "latex/w01_figure.pdf")
    print("latex body regenerated:", body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
