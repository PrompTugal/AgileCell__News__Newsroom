#!/usr/bin/env python3
"""Copy the newsroom's review records of the Predictions 2027 article, and its answers, into vault/reviews/.

Reads every file under admin/content/articles/reviews/predictions-2027-mapped/ at a ref of a local clone of
SGit-AI/SGit-AI__Website__Newsroom (read-only: git ls-tree and git show, no checkout), writes them unchanged
to vault/reviews/, and records the source commit in vault/reviews/source.json. tools/build_vault.py then
copies vault/reviews/ to reviews/ at the vault root. Fetch first:

  git -C /home/user/newsroom-src fetch -q origin dev
  python3 tools/fetch_reviews.py [--repo /home/user/newsroom-src] [--ref origin/dev]

Exits 2, writing nothing, when the folder is not at that ref yet.
"""
import argparse
import json
import os
import subprocess
import sys

FOLDER = "admin/content/articles/reviews/predictions-2027-mapped/"
CELL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(repo, *args, binary=False):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True)
    return r.stdout if binary else r.stdout.decode("utf-8").strip()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="/home/user/newsroom-src")
    ap.add_argument("--ref", default="origin/dev")
    ap.add_argument("--out", default=os.path.join(CELL, "vault", "reviews"))
    a = ap.parse_args(argv)
    commit = git(a.repo, "rev-parse", a.ref)
    names = [n for n in git(a.repo, "ls-tree", "-r", "--name-only", commit, "--", FOLDER).splitlines() if n]
    if not names:
        print(f"no files under {FOLDER} at {a.ref} ({commit[:11]}); nothing written", file=sys.stderr)
        return 2
    os.makedirs(a.out, exist_ok=True)
    files = []
    for n in names:
        rel = n[len(FOLDER):]
        dest = os.path.join(a.out, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(git(a.repo, "show", f"{commit}:{n}", binary=True))
        files.append(rel)
        print(f"  {rel}")
    src = {"repo": "SGit-AI/SGit-AI__Website__Newsroom", "ref": a.ref, "commit": commit, "folder": FOLDER, "files": files}
    with open(os.path.join(a.out, "source.json"), "w", encoding="utf-8") as f:
        json.dump(src, f, indent=2)
        f.write("\n")
    print(f"copied {len(files)} file(s) from {commit[:11]} to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
