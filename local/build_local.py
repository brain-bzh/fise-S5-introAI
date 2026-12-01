import json, os, re, sys
root = sys.argv[1]
m = dict(l.split()[::-1] for l in open(root+"/media/assets.tsv"))
deck = json.load(open(root+"/project/deck.json"))
css = open(root+"/project/deck.css").read()
links = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in deck["faces"].values())
base = """*{margin:0} html,body{background:#2a2f36} body{font:32px/1.2 sans-serif;padding:24px 0}
.wrap{width:1920px;margin:0 auto 32px;box-shadow:0 6px 30px #0006}
body > .wrap > section{width:1920px;height:1080px;overflow:hidden;box-sizing:border-box;position:relative;isolation:isolate}
aside{display:none}
h1{font-size:96px;font-weight:600} h2{font-size:64px;font-weight:600} h3{font-size:44px;font-weight:600}
table{width:100%;border-collapse:separate;border-spacing:0;border:solid #0003;border-width:2px 0 0 2px}
th,td{padding:.35em .6em;text-align:left;border:solid #0003;border-width:0 2px 2px 0}
x-shape,x-icon{display:block}
x-shape{background:#8FA3B5}
x-shape[kind=ellipse]{border-radius:50%}
x-shape[kind=arrow-right]{clip-path:polygon(0 30%,60% 30%,60% 0,100% 50%,60% 100%,60% 70%,0 70%)}
x-shape[kind=arrow-left]{clip-path:polygon(100% 30%,40% 30%,40% 0,0 50%,40% 100%,40% 70%,100% 70%)}
x-shape[kind=arrow-up]{clip-path:polygon(30% 100%,30% 40%,0 40%,50% 0,100% 40%,70% 40%,70% 100%)}
x-shape[kind=arrow-down]{clip-path:polygon(30% 0,30% 60%,0 60%,50% 100%,100% 60%,70% 60%,70% 0)}
.fragment{opacity:1 !important}"""
fit = "<script>function f(){document.body.style.zoom=Math.min(1,(innerWidth-40)/1920)}addEventListener('resize',f);f()</script>"
parts = []
for n, sid in enumerate(deck["order"], 1):
    p = f"{root}/project/slides/{sid}.html"
    if not os.path.exists(p): continue
    s = open(p).read()
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda g: "../media/" + m[g.group(1)], s)
    s = s.replace("<section ", f'<section style="counter-reset:page {n-1}" ', 1)
    parts.append(f'<div class="wrap">{s}</div>')
html = f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>{deck['title']}</title>{links}<style>{base}\n{css}</style></head><body>{''.join(parts)}{fit}</body></html>"
os.makedirs(root+"/local", exist_ok=True)
open(root+"/local/diapos.html", "w").write(html)
print(len(parts), "slides")
