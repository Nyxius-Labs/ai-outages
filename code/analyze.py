"""Pilot: when Claude goes down, what happens to AI-dependent developers' output?

Inputs : data/hourly/*.csv (from process_hour.py), events.csv
Design : for each outage day d, hours [start-3h, end+3h] on d-7, d and d+7.
  1. First stage: Claude-trailer commits per hour on the outage day vs. the same hours a week before/after.
  2. Classify developers on week -7 only (Claude users = >=1 Claude-trailer commit; controls = pushed, no AI trailer).
  3. Outcome on week 0 vs. week +7 (both out of the classification sample): pushes per developer-hour.
     DiD = (Claude users: w0 - w+7) - (controls: w0 - w+7), during outage hours and in the 3 hours after.
  4. Placebo: developers with Copilot/Codex/Cursor trailers (other AI) should not drop.
Run: PYTHONPATH=../.pylib python3 analyze.py
"""
import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIG, OUT = ROOT / "figures", ROOT / "output"
FIG.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(20261202)
NBOOT = 500


def load():
    fs = sorted((ROOT / "data/hourly").glob("*.csv"))
    d = pd.concat((pd.read_csv(f) for f in fs), ignore_index=True)
    d["ts"] = pd.to_datetime(d["hour"].str.rsplit("-", n=1).str[0]) + pd.to_timedelta(
        d["hour"].str.rsplit("-", n=1).str[1].astype(int), unit="h")
    d["ts"] = d["ts"].dt.tz_localize("UTC")
    return d[d.is_bot == 0]


def tag(d, ev):
    rows = []
    for _, e in ev.iterrows():
        s, t = pd.Timestamp(e.start_utc), pd.Timestamp(e.end_utc)
        h0 = s.floor("h") - pd.Timedelta(hours=3); h1 = t.floor("h") + pd.Timedelta(hours=3)
        for wk in (-7, 0, 7):
            off = pd.Timedelta(days=wk)
            m = (d.ts >= h0 + off) & (d.ts <= h1 + off)
            x = d[m].copy()
            x["event"] = e.event_id; x["week"] = wk
            x["rel"] = ((x.ts - off - s.floor("h")) / pd.Timedelta(hours=1)).astype(int)
            x["phase"] = np.select(
                [x.ts - off < s.floor("h"), x.ts - off <= t.floor("h")], ["pre", "outage"], "post")
            rows.append(x)
    return pd.concat(rows, ignore_index=True)


def did(panel, users, ctrl, phase):
    """Per-developer mean pushes/hour in phase, week 0 vs week +7. Returns DiD and its % of users' w+7 level."""
    def rate(ids, wk):
        sub = panel[(panel.week == wk) & (panel.phase == phase)]
        hrs = sub.rel.nunique()
        s = sub[sub.actor_id.isin(ids)].groupby("actor_id").pushes.sum()
        return s.reindex(list(ids), fill_value=0) / max(hrs, 1)
    u0, u7, c0, c7 = rate(users, 0), rate(users, 7), rate(ctrl, 0), rate(ctrl, 7)
    du, dc = (u0 - u7), (c0 - c7)
    est = du.mean() - dc.mean()
    bs = [rng.choice(du.values, len(du)).mean() - rng.choice(dc.values, len(dc)).mean() for _ in range(NBOOT)]
    base = u7.mean()
    return est, np.percentile(bs, [2.5, 97.5]), base


