#!/usr/bin/env python3
"""One infographic per prediction, generated through OpenRouter from our corpus records only.

Input:  corpus/corpus.json (headline, our paraphrased prediction, up to three figures with their
        source, the record's themes, the author as named, the record URL).
Output: visuals/infographics/<slug>.png (at most 1600px on the long side, aimed under 400 KB)
        visuals/infographics/calls.jsonl (one line per call: slug, model, timestamp, usd, ok/failed)
        cell.json "spend" (image_calls and totals kept current after every call)

The API key is read from OPEN_ROUTER_KEY and sent only in the Authorization header to
openrouter.ai. It is never printed, logged or written.

Hard stop: before each call, if totals.usd_estimate plus the projected cost of the call would pass
the cap (cell.json spend.cap_usd, default 40), the run stops and says so.

Usage:
  python3 tools/infographics.py --model MODEL [--slugs a,b] [--limit N] [--concurrency 3]
                                [--force] [--dry-run] [--note TEXT]
"""
import argparse
import base64
import datetime
import io
import json
import os
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://openrouter.ai/api/v1"
CA = "/root/.ccr/ca-bundle.crt"
MAX_SIDE = 1600
MAX_BYTES = 400 * 1024

THEMES = {
    "ai-must-pay": "AI must pay",
    "agents-as-readers": "Agents as readers",
    "builders-and-open-models": "Builders and open models",
    "provenance-and-proof-of-human": "Provenance and proof of human",
    "sceptics-and-offline": "Sceptics and going offline",
    "business-models": "Business models",
    "the-rest": "The rest",
}
LOCK = threading.Lock()


class BudgetStop(Exception):
    pass


def ssl_ctx():
    return ssl.create_default_context(cafile=CA) if os.path.exists(CA) else ssl.create_default_context()


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tidy(s):
    """House style for text we put on an image: no em or en dashes, straight spacing."""
    s = " ".join(str(s or "").split())
    return s.replace(" — ", ", ").replace("—", ", ").replace(" – ", ", ").replace("–", "-")


