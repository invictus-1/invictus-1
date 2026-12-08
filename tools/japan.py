"""The ivory theme: a Japanese screen painting in white stone, gold and wisteria purple.
Folding-screen banner, hanging-scroll cards, paper lanterns and seigaiha waves."""
import math
import random

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from kit import GOLD_LT, Font, Svg, gem, leaf, n, sheen, width, wrap
from palace import marble, petals
from suite import HUB, crest, words
from switch import QUOTES, TAGLINES

NIGHT, DEEP, PURPLE, VIOLET, LILAC = "#1c0638", "#3b0d72", "#6420ad", "#9a4be0", "#dcc8f3"
EDGE = 'stroke="#7d5518" stroke-width=".7"'


def brush(chars, cx, top, size, gap=0):
    """Brush-written kanji, top to bottom, each fitted to a square. Returns path data."""
    f, out = Font.get("brush"), ""
    for i, ch in enumerate(chars):
        g = f.gs[f.cmap[ord(ch)]]
        b = BoundsPen(f.gs)
        g.draw(b)
        x0, y0, x1, y1 = b.bounds
        k = size / max(x1 - x0, y1 - y0)
        cy = top + size / 2 + i * (size + gap)
        pen = SVGPathPen(f.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, Transform(k, 0, 0, -k, cx - k * (x0 + x1) / 2, cy + k * (y0 + y1) / 2)))
        out += pen.getCommands()
    return out


def hanko(s, cx, cy, size, chars="無敗"):
    """Square name seal."""
    h = size / 2
    d = "".join(s.outline(cx, cy - size * .04 + i * size * .42, c, size * .42, "kanji") for i, c in enumerate(chars))
    return (f'<rect x="{n(cx - h)}" y="{n(cy - h)}" width="{size}" height="{size}" rx="{n(size * .12)}" fill="{PURPLE}"/>'
            f'<rect x="{n(cx - h + 2)}" y="{n(cy - h + 2)}" width="{size - 4}" height="{size - 4}" rx="{n(size * .08)}" fill="none" stroke="#f6efff" stroke-width=".8"/>'
            f'<path d="{d}" fill="#f6efff"/>')


def lacquer_frame(s, plate=40, t=8):
    """Dark lacquer frame with gold metal corner fittings."""
    w, h = s.w, s.h
    s.add(f'<rect x="{t / 2 + 1}" y="{t / 2 + 1}" width="{w - t - 2}" height="{h - t - 2}" fill="none" stroke="{NIGHT}" stroke-width="{t}"/>'
          f'<rect x="{t + 1.5}" y="{t + 1.5}" width="{w - 2 * t - 3}" height="{h - 2 * t - 3}" fill="none" stroke="url(#auD)" stroke-width="1.6"/>'
          f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="none" stroke="{VIOLET}" stroke-opacity=".5" stroke-width=".8"/>')
    b, e = t + 3, plate
    d = f"M0 0H{e}C{n(e - 7)} {n(b * .3)} {n(e - 7)} {n(b * .7)} {e} {b}H{b}V{e}C{n(b * .7)} {n(e - 7)} {n(b * .3)} {n(e - 7)} 0 {e}Z"
    s.defs.append(f'<g id="kg"><path d="{d}" fill="url(#auD)" {EDGE}/><g fill="#7d5518"><circle cx="{n(b / 2)}" cy="{n(b / 2)}" r="1.7"/>'
                  f'<circle cx="{n(e * .62)}" cy="{n(b / 2)}" r="1.3"/><circle cx="{n(b / 2)}" cy="{n(e * .62)}" r="1.3"/></g></g>')
    s.add("".join(f'<use href="#kg" transform="translate({x} {y}) scale({a} {c})"/>' for x, y, a, c in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1))))


def shippo(s, r=9):
    """Interlocking-circle brocade."""
    c = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y in ((0, 0), (2 * r, 0), (0, 2 * r), (2 * r, 2 * r), (r, r)))
    s.defs.append(f'<pattern id="sp" width="{2 * r}" height="{2 * r}" patternUnits="userSpaceOnUse"><rect width="{2 * r}" height="{2 * r}" fill="{DEEP}"/>'
                  f'<g fill="none" stroke="#c9973a" stroke-opacity=".5" stroke-width=".7">{c}</g></pattern>')


def waves(s, top, bottom, r=26, x0=0, x1=None):
    """Seigaiha: rows of overlapping waves that lap from side to side."""
    x1 = s.w if x1 is None else x1
    rings = ((1, DEEP), (.78, "#5a1a9e"), (.56, DEEP), (.34, VIOLET))
    s.defs.append('<g id="wv">' + "".join(f'<circle r="{n(r * q)}" fill="{c}" stroke="#e2b551" stroke-width="{1.3 if q == 1 else .7}"/>' for q, c in rings) + "</g>")
    s.css.append("@keyframes la{from{transform:translate(-7px,0)}to{transform:translate(7px,-3px)}}.la{animation:la 4.5s ease-in-out infinite alternate}")
    o, y, i = "", top + r, 0
    while y - r < bottom + 4:
        xs = range(int(x0 - 2 * r + (i % 2) * r), int(x1 + 3 * r), 2 * r)
        o += f'<g class="la" style="animation-delay:-{i * 1.7:.1f}s">' + "".join(f'<use href="#wv" x="{x}" y="{n(y)}"/>' for x in xs) + "</g>"
        y += r * .5
        i += 1
    s.add(f'<g clip-path="url(#pl)">{o}</g>')