def main():
    ev = pd.read_csv(ROOT / "events.csv")
    p = tag(load(), ev)
    lines = ["# AI-outage pilot: results", "",
             "Data: GH Archive PushEvents (bots excluded). Claude users are classified on the week −7 hours only; "
             "outcomes compare the outage day (week 0) with the same hours a week later (week +7).", ""]

    # 1. First stage: Claude-trailer commits per hour, week 0 vs mean of weeks -7/+7
    fs = p.groupby(["event", "week", "rel", "phase"]).agg(
        claude=("claude_commits", "sum"), listed=("commits_listed", "sum"), other=("other_ai_commits", "sum")
    ).reset_index()
    lines += ["## 1. First stage: Claude-trailer commits pushed per hour", "",
              "| Event | Phase | Outage day | Avg of week −7/+7 | Ratio | Other-AI commits ratio (placebo) |",
              "|---|---|---|---|---|---|"]
    fig, axes = plt.subplots(1, len(ev), figsize=(4.2 * len(ev), 3.6), dpi=200, sharey=False)
    for ax, (_, e) in zip(np.atleast_1d(axes), ev.iterrows()):
        f = fs[fs.event == e.event_id]
        w0 = f[f.week == 0].set_index("rel"); wc = f[f.week != 0].groupby("rel")[["claude", "listed", "other"]].mean()
        for ph in ["pre", "outage", "post"]:
            r0 = w0[w0.phase == ph]; rc = wc.loc[r0.index]
            ratio = r0.claude.sum() / max(rc.claude.sum(), 1e-9)
            oratio = r0.other.sum() / max(rc.other.sum(), 1e-9)
            lines.append(f"| {e.event_id} ({e.start_utc[:10]}) | {ph} | {r0.claude.sum():.0f} | {rc.claude.sum():.1f} | "
                         f"{ratio:.2f} | {oratio:.2f} |")
        ax.plot(w0.index, w0.claude, color="#d95f02", marker="o", ms=3, label="Outage day")
        ax.plot(wc.index, wc.claude, color="grey", ls="--", label="Same hours, ±1 week")
        out_rel = w0[w0.phase == "outage"].index
        ax.axvspan(out_rel.min() - .5, out_rel.max() + .5, color="#d95f02", alpha=.12)
        ax.set_title(f"{e.start_utc[:10]}", fontsize=9, loc="left"); ax.set_xlabel("Hours from outage start")
        ax.spines[["top", "right"]].set_visible(False)
    np.atleast_1d(axes)[0].set_ylabel("Claude-trailer commits pushed / hour")
    np.atleast_1d(axes)[0].legend(frameon=False, fontsize=7)
    fig.suptitle("When Claude goes down: Claude Code-tagged commits on GitHub", x=.01, ha="left", fontsize=11)
    fig.text(.01, .005, "Data: GH Archive PushEvents, status.claude.com incidents. Pilot by Nyx(ius) Labs.", fontsize=6, color="grey")
    fig.tight_layout(); fig.savefig(FIG / "fig1_first_stage.png"); plt.close(fig)
    lines.append("")

    # 2-4. Developer-level DiD
    lines += ["## 2. Developer-level DiD: pushes per developer-hour", "",
              "| Event | Group | N devs | Phase | DiD vs controls (95% CI) | Users' week +7 level | DiD as % of level |",
              "|---|---|---|---|---|---|---|"]
    for _, e in ev.iterrows():
        pe = p[p.event == e.event_id]
        cls = pe[pe.week == -7].groupby("actor_id")[["pushes", "claude_commits", "other_ai_commits"]].sum()
        users = set(cls.index[cls.claude_commits > 0])
        other = set(cls.index[(cls.other_ai_commits > 0) & (cls.claude_commits == 0)])
        ctrl = set(cls.index[(cls.claude_commits == 0) & (cls.other_ai_commits == 0)])
        for gname, g in [("Claude users", users), ("Other-AI users (placebo)", other)]:
            if len(g) < 20:
                lines.append(f"| {e.event_id} | {gname} | {len(g)} | | too few | | |"); continue
            for ph in ["outage", "post"]:
                est, ci, base = did(pe, g, ctrl, ph)
                lines.append(f"| {e.event_id} | {gname} | {len(g)} | {ph} | {est:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}] | "
                             f"{base:.3f} | {100*est/base:+.0f}% |")
    lines += ["", f"Controls: developers who pushed in the week −7 window with no AI trailer. Bootstrap {NBOOT} reps over developers.", ""]
    (OUT / "results.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
