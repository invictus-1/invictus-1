"""Stone and petals for the ivory theme: white marble mended with gold (kintsugi), and falling blossom."""
import math
import random

from kit import n, plaque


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
