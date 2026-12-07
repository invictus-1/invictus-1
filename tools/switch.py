"""Points the README at a theme's pictures.

python tools/switch.py auto      swap if the current theme has been up for 7 days
python tools/switch.py other     swap now
python tools/switch.py crimson   show this one (or: ivory)
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ("crimson", "ivory")
DAYS = 7


def main(want):
    with open(f"{ROOT}/theme.json") as f:
        state = json.load(f)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    other = THEMES[1 - THEMES.index(state["theme"])]
    if want == "auto":
        age = (today - datetime.date.fromisoformat(state["since"])).days
        if age < DAYS:
            return print(f"{state['theme']} has been up {age} of {DAYS} days")
        want = "other"
    theme = other if want == "other" else want
    if theme not in THEMES:
        sys.exit(f"Unknown theme: {theme}")
    with open(f"{ROOT}/README.md", encoding="utf-8") as f:
        md = f.read()
    with open(f"{ROOT}/README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(re.sub(rf"assets/({'|'.join(THEMES)})/", f"assets/{theme}/", md))
    with open(f"{ROOT}/theme.json", "w", newline="\n") as f:
        f.write(json.dumps({"theme": theme, "since": today.isoformat()}) + "\n")
    print(f"Now showing {theme}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "other")
