"""The app list, and Seikatsu, which installs them all: its crest and its words, shared by both themes."""
import math

from kit import n, sheen, width, wrap

APPS = [  # repo, name, kanji, meaning, description (two short lines on a card)
    ("Hizou", "HIZOU", "秘蔵", "a hidden treasure", "A private library for images and video."),
    ("Tasogare", "TASOGARE", "黄昏", "twilight", "Write alongside language models."),
    ("Doga", "DŌGA", "動画", "moving pictures", "Plays the file exactly as it was made."),
    ("Ongaku", "ONGAKU", "音楽", "music", "Gapless music and audiobooks."),
    ("Kanade", "KANADE", "奏", "to play music", "Learn piano with falling notes."),
    ("gazou", "GAZOU", "画像", "image", "Open a photo and it is simply there."),
    ("Shorui", "SHORUI", "書類", "documents", "Read and edit PDFs without the wait."),
    ("Shoko", "SHOKO", "書庫", "the archive", "A fast archiver for zip, 7z and more."),
    ("Katsudo", "KATSUDŌ", "活動", "activity", "See where your days really go."),
    ("Saihai", "SAIHAI", "采配", "taking command", "See what is slowing your PC down."),
    ("Shimatsu", "SHIMATSU", "始末", "beginning and end", "Removes programs and their leftovers."),
    ("Zakki", "ZAKKI", "雑記", "jottings", "Notes and code that save themselves."),
    ("Kura", "KURA", "蔵", "the storehouse", "One shelf for all your PC games."),
    ("Tenki", "TENKI", "天気", "weather", "A window that follows your real sky."),
    ("Honryuu", "HONRYUU", "奔流", "a rushing stream", "Torrents that only flow through a VPN."),
    ("Akari", "AKARI", "灯り", "a light in the night", "All the lights of your PC in one place."),
    ("Sekisho", "SEKISHO", "関所", "the gate on the road", "Locks your camera and microphone."),
    ("Hikyaku", "HIKYAKU", "飛脚", "flying feet", "Copies files and proves every copy."),
    ("Shukuba/tree/main/kaido", "KAIDŌ", "街道", "the highway", "Folders open at once, in place of Explorer."),  # these two share a page
    ("Shukuba/tree/main/noren", "NOREN", "暖簾", "the cloth over the door", "Your own Start menu and taskbar."),
]
SECTIONS = (  # slug, title, two kanji for its board, its cards. Four in a row: five do not fit (GitHub gives the page 830 pixels)
    ("collection", "The Royal Collection", "名品", "Hizou Tasogare Doga Ongaku Kanade gazou Shorui Katsudo Zakki Kura Tenki Honryuu".split()),
    ("utilities", "Utilities", "道具", "Saihai Shimatsu Akari Sekisho".split()),
    ("desktop", "Desktop and Files", "卓上", "kaido noren Shoko Hikyaku".split()),
)


def slug(repo):
    """The short name of an app: its repository, or its folder in a shared one."""
    return repo.split("/")[-1]


assert sorted(x for s in SECTIONS for x in s[3]) == sorted(slug(a[0]) for a in APPS), "every app belongs in exactly one section"
HUB = ("Seikatsu", "SEIKATSU", "生活", "daily life",
       "One home for the whole suite. Install, update and open every app from one window.", "RUST · JAVASCRIPT")
MOTTO = "Every app is a petal. Install it, and it blooms."
NO_PETAL = ("Hikyaku", "kaido", "noren")  # the extras and the desktop programs have no petal in Seikatsu either
PETALS = [a[2] for a in APPS if slug(a[0]) not in NO_PETAL]


def crest(s, cx, cy, R, base, lit):
    """A flower whose petals fill with gold one after another. base, lit: (fill, writing)."""
    k = len(PETALS)
    hw = R * .82 * math.sin(math.pi / k)

    def side(m, back=False):
        p = [(0, -.36 * R), (m * hw * .5, -.5 * R), (m * hw * 1.15, -.66 * R), (m * hw, -.84 * R), (m * hw * .9, -.98 * R), (m * hw * .4, -1.02 * R), (0, -.965 * R)]
        p = [f"{n(x)} {n(y)}" for x, y in (p[::-1] if back else p)]
        return f"C{' '.join(p[1:4])}C{' '.join(p[4:])}"
    s.defs.append(f'<path id="bm" d="M0 {n(-.36 * R)}{side(-1)}{side(1, True)}Z"/>')
    s.css.append("@keyframes bm{0%{opacity:0}4%,64%{opacity:1}70%,100%{opacity:0}}.bm{animation:bm 13s ease-in-out infinite both}")
    o = ""
    for i, kj in enumerate(PETALS):
        a = 2 * math.pi * i / k
        size = R * (.124 if len(kj) == 2 else .165)
        d = s.outline(R * .765 * math.sin(a), -R * .765 * math.cos(a) + size * .37, kj, size, "kanji")
        for tag, (fill, ink) in (("<g>", base), (f'<g class="bm" style="animation-delay:{.6 + i * .36:.2f}s">', lit)):
            o += f'{tag}<use href="#bm" transform="rotate({n(360 * i / k)})" fill="{fill}" stroke="url(#auD)" stroke-width="1.5"/><path d="{d}" fill="{ink}"/></g>'
    s.add(f'<g transform="translate({n(cx)} {n(cy)})">{o}</g>')


def words(s, x, y, mobile):
    _, name, _, mean, desc, tech = HUB
    c, a, name = s.c, "middle" if mobile else "start", name.title()
    s.add(s.text(x, y, "THE WHOLE SUITE", 12.5, "bold", c["label"], a, 3))
    fs, tr = (46, 1) if mobile else (50, 1.5)
    d = s.outline(x, y + 46, name, fs, "bold", a, tr)
    ww = width(name, fs, "bold", tr)
    x0 = x - ww / 2 if mobile else x
    s.add(f'<path d="{d}" fill="{c["title"]}"/>')
    sheen(s, d, "fc", x0, x0 + ww, y, 62, 8, 1, 90)
    s.add(s.text(x, y + 72, mean, 19, "italic", c["accent"], a) if mobile else s.text(x + ww + 16, y + 46, mean, 21, "italic", c["accent"]))
    yy = y + (103 if mobile else 80)
    for ln in wrap(desc, 18, 285 if mobile else 372):
        s.add(s.text(x, yy, ln, 18, "roman", c["text"], a))
        yy += 25
    yy += 7
    for ln in wrap(MOTTO, 18, 330 if mobile else 390, "italic"):
        s.add(s.text(x, yy, ln, 18, "italic", c["quote"], a))
        yy += 24
    s.add(s.text(x, yy + 10, tech, 12, "bold", c["gold"], a, 3))
