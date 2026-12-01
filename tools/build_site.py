#!/usr/bin/env python3
"""Construit le site reveal.js du cours à partir de project/ et media/.

Usage : python3 tools/build_site.py [--out site] [--no-notes]
Bibliothèque standard uniquement (exécuté tel quel par GitHub Actions).
"""
import argparse, html, json, re, shutil
from pathlib import Path

REVEAL = "https://cdn.jsdelivr.net/npm/reveal.js@5.1.0"
ROOT = Path(__file__).resolve().parent.parent


def prefix_css(css: str) -> str:
    """Préfixe les sélecteurs de deck.css par « .reveal .slides » pour passer
    devant les règles de reveal.css (sans toucher :root ni @keyframes)."""
    out, i, depth_kf = [], 0, 0
    for m in re.finditer(r"([^{}]*)\{([^{}]*)\}|(@keyframes[^{]*\{)|(\})", css):
        sel, body, kf, close = m.groups()
        if kf:
            out.append(kf); depth_kf = 1; continue
        if close:
            out.append("}"); depth_kf = 0; continue
        sel = sel.strip()
        if depth_kf or sel.startswith(":root") or not sel:
            out.append(f"{sel}{{{body}}}"); continue
        sel = re.sub(r"/\*.*?\*/", "", sel, flags=re.S).strip()
        parts = []
        for s in sel.split(","):
            s = s.strip()
            parts.append(".reveal .slides " + s)
        out.append(",".join(parts) + "{" + body + "}")
    res = "\n".join(out)
    # l'animation d'arrivée ne joue que sur la diapo affichée
    return res.replace(".reveal .slides .rise{", ".reveal .slides section.present .rise{")


EXTRA_CSS = """
html,body{margin:0;background:#0b1622}
.reveal .slides{text-align:left;counter-reset:page}
.reveal .slides>section{width:1920px;height:1080px;padding:0;box-sizing:border-box;top:0;left:0;overflow:hidden;line-height:1.4}
.reveal .slides *{margin:0}
.reveal .slides h1,.reveal .slides h2,.reveal .slides h3{text-transform:none;letter-spacing:normal}
.reveal .slides ul{display:block}
.reveal .slides table{border-collapse:separate;border-spacing:0;border:solid #0002;border-width:1px 0 0 1px}
.reveal .slides th,.reveal .slides td{padding:.35em .6em;border:solid #0002;border-width:0 1px 1px 0;vertical-align:middle}
.reveal .slides img{max-width:none;max-height:none}
x-shape{display:block;flex:none;background:#8FA3B5}
x-shape[kind=line]{height:3px}
x-shape[kind=arrow-right]{clip-path:polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)}
x-shape[kind=arrow-left]{clip-path:polygon(100% 30%,40% 30%,40% 0,0 50%,40% 100%,40% 70%,100% 70%)}
x-shape[kind=arrow-up]{clip-path:polygon(30% 100%,30% 40%,0 40%,50% 0,100% 40%,70% 40%,70% 100%)}
x-shape[kind=arrow-down]{clip-path:polygon(30% 0,30% 60%,0 60%,50% 100%,100% 60%,70% 60%,70% 0)}
.reveal .slides .fragment{visibility:visible}
.reveal .slides .slide::after{content:attr(data-page)}
.reveal .controls{color:#2EC4E8}
.reveal .progress{color:#2EC4E8}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="site")
    ap.add_argument("--no-notes", action="store_true", help="retirer les notes de présentation")
    a = ap.parse_args()
    out = ROOT / a.out
    if out.exists():
        shutil.rmtree(out)
    (out / "media").mkdir(parents=True)

    deck = json.loads((ROOT / "project/deck.json").read_text(encoding="utf-8"))
    assets = dict(reversed(l.split("\t")) for l in (ROOT / "media/assets.tsv").read_text().split("\n") if l.strip())
    assets = {k.strip(): v.strip() for k, v in assets.items()}
    used = set()

    def blob(m):
        f = assets[m.group(1)]
        used.add(f)
        return "media/" + f

    sections = []
    n = 0
    for sid in deck["order"]:
        p = ROOT / "project/slides" / f"{sid}.html"
        if not p.exists():
            continue
        n += 1
        s = p.read_text(encoding="utf-8")
        s = s.replace("<section ", f'<section data-page="{n}" ', 1)
        s = re.sub(r"/_blob/([0-9a-f]{32})", blob, s)
        if a.no_notes:
            s = re.sub(r"<aside>.*?</aside>", "", s, flags=re.S)
        else:
            s = s.replace("<aside>", '<aside class="notes">')
        sections.append(s.strip())

    for f in used:
        shutil.copy2(ROOT / "media" / f, out / "media" / f)

    css = prefix_css((ROOT / "project/deck.css").read_text(encoding="utf-8"))
    fonts = "\n".join(f'<link rel="stylesheet" href="{html.escape(f["href"])}">' for f in deck["faces"].values() if "href" in f)
    notes_js = "" if a.no_notes else f'<script src="{REVEAL}/plugin/notes/notes.js"></script>'
    plugins = "[]" if a.no_notes else "[RevealNotes]"
    title = html.escape(deck["title"])
    page = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{title} — FISE A1, UE INFO, IMT Atlantique">
<link rel="stylesheet" href="{REVEAL}/dist/reveal.css">
{fonts}
<style>
{css}
{EXTRA_CSS}
</style>
</head>
<body>
<div class="reveal"><div class="slides">
{chr(10).join(sections)}
</div></div>
<script src="{REVEAL}/dist/reveal.js"></script>
{notes_js}
<script>
Reveal.initialize({{
  width: 1920, height: 1080, margin: 0.02, minScale: 0.05, maxScale: 2,
  center: false, display: 'flex', hash: true, controls: true, progress: true,
  slideNumber: false, transition: 'fade', transitionSpeed: 'fast',
  plugins: {plugins}
}});
</script>
</body>
</html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")
    (out / ".nojekyll").write_text("")
    print(f"{len(sections)} diapos, {len(used)} images -> {out}")


if __name__ == "__main__":
    main()
