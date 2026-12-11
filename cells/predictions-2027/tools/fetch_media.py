#!/usr/bin/env python3
"""Restore the cell's media from the vault: the media lives in the vault, not in Git.

Usage: fetch_media.py [--from DIR]

Clones vault wh0vdu7y read-only with its public read key (in cell.json; public by design) into a temporary
folder, or reads an existing clone given with --from, and copies the media into this cell's working tree:
visuals/infographics/*.png, video/explainer.mp4, video/frames/*.png and promptugal/images/*. These paths are
git-ignored. No key other than the public read key is used.
"""
import argparse, glob, json, os, shutil, subprocess, sys, tempfile

CELL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = ["visuals/infographics/*.png", "video/explainer.mp4", "video/frames/*.png", "promptugal/images/*"]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--from", dest="src")
    a = ap.parse_args()
    tmp = None
    src = a.src
    if not src:
        c = json.load(open(os.path.join(CELL, "cell.json")))["vault"]
        tmp = tempfile.mkdtemp(prefix="media-")
        src = os.path.join(tmp, "vault")
        subprocess.run(["sgit", "clone", c["read_key"], src, "--base-url", c["remote"]], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = 0
    for pat in MEDIA:
        for f in glob.glob(os.path.join(src, pat)):
            rel = os.path.relpath(f, src)
            dst = os.path.join(CELL, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(f, dst); n += 1
    if tmp:
        shutil.rmtree(tmp)
    print(f"media: {n} files restored from the vault")
    if n == 0:
        sys.exit("no media found in the vault")

if __name__ == "__main__":
    main()
