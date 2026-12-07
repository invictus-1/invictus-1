"""Draws every picture on the profile, in both themes. Run: python tools/build.py (Windows, needs fonttools).
Then run tools/stats.py to fill in the numbers."""
import json
import math
import os

from kit import (GOLD, GOLD_LT, Font, Svg, SVGPathPen, corners, crown, embers, frame, gem, laurel, n, plaque, rosette,
                 sheen, width, wrap)
from palace import column, marble, petals, sunburst
from themes import THEMES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

APPS = [  # repo, name, kanji, meaning, description, built with
    ("Hizou", "HIZOU", "秘蔵", "a hidden treasure", "A fast, private library for your videos and images.", "RUST"),
    ("Tasogare", "TASOGARE", "黄昏", "twilight", "A local-first desk for writing with language models.", "TYPESCRIPT"),
    ("Doga", "DŌGA", "動画", "moving pictures", "A video player that shows the file exactly as it was made.", "RUST · LUA"),
    ("Kanade", "KANADE", "奏", "to play music", "Learn piano with falling notes, key by key.", "TYPESCRIPT"),
    ("Katsudo", "KATSUDŌ", "活動", "activity", "See where your days go. Nobody else ever will.", "RUST"),
    ("Ongaku", "ONGAKU", "音楽", "music", "Gapless, bit-perfect music and audiobooks.", "RUST"),
    ("gazou", "GAZOU", "画像", "image", "Double-click a photo and it is simply there.", "RUST · TYPESCRIPT"),
    ("Shorui", "SHORUI", "書類", "documents", "A PDF reader and editor that opens in an instant.", "RUST"),
    ("Shoko", "SHOKO", "書庫", "the archive", "A fast, modern archiver for zip, 7z and tar.zst.", "RUST"),
]

ARMS = [  # repo, name, sub, description, icon
    ("Performance-Fish-1.6", "Performance Fish", "RIMWORLD 1.6", "The performance mod, brought to 1.6. Runs in a 280-mod pack.", "fish"),
    ("Old-Faf-mods-updated-", "FAF Mod Revival", "FORGED ALLIANCE", "Classic mods that fire, walk and launch again.", "sword"),
    ("Booru-Tagging", "Booru Suite", "IMAGE TAGGING", "Tag a whole library on your GPU, then sync it to Eagle.", "tag"),
    ("VN-Critic", "VN Critic", "VISUAL NOVELS", "Rate every part of a story, weighted your way.", "quill"),
]

T = THEMES[0]  # the theme being drawn


def out(name):
    return f"{ROOT}/assets/{T['name']}/{name}.svg"


def panel(w, h, label):
    """A main panel: lacquer in crimson, marble in ivory."""
    return Svg(w, h, label, T, T["panels"])


def lacquer(s, r=16, cx=.5, cy=.35, glow=.75):
    p = plaque(s.w - 6, s.h - 6, r, 0, 3, 3)
    a, b, c = T["bg"]
    s.defs.append(f'<radialGradient id="bg" cx="{n(cx)}" cy="{n(cy)}" r="{glow}"><stop offset="0" stop-color="{a}"/>'
                  f'<stop offset=".4" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient>'
                  f'<clipPath id="pl"><path d="{p}"/></clipPath>')
    s.add(f'<path d="{p}" fill="url(#bg)"/>')


def damask(s, opacity=.2):
    """Brocade that shows at the sides and fades toward the middle."""
    side = '<path d="M3 3C4-7 9-14 15-12C20-10 19-3 14-3C16-6 14-8 12-7C8-5 7 0 6 3ZM2 7C4 8 7 12 11 11C10 15 4 14 2 10Z"/>'
    lis = ('<path d="M0-22C7-13 6-5 2 3H-2C-6-5-7-13 0-22ZM-8 4H8V6.4H-8ZM-2 7H2L0 18Z"/>'
           f'{side}<g transform="scale(-1 1)">{side}</g>')
    s.defs.append(f'<g id="dm">{lis}</g><pattern id="dp" width="56" height="80" patternUnits="userSpaceOnUse"><g fill="{T["pattern"]}">'
                  '<use href="#dm" x="28" y="22"/><use href="#dm" x="0" y="62"/><use href="#dm" x="56" y="62"/></g></pattern>'
                  '<linearGradient id="dg"><stop offset="0" stop-color="#fff"/><stop offset=".36" stop-color="#000"/>'
                  '<stop offset=".64" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>'
                  f'<mask id="dk"><rect width="{s.w}" height="{s.h}" fill="url(#dg)"/></mask>')
    s.add(f'<g clip-path="url(#pl)"><rect width="{s.w}" height="{s.h}" fill="url(#dp)" opacity="{opacity}" mask="url(#dk)"/></g>')


