#!/usr/bin/env python3
"""Printable gift certificate for Grandma's Depression-Era Kitchen (US Letter, 1 page)."""
import pathlib, base64
from weasyprint import HTML
ROOT = pathlib.Path(__file__).resolve().parents[1]
cover = f"file://{ROOT}/img/book-cover.webp"
CSS = """
@page { size: Letter; margin: 0.5in; }
body { font-family:'Lora',serif; color:#4A2C16; margin:0; }
.card { border:3pt solid #A2221B; border-radius:16pt; padding:22pt 26pt; height:9.55in; box-sizing:border-box; background:#FFFDF7; position:relative; }
.inner { border:1.2pt dashed #C3601F; border-radius:10pt; padding:18pt 22pt; height:100%; box-sizing:border-box; display:flex; flex-direction:column; }
.kicker { font:600 12pt 'Inter'; letter-spacing:2pt; text-transform:uppercase; color:#A2221B; text-align:center; margin:0; }
h1 { font-size:30pt; text-align:center; margin:6pt 0 2pt; color:#A2221B; line-height:1.1; }
.sub { text-align:center; font-style:italic; font-size:13.5pt; margin:0 0 14pt; color:#7A5A40; }
.row { display:flex; gap:22pt; align-items:flex-start; }
.row img { width:2.3in; border-radius:6pt; box-shadow:4pt 5pt 0 #F3E7CC; }
.text { font-size:15.5pt; line-height:1.38; flex:1; }
.text p { margin:0 0 10pt; }
.quote { background:#FAF3E4; border-left:5pt solid #E9A21B; padding:9pt 12pt; border-radius:6pt; font-style:italic; font-size:15pt; margin:14pt 0 0; }
.lines { display:flex; gap:28pt; margin-top:22pt; font:600 13pt 'Inter'; color:#7A5A40; }
.lines div { flex:1; border-bottom:1.5pt solid #4A2C16; padding-bottom:4pt; }
.note { margin-top:18pt; } .note p { font:600 13pt 'Inter'; color:#7A5A40; margin:0 0 4pt; } .note div { border-bottom:1.2pt solid #E4D6BE; height:26pt; }
.foot { margin-top:14pt; text-align:center; font:10.5pt 'Inter'; color:#7A5A40; }
"""
HTMLS = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="card"><div class="inner">
<p class="kicker">A gift from Grandma's kitchen</p>
<h1>A book is on its way to you</h1>
<p class="sub">Grandma's Depression-Era Kitchen &middot; 50 recipes, large print</p>
<div class="row"><img src="{cover}"><div class="text">
<p>This certificate is good for one copy of <b>Grandma's Depression-Era Kitchen</b>: fifty recipes from the lean years and the holiday tables that came after, a photo of every dish, and a little square on each page you can scan to hear Grandma talk you through it.</p>
<p>It's printed just for you and arrives right after the holidays, which is exactly when a recipe book should.</p>
</div></div>
<div class="quote">&ldquo;Recipe books are for January, honey, when the house is quiet and the oven's warm.&rdquo; &mdash; Grandma</div>
<div class="lines"><div>To</div><div>From</div></div>
<div class="note"><p>A note from me</p><div></div><div></div><div></div></div>
<div class="foot">Mini Bites &middot; fridgedoorclub.com/book &middot; amazon.com/dp/B0HWL1GZQG</div>
</div></div></body></html>"""
out = ROOT/"gift"/"grandma-kitchen-gift-certificate.pdf"
HTML(string=HTMLS, base_url=str(ROOT)).write_pdf(out); print(out)