def wisteria(s, spots, seed=3):
    """Hanging racemes that sway. spots: (x, y, length)."""
    rnd = random.Random(seed)
    mix = ["#f0e4fb", "#dcbff7", "#c49af0", "#a86ae4", "#8a40d2", "#6a22b4"]
    for v in range(3):
        o, rows = '<path d="M0 0V96" stroke="#8a7a52" stroke-width=".9"/>', 17
        for j in range(rows):
            t = j / (rows - 1)
            half = 17 * (1 - t) ** .8 * min(1, .5 + t * 4)
            for q in range(max(1, round(half / 3))):
                m = max(1, round(half / 3))
                x = (q - (m - 1) / 2) * 2 * half / m + rnd.uniform(-1.4, 1.4)
                y = 6 + t * 92 + rnd.uniform(-1.8, 1.8)
                c = min(5, max(0, int(t * 5 + rnd.uniform(-.2, 1.2))))
                z = 1.1 - t * .5
                o += (f'<g transform="translate({n(x)} {n(y)}) rotate({rnd.uniform(-35, 35):.0f}) scale({z:.2f})"><path d="M0-3.6C4.4-3.4 4.6 1 0 1.4C-4.6 1-4.4-3.4 0-3.6Z" fill="{mix[c]}"/>'
                      f'<path d="M-2.6 .6Q0 4.6 2.6 .6Q0 2 -2.6 .6Z" fill="{mix[min(5, c + 2)]}"/></g>')
        s.defs.append(f'<g id="ws{v}">{o}</g>')
    s.css.append("@keyframes sy{from{transform:rotate(-3.5deg)}to{transform:rotate(3.5deg)}}.sy{animation:sy 5s ease-in-out infinite alternate}")
    out = ""
    for i, (x, y, L) in enumerate(spots):
        k = L / 100
        fol = "".join(f'<path d="{leaf(0, 0, a, 17, 3.6)}" fill="{c}"/>' for a, c in ((.25, "#a8a05a"), (math.pi - .3, "#8d8a4a"), (.95, "#c2b56a"), (math.pi - 1, "#a8a05a")))
        out += (f'<g transform="translate({n(x)} {n(y)})"><g class="sy" style="animation-delay:-{i * 1.3 % 10:.1f}s;animation-duration:{4.4 + i % 4 * .7:.1f}s">'
                f'<use href="#ws{i % 3}" transform="scale({n(.62 + .5 * k)} {n(k)})"/></g>{fol}</g>')
    s.add(f'<g clip-path="url(#pl)">{out}</g>')


def cloud(x, y, bars, k=1.0, delay=0, op=1):
    """Gold mist bands, as on painted screens. bars: (x offset, width)."""
    H = 13
    rects = "".join(f'<rect x="{a}" y="{i * (H - 1)}" width="{b}" height="{H}" rx="{H / 2}"/>' for i, (a, b) in enumerate(bars))
    lines = "".join(f'<path d="M{a + 8} {i * (H - 1) + 3.2}H{a + b - 14}" />' for i, (a, b) in enumerate(bars))
    return (f'<g transform="translate({x} {y}) scale({k})" opacity="{op}"><g class="cd" style="animation-delay:-{delay}s"><g fill="#a97724" transform="translate(0 1.6)">{rects}</g>'
            f'<g fill="url(#kn)">{rects}</g><g stroke="#fff6d6" stroke-opacity=".7" stroke-linecap="round">{lines}</g></g></g>')


def torii(cx, base, H):
    """Torii in dark lacquer with gold fittings. H is the height from the waterline to the roof."""
    k = H / 200
    o = f'<g transform="translate({n(cx)} {n(base)}) scale({k:.3f})">'
    for m in (1, -1):
        o += (f'<g transform="scale({m} 1)"><path d="M58 -176H74L84 30H62Z" fill="url(#tl)"/><path d="M59.5 -170H63L67 30H63.5Z" fill="#b57ff0" opacity=".45"/>'
              f'<path d="M57 -164H76V-157H57Z" fill="url(#auD)"/><path d="M61 -22H83L84 -14H61Z" fill="url(#auD)"/></g>')
    o += '<path d="M-96 -134H96V-119H-96Z" fill="url(#tl)"/><path d="M-96 -134H96V-131H-96Z" fill="#b57ff0" opacity=".5"/>'
    for m in (1, -1):
        o += f'<g transform="scale({m} 1)"><path d="M90 -136H98V-117H90Z" fill="url(#auD)"/></g>'
    o += '<path d="M-104 -176Q0 -166 104 -176L108 -189Q0 -178 -108 -189Z" fill="#4a1590"/>'
    o += '<path d="M-116 -188Q0 -176 116 -188L128 -213Q0 -192 -128 -213Z" fill="#160430"/>'
    o += '<path d="M-128 -213Q0 -192 128 -213L129 -217Q0 -196 -129 -217Z" fill="url(#auD)"/>'
    o += f'<rect x="-13" y="-168" width="26" height="36" fill="#160430" stroke="url(#auD)" stroke-width="2.4"/>{gem(0, -150, 5)}'
    return o + "</g>"


