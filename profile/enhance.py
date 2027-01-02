#!/usr/bin/env python3
"""Adds the extra animation layer to profile/cards/*.svg. Safe to re-run."""
import re, random, pathlib

CARDS = pathlib.Path(__file__).parent / "cards"
RED = ["#8f1218", "#d11a21", "#ff4a50"]

CSS = """<style>
.fx{pointer-events:none}
.fx-dot{opacity:0;animation:fx-rise linear infinite}
@keyframes fx-rise{0%{opacity:0;transform:translateY(0)}20%,70%{opacity:.55}100%{opacity:0;transform:translateY(-70px)}}
.fx-run{fill:none;stroke:#ff4a50;stroke-linecap:round;stroke-dasharray:.12 .88;animation:fx-run 6s linear infinite}
@keyframes fx-run{to{stroke-dashoffset:-1}}
.fx-shine{animation:fx-shine 5s ease-in-out infinite}
@keyframes fx-shine{0%,55%{transform:translateX(0)}90%,100%{transform:translateX(var(--d))}}
.fx-scan{animation:fx-scan 4.5s linear infinite}
@keyframes fx-scan{to{transform:translateY(var(--d))}}
.fx-ring{fill:none;stroke:#ff4a50;stroke-width:2;transform-box:fill-box;transform-origin:center;animation:fx-ring 2.4s ease-out infinite}
@keyframes fx-ring{0%{opacity:.9;transform:scale(.3)}100%{opacity:0;transform:scale(1.8)}}
.fx-travel{animation:fx-travel 2.8s cubic-bezier(.5,0,.5,1) infinite}
@keyframes fx-travel{0%{transform:translateY(0);opacity:0}10%,90%{opacity:1}100%{transform:translateY(var(--d));opacity:0}}
.fx-slice{opacity:0;animation:fx-glitch 7s steps(1) infinite}
@keyframes fx-glitch{0%,100%{opacity:0}61%{opacity:.5;transform:translateX(-18px)}63%{opacity:.35;transform:translateX(14px)}65%{opacity:0}}
@media (prefers-reduced-motion:reduce){.fx{display:none}}
</style>"""

def dots(rng, w, h, n):
    out = []
    for _ in range(n):
        s = rng.choice([3, 4, 6])
        out.append(f'<rect class="fx-dot" x="{rng.randrange(w)}" y="{rng.randrange(40, h+60)}" width="{s}" height="{s}" rx="1" '
                   f'fill="{rng.choice(RED)}" style="animation-duration:{rng.uniform(3,7):.1f}s;animation-delay:-{rng.uniform(0,7):.1f}s"/>')
    return "".join(out)

def border(w, h):
    r = f'x="2" y="2" width="{w-4}" height="{h-4}" rx="10" pathLength="1" class="fx-run"'
    return f'<rect {r} stroke-width="7" opacity=".18"/><rect {r} stroke-width="2"/>'

def shine(w, h):
    return (f'<defs><linearGradient id="fxs"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<g class="fx-shine" style="--d:{w+320}px"><rect x="-200" y="0" width="120" height="{h}" fill="url(#fxs)" transform="skewX(-18)"/></g>')

