#!/usr/bin/env python3
"""Regenerate the crew themes from crew.json.

Each crew member supplies one base color; the shimmer highlight and the two prompt
border tones are derived from it so every palette is built the same way.

    python3 tools/generate-themes.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CREW = ROOT / "crew.json"
THEMES = ROOT / "plugins" / "crew-themes" / "themes"

WHITE = (255, 255, 255)
INK = (40, 40, 44)          # near-black the border tones are mixed toward


def parse(color):
    if not (color.startswith("rgb(") and color.endswith(")")):
        sys.exit("crew.json: expected rgb(r,g,b), got %r" % color)
    parts = [int(n) for n in color[4:-1].split(",")]
    if len(parts) != 3 or not all(0 <= n <= 255 for n in parts):
        sys.exit("crew.json: bad color %r" % color)
    return tuple(parts)


def mix(a, b, k):
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def rgb(c):
    return "rgb(%d,%d,%d)" % c


def main():
    crew = json.loads(CREW.read_text())
    THEMES.mkdir(parents=True, exist_ok=True)

    seen = set()
    for member in crew:
        slug = member["slug"]
        if slug in seen:
            sys.exit("crew.json: duplicate slug %r" % slug)
        seen.add(slug)

        base = parse(member["color"])
        theme = {
            "name": member["name"],
            "base": "dark",
            "overrides": {
                # Identity only. Semantic colors (success/error/warning, diffs) are
                # left at the base theme's values so they mean the same thing in
                # every pane.
                "clawd_body": rgb(base),                     # the mascot
                "claude": rgb(base),                         # branding + welcome border
                "claudeShimmer": rgb(mix(base, WHITE, 0.28)),
                "promptBorder": rgb(mix(base, INK, 0.45)),
                "promptBorderShimmer": rgb(mix(base, INK, 0.18)),
            },
        }
        (THEMES / ("%s.json" % slug)).write_text(json.dumps(theme, indent=2) + "\n")
        print("  %-9s %s" % (member["name"], member["color"]))

    # Drop themes for crew members that no longer exist.
    for stale in THEMES.glob("*.json"):
        if stale.stem not in seen:
            stale.unlink()
            print("  removed stale theme %s" % stale.name)

    print("\nwrote %d themes to %s" % (len(crew), THEMES.relative_to(ROOT)))


if __name__ == "__main__":
    main()