def fuji(cx, base, w, h):
    k, q = w / 200, h / 100
    return (f'<g transform="translate({cx} {base}) scale({k:.3f} {q:.3f})"><path d="M-100 0C-58 -12 -32 -56 -13 -96Q-7 -101 0 -98Q7 -101 13 -96C32 -56 58 -12 100 0Z" fill="url(#fj)"/>'
            '<path d="M-13 -96Q-7 -101 0 -98Q7 -101 13 -96C18 -85 23 -75 29 -64L21 -70L16 -57L9 -69L2 -53L-5 -68L-12 -56L-18 -70L-29 -63C-23 -75 -18 -85 -13 -96Z" fill="#fff"/></g>')


def crane(x, y, k, delay=0):
    """Origami crane."""
    e = f'stroke="{PURPLE}" stroke-opacity=".55" stroke-width=".6" stroke-linejoin="round"'
    return (f'<g transform="translate({x} {y}) scale({k})"><g class="cr" style="animation-delay:-{delay}s"><g {e}>'
            '<path d="M0 4L-38 -8L-6 10Z" fill="#e9dcf8"/><path d="M4 0L22 -38L14 6Z" fill="#cdb0ee"/><path d="M8 4L38 -14L12 11Z" fill="#f6efff"/>'
            '<path d="M38 -14L49 -8L36 -9Z" fill="#e2b551"/><path d="M-8 6L-18 -42L13 5Z" fill="#fff"/><path d="M-8 6L-18 -42L-12 4Z" fill="#dcc8f3"/><path d="M-8 6L13 5L4 18Z" fill="#b98ae6"/></g></g></g>')


def scene_defs(s):
    s.defs.append(
        f'<linearGradient id="tl"><stop offset="0" stop-color="#4a1590"/><stop offset=".45" stop-color="#2c0a5c"/><stop offset="1" stop-color="#160430"/></linearGradient>'
        '<linearGradient id="fj" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f6cc0"/><stop offset=".6" stop-color="#c3abe2"/><stop offset="1" stop-color="#eee5f8" stop-opacity=".5"/></linearGradient>'
        '<linearGradient id="kn"><stop offset="0" stop-color="#f7dc92"/><stop offset=".5" stop-color="#e0b04a"/><stop offset="1" stop-color="#f3d078"/></linearGradient>'
        '<radialGradient id="sn" cx=".4" cy=".32" r=".75"><stop offset="0" stop-color="#d39bff"/><stop offset=".5" stop-color="#9a45e6"/><stop offset="1" stop-color="#6a1fc0"/></radialGradient>'
        '<radialGradient id="sg"><stop offset=".55" stop-color="#b56cff" stop-opacity=".5"/><stop offset="1" stop-color="#b56cff" stop-opacity="0"/></radialGradient>')
    s.css.append("@keyframes cd{from{transform:translateX(-12px)}to{transform:translateX(12px)}}.cd{animation:cd 13s ease-in-out infinite alternate}"
                 "@keyframes cr{from{transform:translate(-9px,4px) rotate(-3deg)}to{transform:translate(9px,-5px) rotate(3deg)}}.cr{animation:cr 5s ease-in-out infinite alternate}"
                 "@keyframes sg{50%{opacity:.45}}.sg{animation:sg 6s ease-in-out infinite}")


def sun(cx, cy, r):
    return f'<circle class="sg" cx="{cx}" cy="{cy}" r="{n(r * 1.42)}" fill="url(#sg)"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sn)"/>'