def clip_words(s, n):
    s = tidy(s)
    if len(s) <= n:
        return s
    cut = s[: n - 1]
    if " " in cut[n // 2:]:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;:.-") + "…"


def source_label(num, author):
    src = tidy(num.get("source"))
    name = (author or {}).get("name") or ""
    if not src or src.lower().startswith("author"):
        return name or "the author"
    src = clip_words(src, 40)
    return "%s, as cited by %s" % (src, name) if name else src


def pick_figures(rec):
    """Up to three figures: sourced ones first, then shorter definitions."""
    nums = [n for n in rec.get("numbers") or [] if n.get("value") and n.get("measures")]
    ranked = sorted(enumerate(nums), key=lambda p: (
        1 if str(p[1].get("source") or "").lower().startswith("author") or not p[1].get("source") else 0, len(p[1]["measures"]) > 80, p[0]))
    out = []
    for _, n in ranked[:3]:
        out.append({"value": tidy(n["value"]), "label": clip_words(n["measures"], 70),
                    "source": source_label(n, rec.get("author"))})
    return out


def card(rec):
    """The exact text that may appear on the image."""
    author = (rec.get("author") or {}).get("name") or ""
    pred = ""
    for p in rec.get("predictions") or []:
        if p.get("text"):
            pred = p["text"]
            break
    themes = [THEMES[t] for t in rec.get("themes") or [] if t in THEMES][:2]
    return {
        "title": tidy(rec.get("headline")),
        "byline": "Prediction by %s" % author if author else "",
        "theme": " / ".join(themes),
        "prediction": clip_words(pred or rec.get("thesis"), 120),
        "figures": pick_figures(rec),
        "footer": "Summary by PrompTugal from %s" % rec["url"],
    }


def build_prompt(c):
    lines = [
        "Create a clean, flat editorial infographic in landscape format (16:9).",
        "",
        "STRICT RULES",
        "- Render ONLY the text given below, exactly as written, spelled exactly, in British English. "
        "Add no other words, numbers, dates, percentages, statistics, captions or labels.",
        "- Do not invent any figures. If a figure is not listed below, it must not appear.",
        "- No logos of any kind (no newspaper, publication or company logos, no mastheads). "
        "Do not imitate the look of any news website or publication.",
        "- No photographs, no portraits, no faces, no likeness of any real person. "
        "Use simple abstract shapes and generic flat icons only.",
        "- Keep text large, legible and well spaced. Use a single sans-serif typeface.",
        "",
        "STYLE: off-white background (#F7F5F0), deep navy text (#1B2A41), one teal accent (#1E8C93) "
        "and one warm accent (#E07A3F), generous margins, a calm grid. Figures as large numerals in "
        "callout cards with the short label and source in smaller text beneath.",
        "",
        "TEXT TO RENDER (and nothing else):",
        "Small tag at top left: \"%s\"" % c["theme"] if c["theme"] else None,
        "Title (large): \"%s\"" % c["title"],
        "Subtitle (small): \"%s\"" % c["byline"] if c["byline"] else None,
        "Key line (medium): \"%s\"" % c["prediction"],
    ]
    if c["figures"]:
        lines.append("Figure callouts (%d, side by side):" % len(c["figures"]))
        for i, f in enumerate(c["figures"], 1):
            lines.append("  %d. Big number: \"%s\"  Label: \"%s\"  Source line: \"Source: %s\""
                         % (i, f["value"], f["label"], f["source"]))
    else:
        lines.append("No figure callouts: there are no numbers on this image. Use one abstract "
                     "illustration that suits the key line instead.")
    lines += [
        "Footer (small, one line, bottom, rendered character for character): \"%s\"" % c["footer"],
        "",
        "Final check before drawing: every word and number on the image must come from the quoted "
        "text above. Nothing else.",
    ]
    return "\n".join(l for l in lines if l is not None)


# --------------------------------------------------------------------------- spend accounting

def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def record_call(cell_path, calls_path, slug, model, usd, ok, estimated, note=""):
    with LOCK:
        cell = load_json(cell_path)
        sp = cell.setdefault("spend", {})
        calls = sp.setdefault("image_calls", [])
        entry = {"slug": slug, "model": model, "usd": round(usd, 6)}
        if estimated:
            entry["estimated"] = True
        calls.append(entry)
        tot = sp.setdefault("totals", {})
        tot["image_calls"] = len(calls)
        tot["usd_estimate"] = round(sum(c.get("usd") or 0 for c in calls)
                                    + sum(c.get("usd") or 0 for c in sp.get("video_calls") or []), 6)
        save_json(cell_path, cell)
        line = {"slug": slug, "model": model, "timestamp": now(), "usd": round(usd, 6),
                "status": "ok" if ok else "failed"}
        if estimated:
            line["estimated"] = True
        if note:
            line["note"] = note
        with open(calls_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
        return tot["usd_estimate"]


def listed_estimate(model):
    """Projected cost from the listed pricing: prompt ~1k tokens, ~1.3k image tokens, ~300 text tokens."""
    try:
        with urllib.request.urlopen(API + "/models", context=ssl_ctx(), timeout=60) as r:
            data = json.load(r)["data"]
    except Exception:
        return 0.25
    for m in data:
        if m["id"] == model:
            p = m.get("pricing") or {}
            f = lambda k: float(p.get(k) or 0)
            img = f("image_output") or f("completion")
            return 1200 * f("prompt") + 1300 * img + 400 * f("completion") + 400 * f("internal_reasoning")
    return 0.25


# --------------------------------------------------------------------------- the call

def call_model(key, model, prompt):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": "16:9"},
        "usage": {"include": True},
    }
    req = urllib.request.Request(API + "/chat/completions", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "X-Title": "PrompTugal newsroom cell"})
    with urllib.request.urlopen(req, context=ssl_ctx(), timeout=240) as r:
        return json.load(r)


def extract_image(resp):
    for ch in resp.get("choices") or []:
        msg = ch.get("message") or {}
        for im in msg.get("images") or []:
            url = (im.get("image_url") or {}).get("url") or ""
            if url.startswith("data:"):
                return base64.b64decode(url.split(",", 1)[1])
    return None


