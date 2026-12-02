"""Stream the hourly actor files in time order and build a group-hour panel (incremental, O(active actors) per hour).

At each hour h, classify developers using only the PREVIOUS 7 days (h-168 .. h-1):
  claude_heavy: >=HEAVY Claude-trailer commits in the window; claude_light: 1..HEAVY-1
  (claude_user = heavy + light, formed downstream)
  other_ai    : >=1 other-AI trailer commit, no Claude commit
  control     : pushed in the window, no AI-trailer commit
Then record, per group: members (classified count), active, pushes, commits, claude commits in hour h.
Members who don't push in h count as zeros (unconditional outcome).
Output: output/group_hour_panel.csv
"""
import gzip
import glob
import pathlib
from collections import deque
import datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
WIN = 168
GROUPS = ("claude_heavy", "claude_light", "other_ai", "control")
HEAVY = 10  # Claude-tagged commits in the prior 7 days (top quartile of users; ~75% of tagged commits)


def hour_key(path):
    h = pathlib.Path(path).name.replace(".csv.gz", "")
    day, hr = h.rsplit("-", 1)
    return dt.datetime.fromisoformat(day) + dt.timedelta(hours=int(hr))


def group_of(r):
    if r is None or r[0] <= 0:
        return None
    if r[1] >= HEAVY:
        return "claude_heavy"
    return "claude_light" if r[1] > 0 else ("other_ai" if r[2] > 0 else "control")


def main():
    files = sorted(glob.glob(str(ROOT / "data/hourly_full/*.csv.gz")), key=hour_key)
    roll = {}                       # actor -> [active hours, claude commits, other commits] over window
    members = dict.fromkeys(GROUPS, 0)
    q = deque()                     # (ts, [(actor, claude, other), ...])

    def update(a, d_act, d_cl, d_ot):
        r = roll.get(a)
        g0 = group_of(r)
        if r is None:
            r = roll[a] = [0, 0, 0]
        r[0] += d_act; r[1] += d_cl; r[2] += d_ot
        g1 = group_of(r)
        if r[0] <= 0:
            del roll[a]
        if g0 != g1:
            if g0: members[g0] -= 1
            if g1: members[g1] += 1

    out = open(ROOT / "data/derived/group_hour_panel.csv", "w")
    out.write("ts,group,members,active,pushes,commits,claude_commits\n")
    first = None
    for f in files:
        ts = hour_key(f)
        first = first or ts
        while q and q[0][0] <= ts - dt.timedelta(hours=WIN):
            _, old = q.popleft()
            for a, cl, ot in old:
                update(a, -1, -cl, -ot)
        cur = []
        with gzip.open(f, "rt") as fh:
            next(fh)
            for line in fh:
                _, a, bot, pushes, commits, _, cl, ot = line.rstrip("\n").split(",")
                if bot == "1":
                    continue
                cur.append((a, int(pushes), int(commits), int(cl), int(ot)))
        if ts - first >= dt.timedelta(hours=WIN):
            agg = {g: [0, 0, 0, 0] for g in GROUPS}
            for a, pu, co, cl, _ in cur:
                g = group_of(roll.get(a))
                if g:
                    x = agg[g]; x[0] += 1; x[1] += pu; x[2] += co; x[3] += cl
            for g in GROUPS:
                out.write(f"{ts.isoformat()},{g},{members[g]},{','.join(map(str, agg[g]))}\n")
        q.append((ts, [(a, cl, ot) for a, _, _, cl, ot in cur]))
        for a, _, _, cl, ot in cur:
            update(a, 1, cl, ot)
    out.close()


if __name__ == "__main__":
    main()