def hero(T, out, apps, mobile):
    w, h = (420, 592) if mobile else (846, 470)
    s = Svg(w, h, TAGLINES["ivory"], T, "marble")
    c = s.c
    scene_defs(s)
    marble(s, 0, 8, (210, 440, 230, 130) if mobile else (240, 215, 290, 170), (("tr", .3, .34),) if mobile else (("tl", .16, .5), ("tr", .2, .62)))
    o = '<g clip-path="url(#pl)">'
    if mobile:
        o += sun(196, 190, 104) + fuji(70, 330, 250, 92) + cloud(-30, 238, ((0, 130), (26, 130), (-10, 120)), .9, 2) + cloud(318, 130, ((20, 120), (0, 130)), .9, 6)
        o += torii(196, 318, 168) + cloud(296, 262, ((0, 170), (30, 130), (10, 140)), .9, 9) + crane(160, 136, .85)
    else:
        o += sun(608, 200, 124) + fuji(474, 404, 420, 150) + cloud(384, 88, ((24, 118), (0, 112)), 1, 2) + cloud(300, 340, ((0, 150), (34, 170), (12, 110)), 1, 5)
        o += torii(612, 396, 196) + cloud(698, 318, ((0, 180), (28, 150), (-16, 170)), 1, 9) + cloud(-26, 362, ((0, 150), (20, 170)), 1, 7)
        o += crane(560, 146, .95) + crane(648, 122, .55, 2.5)
    s.add(o + "</g>")
    if mobile:
        waves(s, 310, 345, 22)
        s.add(f'<rect x="0" y="352" width="{w}" height="240" fill="url(#mb)"/><path d="M0 352H{w}" stroke="url(#auD)" stroke-width="2"/>')
    else:
        waves(s, 392, 470)
    wisteria(s, ((26, 4, 120), (62, 4, 84), (98, 4, 58), (300, 4, 60), (336, 4, 92), (382, 4, 126)) if mobile else
             ((30, 4, 128), (66, 4, 92), (104, 4, 112), (146, 4, 70), (190, 4, 92), (236, 4, 58), (284, 4, 78), (334, 4, 54), (384, 4, 70), (434, 4, 44), (700, 4, 52), (738, 4, 78)))
    petals(s, 16 if mobile else 22, 5, ((.04, .1), (.9, .95)) if mobile else ((.5, .95),), ("#9a4be0", "#b983ee", "#d9b3ff"))
    if not mobile:  # the folds of the screen
        s.defs.append(f'<linearGradient id="fo"><stop offset="0" stop-color="{DEEP}" stop-opacity=".2"/><stop offset=".3" stop-color="{DEEP}" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".1"/></linearGradient>')
        s.add("".join(f'<rect x="{141 * i}" width="141" height="{h}" fill="url(#fo)" {"" if i % 2 else f"""transform="translate({282 * i + 141} 0) scale(-1 1)" """}/>' for i in range(6)),
              "".join(f'<path d="M{141 * i} 8V{h - 8}" stroke="{DEEP}" stroke-opacity=".35" stroke-width="1"/>' for i in range(1, 6)))

    # brush-written "undefeated"
    d = brush("無敗", 352 if mobile else 786, 148 if mobile else 108, 50 if mobile else 74, 6)
    s.add(f'<path d="{d}" fill="{NIGHT}" stroke="{NIGHT}" stroke-width="1.6" stroke-linejoin="round"/>')
    s.add(hanko(s, 786, 284, 27) if not mobile else "")

    # wordmark
    size, tr, x, by, a = (60, 4, 210, 418, "middle") if mobile else (78, 4, 48, 198, "start")
    d = s.outline(x, by, "INVICTUS", size, "roman", a, tr)
    ww = width("INVICTUS", size, "roman", tr)
    x0 = x - ww / 2 if mobile else x
    s.add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="7" stroke-opacity=".75" stroke-linejoin="round"/><path d="{d}" fill="{DEEP}" stroke="#c8922c" stroke-width="1.1"/>')
    sheen(s, d, "wc", x0, x0 + ww, by - size, size * 1.1, 8, .6, 110)
    s.add(f'<path d="M{n(x0)} {by + 17}H{n(x0 + ww)}" stroke="#b5852a" stroke-width="1.2"/>')
    # Uesugi Yozan: "If you do it, it can be done; if you don't, nothing can."
    size, track, qx, inset = (33, -2, x0 - 4, 8) if mobile else (39, -4, x0, 16)
    d = s.outline(qx, by + 52, "為せば成る", size, "brush", "start", track) + s.outline(qx + inset, by + 92, "為さねば成らぬ何事も", size, "brush", "start", track)
    s.add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5" stroke-opacity=".7" stroke-linejoin="round"/><path d="{d}" fill="{NIGHT}" stroke="{NIGHT}" stroke-width="1.4" stroke-linejoin="round"/>')
    s.add(s.text(x0 + ww - 4, by + 50, "上杉鷹山", 14.5, "kanji", c["accent"], "end", 2.5))
    y = by + (136 if mobile else 127)
    step, p = 2.6, 100 / len(apps)
    s.css.append(f"@keyframes cy{{0%{{opacity:0;transform:translateY(7px)}}{p * .16:.2f}%,{p * .84:.2f}%{{opacity:1;transform:translateY(0)}}"
                 f"{p:.2f}%,100%{{opacity:0;transform:translateY(-7px)}}}}.cy{{opacity:0;animation:cy {len(apps) * step:.1f}s infinite both}}"
                 "@media (prefers-reduced-motion:reduce){.c0{opacity:1}}")
    for i, (_, name, kj, mean, *_r) in enumerate(apps):
        wa, wb, wc = width(kj, 18, "kanji"), width(name, 14, "bold", 3), width(mean, 17, "italic")
        q = x - (wa + wb + wc + 24) / 2 if mobile else x + 2
        s.add(f'<g class="cy c{i}" style="animation-delay:{i * step:.1f}s">' + s.text(q, y + 1, kj, 18, "kanji", c["kanji"])
              + s.text(q + wa + 12, y, name, 14, "bold", c["gold"], track=3) + s.text(q + wa + wb + 24, y, mean, 17, "italic", c["muted"]) + "</g>")
    lacquer_frame(s, 46)
    s.save(out("hero" + ("-mobile" if mobile else "")))


def heading(T, out, slug, title, kj):
    """Lacquered signboard."""
    s = Svg(420, 62, title, T)
    shippo(s)
    s.add(f'<rect x="4" y="4" width="412" height="54" fill="url(#sp)"/><rect x="26" y="13" width="368" height="36" fill="{NIGHT}" stroke="url(#auD)" stroke-width="1.2"/>')
    lacquer_frame(s, 24, 5)
    t = title.upper()
    w = width(t, 17.5, "bold", 2.2)
    x = 210 - (w + 62) / 2
    k = brush(kj[0], x + 13, 18, 26) + brush(kj[1], x + 42, 18, 26)
    s.add(f'<path d="{k}" fill="#d9a9ff" stroke="#d9a9ff" stroke-width=".7"/>')
    d = s.outline(x + 66, 37.5, t, 17.5, "bold", "start", 2.2)
    s.add(f'<path d="{d}" fill="url(#au)"/>')
    sheen(s, d, "hc", x + 60, x + 66 + w, 15, 32, 7, 1, 60)
    s.save(out(f"head-{slug}"))