def rosettes(s, cx, cy, R, k=18, opacity=.4, dur=140):
    s.css.append("@keyframes ro{to{transform:rotate(360deg)}}.ro{animation:ro %ds linear infinite}"
                 ".rr{animation:ro %ds linear infinite reverse}" % (dur, int(dur * 1.3)))
    outer = "".join(f'<path d="{rosette(R * (1 - i * .075), k, .13)}" transform="rotate({n(i * 180 / k)})"/>' for i in range(4))
    inner = rosette(R * .72, k + 5, .22)
    if s.marble:
        opacity = min(1, opacity * 1.5)
    s.add(f'<g clip-path="url(#pl)"><g transform="translate({n(cx)} {n(cy)})" fill="none" stroke="{s.c["line"]}" stroke-width=".6" opacity="{n(opacity)}">'
          f'<g class="ro">{outer}</g><g class="rr"><path d="{inner}"/><path d="{inner}" transform="rotate({n(180 / (k + 5))})"/></g></g></g>')


def drift(s, count, seed, zones):
    if s.marble:
        petals(s, round(count * .7), seed, zones, T["dust"])
    else:
        embers(s, count, seed, zones, T["dust"])


def rule(s, cx, y, half, gap=14):
    s.defs.append(f'<linearGradient id="rl"><stop offset="0" stop-color="#d4a546" stop-opacity="0"/><stop offset="1" stop-color="{s.c["rule"]}"/></linearGradient>')
    for m in (1, -1):
        s.add(f'<g transform="translate({n(cx)} {n(y)}) scale({m} 1)"><rect x="{-half}" y="-.6" width="{half - gap}" height="1.2" '
              f'fill="url(#rl)"/><circle cx="{-gap - 3}" r="1.8" fill="{s.c["dot"]}"/></g>')
    s.add(gem(cx, y, 6))


def seal(s, cx, cy, r):
    s.add(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{r}" fill="url(#auD)"/><circle cx="{n(cx)}" cy="{n(cy)}" r="{r - 3.5}" fill="url(#seal)"/>'
          f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r - 8)}" fill="none" stroke="{GOLD_LT}" stroke-opacity=".6" stroke-width=".9" '
          'stroke-dasharray="1 3.2" stroke-linecap="round"/>')


def engraved(s, d):
    s.add(f'<path d="{d}" fill="{T["carve"]}" transform="translate(0 1.5)"/><path d="{d}" fill="url(#au)"/>')


