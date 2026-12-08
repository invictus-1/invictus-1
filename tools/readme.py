"""Writes README.md from the lists in build.py, showing the theme named in theme.json."""
import json

from build import APPS, ARMS, ROOT
from suite import HUB
from switch import QUOTES, TAGLINES

U = "https://github.com/invictus-1"
with open(f"{ROOT}/theme.json") as f:
    THEME = json.load(f)["theme"]


def pic(name, width, alt):
    """Wide picture, with its own layout on phones."""
    return (f'<picture><source media="(max-width: 600px)" srcset="assets/{name}-mobile.svg">'
            f'<img src="assets/{name}.svg" width="{width}" alt="{alt}"></picture>')


def head(slug, alt):
    return f'<h3 align="center"><img src="assets/head-{slug}.svg" width="420" alt="{alt}"></h3>'


apps = "\n".join(f'<a href="{U}/{r}"><img src="assets/app-{r.lower()}.svg" width="274" alt="{name.title()} ({kj}, {mean}): {d}"></a>'
                 for r, name, kj, mean, d, _ in APPS)
arms = "\n".join(f'<a href="{U}/{r}"><img src="assets/arm-{r.lower().strip("-")}.svg" width="412" alt="{name}, {sub.title()}: {d}"></a>'
                 for r, name, sub, d, _ in ARMS)

md = f"""<p align="center">{pic("hero", 846, TAGLINES[THEME])}</p>

<p align="center">{pic("stats", 834, "Public works, releases, downloads and stars, counted daily.")}</p>

{head("jewel", "The Crown Jewel")}

<p align="center"><a href="{U}/FA-Remaster">{pic("fa-remastered", 834, "FA Remastered: a new 64-bit, multithreaded engine for Supreme Commander: Forged Alliance, written from scratch. Sixteen test replays, identical to the last beat.")}</a></p>

{head("collection", "The Royal Collection")}

<p align="center"><a href="{U}/{HUB[0]}">{pic("seikatsu", 834, f"Seikatsu ({HUB[2]}, {HUB[3]}): {HUB[4]}")}</a></p>

<p align="center">
{apps}
</p>

{head("armoury", "The Armoury")}

<p align="center">
{arms}
</p>

<p align="center">{pic("footer", 834, QUOTES[THEME])}</p>
"""
with open(f"{ROOT}/README.md", "w", encoding="utf-8", newline="\n") as f:
    f.write(md.replace('"assets/', f'"assets/{THEME}/'))
