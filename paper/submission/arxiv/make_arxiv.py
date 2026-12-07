#!/usr/bin/env python3
"""Build the arXiv upload from the paper sources.

Usage (from the repository root of a paper-draft checkout):
    python3 submission/arxiv/make_arxiv.py [--paper-dir .] [--allow-todo]

What it does:
  1. Reads main.tex and replaces every \\input{numbers.tex} / \\input{tab_*.tex} with the
     file's contents, so the upload is a single .tex file.
  2. Replaces the draft date line ("Preliminary; do not cite") with a dated version line.
  3. Points \\bibliography at refs_checked.bib (the verified bibliography).
  4. Adds \\pdfoutput=1 as the first line (tells arXiv to use pdfLaTeX).
  5. Compiles once with tectonic to produce ms.bbl, then writes
     submission/arxiv/upload/{ms.tex, ms.bbl, figs/*.pdf} and submission/arxiv/arxiv_upload.tar.gz.

It refuses to build while the author line still contains \\todo, unless --allow-todo is given
(used only for a test build).
"""
import argparse
import datetime
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TECTONIC = Path.home() / ".local/bin/tectonic"


def flatten(tex: str, paper: Path) -> str:
    def repl(m):
        name = m.group(1)
        if not name.endswith(".tex"):
            name += ".tex"
        body = (paper / name).read_text()
        return f"%%% begin {name}\n{body.rstrip()}\n%%% end {name}"
    return re.sub(r"\\input\{([^}]+)\}", repl, tex)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper-dir", default=str(HERE.parent.parent))
    ap.add_argument("--allow-todo", action="store_true")
    ap.add_argument("--version-date", default=datetime.date.today().strftime("%-d %B %Y"))
    a = ap.parse_args()
    paper = Path(a.paper_dir).resolve()

    tex = (paper / "main.tex").read_text()
    author = re.search(r"\\author\{(.*?)\}\s*\n", tex, re.S)
    if author and "\\todo" in author.group(1) and not a.allow_todo:
        sys.exit("Author line still has \\todo{...}. Fill it in main.tex first (or pass --allow-todo for a test build).")

    tex = flatten(tex, paper)
    tex = re.sub(r"\\date\{[^\n]*\}", lambda m: "\\date{This version: " + a.version_date + "}", tex, count=1)
    tex = tex.replace("\\bibliography{refs}", "\\bibliography{refs_checked}")
    tex = "\\pdfoutput=1\n" + tex
    if "\\todo{" in tex.split("\\begin{document}", 1)[1]:
        print("WARNING: \\todo{...} remains in the body text.", file=sys.stderr)

    build = HERE / "build"
    if build.exists():
        shutil.rmtree(build)
    (build / "figs").mkdir(parents=True)
    (build / "ms.tex").write_text(tex)
    shutil.copy(HERE.parent / "refs_checked.bib", build / "refs_checked.bib")
    figs = sorted(set(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", tex)))
    for f in figs:
        shutil.copy(paper / f, build / f)
    # tectonic is XeTeX-based and trips over \pdfoutput, so it compiles a copy without that line.
    # The .bbl does not depend on the engine; it is renamed to match ms.tex.
    (build / "ms_tectonic.tex").write_text(tex.split("\n", 1)[1])
    subprocess.run([str(TECTONIC), "--keep-intermediates", "ms_tectonic.tex"], cwd=build, check=True)
    shutil.move(build / "ms_tectonic.bbl", build / "ms.bbl")
    shutil.move(build / "ms_tectonic.pdf", build / "ms.pdf")

    up = HERE / "upload"
    if up.exists():
        shutil.rmtree(up)
    (up / "figs").mkdir(parents=True)
    for f in ["ms.tex", "ms.bbl"] + figs:
        shutil.copy(build / f, up / f)
    shutil.copy(build / "ms.pdf", HERE / "ms_tectonic.pdf")
    with tarfile.open(HERE / "arxiv_upload.tar.gz", "w:gz") as t:
        for f in ["ms.tex", "ms.bbl"] + figs:
            t.add(up / f, arcname=f)
    print("Wrote", up, "and", HERE / "arxiv_upload.tar.gz")


if __name__ == "__main__":
    main()
