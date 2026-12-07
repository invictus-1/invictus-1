"""Drawing kit for the profile art: outlined text, gold, frames, filigree, rosettes."""
import math
import os
import random
import re

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = {
    "roman": "C:/Windows/Fonts/pala.ttf",
    "bold": "C:/Windows/Fonts/palab.ttf",
    "italic": "C:/Windows/Fonts/palai.ttf",
    "kanji": "C:/Windows/Fonts/NotoSerifJP-VF.ttf",
    "brush": "衡山毛筆フォント行書.ttf",  # Kouzan brush font, installed by hand
}
FONT_DIRS = ("C:/Windows/Fonts", os.path.expandvars("$LOCALAPPDATA/Microsoft/Windows/Fonts"))

GOLD, GOLD_LT, GOLD_DK = "#d4a546", "#ffe9a8", "#7d5518"


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Font:
    cache = {}

    def __init__(self, key):
        f = TTFont(next(p for p in (os.path.join(d, FONTS[key]) for d in FONT_DIRS) if os.path.exists(p)))
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": 700})
        self.f, self.upm = f, f["head"].unitsPerEm
        self.cmap, self.gs, self.hmtx = f.getBestCmap(), f.getGlyphSet(), f["hmtx"]
        self.kern = {}
        if "kern" in f:
            for t in f["kern"].kernTables:
                self.kern.update(getattr(t, "kernTable", {}))

    @classmethod
    def get(cls, key):
        if key not in cls.cache:
            cls.cache[key] = cls(key)
        return cls.cache[key]

    def layout(self, text, size, track=0):
        """[(glyph, x)], width"""
        s, x, out, prev = size / self.upm, 0, [], None
        for ch in text:
            g = self.cmap[ord(ch)]
            if prev:
                x += self.kern.get((prev, g), 0) * s
            out.append((g, x))
            x += self.hmtx[g][0] * s + track
            prev = g
        return out, x - track


def width(text, size, font="roman", track=0):
    return Font.get(font).layout(text, size, track)[1]


def wrap(text, size, maxw, font="roman"):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and width(t, size, font) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


BASE_DEFS = """
<linearGradient id="au" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset=".28" stop-color="#e6bd5f"/><stop offset=".5" stop-color="#b07c29"/><stop offset=".56" stop-color="#f7d988"/><stop offset="1" stop-color="#a87427"/></linearGradient>
<linearGradient id="auD" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe3a0"/><stop offset=".25" stop-color="#b17d2a"/><stop offset=".5" stop-color="#ffefb9"/><stop offset=".75" stop-color="#96681f"/><stop offset="1" stop-color="#eac76e"/></linearGradient>
<radialGradient id="seal" cx=".38" cy=".3" r=".85"><stop offset="0" stop-color="@s0"/><stop offset=".5" stop-color="@s1"/><stop offset="1" stop-color="@s2"/></radialGradient>
<radialGradient id="ruby" cx=".35" cy=".28" r=".8"><stop offset="0" stop-color="@g0"/><stop offset=".3" stop-color="@g1"/><stop offset="1" stop-color="@g2"/></radialGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe6" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
"""

TWINKLE = (
    "@keyframes tw{0%,80%,100%{opacity:1}90%{opacity:.4}}.tw{animation:tw 4s infinite}"
    + "".join(f".t{i}{{animation-delay:{i * .5}s}}" for i in range(5))
    + "@keyframes gl{0%,70%,100%{opacity:.4}85%{opacity:1}}.gl{animation:gl 3.5s infinite}"
)


