"""Load the group-hour panel and form pushes-per-member series, incl. claude_user = heavy + light."""
import numpy as np
import pandas as pd


def load_wide(path):
    g = pd.read_csv(path, parse_dates=["ts"])
    import analyze_full as F
    g = F.in_window(g)
    _, bad = F.drop_bad_hours(F.hourly_series(keep_bad=True))
    g = g[~g.ts.isin(bad)]
    if "claude_heavy" in set(g.group):
        cu = (g[g.group.isin(["claude_heavy", "claude_light"])].groupby("ts")[["members", "active", "pushes", "commits", "claude_commits"]]
              .sum().reset_index().assign(group="claude_user"))
        g = pd.concat([g, cu], ignore_index=True)
    g["ppm"] = g.pushes / g.members
    g["cpm"] = g.claude_commits / g.members
    g["tau"] = g.claude_commits / g.commits.clip(lower=1)
    w = g.pivot(index="ts", columns="group", values=["ppm", "cpm", "tau", "members"]).reset_index()
    w.columns = ["ts"] + [f"{a}_{b}" for a, b in w.columns[1:]]
    for grp in ["claude_user", "claude_heavy", "claude_light", "other_ai"]:
        if f"ppm_{grp}" in w:
            w[f"gap_{grp}"] = np.log(w[f"ppm_{grp}"]) - np.log(w["ppm_control"])
    for grp in ["claude_user", "claude_heavy", "claude_light"]:
        if f"cpm_{grp}" in w:   # first stage within the group: Claude-tagged commits per member
            n_ = w[f"members_{grp}"]
            w[f"fs_{grp}"] = np.log((w[f"cpm_{grp}"] * n_ + 1) / n_)
    w["date"] = w.ts.dt.strftime("%Y-%m-%d")
    w["how"] = w.ts.dt.day_of_week * 24 + w.ts.dt.hour
    return w
