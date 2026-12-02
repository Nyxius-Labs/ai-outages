"""Stream one GH Archive hour file -> compact per-actor push summary (CSV), then the raw file can be deleted.

Usage: python3 -I process_hour.py <path/to/YYYY-MM-DD-H.json.gz> <out_dir>
Output: <out_dir>/<YYYY-MM-DD-H>.csv with columns
  hour, actor_id, is_bot, pushes, commits, commits_listed, claude_commits, other_ai_commits
claude_commits: listed commits whose message carries a Claude Code trailer.
other_ai_commits: Copilot / Codex / Cursor / Aider / Gemini markers (placebo group).
Commit messages were dropped from the public Events API around Oct 2025, so this only works for earlier hours.
"""
import csv
import gzip
import json
import pathlib
import re
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent / "pilots" / ".pylib"))
try:
    import orjson
    loads = orjson.loads
except ImportError:  # fall back to stdlib
    loads = json.loads

CLAUDE = re.compile(r"co-authored-by:\s*claude|generated with \[?claude code", re.I)
OTHER = re.compile(
    r"co-authored-by:[^\n]*(copilot|codex|cursor|gemini|devin)|generated (with|by) (copilot|codex|cursor|gemini)|^aider: ",
    re.I | re.M,
)


def main(src, out_dir):
    src = pathlib.Path(src)
    hour = src.name.replace(".json.gz", "")
    agg = defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # is_bot, pushes, commits, listed, claude, other
    with gzip.open(src, "rb") as fh:
        for line in fh:
            if b'"PushEvent"' not in line[:200]:
                continue
            try:
                e = loads(line)
            except ValueError:
                continue
            if e.get("type") != "PushEvent":
                continue
            a = e.get("actor") or {}
            aid = a.get("id")
            if aid is None:
                continue
            p = e.get("payload") or {}
            r = agg[aid]
            r[0] = int(a.get("login", "").endswith("[bot]"))
            r[1] += 1
            r[2] += int(p.get("size") or 0)
            for c in p.get("commits") or []:
                m = c.get("message") or ""
                r[3] += 1
                if CLAUDE.search(m):
                    r[4] += 1
                elif OTHER.search(m):
                    r[5] += 1
    out = pathlib.Path(out_dir) / f"{hour}.csv.gz"
    tmp = out.with_name(out.name + ".tmp")
    with gzip.open(tmp, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["hour", "actor_id", "is_bot", "pushes", "commits", "commits_listed", "claude_commits", "other_ai_commits"])
        for aid, r in agg.items():
            w.writerow([hour, aid, *r])
    tmp.rename(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