class Svg:
    def __init__(self, w, h, label, theme, surface="dark"):
        self.w, self.h, self.label = w, h, label
        self.c, self.marble = theme[surface], surface == "marble"
        base = BASE_DEFS
        for i in range(3):
            base = base.replace(f"@s{i}", theme["seal"][i]).replace(f"@g{i}", theme["gem"][i])
        if self.marble:  # purple lettering for pale backgrounds
            base += ('<linearGradient id="ti" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f3bd8"/>'
                     '<stop offset=".5" stop-color="#5a169f"/><stop offset="1" stop-color="#3f0c7a"/></linearGradient>')
        self.defs, self.css, self.body, self.glyphs = [base], [TWINKLE, f".gl{{fill:{theme['facet']}}}"], [], {}

    def add(self, *s):
        self.body.extend(s)

    def text(self, x, y, s, size, font="roman", fill="#fff", anchor="start", track=0):
        """Body text: shared glyph outlines. Returns markup."""
        f = Font.get(font)
        pos, w = f.layout(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k = size / f.upm
        uses = []
        for g, gx in pos:
            key = (font, g)
            if key not in self.glyphs:
                pen = SVGPathPen(f.gs, ntos=lambda v: str(round(v)))
                f.gs[g].draw(pen)
                d = pen.getCommands()
                self.glyphs[key] = f"g{len(self.glyphs)}" if d else None
                if d:
                    self.defs.append(f'<path id="{self.glyphs[key]}" d="{d}"/>')
            if self.glyphs[key]:
                uses.append(f'<use href="#{self.glyphs[key]}" x="{round(gx / k)}"/>')
        return (f'<g transform="translate({n(x)} {n(y)}) scale({k:.5f} {-k:.5f})" fill="{fill}">'
                f'{"".join(uses)}</g>')

    def outline(self, x, y, s, size, font="bold", anchor="middle", track=0):
        """Display text as one path, so a gradient runs across the whole word. Returns path data."""
        f = Font.get(font)
        pos, w = f.layout(s, size, track)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        k, pen = size / f.upm, SVGPathPen(f.gs, ntos=n)
        for g, gx in pos:
            f.gs[g].draw(TransformPen(pen, Transform(k, 0, 0, -k, x + gx, y)))
        return pen.getCommands()

    def save(self, path):
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}.mo{display:none}}"
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
               f'height="{self.h}" role="img" aria-label="{self.label}"><title>{self.label}</title>'
               f'<style>{css}</style><defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(svg)
        return len(svg)


def plaque(w, h, r, d=0, ox=0, oy=0):
    """Rectangle with scooped corners, inset by d."""
    R = r + d
    e = math.sqrt(max(R * R - d * d, 0))
    x0, y0, x1, y1 = ox, oy, ox + w, oy + h
    a = f"A{n(R)} {n(R)} 0 0 0 "
    return (f"M{n(x0 + e)} {n(y0 + d)}H{n(x1 - e)}{a}{n(x1 - d)} {n(y0 + e)}V{n(y1 - e)}{a}{n(x1 - e)} {n(y1 - d)}"
            f"H{n(x0 + e)}{a}{n(x0 + d)} {n(y1 - e)}V{n(y0 + e)}{a}{n(x0 + e)} {n(y0 + d)}Z")


def frame(s, r=16, dur=9, delay=0, m=3):
    """Double gold border with a glint of light travelling round it."""
    w, h = s.w - 2 * m, s.h - 2 * m
    p = plaque(w, h, r, 0, m, m)
    s.css.append(f"@keyframes run{{to{{stroke-dashoffset:-1000}}}}.run{{animation:run {dur}s linear {n(-delay)}s infinite}}")
    s.add(f'<path d="{p}" fill="none" stroke="url(#auD)" stroke-width="2.4"/>',
          f'<path d="{plaque(w, h, r, 6, m, m)}" fill="none" stroke="{s.c["line"]}" stroke-opacity=".5" stroke-width=".8"/>',
          '<g class="mo" fill="none">'
          + "".join(f'<path class="run" pathLength="1000" d="{p}" stroke="{c}" stroke-opacity="{o}" stroke-width="{sw}" '
                    f'stroke-dasharray="0 {60 - ln // 2} {ln} {940 - ln // 2}"/>'
                    for c, o, sw, ln in (("#ffd97a", .16, 6, 110), ("#ffd97a", .3, 3.6, 80), ("#fff0c0", .6, 2, 54), ("#fffdf2", 1, 1.6, 26)))
          + "</g>")


def rosette(R, k, amp, steps=420):
    """Engraved banknote-style rosette, centred on 0,0."""
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        rr = R * (1 - amp + amp * math.cos(k * t))
        pts.append(f"{rr * math.cos(t):.1f} {rr * math.sin(t):.1f}")
    return "M" + "L".join(pts) + "Z"


def leaf(x, y, a, L, w):
    c, s = math.cos(a), math.sin(a)

    def p(u, v):
        return f"{n(x + u * c - v * s)} {n(y + u * s + v * c)}"
    return f"M{p(0, 0)}Q{p(L * .45, -w * 1.5)} {p(L, 0)}Q{p(L * .45, w * 1.5)} {p(0, 0)}Z"


