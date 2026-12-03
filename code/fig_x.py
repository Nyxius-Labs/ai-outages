"""Single X/social image: Claude-tagged commits around Claude incidents (from output/pooled_event_study.csv)."""
import pathlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "output/pooled_event_study.csv")
k, e = d.rel_hour.values, d.effect_pct.values

BG, INK, MUTED, BAND, ACC = "#000000", "#ffffff", "#9a9a9a", "#2e2e2e", "#ff5a36"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=BG)
ax = fig.add_axes([0.08, 0.17, 0.88, 0.56], facecolor=BG)

ax.fill_between(k, d.placebo_lo_pct, d.placebo_hi_pct, color=BAND, lw=0)
ax.axhline(0, color="#555555", lw=1.2)
ax.axvspan(-0.5, 0.5, color=ACC, alpha=0.10, lw=0)
ax.plot(k, e, color=INK, lw=4, solid_capstyle="round", zorder=3)
ax.scatter(k, e, s=70, color=INK, zorder=4)
i0 = list(k).index(0)
ax.scatter([0], [e[i0]], s=260, color=ACC, zorder=5)
ax.annotate(f"\u2212{abs(e[i0]):.0f}% in the\noutage hour", xy=(0, e[i0]), xytext=(0.55, e[i0] - 1.5),
            fontsize=30, fontweight="bold", color=ACC, va="center")
ax.text(2.5, 6.2, "never made up\nafterwards", fontsize=26, color=INK, ha="center", va="center")
ax.text(4.0, d.placebo_lo_pct.iloc[-1] - 0.8, "normal range", fontsize=18, color=MUTED, ha="right", va="top")

ax.set_xticks(k)
ax.set_xticklabels([f"{x:+d}h".replace("-", "\u2212") if x else "outage\nstarts" for x in k], fontsize=20)
ax.set_yticks([-10, 0, 10]); ax.set_yticklabels(["−10%", "0", "+10%"], fontsize=20)
ax.set_ylim(-17, 13.5); ax.set_xlim(-3.3, 4.3)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0, pad=10)

fig.text(0.08, 0.90, "When Claude goes down, Claude Code", fontsize=46, fontweight="bold", color=INK)
fig.text(0.08, 0.815, "commits drop, and don't come back", fontsize=46, fontweight="bold", color=INK)
fig.text(0.08, 0.04, "Claude Code commits on public GitHub, 27 major Claude incidents (Jun–Sep 2025), vs. the same hour in other weeks",
         fontsize=14, color=MUTED)
fig.text(0.96, 0.04, "nyxius.io", fontsize=17, color=INK, ha="right", fontweight="bold")
fig.savefig(ROOT / "figures/fig_x_post.png", facecolor=BG)
print("saved")
