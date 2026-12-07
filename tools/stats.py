"""Counts public works, releases, downloads and stars, and redraws the stats plaque.
Runs daily in GitHub Actions. Standard library only."""
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "invictus-1")
SKIP = (".sig", ".yml", ".yaml", ".json", ".blockmap", ".sha256", ".txt")  # files updaters fetch, not real downloads


def api(path):
    page, out = 1, []
    while True:
        req = urllib.request.Request(f"https://api.github.com/{path}?per_page=100&page={page}",
                                     headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req, timeout=30) as r:
            got = json.load(r)
        out += got
        if len(got) < 100:
            return out
        page += 1


def collect():
    repos = [r for r in api(f"users/{USER}/repos") if not r["private"] and r["name"].lower() != USER.lower()]
    own = [r for r in repos if not r["fork"]]
    releases = [x for r in own for x in api(f"repos/{USER}/{r['name']}/releases") if not x["draft"]]
    return {"works": len(own), "releases": len(releases),
            "downloads": sum(a["download_count"] for x in releases for a in x["assets"] if not a["name"].lower().endswith(SKIP)),
            "stars": sum(r["stargazers_count"] for r in repos)}


def draw(stats, name, D):
    """Each digit is a reel that rolls from 0 to its value."""
    G, k, H = D["glyphs"], 46 / D["upm"], 58
    css = "@keyframes rl{from{transform:translateY(0)}}.rl{animation:rl 2.4s cubic-bezier(.2,.8,.2,1) both}"
    # glyph space is upside down, so the gradient runs bottom to top
    defs = ('<linearGradient id="nu" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff3c4"/>'
            '<stop offset=".5" stop-color="#e0b24f"/><stop offset="1" stop-color="#b07c29"/></linearGradient>')
    for c, g in G.items():
        defs += f'<path id="n{"c" if c == "," else c}" d="{g["d"]}" fill="url(#nu)" transform="scale({k:.5f} {-k:.5f})"/>'
    out, i = "", 0
    for s in D["slots"][name]:
        text = f"{stats[s['key']]:,}"
        x, y = s["x"] - sum(G[c]["w"] for c in text) * k / 2, s["y"]
        for c in text:
            w = G[c]["w"] * k
            if c == ",":
                out += f'<use href="#nc" x="{x:.1f}" y="{y}"/>'
            else:
                reel = "".join(f'<use href="#n{j}" y="{j * H}"/>' for j in range(int(c) + 1))
                defs += f'<clipPath id="r{i}"><rect x="{x - 1:.1f}" y="{y - 42}" width="{w + 2:.1f}" height="50"/></clipPath>'
                out += (f'<g clip-path="url(#r{i})"><g transform="translate({x:.1f} {y})"><g class="rl" '
                        f'style="transform:translateY({-int(c) * H}px);animation-delay:{i * .09:.2f}s">{reel}</g></g></g>')
                i += 1
            x += w
    suffix = "-mobile" if name == "mobile" else ""
    label = ", ".join(f"{v:,} {q}" for q, v in stats.items())
    for theme in ("crimson", "ivory"):
        with open(f"{ROOT}/tools/templates/{theme}-stats{suffix}.svg", encoding="utf-8") as f:
            t = f.read()
        t = t.replace("@LABEL@", label).replace("@NUMBERS@", out).replace("@DIGITS@", defs).replace("@CSS@", css)
        with open(f"{ROOT}/assets/{theme}/stats{suffix}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(t)


if __name__ == "__main__":
    stats = collect()
    if not stats["works"]:
        sys.exit("No repositories came back; keeping the old numbers.")
    with open(f"{ROOT}/tools/templates/digits.json") as f:
        D = json.load(f)
    for name in D["slots"]:
        draw(stats, name, D)
    print(stats)
