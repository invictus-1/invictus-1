"""Points the README at a theme's pictures.

python tools/switch.py other     swap now
python tools/switch.py crimson   show this one (or: ivory)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ("crimson", "ivory")
# what the banner and footer pictures say, for screen readers
TAGLINES = {
    "crimson": "Invictus. Fit for a king. Free for everyone.",
    "ivory": "Invictus. 為せば成る、為さねば成らぬ、何事も。上杉鷹山",
}
QUOTES = {
    "crimson": "I am the captain of my soul. W. E. Henley, Invictus.",
    "ivory": "千日の稽古を鍛とし、万日の稽古を錬とす。宮本武蔵『五輪書』",
}


def main(want):
    with open(f"{ROOT}/theme.json") as f:
        state = json.load(f)
    other = THEMES[1 - THEMES.index(state["theme"])]
    theme = other if want == "other" else want
    if theme not in THEMES:
        sys.exit(f"Unknown theme: {theme}")
    with open(f"{ROOT}/README.md", encoding="utf-8") as f:
        md = f.read()
    with open(f"{ROOT}/README.md", "w", encoding="utf-8", newline="\n") as f:
        md = re.sub(rf"assets/({'|'.join(THEMES)})/", f"assets/{theme}/", md)
        for texts in (TAGLINES, QUOTES):
            for old in texts.values():
                md = md.replace(old, texts[theme])
        f.write(md)
    with open(f"{ROOT}/theme.json", "w", newline="\n") as f:
        f.write(json.dumps({"theme": theme}) + "\n")
    print(f"Now showing {theme}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "other")
