#!/usr/bin/env python3
"""Build or check canonical/bundle-manifest.json.

The "shared template bundle" is every file that is byte-identical at the same
path in at least MIN_REPOS of the E47 repositories (LICENSE, README, .gitignore,
.github/ and the drifted E47_PHI4_QSP_LCU.md excluded).  The hub
(E47-Kartekeya) is the canonical home: each entry records where the hub holds
the canonical copy.  Nothing is deleted from any repository by this tool.

usage: bundle_manifest.py --repos-dir DIR [--write | --check]
"""
import argparse, collections, hashlib, json, pathlib, subprocess, sys

HUB = "E47-Kartekeya"
REPOS = ["E47-Kartekeya", "nicholaskouns-create.github.io", "Identity", "tower", "Time", "Radar",
         "E47-Electroweak-Identities", "E47-Foundry-Lifetime-Intersection", "auth-kernel",
         "bi-a7-semimetal-proofs", "Genesis", "Kiliani"]
MIN_REPOS = 6
EXCLUDE_EXACT = {"LICENSE", "README.md", ".gitignore", "E47_PHI4_QSP_LCU.md", "CITATION.cff", "NOTICE",
                 "CANONICAL_BUNDLE.md"}
FALLBACK = "canonical/template-bundle/"


def tree(repo_dir):
    out = subprocess.check_output(["git", "-C", str(repo_dir), "ls-tree", "-r", "-l", "HEAD"], text=True)
    files = {}
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        _, _, blob, size = meta.split(None, 3)
        files[path] = (blob, int(size))
    return files


def build(repos_dir):
    repos_dir = pathlib.Path(repos_dir)
    trees = {r: tree(repos_dir / r) for r in REPOS}
    by_key = collections.defaultdict(list)
    for r, files in trees.items():
        for p, (blob, size) in files.items():
            if p in EXCLUDE_EXACT or p.startswith(".github/") or p.startswith("canonical/"):
                continue
            by_key[(p, blob)].append(r)
    hub_by_blob = {}
    for p, (blob, _) in trees[HUB].items():
        if p.startswith("canonical/"):
            continue  # the consolidation's own files are not the canonical copies of anything
        hub_by_blob.setdefault(blob, p)
    entries = []
    for (p, blob), rs in sorted(by_key.items()):
        if len(rs) < MIN_REPOS:
            continue
        size = trees[rs[0]][p][1]
        hub_path = p if (p in trees[HUB] and trees[HUB][p][0] == blob and not p.startswith("canonical/")) else hub_by_blob.get(blob)
        in_hub_already = hub_path is not None
        entries.append({
            "path": p, "git_blob": blob, "bytes": size,
            "identical_in": sorted(rs),
            "canonical_path_in_hub": hub_path or FALLBACK + p,
            "hub_copy_added_by_consolidation": not in_hub_already,
        })
    total_files = sum(e["bytes"] * len(e["identical_in"]) for e in entries)
    dup = sum(e["bytes"] * (len(e["identical_in"]) - 1) for e in entries)
    return {"schema": "e47-template-bundle-manifest/1", "hub": HUB, "min_repos": MIN_REPOS,
            "entries": entries, "total_bytes_all_copies": total_files, "redundant_bytes": dup}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos-dir", required=True)
    ap.add_argument("--manifest", default=str(pathlib.Path(__file__).with_name("bundle-manifest.json")))
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    m = build(a.repos_dir)
    text = json.dumps(m, indent=2, ensure_ascii=False) + "\n"
    if a.write:
        pathlib.Path(a.manifest).write_text(text, encoding="utf-8")
        print(f"wrote {a.manifest}: {len(m['entries'])} files, {m['total_bytes_all_copies']} bytes across copies")
        return 0
    cur = pathlib.Path(a.manifest).read_text(encoding="utf-8")
    if cur != text:
        print("bundle manifest is out of date: rerun with --write", file=sys.stderr)
        return 1
    print("bundle manifest up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
