"""Paper versions of the event-time figures: no title, no credit line, vector PDF.

Drawn from the saved coefficients (output/pooled_event_study.csv, output/confirm_event_study.csv), so it needs no
re-estimation. The titled PNGs in figures/ remain the versions for the blog and X.
"""
import pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "output", ROOT / "figures"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})


def event_plot(csv, ylab, out):
    d = pd.read_csv(csv)
    k = d.rel_hour.values
    fig, ax = plt.subplots(figsize=(6.0, 3.3))
    ax.fill_between(k, d.placebo_lo_pct, d.placebo_hi_pct, color="0.85", lw=0, label="95% range, re-dated incidents")
    ax.axhline(0, color="black", lw=0.7)
    ax.axvspan(-0.5, 0.5, color="0.5", alpha=0.08)
    ax.plot(k, d.effect_pct, "o-", color="black", lw=1.4, ms=4, label="Estimate")
    ax.set_xticks(k); ax.set_xticklabels([f"{x:+d}" if x else "0" for x in k])
    ax.set_xlabel("Hours relative to posted incident start"); ax.set_ylabel(ylab)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(out); plt.close(fig)


if __name__ == "__main__":
    event_plot(OUT / "pooled_event_study.csv", "Claude-tagged commits (%)", FIG / "fig_headline_paper.pdf")
    if (OUT / "confirm_event_study.csv").exists():
        event_plot(OUT / "confirm_event_study.csv", "Pushes per developer,\nheavy users vs. controls (%)",
                   FIG / "fig_confirm_paper.pdf")
