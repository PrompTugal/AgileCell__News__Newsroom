#!/usr/bin/env python3
"""Corpus charts for the Predictions 2027 cell, drawn as SVG.

Reads corpus/corpus.json and, when present, analysis/*.json, and writes to visuals/charts/:
  themes.svg          pieces per theme (one series, one axis)
  evidence.svg        type of evidence by theme (stacked, ordinal blue ramp); the type, not its quality
  organisations.svg   organisations named by two or more pieces
  disagreements.svg   the nine disagreements, two sides per row, coloured by type (incompatible,
                      tension, complementary); until 2026-12-11 contradictions.svg
Each chart carries its own light and dark colours (prefers-color-scheme). Charts whose inputs are
missing are skipped with a note. Palette: the dataviz reference palette, checked with the validator
(slots 1 to 3 for the three disagreement types, which validate all-pairs; ordinal ramp 250/500/700
light and 200/400/600 dark).

Usage: python3 tools/charts.py [--cell DIR] [--out DIR]
"""
import argparse
import json
import os
import sys
from html import escape

THEMES = [
    ("ai-must-pay", "AI must pay"),
    ("agents-as-readers", "Agents as readers"),
    ("builders-and-open-models", "Builders and open models"),
    ("provenance-and-proof-of-human", "Provenance, trust and proof of human"),
    ("sceptics-and-offline", "Sceptics and going offline"),
    ("business-models", "Business models"),
    ("the-rest", "The rest"),
]
THEME_LABEL = dict(THEMES)
STRENGTHS = [("data", "Rests on data"), ("mixed", "Data and anecdote"), ("anecdote", "Rests on anecdote"), ("opinion", "Argument, no evidence")]

FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
# Light and dark roles. Ordinal ramp: data darkest in light mode, lightest in dark mode.
STYLE = """
.pc{--ink:#191919;--ink2:#666666;--grid:#e7e7e7;--base:#c2c2c2;--surf:#ffffff;--s1:#257de0;--s2:#f47230;--s3:#00b894;
--o-data:#0e3d7e;--o-mixed:#2370cd;--o-anecdote:#84b9f3;--o-opinion:#c9ced6;font-family:%s}
@media (prefers-color-scheme: dark){.pc{--ink:#efefef;--ink2:#9c9c9c;--grid:#303030;--base:#474747;--surf:#191919;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--o-data:#9dc8f7;--o-mixed:#338ced;--o-anecdote:#1757ac;--o-opinion:#5b6472}}
.pc .bg{fill:var(--surf)}.pc .t{fill:var(--ink)}.pc .t2{fill:var(--ink2)}.pc .grid{stroke:var(--grid)}
.pc .base{stroke:var(--base)}.pc .bar{fill:var(--s1)}.pc .sa{fill:var(--s1)}.pc .sb{fill:var(--s2)}
.pc .sc{fill:var(--s3)}
.pc .la{stroke:var(--s1)}.pc .lb{stroke:var(--s2)}.pc .lc{stroke:var(--s3)}.pc .o-data{fill:var(--o-data)}.pc .o-mixed{fill:var(--o-mixed)}
.pc .o-anecdote{fill:var(--o-anecdote)}.pc .o-opinion{fill:var(--o-opinion)}.pc .gap{stroke:var(--surf)}
""" % FONT.replace('"', "&quot;")


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def first(d, *keys):
    for k in keys:
        if isinstance(d, dict) and d.get(k) not in (None, "", []):
            return d[k]
    return None


def norm_strength(v):
    if isinstance(v, (int, float)):
        return "data" if v >= 2 else "mixed" if v >= 1 else "anecdote"
    v = str(v or "").lower()
    if v.startswith(("data", "strong", "high", "evidence")):
        return "data"
    if v.startswith(("mix", "some", "medium", "moderate", "partial")):
        return "mixed"
    if v.startswith(("opinion", "none", "assert")):
        return "opinion"
    if v.startswith(("anec", "weak", "low")):
        return "anecdote"
    return None


def load_evidence(analysis_dir):
    """Return {slug: evidence type} from analysis/evidence*.json, tolerant of a few shapes."""
    for name in ("evidence.json", "evidence_strength.json", "evidence-strength.json"):
        d = load(os.path.join(analysis_dir, name))
        if d is None:
            continue
        rows = d
        if isinstance(d, dict):
            rows = first(d, "records", "pieces", "items", "evidence")
            if rows is None:
                rows = [dict(v, slug=k) if isinstance(v, dict) else {"slug": k, "strength": v}
                        for k, v in d.items() if k not in ("source", "built_at", "note", "notes", "scale")]
        out = {}
        for r in rows or []:
            if not isinstance(r, dict):
                continue
            s = norm_strength(first(r, "evidence_type", "strength", "evidence", "level", "rating", "score", "grade"))
            if r.get("slug") and s:
                out[r["slug"]] = s
        if out:
            return out
    return {}