def hero(mobile):
    w, h = (420, 470) if mobile else (846, 452)
    s = panel(w, h, "Invictus. Fit for a king. Free for everyone.")
    c = s.c
    cx, cy = w / 2, 142 if mobile else 138
    pillars = s.marble and not mobile
    if s.marble:
        marble(s, 24, 5, (cx, h * .72, w * .42, h * .34),
               (("tl", .34, .42), ("tr", .3, .36)) if mobile else (("tl", .3, .52), ("br", .28, .5), ("tr", .26, .4), ("bl", .22, .34)))
    else:
        lacquer(s, 24, .5, cy / h, .62)
        damask(s, .22 if mobile else .34)
    rosettes(s, cx, cy, 205 if mobile else 250, 24, .3)
    if pillars:
        for x in (74, w - 74):
            column(s, x, 34, h - 22, 46)
    drift(s, 20 if mobile else 34, 7, ((.03, .09), (.9, .93)) if mobile else ((.03, .16), (.82, .95)))
    frame(s, 24, 11)
    if not pillars:
        corners(s, 66 if mobile else 112, 14, .95)

    # crest
    s.defs.append(f'<radialGradient id="halo"><stop offset="0" stop-color="{T["halo"]}" stop-opacity=".55"/><stop offset="1" stop-color="{T["halo"]}" stop-opacity="0"/></radialGradient>')
    s.css.append("@keyframes ha{50%{opacity:.45}}.ha{animation:ha 5s ease-in-out infinite}"
                 "@keyframes fl{50%{transform:translateY(-3px)}}.fl{animation:fl 6s ease-in-out infinite}")
    s.add(f'<circle class="ha" cx="{cx}" cy="{cy}" r="125" fill="url(#halo)"/>')
    if s.marble:
        s.css.append("@keyframes sb{to{transform:rotate(360deg)}}.sb{animation:sb 90s linear infinite}")
        s.add(sunburst(cx, cy + 14, 47, 93))
    else:
        s.add(laurel(cx, cy + 12, 76, 11, 98, 218))
    seal(s, cx, cy + 14, 50)
    engraved(s, s.outline(cx, cy + 10, "無", 35, "kanji") + s.outline(cx, cy + 45, "敗", 35, "kanji"))
    s.add(f'<g class="fl">{crown(cx, cy - 44, 84)}</g>')

    # wordmark
    size, track, by = (58, 5, 318) if mobile else (98, 15, 316)
    d = s.outline(cx, by, "INVICTUS", size, "roman", track=track)
    ww = width("INVICTUS", size, "roman", track)
    stops = "".join(f'<stop offset="{o}" stop-color="{col}"/>' for o, col in zip(("0", ".42", ".54", ".6", "1"), T["wordmark"]))
    s.defs.append(f'<linearGradient id="wm" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{by - size * .72:.0f}" y2="{by}">{stops}</linearGradient>')
    (sc, so, sy), (ec, eo, ew) = T["wordmark_shadow"], T["wordmark_edge"]
    s.add(f'<path d="{d}" fill="{sc}" opacity="{so}" transform="translate(0 {sy})"/>'
          f'<path d="{d}" fill="url(#wm)" stroke="{ec}" stroke-opacity="{eo}" stroke-width="{ew}"/>')
    sheen(s, d, "wc", cx - ww / 2, cx + ww / 2, by - size, size * 1.1, 8, .6, 120)
    rule(s, cx, by + 24, 150 if mobile else 230)
    if mobile:
        s.add(s.text(cx, by + 60, "Fit for a king.", 25, "italic", c["text"], "middle"),
              s.text(cx, by + 90, "Free for everyone.", 25, "italic", c["text"], "middle"))
        ty = by + 124
    else:
        s.add(s.text(cx, by + 61, "Fit for a king. Free for everyone.", 28, "italic", c["text"], "middle"))
        ty = by + 99

    # app names, one after another
    step, p = 2.6, 100 / len(APPS)
    s.css.append(f"@keyframes cy{{0%{{opacity:0;transform:translateY(7px)}}{p * .16:.2f}%,{p * .84:.2f}%{{opacity:1;transform:translateY(0)}}"
                 f"{p:.2f}%,100%{{opacity:0;transform:translateY(-7px)}}}}.cy{{opacity:0;animation:cy {len(APPS) * step:.1f}s infinite both}}"
                 "@media (prefers-reduced-motion:reduce){.c0{opacity:1}}")
    for i, (_, name, kj, mean, *_rest) in enumerate(APPS):
        wa, wb, wc = width(kj, 18, "kanji"), width(name, 14, "bold", 3), width(mean, 17, "italic")
        x = cx - (wa + wb + wc + 24) / 2
        s.add(f'<g class="cy c{i}" style="animation-delay:{i * step:.1f}s">' + s.text(x, ty + 1, kj, 18, "kanji", c["kanji"])
              + s.text(x + wa + 12, ty, name, 14, "bold", c["gold"] if s.marble else GOLD_LT, track=3)
              + s.text(x + wa + wb + 24, ty, mean, 17, "italic", c["muted"]) + "</g>")
    return s.save(out("hero" + ("-mobile" if mobile else "")))


def heading(slug, title):
    s = Svg(420, 62, title, T)
    lacquer(s, 12, .5, .5, .6)
    frame(s, 12, 8)
    t = title.upper()
    w = width(t, 21, "bold", 3)
    d = s.outline(210, 38.5, t, 21, "bold", track=3)
    s.add(f'<path d="{d}" fill="url(#au)"/>')
    sheen(s, d, "hc", 210 - w / 2, 210 + w / 2, 15, 32, 7, 1, 60)
    for m in (-1, 1):
        s.add(gem(210 + m * (w / 2 + 20), 31, 5))
    return s.save(out(f"head-{slug}"))