def ball():
    xs = [104 + i * 145 for i in range(7)]  # landing points across the grid
    css = ('<style>.bx{animation:bx 8s linear infinite alternate}@keyframes bx{from{transform:translateX(104px)}to{transform:translateX(974px)}}'
           '.by{animation:by .6667s cubic-bezier(.33,.66,.66,1) infinite alternate}@keyframes by{from{transform:translateY(200px)}to{transform:translateY(92px)}}'
           '.sq{transform-origin:0 16px;animation:sq 1.3333s linear infinite}@keyframes sq{0%,100%{transform:scale(1.3,.7)}10%,90%{transform:scale(1)}}'
           '.sh{animation:sh .6667s ease-out infinite alternate}@keyframes sh{from{transform:scale(1);opacity:.6}to{transform:scale(.4);opacity:.15}}'
           '.mr{animation:mr 1.6s linear infinite}@keyframes mr{0%{transform:scaleX(1)}50%{transform:scaleX(-1)}100%{transform:scaleX(1)}}'
           '.hit{fill:none;stroke:#ff4a50;stroke-width:2;opacity:0;transform-box:fill-box;transform-origin:center;animation:hit 16s ease-out infinite}'
           '@keyframes hit{0%{opacity:1;transform:scale(.2)}5%{opacity:0;transform:scale(1.8)}100%{opacity:0}}</style>')
    grad = ('<defs><radialGradient id="fxb" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffd0d2"/>'
            '<stop offset=".35" stop-color="#ff4a50"/><stop offset="1" stop-color="#4c0c11"/></radialGradient></defs>')
    hits = "".join(f'<ellipse class="hit" cx="{x}" cy="216" rx="30" ry="9" style="animation-delay:{t:.3f}s"/>'
                   for i, x in enumerate(xs) for t in {i * 4 / 3, (16 - i * 4 / 3) % 16})
    seams = "".join(f'<g class="mr" style="animation-delay:-{d}s"><ellipse rx="10" ry="16" fill="none" stroke="#fff" stroke-opacity=".45"/></g>' for d in (0, .4))
    shadow = '<g class="bx"><g transform="translate(0 218)"><ellipse class="sh" rx="18" ry="4" fill="#000"/></g></g>'
    body = ('<g class="bx"><g class="by"><g class="sq"><circle r="16" fill="url(#fxb)"/>' + seams +
            '<ellipse rx="16" ry="5" fill="none" stroke="#fff" stroke-opacity=".3"/></g></g></g>')
    return css + grad + hits + shadow + body

def extra(name, w, h, rng):
    if name == "header":
        slices = "".join(f'<rect class="fx-slice" x="120" y="{y}" width="{rng.randrange(120,260)}" height="{rng.choice([3,6,9])}" '
                         f'fill="{rng.choice(RED)}" style="animation-delay:{i*.04:.2f}s"/>' for i, y in enumerate(range(70, 460, 48)))
        scan = ('<defs><linearGradient id="fxc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4a50" stop-opacity="0"/>'
                '<stop offset="1" stop-color="#ff4a50" stop-opacity=".22"/></linearGradient></defs>'
                f'<g class="fx-scan" style="--d:{h+90}px"><rect y="-90" width="{w}" height="90" fill="url(#fxc)"/></g>')
        return slices + scan
    if name == "about":
        return '<g class="fx-travel" style="--d:144px"><circle cx="48" cy="88" r="12" fill="#ff4a50" opacity=".3"/><circle cx="48" cy="88" r="5" fill="#fff"/></g>'
    if name.startswith("link-"):
        cx = {"instagram": 101, "github": 119, "linkedin": 107, "email": 125}[name[5:]]
        return f'<circle class="fx-ring" cx="{cx}" cy="37" r="20"/>' + shine(w, h)
    if name == "streak":
        return ball()
    return shine(w, h)

for path in sorted(CARDS.glob("*.svg")):
    svg = path.read_text()
    svg = re.sub(r"<!--fx-->.*?<!--/fx-->", "", svg, flags=re.S)
    w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
    rng = random.Random(path.stem)
    n = max(8, w * h // 14000)
    back = f'<!--fx-->{CSS}<g class="fx">{dots(rng, w, h, n)}</g><!--/fx-->'
    front = f'<!--fx--><g class="fx">{extra(path.stem, w, h, rng)}{"" if path.stem == "projects-title" else border(w, h)}</g><!--/fx-->'
    bg = re.search(r'<rect width="\d+" height="\d+" fill="#0d1117"\s*/>', svg)
    at = bg.end()
    svg = svg[:at] + back + svg[at:]
    end = svg.rindex("</svg>")
    path.write_text(svg[:end] + front + svg[end:])
    print("enhanced", path.name)