def enso(s, cx, cy, r, i):
    """Gold brush circle that paints itself."""
    rnd, a0 = random.Random(i), math.radians(-70 + i * 37 % 60)
    up, dn, N, span = [], [], 90, math.radians(330)
    for j in range(N + 1):
        t = j / N
        a, v = a0 + span * t, 7.5 * (.35 + .65 * math.sin(math.pi * min(1, t * 1.15 + .12)) ** .6) * (1 - .75 * t ** 5) / 2
        rr = r + 1.6 * math.sin(a * 2 + i)
        up.append((cx + (rr + v) * math.cos(a), cy + (rr + v) * math.sin(a)))
        dn.append((cx + (rr - v + rnd.uniform(-.5, .5)) * math.cos(a), cy + (rr - v + rnd.uniform(-.5, .5)) * math.sin(a)))
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in up + dn[::-1]) + "Z"
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    xm, ym = cx - r * math.cos(a0), cy - r * math.sin(a0)
    s.defs.append(f'<mask id="em"><path class="en" pathLength="100" d="M{n(x0)} {n(y0)}A{r} {r} 0 0 1 {n(xm)} {n(ym)}A{r} {r} 0 0 1 {n(x0)} {n(y0)}" fill="none" stroke="#fff" stroke-width="22" stroke-dasharray="101 200"/></mask>')
    s.css.append(f"@keyframes en{{from{{stroke-dashoffset:101}}}}.en{{animation:en 2.6s cubic-bezier(.5,0,.2,1) {i * .18:.2f}s backwards}}")
    s.add(f'<g mask="url(#em)"><path d="{d}" fill="url(#auD)"/></g>')


