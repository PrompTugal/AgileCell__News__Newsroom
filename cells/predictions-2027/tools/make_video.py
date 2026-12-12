#!/usr/bin/env python3
"""Build the Predictions 2027 explainer video with ffmpeg only.

Reads our records (corpus/corpus.json, analysis/themes.json, analysis/disagreements.json,
analysis/evidence.json, analysis/gaps.md for wording) and our images (visuals/infographics/<slug>.png,
visuals/charts/*.svg). Charts are rendered to PNG with Playwright (viewport sized to the SVG, no fullPage);
title, section and end cards are rendered from HTML with Playwright. ffmpeg makes one clip per segment,
joins them, burns in the captions and adds a silent AAC track. No voice, no music, no paid calls.

Writes to video/:
  explainer.mp4     1920x1080, H.264 + silent AAC
  explainer.srt     captions (also burned in)
  storyboard.json   segments: start, end, image, caption
  frames/           rendered cards and charts used by the storyboard

Usage: python3 tools/make_video.py [--cell DIR]
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

W, H, FPS = 1920, 1080, 30
BG = "#f4f3ef"
INK = "#191919"
INK2 = "#5c5c5c"
ACCENT = "#257de0"
FONT_DIR = "/usr/share/fonts/opentype/inter"
FONT_SEMI = os.path.join(FONT_DIR, "Inter-SemiBold.otf")
CHROME = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell"

BANNED = re.compile(r"\b(perfect|perfectly|best|most|largest|biggest|greatest|unusually|simple|almost|mostly)\b", re.I)

# One infographic per theme (a piece whose themes include that theme).
THEME_PICKS = {
    "ai-must-pay": "dear-google-can-we-talk",
    "agents-as-readers": "subscriptions-in-a-world-of-agents",
    "builders-and-open-models": "newsrooms-will-choose-open-ai-models-that-do-less",
    "provenance-and-proof-of-human": "journalists-will-have-to-prove-theyre-human",
    "sceptics-and-offline": "journalism-escapes-the-ai-subsidy-trap",
    "business-models": "local-news-funding-goes-local",
    "the-rest": "the-future-of-news-is-funnier",
}
# Short paraphrase of each theme's summary in themes.json, for captions.
THEME_LINES = {
    "ai-must-pay": "ask for payment, leverage or a way out of dependence on Google and AI firms.",
    "agents-as-readers": "ask how journalism serves an audience that arrives through an AI layer.",
    "builders-and-open-models": "see journalists building their own tools and running open models.",
    "provenance-and-proof-of-human": "ask how journalism shows where information comes from.",
    "sceptics-and-offline": "doubt generative AI as the fix, and look to print and in-person community.",
    "business-models": "ask who pays for journalism in 2027.",
    "the-rest": "are about coverage, formats, talent, politics and craft.",
}
# Two disagreements (both tensions), one piece from each side.
PAIRS = [
    ("where-audiences-are",
     "publishers-build-a-creator-army-to-defend-their-subs-business",
     "Go where audiences are: {a} wants publishers to build networks of trusted creators.",
     "we-cant-keep-trying-to-reach-audiences-where-they-are",
     "Or bring them home: {b} argues journalism should build its own trusted destinations."),
    ("nonprofit-vs-for-profit",
     "were-going-to-tackle-the-proximity-paradox",
     "Nonprofit or for-profit? {a} sees nonprofit local news winning in the majority of places.",
     "well-see-a-for-profit-boom-in-local-news",
     "{b} expects more local outlets to try for-profit and hybrid models in 2027."),
]


def load(cell, rel):
    with open(os.path.join(cell, rel), encoding="utf-8") as f:
        return json.load(f)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit("ffmpeg failed: " + " ".join(cmd[:6]))


# ---------------------------------------------------------------- HTML cards

CARD_CSS = f"""
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{W}px;height:{H}px;background:{BG};color:{INK};font-family:Inter,sans-serif}}
.wrap{{position:absolute;left:140px;right:140px;top:110px;bottom:220px;display:flex;flex-direction:column;justify-content:center}}
.kicker{{font-size:30px;font-weight:600;color:{ACCENT};letter-spacing:.02em;margin-bottom:28px}}
h1{{font-size:84px;font-weight:700;line-height:1.08;letter-spacing:-.015em}}
h2{{font-size:64px;font-weight:700;line-height:1.1;letter-spacing:-.01em}}
.sub{{font-size:44px;font-weight:500;margin-top:30px;line-height:1.25}}
.note{{font-size:30px;color:{INK2};margin-top:34px;line-height:1.35}}
.rule{{width:120px;height:8px;background:{ACCENT};margin-bottom:40px;border-radius:4px}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:40px;margin-top:56px}}
.stat b{{display:block;font-size:110px;font-weight:700;color:{ACCENT};letter-spacing:-.02em}}
.stat span{{display:block;font-size:30px;line-height:1.3;margin-top:6px}}
.foot{{position:absolute;left:140px;right:140px;top:60px;font-size:24px;color:{INK2}}}
"""


def card_html(body, foot="A summary by PrompTugal; a beta service."):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CARD_CSS}</style></head><body>"
            f"<div class='wrap'>{body}</div><div class='foot'>{html.escape(foot)}</div></body></html>")


def render_assets(cell, frames, cards):
    """Render HTML cards (1920x1080) and the SVG charts (viewport = SVG size, scale 2) to PNG."""
    from playwright.sync_api import sync_playwright
    kw = {"executable_path": CHROME} if os.path.exists(CHROME) else {}
    with sync_playwright() as p:
        b = p.chromium.launch(**kw)
        for name, doc in cards.items():
            pg = b.new_page(viewport={"width": W, "height": H}, color_scheme="light")
            pg.set_content(doc)
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(frames, name + ".png"))
            pg.close()
        for name in ("themes", "disagreements", "evidence"):
            with open(os.path.join(cell, "visuals/charts", name + ".svg"), encoding="utf-8") as f:
                svg = f.read()
            m = re.search(r'<svg[^>]*\bwidth="(\d+)"[^>]*\bheight="(\d+)"', svg)
            w, h = int(m.group(1)), int(m.group(2))
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2, color_scheme="light")
            pg.set_content("<!doctype html><html><body style='margin:0;background:#fff'>" + svg + "</body></html>")
            pg.wait_for_timeout(200)
            pg.screenshot(path=os.path.join(frames, "chart-" + name + ".png"))
            if name == "disagreements":
                # Pages that fit the frame: whole disagreement blocks, split at the separator lines.
                ys = pg.evaluate("""() => [...document.querySelector('svg').children]
                    .filter(e => e.tagName === 'line').map(e => e.getBBox().y)""")
                bounds = sorted(set(round(y) for y in ys)) + [h]
                pages, top = [], bounds[0]
                for a, b2 in zip(bounds, bounds[1:]):
                    if b2 - top > 420 and a > top:
                        pages.append((top, a)); top = a
                pages.append((top, bounds[-1]))
                for old_page in [f for f in os.listdir(frames) if f.startswith(("chart-contradictions", "chart-disagreements-p"))]:
                    os.remove(os.path.join(frames, old_page))
                for k, (y0, y1) in enumerate(pages, 1):
                    pg.screenshot(path=os.path.join(frames, f"chart-disagreements-p{k}.png"),
                                  clip={"x": 0, "y": y0, "width": w, "height": y1 - y0})
            pg.close()
        b.close()


# ---------------------------------------------------------------- clips

def fades(d):
    c = BG.replace("#", "0x")
    return f"fade=t=in:st=0:d=0.4:color={c},fade=t=out:st={d - 0.4:.2f}:d=0.4:color={c}"


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]


def clip_still(src, d, out):
    """A full-frame card, shown as is."""
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", src,
         "-vf", f"scale={W}:{H},format=yuv420p,{fades(d)}", *ENC, out])


def clip_infographic(src, d, label, out, tmp):
    """Letterbox a 16:9 infographic (1440x810, whole image visible) with a gentle zoom about its centre."""
    iw, ih, top = 1440, 810, 80
    cx, cy = W / 2, top + ih / 2
    lab = os.path.join(tmp, os.path.basename(out) + ".txt")
    with open(lab, "w", encoding="utf-8") as f:
        f.write(label)
    n = int(round(d * FPS))
    s = 2  # zoom on a 2x canvas for smoother motion
    z = f"1+0.035*on/{n}"
    vf = (f"color=c={BG.replace('#', '0x')}:s={W * s}x{H * s}:d={d}:r={FPS}[bg];"
          f"[0:v]scale={iw * s}:{ih * s}:flags=lanczos[im];"
          f"[bg][im]overlay={(W - iw) // 2 * s}:{top * s}:shortest=1,"
          f"zoompan=z='{z}':x='{cx * s}*(1-1/zoom)':y='{cy * s}*(1-1/zoom)':d=1:s={W}x{H}:fps={FPS},"
          f"drawtext=fontfile={FONT_SEMI}:textfile={lab}:fontsize=34:fontcolor={INK}:x=(w-tw)/2:y=20,"
          f"format=yuv420p,{fades(d)}")
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", src,
         "-filter_complex", vf, "-frames:v", str(n), *ENC, out])


def clip_chart(src, d, out):
    """A chart on a white panel, centred above the caption band."""
    maxw, maxh = 1560, 860
    vf = (f"color=c={BG.replace('#', '0x')}:s={W}x{H}:d={d}:r={FPS}[bg];"
          f"[0:v]scale=w={maxw}:h={maxh}:force_original_aspect_ratio=decrease,"
          f"pad=iw+80:ih+60:40:30:white[im];"
          f"[bg][im]overlay=(W-w)/2:(900-h)/2+10:shortest=1,format=yuv420p,{fades(d)}")
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", src,
         "-filter_complex", vf, *ENC, out])


def clip_scroll(src, d, out, hold=2.0):
    """A tall chart, scaled to 1100 wide on a white panel, scrolled top to bottom after a short hold."""
    vf = (f"[0:v]scale=1100:-2,pad=1180:ih+80:40:40:white,pad={W}:ih+300:(ow-iw)/2:40:{BG.replace('#', '0x')},"
          f"crop={W}:{H}:0:'(ih-{H})*min(max(t-{hold},0)/{d - 2 * hold},1)',format=yuv420p,{fades(d)}")
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", src,
         "-filter_complex", vf, *ENC, out])


# ---------------------------------------------------------------- captions

def ts(t, sep=","):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def ass_ts(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_captions(caps, srt_path, ass_path):
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, (a, b, lines) in enumerate(caps, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(lines) + "\n\n")
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Medium,40,&H00FFFFFF,&H00FFFFFF,&H28191919,&H00000000,0,0,0,0,100,100,0,0,3,14,0,2,120,120,46,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(head)
        for a, b, lines in caps:
            text = "\\N".join(l.replace("{", "(").replace("}", ")") for l in lines)
            f.write(f"Dialogue: 0,{ass_ts(a)},{ass_ts(b)},Cap,,0,0,0,,{text}\n")


def check_text(lines):
    for l in lines:
        if len(l) > 120:
            raise SystemExit(f"caption line over 120 characters: {l}")
        if "—" in l or "–" in l:
            raise SystemExit(f"dash in caption: {l}")
        if BANNED.search(l):
            raise SystemExit(f"banned word in caption: {l}")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args = ap.parse_args()
    cell = args.cell
    vdir = os.path.join(cell, "video")
    frames = os.path.join(vdir, "frames")
    os.makedirs(frames, exist_ok=True)

    corpus = load(cell, "corpus/corpus.json")
    recs = {r["slug"]: r for r in corpus["records"]}
    themes = load(cell, "analysis/themes.json")["themes"]
    dis = load(cell, "analysis/disagreements.json")["disagreements"]
    contra = {c["id"]: c for c in dis}
    by_type = {t: sum(1 for c in dis if c["type"] == t) for t in ("incompatible", "tension", "complementary")}
    ev = load(cell, "analysis/evidence.json")["summary"]
    with open(os.path.join(cell, "analysis/gaps.md"), encoding="utf-8") as f:
        gaps = f.read()
    if "None of the 103 records proposes" not in gaps:
        raise SystemExit("gaps.md no longer carries the gap wording; re-read it before building")

    n_pieces = corpus["count"]
    n_authors = len({r["author"]["name"] for r in recs.values()})
    n_figures = sum(len(r["numbers"]) for r in recs.values())
    n_fig_pieces = sum(1 for r in recs.values() if r["numbers"])
    n_orgs = len({e["name"] for r in recs.values() for e in r["entities"]})
    bs = ev["by_type"]

    cards = {
        "title": card_html(
            "<div class='rule'></div><h1>Nieman Lab's 2027 predictions, mapped.</h1>"
            f"<div class='sub'>{n_pieces} pieces, one map.</div>"
            "<div class='note'>A summary by PrompTugal; a beta service.</div>",
            foot="Every summary links to the original at niemanlab.org. Nieman Lab's text is theirs."),
        "collection": card_html(
            "<div class='kicker'>THE COLLECTION</div><h2>Predictions for Journalism 2027</h2>"
            "<div class='stats'>"
            f"<div class='stat'><b>{n_pieces}</b><span>predictions</span></div>"
            f"<div class='stat'><b>{n_authors}</b><span>authors</span></div>"
            f"<div class='stat'><b>{n_figures}</b><span>figures with their sources, in {n_fig_pieces} pieces</span></div>"
            f"<div class='stat'><b>{n_orgs}</b><span>organisations named</span></div>"
            "</div><div class='note'>Counts from our records, one per piece, made from extracts of each page on niemanlab.org.</div>"),
        "gap": card_html(
            "<div class='kicker'>THE GAP WE SEE</div>"
            "<h2>None of the 103 records proposes that sources own their data and license it themselves.</h2>"
            "<div class='note'>The pieces that come closest keep ownership and licensing with publishers, "
            "newsrooms or coalitions of institutions. Based on our records of the 103 pieces.</div>"),
        "end": card_html(
            "<div class='rule'></div><h2>Summary by PrompTugal</h2>"
            "<div class='sub'>Every summary links to the original at niemanlab.org. "
            "Every piece links to its original in the vault. Read the map in the vault.</div>"
            "<div class='note'>The collection: https://www.niemanlab.org/collection/predictions-2027/<br>"
            "Nieman Lab's text is theirs. Infographics and charts by PrompTugal; a beta service.</div>",
            foot="Captions included. No voice, no music."),
    }

    # Segments: (kind, image, duration, [(offset, end_offset, [lines])], label)
    render_assets(cell, frames, cards)  # first, so the chart pages exist when the segments are listed
    segs = []
    segs.append(("still", "video/frames/title.png", 6.0,
                 [(0, 6, ["Nieman Lab's 2027 predictions, mapped. 103 pieces, one map.",
                          "A summary by PrompTugal; a beta service."])], None))
    segs.append(("still", "video/frames/collection.png", 8.0,
                 [(0, 4, [f"The collection: {n_pieces} predictions for journalism in 2027, by {n_authors} authors."]),
                  (4, 8, [f"Our records hold {n_figures} figures with their sources and name {n_orgs} organisations."])],
                 None))
    segs.append(("chart", "video/frames/chart-themes.png", 7.0,
                 [(0, 7, ["We sorted the pieces into seven themes.",
                          "A piece can sit in one or two themes, so the counts add up to more than 103."])], None))
    for i, th in enumerate(themes, 1):
        slug = THEME_PICKS[th["id"]]
        if th["id"] not in recs[slug]["themes"] and slug not in th["slugs"]:
            raise SystemExit(f"{slug} is not in theme {th['id']}")
        r = recs[slug]
        segs.append(("info", f"visuals/infographics/{slug}.png", 4.0,
                     [(0, 4, [f"{th['label']}: {th['count']} pieces {THEME_LINES[th['id']]}",
                              f"Shown: {r['author']['name']}, “{r['headline']}”"])],
                     f"Theme {i} of {len(themes)}: {th['label']}"))
    cpages = sorted(f for f in os.listdir(os.path.join(cell, "video/frames")) if f.startswith("chart-disagreements-p"))
    per = round(11.0 / len(cpages), 2)
    for k, f in enumerate(cpages):
        cap = (f"{len(contra)} disagreements: {by_type['incompatible']} incompatible, {by_type['tension']} tensions, "
               f"{by_type['complementary']} complementary." if k == 0 else
               "Authors as named on Nieman Lab. Here are two of the tensions." if k == len(cpages) - 1 else
               f"The disagreements, {k + 1} of {len(cpages)}.")
        segs.append(("chart", f"video/frames/{f}", per, [(0, per, [cap])], None))
    for cid, sa, ta, sb, tb in PAIRS:
        c = contra[cid]
        if sa not in c["a"]["slugs"] or sb not in c["b"]["slugs"] or c["type"] != "tension":
            raise SystemExit(f"pair {cid} no longer matches disagreements.json (two tensions)")
        na, nb = recs[sa]["author"]["name"], recs[sb]["author"]["name"]
        segs.append(("info", f"visuals/infographics/{sa}.png", 4.0,
                     [(0, 4, [ta.format(a=na)])], f"Disagreement ({c['type']}): {c['title']}"))
        segs.append(("info", f"visuals/infographics/{sb}.png", 4.0,
                     [(0, 4, [tb.format(b=nb)])], f"Disagreement ({c['type']}): {c['title']}"))
    segs.append(("chart", "video/frames/chart-evidence.png", 9.0,
                 [(0, 4.5, [f"The type of evidence each piece offers, not its quality: {bs['data']} rest on data, "
                            f"{bs['mixed']} mix named sources with argument,"]),
                  (4.5, 9, [f"{bs['anecdote']} rest on anecdote and {bs['opinion']} on opinion. "
                            "Opinion means an argument with no evidence offered."])], None))
    segs.append(("still", "video/frames/gap.png", 9.0,
                 [(0, 4.5, ["The gap we see: none of the 103 records proposes that sources own their data and license it themselves."]),
                  (4.5, 9, ["The closest pieces keep ownership with publishers, newsrooms or coalitions of institutions."])],
                 None))
    segs.append(("still", "video/frames/end.png", 8.0,
                 [(0, 4, ["Summary by PrompTugal. Every summary links to the original at niemanlab.org.",
                          "Every piece links to its original in the vault. Read the map in the vault."]),
                  (4, 8, ["The collection: niemanlab.org/collection/predictions-2027. Nieman Lab's text is theirs."])], None))

    caps, board, t = [], [], 0.0
    for kind, img, d, cs, label in segs:
        seg_caps = []
        for a, b, lines in cs:
            check_text(lines)
            caps.append((t + a + (0.15 if a == 0 else 0), t + b - 0.15, lines))
            seg_caps.append(" ".join(lines))
        if label:
            check_text([label])
        board.append({"start": round(t, 2), "end": round(t + d, 2), "kind": kind, "image": img,
                      "label": label, "caption": " ".join(seg_caps)})
        t += d
    total = t
    if not 60 <= total <= 120:
        raise SystemExit(f"total {total} s is outside 60 to 120 s")

    tmp = tempfile.mkdtemp(prefix="mkvideo-")
    try:
        parts = []
        for i, (kind, img, d, _, label) in enumerate(segs):
            src = os.path.join(cell, img)
            out = os.path.join(tmp, f"seg{i:02d}.mp4")
            if kind == "still":
                clip_still(src, d, out)
            elif kind == "chart":
                clip_chart(src, d, out)
            elif kind == "scroll":
                clip_scroll(src, d, out)
            else:
                clip_infographic(src, d, label, out, tmp)
            parts.append(out)
            print(f"segment {i + 1:2d}/{len(segs)} {kind:6s} {d:4.1f}s {img}")
        lst = os.path.join(tmp, "list.txt")
        with open(lst, "w") as f:
            f.writelines(f"file '{p}'\n" for p in parts)
        joined = os.path.join(tmp, "joined.mp4")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])

        srt = os.path.join(vdir, "explainer.srt")
        ass = os.path.join(tmp, "captions.ass")
        write_captions(caps, srt, ass)
        out = os.path.join(vdir, "explainer.mp4")
        run(["ffmpeg", "-y", "-i", joined, "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
             "-vf", f"ass={ass}:fontsdir={FONT_DIR}", "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-c:a", "aac", "-b:a", "64k", "-t", f"{total}", "-movflags", "+faststart",
             "-metadata", "title=Nieman Lab's 2027 predictions, mapped (a summary by PrompTugal, beta)", out])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    with open(os.path.join(vdir, "storyboard.json"), "w", encoding="utf-8") as f:
        json.dump({"video": "video/explainer.mp4", "duration_s": total, "size": f"{W}x{H}", "fps": FPS,
                   "audio": "silent AAC track; no voice, no music", "captions": "video/explainer.srt (burned in)",
                   "segments": board}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"done: {out} ({total:.1f} s, {os.path.getsize(out) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