def app_card(i, app):
    repo, name, kj, mean, desc, tech = app
    s = panel(274, 372, f"{name.title()}: {desc}")
    cx, cy = 137, 114
    if s.marble:
        marble(s, 18, 20 + i, (cx, 280, 135, 100), (("tl", .4, .4), ("tr", .3, .46)) if i % 2 else (("tr", .4, .4), ("tl", .3, .46)))
    else:
        lacquer(s, 18, .5, cy / 372, .6)
    rosettes(s, cx, cy, 104, 10 + i * 2, .5, 90)
    frame(s, 18, 9, i)
    corners(s, 40, 13, .9)
    seal(s, cx, cy, 62)
    if len(kj) == 2:
        k = s.outline(cx, cy - 4, kj[0], 45, "kanji") + s.outline(cx, cy + 41, kj[1], 45, "kanji")
    else:
        k = s.outline(cx, cy + 25, kj, 70, "kanji")
    engraved(s, k)
    sheen(s, k, "kc", cx - 40, cx + 40, cy - 60, 120, 9, round(i * .55, 2), 50)
    s.add(f'<path d="{s.outline(cx, 222, name, 25, "bold", track=3)}" fill="{s.c["title"]}"/>')
    s.add(s.text(cx, 243, mean, 15.5, "italic", s.c["accent"], "middle"))
    rule(s, cx, 261, 78, 12)
    for j, line in enumerate(wrap(desc, 15.5, 206)):
        s.add(s.text(cx, 288 + j * 20, line, 15.5, "roman", s.c["text"], "middle"))
    s.add(s.text(cx, 347, tech, 10.5, "bold", s.c["gold"], "middle", 2))
    return s.save(out(f"app-{repo.lower()}"))


def radar(s, cx, cy, R):
    """A strategic-zoom map: range rings, a sweep and two armies."""
    rim, sea, land, edge = T["map"]
    s.css.append("@keyframes sw{to{transform:rotate(360deg)}}.sw{animation:sw 6s linear infinite}"
                 "@keyframes bl{0%{opacity:1}55%,100%{opacity:.4}}.bl{animation:bl 6s linear infinite}"
                 "@keyframes pg{0%{r:3px;opacity:.9}100%{r:30px;opacity:0}}.pg{animation:pg 3s ease-out infinite}")
    s.defs.append(f'<clipPath id="rc"><circle r="{R}"/></clipPath>')
    o = f'<g transform="translate({cx} {cy})"><circle r="{R + 9}" fill="url(#auD)"/><circle r="{R + 5.5}" fill="{rim}"/><circle r="{R}" fill="{sea}"/>'
    grid = "".join(f"M{v} {-R}V{R}M{-R} {v}H{R}" for v in range(-100, 101, 20))
    o += f'<g clip-path="url(#rc)"><path d="{grid}" stroke="{land}" stroke-opacity=".3" stroke-width=".6"/>'
    for q, op in ((1, .5), (.82, .3)):  # coastline
        pts = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            rr = q * R * (.72 + .13 * math.sin(3 * t + .6) + .08 * math.sin(5 * t + 2) + .04 * math.sin(9 * t))
            pts.append(f"{rr * math.cos(t):.1f} {rr * math.sin(t):.1f}")
        o += f'<path d="M{"L".join(pts)}Z" fill="{land}" fill-opacity=".1" stroke="{GOLD}" stroke-opacity="{op}" stroke-width=".9"/>'
    o += "".join(f'<circle r="{n(R * f)}" fill="none" stroke="{GOLD}" stroke-opacity=".45" stroke-width=".8"/>' for f in (.33, .66))
    wedge = ""
    for i in range(12):
        a0, a1 = math.radians(-i * 5), math.radians(-(i + 1) * 5)
        wedge += (f'<path d="M0 0L{n(R * math.cos(a0))} {n(R * math.sin(a0))}A{R} {R} 0 0 0 {n(R * math.cos(a1))} {n(R * math.sin(a1))}Z" '
                  f'fill="#ffcf6a" opacity="{.3 * (1 - i / 12):.3f}"/>')
    o += f'<g class="sw">{wedge}<path d="M0 0H{R}" stroke="#ffe9a8" stroke-width="1.4"/></g>'

    def unit(x, y, kind, col):
        d = {"d": "M0-6L6 0L0 6L-6 0Z", "t": "M0-5.5L6 4.5H-6Z", "s": "M-4.6-4.6H4.6V4.6H-4.6Z"}[kind]
        seen = (math.degrees(math.atan2(y, x)) % 360) / 60  # lights up as the sweep passes
        return f'<g class="bl" style="animation-delay:{seen - 6:.2f}s"><path transform="translate({x} {y})" d="{d}" fill="{col}" stroke="{edge}"/></g>'
    for x, y, t in ((-58, 34, "d"), (-40, 52, "d"), (-66, 8, "s"), (-30, 24, "t"), (-14, 42, "t"), (-46, -14, "d"), (-72, 54, "s")):
        o += unit(x, y, t, "#ffd873")
    for x, y, t in ((52, -40, "d"), (68, -22, "d"), (36, -58, "s"), (28, -26, "t"), (46, -6, "t"), (70, -54, "s")):
        o += unit(x, y, t, T["foe"])
    o += ('<g class="mo" fill="none" stroke-width="1.4"><circle class="pg" cx="4" cy="2" r="3" stroke="#fff1c4"/>'
          f'<circle class="pg" style="animation-delay:1.5s" cx="4" cy="2" r="3" stroke="{T["pulse"]}"/></g></g></g>')
    s.add(o)


