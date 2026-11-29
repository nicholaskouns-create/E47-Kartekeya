#!/usr/bin/env python3
"""Render or check the per-repository copies of E47_PHI4_QSP_LCU.md.

canonical/E47_PHI4_QSP_LCU.md is the canonical body.  Every other repository
carries the same body plus its own "Local application boundary" paragraph,
stored in canonical/local_boundaries.json (the only part that is allowed to
differ between repositories).

usage: sync_canonical.py --repos-dir DIR [--write | --check]
"""
import argparse, json, pathlib, sys

HERE = pathlib.Path(__file__).parent
MARK = "<!-- LOCAL_BOUNDARY -->"


def render(repo):
    canon = (HERE / "E47_PHI4_QSP_LCU.md").read_text(encoding="utf-8")
    boundaries = json.loads((HERE / "local_boundaries.json").read_text(encoding="utf-8"))
    return canon.replace(MARK, boundaries[repo]), boundaries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos-dir", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    boundaries = json.loads((HERE / "local_boundaries.json").read_text(encoding="utf-8"))
    bad = 0
    for repo in boundaries:
        path = pathlib.Path(a.repos_dir) / repo / "E47_PHI4_QSP_LCU.md"
        want, _ = render(repo)
        have = path.read_text(encoding="utf-8") if path.exists() else None
        if have == want:
            continue
        if a.write:
            path.write_text(want, encoding="utf-8")
            print("updated", path)
        else:
            print("DRIFT", path)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