def branch(x, y, a, L, k0, k1, w0, side=1, forks=(), sub=()):
    """One filigree scroll: it coils tighter along its length while it tapers. Returns path data."""
    N = max(26, int(L / 1.6))
    ds, pts, th, px, py = L / N, [], a, x, y
    for i in range(N + 1):
        t = i / N
        pts.append((px, py, th, w0 * (1 - t) ** .8 + .45))
        th += side * (k0 + (k1 - k0) * t ** 2.4) * ds
        px += math.cos(th) * ds
        py += math.sin(th) * ds
    left = [(q[0] - math.sin(q[2]) * q[3] / 2, q[1] + math.cos(q[2]) * q[3] / 2) for q in pts]
    right = [(q[0] + math.sin(q[2]) * q[3] / 2, q[1] - math.cos(q[2]) * q[3] / 2) for q in pts]
    out = "M" + "L".join(f"{n(u)} {n(v)}" for u, v in left + right[::-1]) + "Z"
    ex, ey = pts[-1][:2]
    b = max(.9, w0 * .55)
    out += f"M{n(ex - b)} {n(ey)}a{n(b)} {n(b)} 0 1 0 {n(2 * b)} 0a{n(b)} {n(b)} 0 1 0 {n(-2 * b)} 0Z"
    for at, scale, turn in forks:
        fx, fy, fa, fw = pts[int(at * N)]
        out += branch(fx, fy, fa - side * turn, L * scale, k0 / scale, k1 / scale * .9, fw * .85, -side, sub)
        out += leaf(fx, fy, fa - side * (turn + .75), L * .085, L * .03)
    return out


def corner(size):
    """Corner flourish for the top-left, mirrored about the diagonal."""
    d = ""
    for sgn in (1, -1):
        a = math.pi / 4 - sgn * math.pi / 4 * .8
        d += branch(4, 4, a, size, .27 / size, 27 / size, size * .03, sgn, forks=[(.26, .62, .42), (.52, .36, .5)])
    return d + leaf(3, 3, math.pi / 4, size * .3, size * .05)


def corners(s, size, edge=14, opacity=1):
    """A flourish in each corner, kept at least `edge` inside the picture."""
    d = corner(size)
    low = min(float(v) for pair in re.findall(r"[ML](-?[\d.]+) (-?[\d.]+)", d) for v in pair)
    inset = round(edge - low, 1)
    s.defs.append(f'<path id="cn" d="{d}"/>')
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        tx, ty = (inset if sx > 0 else s.w - inset), (inset if sy > 0 else s.h - inset)
        s.add(f'<use href="#cn" transform="translate({tx} {ty}) scale({sx} {sy})" fill="url(#auD)" opacity="{opacity}"/>')


def gem(x, y, r):
    """Faceted ruby lozenge in a gold setting."""
    q = r * .5
    return (f'<g transform="translate({n(x)} {n(y)})"><path d="M0 {n(-r - 2)}L{n(r + 2)} 0L0 {n(r + 2)}L{n(-r - 2)} 0Z" fill="url(#auD)"/>'
            f'<path d="M0 {n(-r)}L{n(r)} 0L0 {n(r)}L{n(-r)} 0Z" fill="url(#ruby)"/>'
            f'<path class="gl" d="M0 {n(-r)}L{n(-q)} {n(-q * .1)}L0 {n(-q * .5)}L{n(q)} {n(-q * .1)}Z" opacity=".5"/></g>')


