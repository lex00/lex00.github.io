#!/usr/bin/env python3
"""Draw the tables of keep-your-apply-role-out-of-ci as images for a LinkedIn post.

    python3 scripts/gen_apply_path_tables.py

LinkedIn takes no tables, so each one is a light image at 2x: table-refusals-light.png
and table-start-up-light.png in ~/Documents/blogs/keep-your-apply-role-out-of-ci/.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

BLOG = Path.home() / "Documents/blogs/keep-your-apply-role-out-of-ci"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = 'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif"'
BG, HEAD, RULE, TEXT, MUTED, GREEN, RED = "#ffffff", "#f6f8fa", "#d0d7de", "#1f2328", "#57606a", "#1a7f37", "#cf222e"
W, PAD, ROW, SPLIT = 1200, 60, 76, 700

TABLES = {
    "table-refusals-light": dict(
        title="An unapproved plan is refused",
        head=("Case", "Result"),
        rows=[("Approved plan, unchanged", "applies", GREEN),
              ("Decision or approval missing from the record", "refused, exit 3", RED),
              ("Plan that moved after its approval", "refused, exit 4", RED)],
        note=""),
    "table-start-up-light": dict(
        title="Start-up time",
        head=("Machine", "Seconds to the first step"),
        rows=[("Fly Machine from a pool", "18", TEXT),
              ("New Fly Machine", "22", TEXT),
              ("CodeBuild build", "45 to 71", TEXT)],
        note="The Fly rows are medians of five and six runs on a Machine with 1 CPU and 2 GB."),
}


def text(x, y, s, size, fill, weight=400) -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'


def render(t: dict) -> tuple[str, int]:
    top = 150
    h = top + ROW * (len(t["rows"]) + 1) + (90 if t["note"] else 50)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" {FONT}>',
         f'<rect width="{W}" height="{h}" fill="{BG}"/>',
         text(PAD, 96, t["title"], 44, TEXT, 800),
         f'<rect x="{PAD}" y="{top}" width="{W - 2 * PAD}" height="{ROW * (len(t["rows"]) + 1)}" rx="12" '
         f'fill="{BG}" stroke="{RULE}" stroke-width="2"/>',
         f'<path d="M{PAD + 1} {top + ROW} V{top + 13} a12 12 0 0 1 12 -12 H{W - PAD - 13} a12 12 0 0 1 12 12 '
         f'V{top + ROW} z" fill="{HEAD}"/>',
         text(PAD + 28, top + 48, t["head"][0], 24, MUTED, 700),
         text(SPLIT, top + 48, t["head"][1], 24, MUTED, 700)]
    for i, (left, right, color) in enumerate(t["rows"]):
        y = top + ROW * (i + 1)
        p.append(f'<path d="M{PAD} {y} H{W - PAD}" stroke="{RULE}" stroke-width="2"/>')
        p.append(text(PAD + 28, y + 48, left, 26, TEXT))
        p.append(text(SPLIT, y + 48, right, 26, color, 700))
    if t["note"]:
        p.append(text(PAD, h - 40, t["note"], 20, MUTED))
    p.append("</svg>")
    return "".join(p), h


def main() -> None:
    BLOG.mkdir(parents=True, exist_ok=True)
    for name, t in TABLES.items():
        svg, h = render(t)
        src = BLOG / f"{name}.svg"
        src.write_text(svg)
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={W},{h}",
                        f"--screenshot={BLOG / (name + '.png')}", f"file://{src}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(BLOG / f"{name}.png")


if __name__ == "__main__":
    main()