def side_slugs(side):
    if isinstance(side, list):
        items = side
    else:
        items = first(side, "slugs", "pieces", "records", "authors", "who") or []
    out = []
    for i in items:
        if isinstance(i, str):
            out.append(i)
        elif isinstance(i, dict) and first(i, "slug", "id"):
            out.append(first(i, "slug", "id"))
    return out


# Disagreement types, in categorical slot order (tension 1, incompatible 2, complementary 3).
TYPES = [("tension", "a", "Tension: can coexist"), ("incompatible", "b", "Incompatible: both cannot be true"),
         ("complementary", "c", "Complementary: can help each other")]
TYPE_CLS = {t: c for t, c, _ in TYPES}


def load_disagreements(analysis_dir):
    d = load(os.path.join(analysis_dir, "disagreements.json"))
    if d is None:
        return []
    rows = first(d, "disagreements", "items", "pairs") if isinstance(d, dict) else d
    out = []
    for i, c in enumerate(rows or []):
        if not isinstance(c, dict):
            continue
        sides = c.get("sides")
        a = first(c, "a", "side_a", "for", "left")
        b = first(c, "b", "side_b", "against", "right")
        if (a is None or b is None) and isinstance(sides, list) and len(sides) >= 2:
            a, b = sides[0], sides[1]
        if a is None or b is None:
            continue
        pos = lambda s: (first(s, "position", "claim", "label", "says", "summary") if isinstance(s, dict) else None) or ""
        out.append({"id": c.get("id") or "c%d" % i, "type": c.get("type") or "tension",
                    "title": first(c, "title", "label", "topic", "name") or "Disagreement %d" % (i + 1),
                    "why": first(c, "why", "explanation", "summary", "note") or "", "reason": c.get("reason") or "",
                    "a": {"position": pos(a), "slugs": side_slugs(a)},
                    "b": {"position": pos(b), "slugs": side_slugs(b)}})
    return out