def crown(cx, cy, w):
    """Five-point crown; cy is the bottom of the band."""
    tips = [(-60, -50), (-32, -64), (0, -78), (32, -64), (60, -50)]
    val = [(-41, -27), (-15, -29), (15, -29), (41, -27)]
    d = "M-46 -8L-60 -50"
    for i, (vx, vy) in enumerate(val):
        (ax, _), (bx, by) = tips[i], tips[i + 1]
        d += f"Q{ax * .9 + vx * .1:.1f} {vy - 3} {vx} {vy}Q{bx * .9 + vx * .1:.1f} {vy - 3} {bx} {by}"
    d += "L46 -8Q0 2 -46 -8Z"
    o = f'<g transform="translate({n(cx)} {n(cy)}) scale({w / 120:.3f})">'
    o += '<path d="M-44 -14C-40 -50 -14 -52 0 -44C14 -52 40 -50 44 -14Q0 -4 -44 -14Z" fill="url(#seal)"/>'
    o += f'<path d="{d}" fill="url(#au)" stroke="#5a3b0f" stroke-width=".8"/>'
    o += '<path d="M-47 -10Q0 1 47 -10L46 5Q0 16 -46 5Z" fill="url(#auD)" stroke="#5a3b0f" stroke-width=".8"/>'
    for x, y in tips:
        o += f'<circle cx="{x}" cy="{y - 3}" r="{5.6 if x == 0 else 4.4}" fill="url(#auD)" stroke="#5a3b0f" stroke-width=".7"/>'
    for i, x in enumerate((-32, -16, 0, 16, 32)):
        big = x % 32 == 0
        o += (f'<ellipse class="tw t{i}" cx="{x}" cy="{n(3.2 - x * x * .0045)}" rx="{5 if big else 3}" ry="{3.6 if big else 3}" '
              f'fill="{"url(#ruby)" if big else "#fff3cf"}" stroke="#5a3b0f" stroke-width=".6"/>')
    return o + "</g>"


def laurel(cx, cy, R, leaves=11, a0=100, a1=222):
    """Two laurel branches rising from the bottom."""
    o = ""
    for m in (1, -1):
        g, arc = "", []
        for i in range(leaves + 1):
            t = i / leaves
            a = math.radians(a0 + (a1 - a0) * t)
            x, y = R * math.cos(a), R * math.sin(a)
            arc.append(f"{n(x)} {n(y)}")
            tan = a + math.pi / 2
            L = R * (.36 - .10 * t)
            if i == leaves:
                g += f'<path d="{leaf(x, y, tan, L, L * .26)}" fill="url(#auD)"/>'
                break
            g += f'<path d="{leaf(x, y, tan - .55, L, L * .26)}" fill="url(#auD)"/>'
            g += f'<path d="{leaf(x, y, tan + .6, L * .86, L * .24)}" fill="url(#au)"/>'
            if i % 3 == 1:
                g += f'<circle cx="{n(R * math.cos(a + .06))}" cy="{n(R * math.sin(a + .06))}" r="{n(R * .028)}" fill="url(#ruby)"/>'
        o += (f'<g transform="translate({n(cx)} {n(cy)}) scale({m} 1)"><path d="M{"L".join(arc)}" fill="none" '
              f'stroke="{GOLD_DK}" stroke-width="1.6"/>{g}</g>')
    return o


def embers(s, count, seed, zones, colours):
    """Gold dust drifting upwards. `zones` are the columns it may use, so it keeps clear of text."""
    rnd = random.Random(seed)
    s.css.append(f"@keyframes em{{0%{{transform:translate(0,0);opacity:0}}12%{{opacity:.95}}70%{{opacity:.6}}"
                 f"100%{{transform:translate(18px,{-s.h}px);opacity:0}}}}.em{{animation:em 12s linear infinite}}")
    o = '<g class="mo" clip-path="url(#pl)">'
    for _ in range(count):
        dur = rnd.uniform(9, 19)
        o += (f'<circle class="em" cx="{s.w * rnd.uniform(*rnd.choice(zones)):.0f}" cy="{s.h * rnd.uniform(.75, 1.02):.0f}" r="{rnd.uniform(.6, 1.9):.1f}" '
              f'fill="{rnd.choice(colours)}" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/>')
    s.add(o + "</g>")


def sheen(s, d, id_, x0, x1, y, h, dur=7, delay=0, band=90):
    """A highlight sweeping across the shape d."""
    s.defs.append(f'<clipPath id="{id_}"><path d="{d}"/></clipPath>')
    s.css.append(f"@keyframes k{id_}{{0%{{transform:translateX(0)}}38%,100%{{transform:translateX({n(x1 - x0 + 2 * band)}px)}}}}"
                 f".{id_}{{animation:k{id_} {dur}s ease-in-out {delay}s infinite}}")
    s.add(f'<g class="mo" clip-path="url(#{id_})"><rect class="{id_}" x="{n(x0 - band)}" y="{n(y)}" width="{band}" height="{n(h)}" fill="url(#sh)"/></g>')
