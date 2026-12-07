"""Paper versions of the event-time and permutation figures: no title, no credit line, vector PDF.

Drawn from the saved coefficients (output/pooled_event_study.csv, output/confirm_event_study.csv) and placebo draws
(output/perm_draws_main.csv, output/perm_draws_confirm.csv), so it needs no re-estimation. The titled PNGs in figures/ remain the versions for the blog and X.
"""
import pathlib
import numpy as np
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
    fig.tight_layout(); fig.savefig(out, metadata={"CreationDate": None}); plt.close(fig)


def wide_plot(csv, out):
    """Registered model over hours -24..+24 (code/audit_review.py): coefficients with their placebo 2.5-97.5 range."""
    d = pd.read_csv(csv)
    k = d.rel_hour.values
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.fill_between(k, d.placebo_lo_pct, d.placebo_hi_pct, color="0.85", lw=0, label="95% range, 1,000 re-dated incident sets")
    ax.axhline(0, color="black", lw=0.7)
    ax.axvspan(-0.5, 1.5, color="0.5", alpha=0.10)
    ax.plot(k, d.effect_pct, "o-", color="black", lw=1.0, ms=2.8, label="Estimate")
    ax.set_xticks(range(-24, 25, 6))
    ax.set_xlim(-24.5, 24.5)
    ax.set_xlabel("Hours relative to posted incident start (shaded: the registered hours 0 and +1)")
    ax.set_ylabel("Heavy users vs. controls\n(log points)")
    ax.legend(frameon=False, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.tight_layout(); fig.savefig(out, metadata={"CreationDate": None}); plt.close(fig)


def perm_plot(csv, xlab, out):
    """Histogram of placebo estimates (re-dated incidents) with the actual estimate marked.
    The axis is cut at 2.5 times the actual estimate; the few placebo estimates beyond it are drawn in the end bins."""
    d = pd.read_csv(csv)
    actual = d.actual.iloc[0]
    draws = d.draw.values
    lim = 2.5 * abs(actual)
    bins = np.linspace(-lim, lim, 41)
    shown = np.clip(draws, -lim + 1e-9, lim - 1e-9)
    far = np.abs(draws) >= abs(actual)
    fig, ax = plt.subplots(figsize=(6.0, 2.8))
    ax.hist(shown[~far], bins=bins, color="0.78", lw=0, label="Placebo estimates")
    ax.hist(shown[far], bins=bins, color="0.25", lw=0, label="Placebo estimates as far from zero as the estimate")
    ax.axvline(actual, color="black", lw=1.4)
    ax.axvline(-actual, color="black", lw=0.8, ls=":")
    top = ax.get_ylim()[1]
    ax.set_ylim(0, top * 1.25)
    ax.text(actual, top * 1.12, f"Estimate: {actual:+.1f} " if actual < 0 else f" Estimate: {actual:+.1f}",
            ha="right" if actual < 0 else "left", va="center", fontsize=8)
    ax.set_xlim(-lim, lim)
    ax.set_xlabel(xlab); ax.set_ylabel("Number of draws")
    leg = ax.legend(frameon=True, fontsize=7.5, loc="upper right", facecolor="white", edgecolor="none", framealpha=1)
    leg.set_zorder(5)
    fig.tight_layout(); fig.savefig(out, metadata={"CreationDate": None}); plt.close(fig)


if __name__ == "__main__":
    event_plot(OUT / "pooled_event_study.csv", "Claude-tagged commits (%)", FIG / "fig_headline_paper.pdf")
    if (OUT / "confirm_event_study.csv").exists():
        event_plot(OUT / "confirm_event_study.csv", "Pushes per developer, heavy users\nvs. controls (log points)",
                   FIG / "fig_confirm_paper.pdf")
    if (OUT / "review_event_wide.csv").exists():
        wide_plot(OUT / "review_event_wide.csv", FIG / "fig_wide_paper.pdf")
    if (OUT / "perm_draws_main.csv").exists():
        perm_plot(OUT / "perm_draws_main.csv", "Placebo estimate, Claude-tagged commits (log points)",
                  FIG / "fig_perm_main_paper.pdf")
    if (OUT / "perm_draws_confirm.csv").exists():
        perm_plot(OUT / "perm_draws_confirm.csv", "Placebo estimate, heavy users vs. controls (log points)",
                  FIG / "fig_perm_confirm_paper.pdf")