def clip(s, n):
    s = str(s or "")
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def clip_words(s, n):
    """Truncate at a word boundary, ending with an ellipsis, within n characters."""
    s = " ".join(str(s or "").split())
    if len(s) <= n:
        return s
    cut = s[: n - 1]
    if " " in cut[n // 2:]:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;:.-") + "…"


def bar_path(x, y, w, h, r=4):
    """A bar anchored at x with a rounded data end on the right."""
    r = min(r, w, h / 2)
    if w <= 0:
        return ""
    return ("M%.1f,%.1f H%.1f Q%.1f,%.1f %.1f,%.1f V%.1f Q%.1f,%.1f %.1f,%.1f H%.1f Z"
            % (x, y, x + w - r, x + w, y, x + w, y + r, y + h - r, x + w, y + h, x + w - r, y + h, x))


def svg_doc(w, h, title, caption, body):
    assert len(caption) <= 120, caption
    uid = "pc-" + "".join(ch for ch in title.lower() if ch.isalnum())[:16]
    head = ('<svg xmlns="http://www.w3.org/2000/svg" class="pc" viewBox="0 0 %d %d" width="%d" height="%d" '
            'role="img" aria-labelledby="{u}-t {u}-d"><title id="{u}-t">%s</title><desc id="{u}-d">%s</desc>'
            % (w, h, w, h, escape(title), escape(caption))).replace("{u}", uid)
    return head + ('<style>%s</style><rect class="bg" width="%d" height="%d" rx="8"/>'
                   '<text class="t" x="24" y="34" font-size="17" font-weight="600">%s</text>'
                   '<text class="t2" x="24" y="56" font-size="13">%s</text>%s</svg>\n'
                   % (STYLE, w, h, escape(title), escape(caption), body))


def hbar_chart(rows, title, caption, label_w=230):
    """rows: [(label, value, tooltip)] one series, one axis."""
    W, top, rh = 720, 92, 30
    H = top + rh * len(rows) + 44
    x0, x1 = 24 + label_w, W - 60
    vmax = max([v for _, v, _ in rows] + [1])
    step = 1 if vmax <= 8 else 2 if vmax <= 16 else 5 if vmax <= 40 else 10
    body = []
    t = 0
    while t <= vmax:
        x = x0 + (x1 - x0) * t / vmax
        body.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke-width="1"/>' % (x, x, top - 8, H - 40))
        body.append('<text class="t2" x="%.1f" y="%d" font-size="11" text-anchor="middle">%d</text>' % (x, H - 24, t))
        t += step
    body.append('<line class="base" x1="%d" x2="%d" y1="%d" y2="%d" stroke-width="1"/>' % (x0, x0, top - 8, H - 40))
    for i, (label, v, tip) in enumerate(rows):
        y = top + i * rh
        w = (x1 - x0) * v / vmax
        body.append('<text class="t" x="%d" y="%d" font-size="13" text-anchor="end">%s</text>'
                    % (x0 - 10, y + 16, escape(clip(label, 34))))
        body.append('<g><title>%s</title><rect x="%d" y="%d" width="%d" height="%d" fill="transparent"/>'
                    '<path class="bar" d="%s"/></g>' % (escape(tip), x0, y, x1 - x0 + 50, rh, bar_path(x0, y + 6, w, rh - 12)))
        body.append('<text class="t" x="%.1f" y="%d" font-size="12">%d</text>' % (x0 + w + 6, y + 16, v))
    return svg_doc(W, H, title, caption, "".join(body))


def chart_themes(records):
    counts = {k: 0 for k, _ in THEMES}
    for r in records:
        for t in r.get("themes") or []:
            if t in counts:
                counts[t] += 1
    rows = [(THEME_LABEL[k], counts[k], "%s: %d pieces" % (THEME_LABEL[k], counts[k])) for k, _ in THEMES]
    return hbar_chart(rows, "Pieces per theme",
                      "Count of the %d pieces mapped; a piece can sit in more than one theme." % len(records))


def chart_organisations(records):
    seen = {}
    for r in records:
        names = {(e.get("name") or "").strip() for e in r.get("entities") or [] if e.get("kind") == "organisation"}
        for n in names:
            if n:
                seen.setdefault(n.lower(), [n, set()])[1].add(r.get("slug"))
    rows = sorted(((v[0], len(v[1])) for v in seen.values() if len(v[1]) >= 2), key=lambda x: (-x[1], x[0].lower()))
    if not rows:
        return None
    rows = rows[:25]
    return hbar_chart([(n, c, "%s: named in %d pieces" % (n, c)) for n, c in rows],
                      "Organisations named by two or more pieces",
                      "Pieces that name each organisation; up to 25 shown.")


def chart_evidence(records, ev):
    if not ev:
        return None
    W, top, rh, label_w = 720, 116, 30, 230
    x0, x1 = 24 + label_w, W - 60
    data = []
    for k, label in THEMES:
        c = {s: 0 for s, _ in STRENGTHS}
        for r in records:
            if k in (r.get("themes") or []) and ev.get(r.get("slug")):
                c[ev[r["slug"]]] += 1
        data.append((label, c))
    vmax = max([sum(c.values()) for _, c in data] + [1])
    H = top + rh * len(data) + 44
    body = []
    lx = 24
    for s, lab in STRENGTHS:  # legend above the plot
        body.append('<rect class="o-%s" x="%d" y="72" width="12" height="12" rx="2"/>'
                    '<text class="t2" x="%d" y="82" font-size="12">%s</text>' % (s, lx, lx + 18, lab))
        lx += 18 + len(lab) * 7 + 22
    step = 1 if vmax <= 8 else 2 if vmax <= 16 else 5 if vmax <= 40 else 10
    t = 0
    while t <= vmax:
        x = x0 + (x1 - x0) * t / vmax
        body.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (x, x, top - 8, H - 40))
        body.append('<text class="t2" x="%.1f" y="%d" font-size="11" text-anchor="middle">%d</text>' % (x, H - 24, t))
        t += step
    body.append('<line class="base" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (x0, x0, top - 8, H - 40))
    for i, (label, c) in enumerate(data):
        y = top + i * rh
        body.append('<text class="t" x="%d" y="%d" font-size="13" text-anchor="end">%s</text>' % (x0 - 10, y + 16, escape(label)))
        x = x0
        segs = [(s, c[s]) for s, _ in STRENGTHS if c[s]]
        for j, (s, v) in enumerate(segs):
            w = (x1 - x0) * v / vmax
            d = bar_path(x, y + 6, w, rh - 12) if j == len(segs) - 1 else \
                "M%.1f,%d h%.1f v%d h%.1f Z" % (x, y + 6, w, rh - 12, -w)
            body.append('<g><title>%s, %s: %d</title><path class="o-%s" d="%s"/></g>'
                        % (escape(label), dict(STRENGTHS)[s].lower(), v, s, d))
            if j:  # 2px surface gap between segments
                body.append('<line class="gap" x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke-width="2"/>' % (x, x, y + 6, y + rh - 6))
            x += w
        total = sum(c.values())
        body.append('<text class="t" x="%.1f" y="%d" font-size="12">%d</text>' % (x + 6, y + 16, total))
    return svg_doc(W, H, "Type of evidence by theme", "Pieces in each theme by the type of evidence they offer, not its quality.", "".join(body))


def chart_disagreements(records, cons):
    if not cons:
        return None
    by_slug = {r.get("slug"): r for r in records}
    name = lambda s: ((by_slug.get(s) or {}).get("author") or {}).get("name") or s
    W = 720
    cx = W / 2
    y = 92
    body = []
    for c in cons:
        a = [name(s) for s in c["a"]["slugs"]]
        b = [name(s) for s in c["b"]["slugs"]]
        n = max(len(a), len(b), 1)
        h = 58 + 20 * n
        body.append('<line class="grid" x1="24" x2="%d" y1="%d" y2="%d"/>' % (W - 24, y, y))
        # Title on its own line, the two positions on the line below, each kept to its half.
        cls = TYPE_CLS.get(c["type"], "a")
        body.append('<text class="t" x="%.1f" y="%d" font-size="13" font-weight="600" text-anchor="middle">%s</text>'
                    % (cx, y + 20, escape(clip_words(c["title"], 72))))
        body.append('<g><title>%s</title><rect class="s%s" x="24" y="%d" width="10" height="10" rx="2"/>'
                    '<text class="t2" x="38" y="%d" font-size="11">%s</text></g>'
                    % (escape(c.get("reason") or c["type"]), cls, y + 11, y + 20, escape(c["type"])))
        body.append('<text class="t2" x="24" y="%d" font-size="11"><title>%s</title>%s</text>'
                    % (y + 38, escape(c["a"]["position"]), escape(clip_words(c["a"]["position"], 50))))
        body.append('<text class="t2" x="%d" y="%d" font-size="11" text-anchor="end"><title>%s</title>%s</text>'
                    % (W - 24, y + 38, escape(c["b"]["position"]), escape(clip_words(c["b"]["position"], 50))))
        my = y + 44 + 10 * n
        for side, names, x_text, x_dot, anchor in (("a", a, 40, 200, "start"), ("b", b, W - 40, W - 200, "end")):
            for i, nm in enumerate(names):
                yy = y + 58 + 20 * i
                body.append('<path class="l%s" d="M%d,%d C%.1f,%d %.1f,%.1f %.1f,%.1f" fill="none" stroke-width="2" opacity=".55"/>'
                            % (cls, x_dot, yy - 4, (x_dot + cx) / 2, yy - 4, (x_dot + cx) / 2, my, cx + (-14 if side == "a" else 14), my))
                body.append('<g><title>%s: %s</title><circle class="s%s" cx="%d" cy="%d" r="5"/></g>'
                            % (escape(nm), escape(c[side]["position"]), cls, x_dot, yy - 4))
                body.append('<text class="t" x="%d" y="%d" font-size="12" text-anchor="%s">%s</text>'
                            % (x_text if side == "a" else x_text, yy, anchor, escape(clip(nm, 22))))
        body.append('<text class="t2" x="%.1f" y="%.1f" font-size="12" text-anchor="middle">vs</text>' % (cx, my + 4))
        y += h + 8
    H = y + 40
    lx = 24
    for t, cls, lab in TYPES:
        body.append('<circle class="s%s" cx="%d" cy="%d" r="5"/><text class="t2" x="%d" y="%d" font-size="12">%s</text>'
                    % (cls, lx + 6, H - 24, lx + 16, H - 20, escape(lab)))
        lx += 16 + len(lab) * 6.4 + 22
    return svg_doc(W, H, "The disagreements", "Where the pieces pull apart, coloured by type; authors as named on Nieman Lab.", "".join(body))


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cell", default=os.path.dirname(here), help="the cell folder (default: parent of tools/)")
    ap.add_argument("--out", default=None, help="output folder (default: <cell>/visuals/charts)")
    a = ap.parse_args(argv)
    out = a.out or os.path.join(a.cell, "visuals", "charts")
    corpus = load(os.path.join(a.cell, "corpus", "corpus.json"))
    if not corpus or not corpus.get("records"):
        print("charts: skipped, no corpus/corpus.json yet")
        return 0
    records = corpus["records"]
    analysis = os.path.join(a.cell, "analysis")
    charts = {
        "themes.svg": chart_themes(records),
        "organisations.svg": chart_organisations(records),
        "evidence.svg": chart_evidence(records, load_evidence(analysis)),
        "disagreements.svg": chart_disagreements(records, load_disagreements(analysis)),
    }
    os.makedirs(out, exist_ok=True)
    for name, svg in charts.items():
        if svg is None:
            print("charts: %-20s skipped (input missing)" % name)
            continue
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print("charts: %-20s %6d bytes" % (name, len(svg.encode())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
