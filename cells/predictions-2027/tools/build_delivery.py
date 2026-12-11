#!/usr/bin/env python3
"""Assemble the delivery repository's tree: the published vault as static files.

Usage: build_delivery.py <vault-clone-dir> <delivery-repo-dir>

Runs `sgit publish --visibility public --layout flat` in a copy of the vault clone, then copies the plaintext
surface (index.html, manifest.json, cover.json, the public read-key file) and every object the manifest lists
into the delivery tree, plus README.md and .nojekyll. Any static host (GitHub Pages included) then serves the
vault: `sgit clone <public read key> <dir> --transport static --base-url <pages URL>`.
Only already-public material is written: the read key is public (cell.json); the write key never leaves its
sealed copy. Tested on 11 Dec 2026 by cloning from a local static server.
"""
import json, os, shutil, subprocess, sys, tempfile

def main(vault, out):
    tmp = tempfile.mkdtemp(prefix="delivery-")
    work = os.path.join(tmp, "vault")
    shutil.copytree(vault, work, symlinks=True)
    pub = os.path.join(work, ".sg_vault", "publish")
    shutil.rmtree(pub, ignore_errors=True)
    r = subprocess.run(["sgit", "publish", "--visibility", "public", "--layout", "flat", "--yes", "."],
                       cwd=work, capture_output=True, text=True)
    if r.returncode:
        sys.exit("sgit publish failed: " + (r.stderr or r.stdout)[-600:])
    m = json.load(open(os.path.join(pub, "manifest.json")))
    os.makedirs(out, exist_ok=True)
    for name in ["bare"] + sorted(os.listdir(pub)):
        p = os.path.join(out, name)
        if os.path.isdir(p): shutil.rmtree(p)
        elif os.path.exists(p): os.remove(p)
    for name in os.listdir(pub):
        shutil.copy2(os.path.join(pub, name), os.path.join(out, name))
    for o in m["objects"]:
        dst = os.path.join(out, o["file_id"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(work, ".sg_vault", o["file_id"]), dst)
    open(os.path.join(out, ".nojekyll"), "w").close()
    cell = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    c = json.load(open(os.path.join(cell, "cell.json")))
    rk = c["vault"]["read_key"]
    open(os.path.join(out, "README.md"), "w").write(f"""# Nieman Lab's 2027 predictions, mapped

The delivery of the Predictions 2027 cell (cl-1.newsroom.predictions-2027@dinis): an encrypted sgit vault,
published as static files. Everything in it is public: 103 summaries of Nieman Lab's Predictions for
Journalism 2027 in our own words, each linked to its original; semantic graphs (JSON and Turtle); the
analysis; infographics and charts; the draft articles; and a 102-second explainer video. Nieman Lab's text
is theirs. A beta service.

- Open it in the vault browser: {c['vault']['browser_url']}
- Clone it from this site: `sgit clone {rk} predictions-2027 --transport static --base-url <this site's address>`
- Source and method: https://github.com/PrompTugal/AgileCell__News__Newsroom/tree/dev/cells/predictions-2027

Vault {m['vault_id']}, head {m['head']}, {len(m['objects'])} objects, built by sgit publish ({m['layout']} layout).
""")
    shutil.rmtree(tmp)
    print(f"delivery: {len(m['objects'])} objects, head {m['head']}, into {out}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
