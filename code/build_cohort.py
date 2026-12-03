"""Frozen-cohort panel for the confirmation sample (docs/confirmation_plan.md).

Classify developers once, from the 28 days ending at the last hour with commit messages (2025-10-08 16:00 UTC),
then count each cohort's pushes in every later hour. Output: data/derived/cohort_hour_panel.csv
(ts, group, members, active, pushes).
"""
import datetime as dt
import glob
import gzip
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLASS_START = dt.datetime(2025, 9, 10, 17)
CLASS_END = dt.datetime(2025, 10, 8, 16)        # inclusive: last hour with commit messages
OUT_START = dt.datetime(2025, 10, 15, 0)
OUT_END = dt.datetime(2026, 8, 15, 23)
HEAVY = 40                                       # >= 40 tagged commits in 28 days (10 a week)
GROUPS = ("claude_heavy", "claude_light", "other_ai", "control")


def hour_key(path):
    h = pathlib.Path(path).name.replace(".csv.gz", "")
    day, hr = h.rsplit("-", 1)
    return dt.datetime.fromisoformat(day) + dt.timedelta(hours=int(hr))


def rows(path):
    with gzip.open(path, "rt") as fh:
        next(fh)
        for line in fh:
            x = line.rstrip("\n").split(",")
            if x[2] == "1":          # bot
                continue
            yield int(x[1]), int(x[3]), int(x[6]), int(x[7])   # actor, pushes, claude, other


def main():
    files = sorted(glob.glob(str(ROOT / "data/hourly_full/*.csv.gz")), key=hour_key)
    cls = [f for f in files if CLASS_START <= hour_key(f) <= CLASS_END]
    out = [f for f in files if OUT_START <= hour_key(f) <= OUT_END]
    print(f"classification hours: {len(cls)} (expected {int((CLASS_END - CLASS_START).total_seconds() // 3600) + 1}); "
          f"outcome hours: {len(out)}")
    tot = defaultdict(lambda: [0, 0, 0])         # pushes, claude, other
    for f in cls:
        for a, p, c, o in rows(f):
            t = tot[a]; t[0] += p; t[1] += c; t[2] += o
    group = {}
    for a, (p, c, o) in tot.items():
        if c >= HEAVY:
            group[a] = "claude_heavy"
        elif c > 0:
            group[a] = "claude_light"
        elif o > 0:
            group[a] = "other_ai"
        elif p > 0:
            group[a] = "control"
    members = {g: 0 for g in GROUPS}
    for g in group.values():
        members[g] += 1
    print("cohort sizes:", members)
    with open(ROOT / "data/derived/cohort_sizes.txt", "w") as fh:
        fh.write(f"classification {CLASS_START} to {CLASS_END} UTC\n{members}\n")
    with open(ROOT / "data/derived/cohort_hour_panel.csv", "w") as fh:
        fh.write("ts,group,members,active,pushes\n")
        for f in out:
            act = dict.fromkeys(GROUPS, 0); pus = dict.fromkeys(GROUPS, 0)
            for a, p, _, _ in rows(f):
                g = group.get(a)
                if g:
                    act[g] += 1; pus[g] += p
            ts = hour_key(f).isoformat()
            for g in GROUPS:
                fh.write(f"{ts},{g},{members[g]},{act[g]},{pus[g]}\n")


if __name__ == "__main__":
    main()