def feature(mobile):
    w, h = (420, 610) if mobile else (834, 324)
    s = panel(w, h, "FA Remastered: a new 64-bit engine for Supreme Commander: Forged Alliance")
    c = s.c
    rx, ry, R = (210, 168, 112) if mobile else (652, 170, 112)
    if s.marble:
        marble(s, 20, 41, (210, 440, 210, 150) if mobile else (265, 165, 290, 160),
               (("tl", .36, .3), ("tr", .3, .4)) if mobile else (("br", .32, .55), ("tr", .36, .4)))
    else:
        lacquer(s, 20, rx / w, ry / h, .6)
    rosettes(s, rx, ry, 178, 20, .34, 120)
    drift(s, 14, 3, ((.03, .08), (.9, .93)) if mobile else ((.57, .95),))
    frame(s, 20, 10)
    corners(s, 54, 15, .95)
    radar(s, rx, ry, R)
    s.add(crown(rx, ry - R - 1, 58))
    x, y, a = (210, 338, "middle") if mobile else (62, 84, "start")
    s.add(s.text(x, y, "SUPREME COMMANDER", 12.5, "bold", c["label"], a, 3))
    fs, tr = (44, 1) if mobile else (50, 1.5)
    d = s.outline(x, y + 46, "FA Remastered", fs, "bold", a, tr)
    ww = width("FA Remastered", fs, "bold", tr)
    s.add(f'<path d="{d}" fill="{c["title"]}"/>')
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
    return s.save(out("fa-remastered" + ("-mobile" if mobile else "")))


ICONS = {  # @ is the engraving colour
    "fish": '<path d="M-22 1C-12-14 8-14 17 0C8 14-12 14-22 1Z" fill="url(#au)"/><path d="M14 0L27-11Q22 0 27 11Z" fill="url(#auD)"/>'
            '<path d="M-8-9Q-2 0-8 10M-1-10Q5 0-1 10M6-8Q11 0 6 8" fill="none" stroke="@" stroke-width="1.5"/><circle cx="-14" cy="-2" r="2" fill="@"/>',
    "sword": "".join(f'<g transform="rotate({a})"><path d="M0-27L3.4-20V9H-3.4V-20Z" fill="url(#auD)"/><path d="M0-24V9" stroke="@" stroke-width=".9"/>'
                     '<path d="M-10 9H10V12.5H-10Z" fill="url(#au)"/><path d="M-2 12H2V21H-2Z" fill="#b98431"/><circle cy="23" r="3.4" fill="url(#auD)"/></g>' for a in (-42, 42)),
    "tag": '<g transform="rotate(-38)"><path d="M-25 0L-13-13H22V13H-13Z" fill="url(#au)"/><circle cx="-13" r="3.6" fill="@"/>'
           '<path d="M-3-5H16M-3 0H16M-3 5H10" stroke="@" stroke-width="1.7"/></g>',
    "quill": '<g transform="rotate(38)"><path d="M0-30C13-20 12 4 2 15H-2C-12 4-11-18 0-30Z" fill="url(#auD)"/>'
             '<path d="M0-22V15" stroke="@" stroke-width="1.5"/><path d="M0-8L7-14M0 0L8-6M0-4L-7-10M0 5L-7-1" stroke="@" stroke-width="1.1"/>'
             '<path d="M-2 15H2L0 29Z" fill="#ffe9a8"/></g>',
}