def app_card(T, out, i, app):
    """Hanging scroll."""
    repo, name, kj, mean, desc, tech = app
    s = Svg(274, 408, f"{name.title()}: {desc}", T, "marble")
    c, cx = s.c, 137
    shippo(s)
    s.defs.append('<linearGradient id="pp" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fffdf8"/><stop offset="1" stop-color="#f1eaf6"/></linearGradient>'
                  f'<linearGradient id="rd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b3aa8"/><stop offset=".35" stop-color="{DEEP}"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>'
                  '<clipPath id="pl"><rect x="30" y="66" width="214" height="290"/></clipPath>')
    s.css.append("@keyframes hg{from{transform:rotate(-.45deg)}to{transform:rotate(.45deg)}}.hg{animation:hg 4.6s ease-in-out infinite alternate}")
    s.add(f'<g transform="translate({cx} 6)"><g class="hg" style="animation-delay:-{i * 1.37 % 9:.2f}s"><g transform="scale(.972) translate({-cx} -6)">')
    s.add(f'<path d="M{cx} 7L72 31M{cx} 7L202 31" stroke="#c9973a" stroke-width="1.8" fill="none"/><circle cx="{cx}" cy="6" r="3.6" fill="url(#auD)" {EDGE}/>')
    s.add('<rect x="18" y="32" width="238" height="352" fill="url(#sp)"/><rect x="18.6" y="32" width="236.8" height="352" fill="none" stroke="#c9973a" stroke-width="1.2"/>')
    for x in (92, 170):  # ribbons
        s.add(f'<path d="M{x} 34H{x + 12}V64H{x}Z" fill="#f1eaf6"/><path d="M{x + 3} 34V64M{x + 9} 34V64" stroke="#c9973a" stroke-width=".8"/>')
    s.add('<rect x="27" y="63" width="220" height="296" fill="url(#auD)"/><rect x="30" y="66" width="214" height="290" fill="url(#pp)"/>')
    enso(s, cx, 144, 66, i)
    two = len(kj) == 2
    d = brush(kj, cx, 84 if two else 97, 57 if two else 94, 6)
    s.add(f'<path d="{d}" fill="{NIGHT}" stroke="{NIGHT}" stroke-width="1.5" stroke-linejoin="round"/>')
    s.add(hanko(s, 224, 92, 19))
    s.add(f'<path d="{s.outline(cx, 245, name, 24, "bold", track=3)}" fill="url(#ti)"/>')
    s.add(s.text(cx, 264, mean, 15.5, "italic", c["accent"], "middle"))
    lines = wrap(desc, 15, 203)
    y = 290 if len(lines) == 3 else 297
    for ln in lines:
        s.add(s.text(cx, y, ln, 15, "roman", c["text"], "middle"))
        y += 18
    s.add(s.text(cx, 347, tech, 10, "bold", c["gold"], "middle", 2))
    s.add(f'<rect x="12" y="28" width="250" height="7" rx="2" fill="url(#rd)"/><rect x="10" y="377" width="254" height="14" rx="3" fill="url(#rd)"/>')
    for x, y, a, b in ((8, 27, 8, 9), (258, 27, 8, 9), (3, 375, 12, 18), (259, 375, 12, 18)):
        s.add(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="3" fill="url(#auD)" {EDGE}/>')
    s.add("</g></g></g>")
    s.save(out(f"app-{repo.lower()}"))


def katana(L):
    """Sword lying along x, guard at the origin, blade to the right."""
    wrapx = "".join(f'<path d="M{-18 - j * 11} -4.5L{-24 - j * 11} 0L{-18 - j * 11} 4.5L{-12 - j * 11} 0Z" fill="#efe3ff"/>' for j in range(5))
    return (f'<path d="M0 -4Q{L * .55} -13 {L} -20Q{L * .97} -11 {L * .9} -8Q{L * .5} 1 0 4.5Z" fill="#e9e4f2" stroke="{DEEP}" stroke-width=".8"/>'
            f'<path d="M0 1.5Q{L * .5} -2 {L * .92} -11" fill="none" stroke="#a796bf" stroke-width="1.2"/><rect x="-82" y="-5.5" width="80" height="11" rx="4" fill="{DEEP}"/>{wrapx}'
            f'<rect x="-88" y="-6.5" width="10" height="13" rx="3" fill="url(#auD)"/><rect x="-5" y="-6.5" width="9" height="13" fill="url(#auD)"/>')


def feature(T, out, radar, mobile):
    w, h = (420, 620) if mobile else (834, 330)
    s = Svg(w, h, "FA Remastered: a new 64-bit engine for Supreme Commander: Forged Alliance", T, "marble")
    c = s.c
    rx, ry, R = (210, 170, 104) if mobile else (656, 165, 104)
    marble(s, 0, 41, (210, 450, 220, 150) if mobile else (265, 165, 300, 170), (("tl", .36, .3), ("tr", .3, .4)) if mobile else (("br", .32, .55), ("tr", .36, .4)))
    petals(s, 12, 3, ((.04, .09), (.9, .94)) if mobile else ((.58, .95),), ("#9a4be0", "#b983ee", "#d9a63a"))
    s.add(f'<g clip-path="url(#pl)"><g transform="translate({rx} {ry}) rotate(-52) translate(-106 0)">{katana(292)}</g></g>')
    # sword guard round the map
    pts = []
    for i in range(160):
        t = 2 * math.pi * i / 160
        rr = R + 19 + 7 * abs(math.cos(2 * t)) ** .7
        pts.append(f"{rx + rr * math.cos(t):.1f} {ry + rr * math.sin(t):.1f}")
    s.add(f'<path d="M{"L".join(pts)}Z" fill="{NIGHT}" stroke="url(#auD)" stroke-width="3"/>')
    for a in range(0, 360, 45):
        if a % 90:
            x, y = rx + (R + 15) * math.cos(math.radians(a)), ry + (R + 15) * math.sin(math.radians(a))
            s.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="2.6" fill="url(#auD)"/>')
    radar(s, rx, ry, R)
    x, y, a = (210, 344, "middle") if mobile else (54, 82, "start")
    s.add(s.text(x, y, "SUPREME COMMANDER", 12.5, "bold", c["label"], a, 3))
    fs, tr = (44, 1) if mobile else (50, 1.5)
    d = s.outline(x, y + 46, "FA Remastered", fs, "bold", a, tr)
    ww = width("FA Remastered", fs, "bold", tr)
    s.add(f'<path d="{d}" fill="url(#ti)"/>')
    x0 = x - ww / 2 if mobile else x
    sheen(s, d, "fc", x0, x0 + ww, y, 62, 8, 1, 90)
    yy = y + 80
    for ln in wrap("A new 64-bit, multithreaded engine for Forged Alliance, written from scratch. "
                   "Remastered graphics, with the original look still there.", 18, 330 if mobile else 415):
        s.add(s.text(x, yy, ln, 18, "roman", c["text"], a))
        yy += 25
    yy += 7
    for ln in wrap("Sixteen test replays, identical to the last beat.", 18, 330 if mobile else 430, "italic"):
        s.add(s.text(x, yy, ln, 18, "italic", c["quote"], a))
        yy += 24
    s.add(s.text(x, yy + 10, "C++ · LUA", 12, "bold", c["gold"], a, 3))
    lacquer_frame(s, 40)
    s.save(out("fa-remastered" + ("-mobile" if mobile else "")))


def hub(T, out, mobile):
    """Seikatsu's crest in a round window."""
    w, h = (420, 634) if mobile else (834, 330)
    s = Svg(w, h, f"Seikatsu: {HUB[4]}", T, "marble")
    scene_defs(s)
    rx, ry, R = (210, 178, 124) if mobile else (192, 165, 120)
    marble(s, 0, 23, (210, 470, 220, 150) if mobile else (590, 165, 270, 170), (("tl", .36, .3), ("tr", .3, .4)) if mobile else (("tl", .3, .4), ("tr", .16, .3)))
    mist = (cloud(-40, 62, ((0, 130), (24, 120)), .9, 3) + cloud(318, 268, ((10, 140), (-14, 150)), .9, 8) if mobile else
            cloud(-30, 52, ((0, 120), (22, 130)), 1, 3) + cloud(262, 274, ((14, 110), (-10, 112)), .9, 8))
    s.add(f'<g clip-path="url(#pl)">{mist}</g>')
    # the window: a paper-screen lattice against the night
    q = R + 17
    s.defs.append(f'<radialGradient id="nw"><stop offset=".4" stop-color="#7a2fd0"/><stop offset="1" stop-color="{NIGHT}"/></radialGradient><clipPath id="rw"><circle r="{q}"/></clipPath>')
    grid = "".join(f"M{v} {-q}V{q}M{-q} {v}H{q}" for v in range(-126, 127, 28))
    s.add(f'<g transform="translate({rx} {ry})"><circle r="{q + 7}" fill="url(#auD)"/><circle r="{q + 5}" fill="{NIGHT}"/><circle r="{q}" fill="url(#nw)" stroke="url(#auD)" stroke-width="1.6"/>'
          f'<path d="{grid}" clip-path="url(#rw)" stroke="#e2b551" stroke-opacity=".4"/></g>')
    crest(s, rx, ry, R, (DEEP, "#ecd9ff"), ("url(#au)", NIGHT))
    s.add(f'<circle cx="{rx}" cy="{ry}" r="53" fill="#fffdf8" stroke="url(#auD)" stroke-width="2.4"/>')
    enso(s, rx, ry, 45, 2)
    s.add(f'<path d="{brush(HUB[2], rx, ry - 32, 31, 2)}" fill="{NIGHT}" stroke="{NIGHT}" stroke-width="1.3" stroke-linejoin="round"/>')
    if not mobile:
        wisteria(s, ((676, 4, 48), (712, 4, 66), (750, 4, 84), (792, 4, 122)), 5)
    petals(s, 12, 9, ((.04, .09), (.9, .94)) if mobile else ((.9, .95),), ("#9a4be0", "#b983ee", "#d9a63a"))
    words(s, *((210, 368) if mobile else (396, 101)), mobile)
    lacquer_frame(s, 40)
    s.save(out("seikatsu" + ("-mobile" if mobile else "")))


def arm_card(T, out, i, arm, icons):
    """Lacquer-framed panel with a family crest."""
    repo, name, sub, desc, icon = arm
    s = Svg(412, 138, f"{name}: {desc}", T, "marble")
    marble(s, 0, 60 + i, (268, 69, 165, 80), (("tl", .27, .7),) if i % 2 else (("bl", .27, .7),))
    s.css.append("@keyframes mo{to{transform:rotate(360deg)}}.mn{animation:mo 60s linear infinite}")
    pet = "".join(f'<g transform="rotate({72 * j})"><circle cy="-29" r="20" fill="{DEEP}" stroke="url(#auD)" stroke-width="2.4"/></g>' for j in range(5))
    s.add(f'<g transform="translate(76 69)"><g class="mn">{pet}</g><circle r="32" fill="url(#seal)" stroke="url(#auD)" stroke-width="2.4"/>'
          f'<g transform="scale(.86)">{icons[icon].replace("@", T["ink"])}</g></g>')
    s.add(s.text(142, 40, sub, 10.5, "bold", s.c["label"], track=2.4))
    s.add(f'<path d="{s.outline(142, 66, name, 24, "bold", "start", .4)}" fill="url(#ti)"/>')
    for j, ln in enumerate(wrap(desc, 15.5, 240)):
        s.add(s.text(142, 90 + j * 20, ln, 15.5, "roman", s.c["text"]))
    lacquer_frame(s, 24, 5)
    s.save(out(f"arm-{repo.lower().strip('-')}"))


def stats_template(T, path, slots, mobile):
    """Four glowing paper lanterns; the numbers are added by stats.py."""
    w, h = (420, 236) if mobile else (834, 132)
    s = Svg(w, h, "@LABEL@", T)
    s.defs.append('<radialGradient id="ln" cx=".5" cy=".55" r=".62"><stop offset="0" stop-color="#8a3fe0"/><stop offset=".55" stop-color="#56189c"/><stop offset="1" stop-color="#2a0858"/></radialGradient>'
                  '<radialGradient id="lg"><stop offset=".3" stop-color="#d79bff" stop-opacity=".34"/><stop offset="1" stop-color="#d79bff" stop-opacity="0"/></radialGradient>'
                  '<clipPath id="lc"><path d="M-58 -44H58C84 -40 93 -18 93 0C93 18 84 40 58 44H-58C-84 40 -93 18 -93 0C-93 -18 -84 -40 -58 -44Z"/></clipPath>')
    s.css.append("@keyframes lf{0%,100%{opacity:.55}30%{opacity:1}55%{opacity:.7}75%{opacity:.95}}.lf{animation:lf 5s ease-in-out infinite}")
    for yy in ((8,) if mobile else (6,)):
        s.add(f'<path d="M0 {yy}Q{w / 2} {yy + 9} {w} {yy}" fill="none" stroke="#c9973a" stroke-width="2"/>')
    for i, q in enumerate(slots):
        x, y = q["x"], q["y"] - 3
        ribs = "".join(f'<path d="M-94 {v}Q0 {n(v + 7 * v / 44)} 94 {v}"/>' for v in range(-33, 34, 11))
        s.add(f'<g transform="translate({x} {y})"><ellipse class="lf" style="animation-delay:-{i * 1.3}s" rx="106" ry="60" fill="url(#lg)"/>'
              f'<path d="M0 -62V-48" stroke="#c9973a" stroke-width="2"/><g clip-path="url(#lc)"><rect x="-96" y="-46" width="192" height="92" fill="url(#ln)"/>'
              f'<ellipse class="lf" style="animation-delay:-{i * 1.3}s" cy="6" rx="70" ry="32" fill="url(#lg)"/><g fill="none" stroke="#150330" stroke-opacity=".38">{ribs}</g></g>'
              f'<path d="M-58 -44H58C84 -40 93 -18 93 0C93 18 84 40 58 44H-58C-84 40 -93 18 -93 0C-93 -18 -84 -40 -58 -44Z" fill="none" stroke="#c9973a" stroke-width="1.2"/>'
              f'<rect x="-50" y="-50" width="100" height="8" rx="2" fill="{NIGHT}" stroke="url(#auD)" stroke-width="1.4"/><rect x="-50" y="42" width="100" height="8" rx="2" fill="{NIGHT}" stroke="url(#auD)" stroke-width="1.4"/></g>')
        s.add(s.text(x, q["y"] + 26, q["key"].upper(), 11.5, "bold", "#f0dcff", "middle", 2.6))
    s.add("@NUMBERS@")
    s.defs.append("@DIGITS@")
    s.css.append("@CSS@")
    s.save(path)


def footer(T, out, mobile):
    """Musashi's words over a moonlit sea: the boat is the one he took to his duel at Ganryujima."""
    w, h = (420, 206) if mobile else (834, 196)
    s = Svg(w, h, QUOTES["ivory"], T)
    s.defs.append(f'<linearGradient id="ng" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="#4a1590"/></linearGradient><clipPath id="pl"><rect x="3" y="3" width="{w - 6}" height="{h - 6}"/></clipPath>')
    s.css.append("@keyframes bt{from{transform:translate(-5px,2px) rotate(-5deg)}to{transform:translate(5px,-3px) rotate(5deg)}}.bt{animation:bt 3.6s ease-in-out infinite alternate}")
    s.add(f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="url(#ng)"/>')
    rnd = random.Random(4)
    # stars stay clear of the writing, where a dot could read as part of a character
    x0, x1 = (24, 396) if mobile else (172, 684)
    stars = [(rnd.uniform(16, w - 16), rnd.uniform(13, 128)) for _ in range(150)]
    stars = [(x, y) for x, y in stars if not (x0 < x < x1 and y > 19)]
    s.add("".join(f'<circle class="tw t{i % 5}" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.3):.1f}" fill="#ffe9a8" opacity=".8"/>' for i, (x, y) in enumerate(stars[:34])))
    if not mobile:
        s.add('<circle cx="104" cy="70" r="31" fill="#ffe9b8"/><circle cx="104" cy="70" r="42" fill="none" stroke="#ffe9b8" stroke-opacity=".22" stroke-width="6"/>')
    # two lines of brushwork, the second stepped to the right
    size, mid, step = (36, w / 2, 12) if mobile else (46, w / 2 + 8, 34)
    d = s.outline(mid - step, 58 if mobile else 62, "千日の稽古を鍛とし", size, "brush") + s.outline(mid + step, 104 if mobile else 114, "万日の稽古を錬とす", size, "brush")
    s.add(f'<path d="{d}" fill="{GOLD_LT}" stroke="{GOLD_LT}" stroke-width=".9" stroke-linejoin="round"/>')
    sheen(s, d, "fq", mid - size * 5.5, mid + size * 5.5, 14, 112, 9, 1, 110)
    x, y = (w / 2 - 12, 134) if mobile else (w / 2 + 34, 143)
    s.add(s.text(x, y, "宮本武蔵『五輪書』", 14.5, "kanji", "#d9a9ff", "middle", 2.5))
    s.add(f'<g transform="translate({w - 54 if mobile else 734} {h - 46})"><g class="bt" stroke="{PURPLE}" stroke-width=".7" stroke-linejoin="round">'
          '<path d="M0 -34L17 -3H-17Z" fill="#fff"/><path d="M0 -34L17 -3H0Z" fill="#dcc8f3"/><path d="M-34 -10L-17 -3H17L34 -10L19 12H-19Z" fill="#f6efff"/><path d="M0 -3H17L34 -10L19 12H0Z" fill="#cdb0ee"/></g></g>')
    waves(s, h - 46, h, 22)
    lacquer_frame(s, 32, 6)
    s.save(out("footer" + ("-mobile" if mobile else "")))


def draw(T, out, root, apps, arms, icons, radar, slots):
    for m in (False, True):
        hero(T, out, [HUB, *apps], m)
        hub(T, out, m)
        feature(T, out, radar, m)
        footer(T, out, m)
        stats_template(T, f"{root}/tools/templates/ivory-stats{'-mobile' if m else ''}.svg", slots["mobile" if m else "desktop"], m)
    for slug, t, kj in (("jewel", "The Crown Jewel", "至宝"), ("collection", "The Royal Collection", "名品"), ("armoury", "The Armoury", "武庫")):
        heading(T, out, slug, t, kj)
    for i, a in enumerate(apps):
        app_card(T, out, i, a)
    for i, a in enumerate(arms):
        arm_card(T, out, i, a, icons)
