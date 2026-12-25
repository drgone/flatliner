#!/usr/bin/env python3
"""Rebuild the COMBINER illustrated assembly sheet.
Writes page1..4 .svg/.png and combiner-assembly .svg/.png into the parent docs/assembly folder.
Needs KiCad's python module (pcbnew) and cairosvg (pip install cairosvg)."""
import os, re, sys
GEN = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(GEN)
os.chdir(GEN)
sys.path.insert(0, GEN)
def out(name): return os.path.join(OUT, name)
def run(name):
    # __file__ is set so the exec'd scripts can find their siblings relative to this folder
    exec(compile(open(os.path.join(GEN, name)).read(), name, "exec"), globals())
run("pages.py")
run("logic.py")
outs = {}
for n, f in ((1, page1), (2, page2), (3, page3)):
    svg, y = f(); open(out(f"page{n}.svg"), "w").write(svg); outs[n] = svg
y4 = page4(); add("</svg>"); svg4 = "\n".join(S); H4 = int(y4) + 20
svg4 = re.sub(r'height="\d+" viewBox="0 0 2400 \d+"', f'height="{H4}" viewBox="0 0 2400 {H4}"', svg4, count=1)
open(out("page4.svg"), "w").write(svg4)
parts = []; off = 0
def inner(svg): return svg[svg.index(">") + 1: svg.rindex("</svg>")]
for n in (1, 2, 3):
    svg = outs[n]
    h = float(re.search(r'<svg[^>]*height="([\d.]+)"', svg).group(1))
    parts.append(f'<g transform="translate(0 {off})">{inner(svg)}</g>'); off += h - 5
parts.append(f'<g transform="translate(0 {off})">{inner(svg4)}</g>'); off += H4
comb = f'<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="{off}" viewBox="0 0 2400 {off}">' + "".join(parts) + "</svg>"
open(out("combiner-assembly.svg"), "w").write(comb)
print("H4", H4, "total", off)

try:
    import cairosvg
except ImportError:
    sys.exit("SVGs written to %s, but cairosvg is not installed so PNGs were not rendered: pip install cairosvg" % OUT)
for n in ("page1", "page2", "page3", "page4", "combiner-assembly"):
    cairosvg.svg2png(url=out(n + ".svg"), write_to=out(n + ".png"))
print("wrote SVGs and PNGs to", OUT)