def arm_card(i, arm):
    repo, name, sub, desc, icon = arm
    s = panel(412, 138, f"{name}: {desc}")
    if s.marble:
        marble(s, 14, 60 + i, (268, 69, 165, 80), (("tl", .27, .7),) if i % 2 else (("bl", .27, .7),))
    else:
        lacquer(s, 14, .17, .5, .7)
    rosettes(s, 74, 69, 66, 12 + 2 * i, .45, 80)
    frame(s, 14, 8, i * 1.7)
    seal(s, 74, 69, 44)
    s.add(f'<g transform="translate(74 69) scale(.92)">{ICONS[icon].replace("@", T["ink"])}</g>')
    s.add(s.text(138, 38, sub, 10.5, "bold", s.c["label"], track=2.4))
    s.add(f'<path d="{s.outline(138, 64, name, 24, "bold", "start", .4)}" fill="{s.c["title"]}"/>')
    for j, ln in enumerate(wrap(desc, 15.5, 246)):
        s.add(s.text(138, 88 + j * 20, ln, 15.5, "roman", s.c["text"]))
    return s.save(out(f"arm-{repo.lower().strip('-')}"))


def stats_template(mobile):
    """Everything but the numbers; tools/stats.py drops those in each day."""
    w, h = (420, 236) if mobile else (834, 132)
    s = Svg(w, h, "@LABEL@", T)
    lacquer(s, 16, .5, .5, .75)
    damask(s, .2)
    frame(s, 16, 10)
    slots = []
    for i, t in enumerate(("works", "releases", "downloads", "stars")):
        x, y = (112 + 196 * (i % 2), 70 + 102 * (i // 2)) if mobile else (112 + i * 203.3, 73)
        slots.append({"key": t, "x": round(x, 1), "y": y})
        s.add(s.text(x, y + 29, t.upper(), 12.5, "bold", s.c["accent"], "middle", 3))
        if not mobile and i:
            s.add(f'<path d="M{n(x - 101.6)} 28V52M{n(x - 101.6)} 80V104" stroke="{GOLD}" stroke-opacity=".55"/>', gem(x - 101.6, 66, 5))
    if mobile:
        s.add(f'<path d="M210 34V100M210 136V202M48 118H192M228 118H372" stroke="{GOLD}" stroke-opacity=".45"/>', gem(210, 118, 5))
    s.add("@NUMBERS@")
    s.defs.append("@DIGITS@")
    s.css.append("@CSS@")
    s.save(f"{ROOT}/tools/templates/{T['name']}-stats{'-mobile' if mobile else ''}.svg")
    return slots


def digits(slots):
    f = Font.get("kanji")  # Noto Serif JP, open licence (OFL)
    data = {"upm": f.upm, "slots": slots, "glyphs": {}}
    for ch in "0123456789,":
        pen = SVGPathPen(f.gs, ntos=lambda v: str(round(v)))
        g = f.cmap[ord(ch)]
        f.gs[g].draw(pen)
        data["glyphs"][ch] = {"d": pen.getCommands(), "w": f.hmtx[g][0]}
    with open(f"{ROOT}/tools/templates/digits.json", "w", newline="\n") as fh:
        json.dump(data, fh)


def footer(mobile):
    w = 420 if mobile else 834
    s = Svg(w, 118, "I am the captain of my soul. W. E. Henley, Invictus", T)
    lacquer(s, 16, .5, .4, .6)
    damask(s, .3)
    drift(s, 14, 11, ((.03, .08), (.9, .93)) if mobile else ((.03, .22), (.76, .95)))
    frame(s, 16, 10)
    s.add(s.text(w / 2, 53, "“I am the captain of my soul.”", 25 if mobile else 29, "italic", s.c["quote"], "middle"))
    rule(s, w / 2, 73, 150)
    s.add(s.text(w / 2, 98, "W. E. HENLEY · INVICTUS", 11.5, "bold", s.c["accent"], "middle", 3))
    return s.save(out("footer" + ("-mobile" if mobile else "")))


if __name__ == "__main__":
    os.makedirs(f"{ROOT}/tools/templates", exist_ok=True)
    for T in THEMES:
        os.makedirs(f"{ROOT}/assets/{T['name']}", exist_ok=True)
        total, slots = 0, {}
        for m in (False, True):
            total += hero(m) + feature(m) + footer(m)
            slots["mobile" if m else "desktop"] = stats_template(m)
        for slug, t in (("jewel", "The Crown Jewel"), ("collection", "The Royal Collection"), ("armoury", "The Armoury")):
            total += heading(slug, t)
        total += sum(app_card(i, a) for i, a in enumerate(APPS)) + sum(arm_card(i, a) for i, a in enumerate(ARMS))
        print(T["name"], f"{total // 1024}K")
    digits(slots)