def shrink(raw):
    from PIL import Image
    im = Image.open(io.BytesIO(raw))
    im.load()
    im = im.convert("RGB")
    if max(im.size) > MAX_SIDE:
        s = MAX_SIDE / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    if buf.tell() > MAX_BYTES:
        for colours in (256, 128, 64):
            buf = io.BytesIO()
            im.quantize(colors=colours, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE) \
              .save(buf, "PNG", optimize=True)
            if buf.tell() <= MAX_BYTES:
                break
    return buf.getvalue(), im.size


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cell", default=os.path.dirname(here))
    ap.add_argument("--model", required=True)
    ap.add_argument("--slugs", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--concurrency", type=int, default=3)
    ap.add_argument("--force", action="store_true", help="regenerate even if the PNG exists")
    ap.add_argument("--dry-run", action="store_true", help="print the prompt(s) and make no call")
    ap.add_argument("--note", default="", help="note for calls.jsonl, for example why it was regenerated")
    a = ap.parse_args(argv)

    cell_path = os.path.join(a.cell, "cell.json")
    out_dir = os.path.join(a.cell, "visuals", "infographics")
    calls_path = os.path.join(out_dir, "calls.jsonl")
    os.makedirs(out_dir, exist_ok=True)
    records = load_json(os.path.join(a.cell, "corpus", "corpus.json"))["records"]
    if a.slugs:
        want = [s.strip() for s in a.slugs.split(",") if s.strip()]
        by = {r["slug"]: r for r in records}
        missing = [s for s in want if s not in by]
        if missing:
            print("unknown slugs: %s" % ", ".join(missing))
            return 2
        records = [by[s] for s in want]
    if not a.force:
        records = [r for r in records if not os.path.exists(os.path.join(out_dir, r["slug"] + ".png"))]
    if a.limit:
        records = records[: a.limit]

    if a.dry_run:
        for r in records:
            print("=== %s\n%s\n" % (r["slug"], build_prompt(card(r))))
        return 0

    key = os.environ.get("OPEN_ROUTER_KEY")
    if not key:
        print("OPEN_ROUTER_KEY is not set")
        return 2

    cap = float((load_json(cell_path).get("spend") or {}).get("cap_usd") or 40)
    listed = listed_estimate(a.model)
    seen = []  # reported costs so far, to project the next call
    pending = [0.0]  # projected cost of calls in flight
    state = {"stop": None}
    results = {"ok": [], "failed": []}

    def project():
        return max([listed] + seen[-10:]) * 1.2

    def one(rec):
        slug = rec["slug"]
        with LOCK:
            if state["stop"]:
                return
            spent = float(load_json(cell_path)["spend"]["totals"].get("usd_estimate") or 0)
            proj = project()
            if spent + pending[0] + proj > cap:
                state["stop"] = "budget: spent %.2f + in flight %.2f + next %.2f would pass %.2f USD" % (
                    spent, pending[0], proj, cap)
                return
            pending[0] += proj
        usd, estimated, ok, note = proj, True, False, a.note
        try:
            resp = None
            for attempt in range(2):
                try:
                    resp = call_model(key, a.model, build_prompt(card(rec)))
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (429, 500, 502, 503) and attempt == 0:
                        time.sleep(8)
                        continue
                    raise
            cost = (resp.get("usage") or {}).get("cost")
            if cost is not None:
                usd, estimated = float(cost), False
                with LOCK:
                    seen.append(usd)
            raw = extract_image(resp)
            if raw:
                data, size = shrink(raw)
                with open(os.path.join(out_dir, slug + ".png"), "wb") as f:
                    f.write(data)
                ok = True
                print("ok      %-60s %4dx%-4d %4d KB  $%.4f%s" % (slug, size[0], size[1], len(data) // 1024, usd,
                                                               " (est)" if estimated else ""))
            else:
                note = (note + "; " if note else "") + "no image in response"
                print("failed  %-60s no image in response" % slug)
        except urllib.error.HTTPError as e:
            note = (note + "; " if note else "") + "HTTP %d" % e.code
            usd, estimated = 0.0, True  # a rejected request is not billed
            print("failed  %-60s HTTP %d" % (slug, e.code))
        except Exception as e:  # network, decode
            note = (note + "; " if note else "") + type(e).__name__
            print("failed  %-60s %s" % (slug, type(e).__name__))
        finally:
            with LOCK:
                pending[0] -= proj
        record_call(cell_path, calls_path, slug, a.model, usd, ok, estimated, note)
        results["ok" if ok else "failed"].append(slug)

    with ThreadPoolExecutor(max_workers=max(1, a.concurrency)) as ex:
        list(ex.map(one, records))

    total = load_json(cell_path)["spend"]["totals"]
    print("done: %d ok, %d failed; spend now %.4f USD over %d image calls"
          % (len(results["ok"]), len(results["failed"]), total["usd_estimate"], total["image_calls"]))
    if results["failed"]:
        print("failed: " + ", ".join(results["failed"]))
    if state["stop"]:
        print("STOPPED: " + state["stop"])
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
