#!/usr/bin/env python3
"""Sunday Recipe Card — one-page, large-print, printable (US Letter).

Usage:  python3 tools/card.py recipes/old-fashioned-snowball-cookies.html 2026-12-21
Reads the recipe page's JSON-LD (Recipe), the opening memory paragraph and the
"Grandma's secret" line, and writes cards/<date>-<slug>.pdf (+ a PNG preview).
House style: terracotta title bar, cream card, Lora body, 16 pt minimum.
"""
import json, re, sys, io, base64, pathlib, html as H
import qrcode
from weasyprint import HTML

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = "https://fridgedoorclub.com"

def strip(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def load(page):
    t = (ROOT / page).read_text()
    rec = None
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        d = json.loads(s)
        if "Recipe" in str(d.get("@type")): rec = d
    assert rec, "no Recipe JSON-LD"
    body = re.sub(r"<script.*?</script>", "", t, flags=re.S)
    # memory = first <p> after the h1
    h1 = body.find("<h1"); p = re.search(r"<p[^>]*>(.*?)</p>", body[h1:], re.S)
    memory = strip(p.group(1)) if p else ""
    sec = re.search(r"Grandma's secret:?</(?:strong|b)>\s*(.*?)</p>", body, re.S)
    secret = strip(sec.group(1)) if sec else ""
    img = rec.get("image")
    if isinstance(img, list): img = img[0]
    if isinstance(img, dict): img = img.get("url")
    if img: img = re.sub(r"^https?://[^/]+", "", img)
    else:
        m = re.search(r'<img[^>]+src="(/img/(?!favicon|badge|apple|og-)[^"]+)"', body); img = m.group(1) if m else None
    return rec, memory, secret, img

def qr_png(url):
    q = qrcode.QRCode(box_size=8, border=1); q.add_data(url); q.make(fit=True)
    b = io.BytesIO(); q.make_image(fill_color="#4A2C16", back_color="#FFFDF7").save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()

def iso_min(s):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?", s or "");
    if not m: return ""
    h, mi = int(m.group(1) or 0), int(m.group(2) or 0)
    return (f"{h} hr " if h else "") + (f"{mi} min" if mi else "")

CSS = """
@page { size: Letter; margin: 0.45in 0.55in 0.45in; @bottom-center { content: "fridgedoorclub.com  ·  Sunday Recipe Card  ·  Grandma's Depression-Era Kitchen is on Amazon"; font: 10.5pt 'Inter'; color:#7A5A40; } }
body { font-family: 'Lora', serif; color:#4A2C16; font-size:15pt; line-height:1.3; margin:0; }
.bar { background:#A2221B; color:#FFFDF7; padding:10pt 16pt; border-radius:10pt; display:flex; justify-content:space-between; align-items:center; }
.bar h1 { font-size:23pt; margin:0; font-weight:700; letter-spacing:.2pt; }
.bar .kicker { font: 600 11pt 'Inter'; text-transform:uppercase; letter-spacing:1.2pt; opacity:.9; }
.top { display:flex; gap:16pt; margin-top:12pt; }
.top img.photo { width:2.15in; height:2.15in; object-fit:cover; border-radius:10pt; border:3pt solid #F3E7CC; }
.memory { font-style:italic; font-size:14.5pt; color:#4A2C16; background:#FAF3E4; border-left:5pt solid #E9A21B; padding:8pt 12pt; border-radius:6pt; margin:0; }
.facts { display:flex; gap:10pt; margin:10pt 0 0; font: 600 12.5pt 'Inter'; color:#7A5A40; }
.facts span { background:#F3E7CC; padding:4pt 9pt; border-radius:20pt; }
.cols { display:flex; gap:18pt; margin-top:12pt; }
.ing { width:42%; } .steps { width:58%; }
h2 { font: 700 13pt 'Inter'; text-transform:uppercase; letter-spacing:1.3pt; color:#A2221B; margin:0 0 6pt; border-bottom:2pt solid #E4D6BE; padding-bottom:3pt; }
ul, ol { margin:0; padding-left:1.1em; } li { margin:0 0 2pt; }
ol li { padding-left:2pt; }
.secret { margin-top:6pt; background:#FFFDF7; border:2pt dashed #C3601F; border-radius:8pt; padding:8pt 12pt; font-size:15pt; }
.secret b { color:#C3601F; font-family:'Inter'; }
.foot { display:flex; align-items:center; gap:12pt; margin-top:8pt; font: 12pt 'Inter'; color:#7A5A40; }
.foot img { width:0.75in; height:0.75in; }
.notes { margin-top:8pt; } .notes div { border-bottom:1.2pt solid #E4D6BE; height:20pt; }
"""

def build(page, date):
    rec, memory, secret, img = load(page)
    import datetime; d=datetime.date.fromisoformat(date); nice=d.strftime('%B %-d, %Y')
    slug = pathlib.Path(page).stem.replace("old-fashioned-", "")
    url = f"{SITE}/{page.replace('.html','')}"
    ing = "".join(f"<li>{H.escape(i)}</li>" for i in rec["recipeIngredient"])
    steps = "".join(f"<li>{H.escape(s['text'] if isinstance(s,dict) else s)}</li>" for s in rec["recipeInstructions"])
    facts = []
    if rec.get("prepTime"): facts.append(f"Prep {iso_min(rec['prepTime'])}")
    if rec.get("cookTime"): facts.append(f"Bake {iso_min(rec['cookTime'])}")
    if rec.get("recipeYield"): facts.append(f"Makes {rec['recipeYield'].replace('About','about')}")
    photo = f'<img class="photo" src="file://{ROOT}{img}">' if img else ""
    doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="bar"><h1>{H.escape(rec['name'])}</h1><div class="kicker">Sunday Recipe Card · {nice}</div></div>
<div class="top">{photo}<div><p class="memory">{H.escape(memory)}</p>
<div class="facts">{''.join(f'<span>{H.escape(f)}</span>' for f in facts)}</div></div></div>
<div class="cols"><div class="ing"><h2>What you'll need</h2><ul>{ing}</ul></div>
<div class="steps"><h2>How to make it</h2><ol>{steps}</ol></div></div>
{f'<div class="secret"><b>Grandma&#8217;s secret:</b> {H.escape(secret)}</div>' if secret else ''}
<div class="foot"><img src="{qr_png(url)}"><div>Point your phone at the square to open this recipe, the questions people asked, and the video.<br><b>{url.replace('https://','')}</b></div></div>
</body></html>"""
    out = ROOT / "cards" / f"{date}-{slug}.pdf"; out.parent.mkdir(exist_ok=True)
    HTML(string=doc, base_url=str(ROOT)).write_pdf(out)
    print(out)
    return out

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
