"""Pieces only the ivory theme uses: veined marble, columns, a sunburst and falling petals."""
import math
import random

from kit import branch, n, plaque


def crack(rnd, x0, y0, x1, y1, rough):
    """A wandering line between two points."""
    pts = [(x0, y0), (x1, y1)]
    while len(pts) < 33:
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            d = rnd.gauss(0, rough) * L
            out += [((a[0] + b[0]) / 2 - (b[1] - a[1]) / L * d, (a[1] + b[1]) / 2 + (b[0] - a[0]) / L * d), b]
        pts = out
    return pts


def ribbon(rnd, pts, w):
    """Give a crack a thickness that swells and thins."""
    up, dn, ph = [], [], rnd.uniform(0, 6)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        t = i / (len(pts) - 1)
        v = w * (.25 + .75 * abs(math.sin(t * 5 + ph))) * (1 - .6 * t) / 2
        nx, ny = -(b[1] - a[1]) / L * v, (b[0] - a[0]) / L * v
        up.append((x + nx, y + ny))
        dn.append((x - nx, y - ny))
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in up + dn[::-1]) + "Z"


def marble(s, r, seed, calm, gold):
    """White marble with lilac-grey veins and veins of gold that catch the light.
    `calm` is (x, y, rx, ry): the area that stays quiet so text reads well.
    `gold` lists veins as (corner, how far along the edge, how far up or down the side)."""
    rnd = random.Random(seed)
    w, h = s.w, s.h
    p = plaque(w - 6, h - 6, r, 0, 3, 3)
    s.defs.append('<linearGradient id="mb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#f8f5fb"/><stop offset="1" stop-color="#ebe4f2"/></linearGradient>'
                  '<radialGradient id="cl"><stop offset="0" stop-color="#a698bd" stop-opacity=".34"/><stop offset="1" stop-color="#a698bd" stop-opacity="0"/></radialGradient>'
                  '<radialGradient id="cm"><stop offset="0" stop-color="#fff" stop-opacity=".92"/><stop offset=".6" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                  f'<clipPath id="pl"><path d="{p}"/></clipPath>')
    o = f'<path d="{p}" fill="url(#mb)"/><g clip-path="url(#pl)">'
    tilt = rnd.uniform(-42, -28)
    for _ in range(max(5, w * h // 26000)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        o += f'<ellipse rx="{rnd.uniform(70, 170):.0f}" ry="{rnd.uniform(16, 42):.0f}" fill="url(#cl)" transform="translate({x:.0f} {y:.0f}) rotate({tilt + rnd.uniform(-14, 14):.0f})"/>'
    span = w + h
    veins = ""
    for i in range(max(5, span // 110)):
        c = span * (i + rnd.uniform(.2, .8)) / max(5, span // 110)  # diagonals, evenly spread
        pts = crack(rnd, c + 20, -20, c - h * 1.25 - 20, h + 20, .13)
        veins += ribbon(rnd, pts, rnd.uniform(1.2, 3.2))
        for _ in range(2):
            a = rnd.choice(pts[5:26])
            ang, L = math.radians(rnd.uniform(70, 175)), rnd.uniform(40, 120)
            veins += ribbon(rnd, crack(rnd, *a, a[0] + math.cos(ang) * L, a[1] + math.sin(ang) * L, .14), rnd.uniform(.6, 1.4))
    o += f'<path d="{veins}" fill="#8f7fab" opacity=".42"/>'
    x, y, rx, ry = calm
    o += f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" fill="url(#cm)"/>'
    s.css.append("@keyframes ve{to{stroke-dashoffset:-400}}.ve{animation:ve 9s linear infinite}")
    for i, (corner, along, down) in enumerate(gold):
        right, low = "r" in corner, "b" in corner
        a = (w * (1 - along) if right else w * along, h + 8 if low else -8)
        b = (w + 8 if right else -8, h * (1 - down) if low else h * down)
        pts = crack(rnd, *a, *b, .12)
        fork = pts[14]
        d = ribbon(rnd, pts, 2.6) + ribbon(rnd, crack(rnd, *fork, fork[0] + (b[0] - a[0]) * .3, fork[1] + (b[1] - a[1]) * .05, .14), 1.4)
        o += f'<path d="{d}" fill="url(#auD)" stroke="#b5852a" stroke-width=".5"/>'
        line = "M" + "L".join(f"{n(u)} {n(v)}" for u, v in pts)
        o += f'<path class="ve mo" pathLength="200" d="{line}" fill="none" stroke="#fff8dc" stroke-width="2" stroke-dasharray="16 384" style="animation-delay:-{i * 3.4:.1f}s"/>'
    s.add(o + "</g>")


def sunburst(cx, cy, r0, r1, rays=32):
    """Gold sun behind the seal: straight and flame-shaped rays by turns."""
    o = f'<g transform="translate({n(cx)} {n(cy)})"><g class="sb">'
    for i in range(rays):
        a = 360 * i / rays
        if i % 2:
            L = r1 * .84
            d = f"M{r0} -4.2C{r0 + 9} -7 {L - 14} 5 {L} 0C{L - 14} 8 {r0 + 9} -1 {r0} 4.2Z"
            o += f'<path d="{d}" fill="url(#au)" stroke="#8a5f14" stroke-width=".5" transform="rotate({n(a)})"/>'
        else:
            o += (f'<g transform="rotate({n(a)})"><path d="M{r0} -4.6L{r1} 0L{r0} 0Z" fill="#f3cf74"/><path d="M{r0} 4.6L{r1} 0L{r0} 0Z" fill="#b17d2a"/></g>')
    return o + "</g></g>"


def column(s, cx, top, bottom, w):
    """Ionic column: fluted marble shaft, gold capital and base."""
    if 'id="co"' not in "".join(s.defs):
        s.defs.append('<linearGradient id="co"><stop offset="0" stop-color="#a796bf"/><stop offset=".2" stop-color="#efe9f5"/><stop offset=".42" stop-color="#fff"/><stop offset=".75" stop-color="#d9cfe5"/><stop offset="1" stop-color="#8c7ba6"/></linearGradient>'
                      '<linearGradient id="cf"><stop offset="0" stop-color="#6d5a8a" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity=".7"/></linearGradient>'
                      '<linearGradient id="cs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b1645" stop-opacity=".4"/><stop offset="1" stop-color="#2b1645" stop-opacity="0"/></linearGradient>')
    h, y0, y1 = w / 2, top + 30, bottom - 24
    o = f'<g transform="translate({n(cx)} 0)">'
    o += f'<path d="M{n(-h * .86)} {y0}L{n(-h)} {y1}H{n(h)}L{n(h * .86)} {y0}Z" fill="url(#co)"/>'
    for i in range(-2, 3):
        x = i * h * .36
        fw = h * (.2 - abs(i) * .03)
        o += f'<rect x="{n(x - fw / 2)}" y="{y0 + 8}" width="{n(fw)}" height="{y1 - y0 - 16}" rx="{n(fw / 2)}" fill="url(#cf)"/>'
    o += f'<rect x="{n(-h * .87)}" y="{y0}" width="{n(h * 1.74)}" height="26" fill="url(#cs)"/>'
    # capital
    e = 'fill="url(#auD)" stroke="#7d5518" stroke-width=".7"'
    o += f'<rect x="{n(-h - 9)}" y="{top}" width="{n(w + 18)}" height="7" {e}/><rect x="{n(-h - 5)}" y="{top + 7}" width="{n(w + 10)}" height="13" {e}/>'
    for m in (1, -1):
        o += f'<g transform="scale({m} 1)"><circle cx="{n(h + 2)}" cy="{top + 18}" r="11" {e}/>'
        o += f'<path d="{branch(h + 1, top + 9.5, 0, 46, .1, .42, 2, 1)}" fill="#7d5518"/></g>'
    o += f'<path d="M{n(-h * .8)} {top + 22}Q0 {top + 31} {n(h * .8)} {top + 22}V{top + 28}Q0 {top + 37} {n(-h * .8)} {top + 28}Z" {e}/>'
    # base
    o += (f'<rect x="{n(-h - 3)}" y="{y1}" width="{n(w + 6)}" height="7" rx="3.5" {e}/><rect x="{n(-h + 1)}" y="{y1 + 7}" width="{n(w - 2)}" height="4" fill="#7d5518"/>'
          f'<rect x="{n(-h - 6)}" y="{y1 + 11}" width="{n(w + 12)}" height="13" rx="1.5" {e}/></g>')
    s.add(o)


def petals(s, count, seed, zones, colours):
    """Petals drifting down."""
    rnd = random.Random(seed)
    s.css.append(f"@keyframes pe{{0%{{transform:translate(0,-12px) rotate(0);opacity:0}}10%{{opacity:.9}}50%{{transform:translate(16px,{s.h // 2}px) rotate(200deg)}}"
                 f"88%{{opacity:.8}}100%{{transform:translate(-4px,{s.h}px) rotate(400deg);opacity:0}}}}.pe{{animation:pe 14s linear infinite}}")
    o = '<g class="mo" clip-path="url(#pl)">'
    for _ in range(count):
        dur, z = rnd.uniform(11, 21), rnd.uniform(.6, 1.15)
        o += (f'<g transform="translate({s.w * rnd.uniform(*rnd.choice(zones)):.0f} 0) scale({z:.2f} 1)"><path class="pe" d="M0-5.5C5-3 4.5 3.5 0 5.5C-4.5 3.5-5-3 0-5.5Z" '
              f'fill="{rnd.choice(colours)}" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/></g>')
    s.add(o + "</g>")
