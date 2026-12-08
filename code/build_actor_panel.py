"""Review round (2026-12-07, after all results were seen; NOT part of the plan): account-level data for Claude users.

Rebuilds the frozen cohorts exactly as build_cohort.py and keeps, for every heavy or light Claude user:
  - classification-window statistics (10 Sep - 8 Oct 2025): tagged commits, all commits, pushes, active hours,
    pushes by UTC hour of day (24 columns), and the largest number of pushes in one hour;
  - every outcome hour (15 Oct 2025 - 15 Aug 2026) in which the account pushed: (ts, actor, pushes).
Outputs (gitignored, rebuilt by `make audit`): data/derived/actor_class.csv, data/derived/actor_pushes.csv.gz.
Run time is dominated by reading ~7,900 hourly files; files are read in parallel.
"""
import gzip
import glob
import os
import pathlib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
import build_cohort as B

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLASS_OUT = ROOT / "data/derived/actor_class.csv"
PUSH_OUT = ROOT / "data/derived/actor_pushes.csv.gz"


def read_cls(f):
    """Per-actor (pushes, claude, other, commits) in one classification hour, non-bot accounts."""
    out = []
    with gzip.open(f, "rt") as fh:
        next(fh)
        for line in fh:
            x = line.rstrip("\n").split(",")
            if x[2] == "1":
                continue
            out.append((int(x[1]), int(x[3]), int(x[6]), int(x[7]), int(x[4])))
    return B.hour_key(f).hour, out


def read_out(args):
    f, keep = args
    ts = B.hour_key(f).isoformat()
    return [(ts, a, p) for a, p, _, _ in B.rows(f) if a in keep]


def main():
    files = sorted(glob.glob(str(ROOT / "data/hourly_full/*.csv.gz")), key=B.hour_key)
    cls = [f for f in files if B.CLASS_START <= B.hour_key(f) <= B.CLASS_END]
    out = [f for f in files if B.OUT_START <= B.hour_key(f) <= B.OUT_END]
    tot = defaultdict(lambda: [0, 0, 0, 0, 0, 0])      # pushes, claude, other, commits, active hours, max pushes/hour
    hod = defaultdict(lambda: np.zeros(24, int))
    with ProcessPoolExecutor(int(os.environ.get("AO_WORKERS", 8))) as ex:
        for hr, rows in ex.map(read_cls, cls, chunksize=8):
            for a, p, c, o, n in rows:
                t = tot[a]; t[0] += p; t[1] += c; t[2] += o; t[3] += n; t[4] += p > 0; t[5] = max(t[5], p)
                if p:
                    hod[a][hr] += p
    rec = []
    for a, (p, c, o, n, act, mx) in tot.items():
        if c > 0:
            rec.append([a, "claude_heavy" if c >= B.HEAVY else "claude_light", c, n, p, act, mx] + list(hod[a]))
    cl = pd.DataFrame(rec, columns=["actor", "group", "tagged", "commits", "pushes", "active_hours", "max_pushes_hour"] +
                      [f"h{i:02d}" for i in range(24)])
    cl.to_csv(CLASS_OUT, index=False)
    print(cl.group.value_counts().to_dict())
    keep = set(cl.actor)
    with ProcessPoolExecutor(int(os.environ.get("AO_WORKERS", 8))) as ex, gzip.open(PUSH_OUT, "wt") as fh:
        fh.write("ts,actor,pushes\n")
        for rows in ex.map(read_out, [(f, keep) for f in out], chunksize=8):
            fh.writelines(f"{t},{a},{p}\n" for t, a, p in rows)


if __name__ == "__main__":
    main()
