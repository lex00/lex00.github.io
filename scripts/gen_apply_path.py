#!/usr/bin/env python3
"""Draw the diagram for keep-your-apply-role-out-of-ci.

    python3 scripts/gen_apply_path.py

The path of a plan and an apply: terragucci and plywood in the CI's jobs,
chant between, and a Fly Machine or a CodeBuild build that applies. Writes
static/img/apply-role-path.svg with the three product icons embedded.
"""

from __future__ import annotations

import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "static/img"
OUT = IMG / "apply-role-path.svg"

BG, PANEL, RULE = "#0d1117", "#161b22", "#30363d"
TEXT, MUTED, GREEN, ORANGE = "#e6edf3", "#8b949e", "#3fb950", "#f0883e"
W, H = 1000, 530


def inner(svg: str) -> tuple[str, str]:
    """The viewBox and the body of an icon, without its own style block."""
    box = re.search(r'viewBox="([^"]+)"', svg).group(1)
    body = svg[svg.index(">", svg.index("<svg")) + 1 : svg.rindex("</svg>")]
    return box, re.sub(r"<style>.*?</style>", "", body, flags=re.S)


def icon_svg(name: str, x: float, y: float, size: float, fill: str | None = None) -> str:
    box, body = inner((IMG / name).read_text())
    if fill:
        body = f'<g fill="{fill}">{body.replace("<g>", "<g>", 1)}</g>'
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{box}" '
            f'shape-rendering="crispEdges">{body}</svg>')


def icon_png(name: str, x: float, y: float, size: float) -> str:
    data = base64.b64encode((IMG / name).read_bytes()).decode()
    return (f'<image x="{x}" y="{y}" width="{size}" height="{size}" '
            f'style="image-rendering:pixelated" href="data:image/png;base64,{data}"/>')


def text(x, y, s, size=14, fill=TEXT, weight=400, anchor="start", spacing=0) -> str:
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{s}</text>')


def box(x, y, w, h, stroke=RULE, fill=PANEL, dash=False) -> str:
    d = ' stroke-dasharray="6 5"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2"{d}/>')


def arrow(d: str, color: str, marker: str) -> str:
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#{marker})"/>'


def step(y, n, title, sub, color) -> str:
    return (box(45, y, 290, 56) + text(64, y + 36, n, 24, color, 700)
            + text(98, y + 25, title, 16, TEXT, 700) + text(98, y + 45, sub, 13, MUTED))


def machine(y, name, where) -> str:
    rows = ["Reads the recorded approval", "Plans again and compares", "Takes the apply role", "Applies"]
    out = box(665, y, 290, 160, GREEN, "#0f1a13") + text(685, y + 30, name, 17, TEXT, 700)
    out += text(935, y + 30, where, 12, MUTED, 400, "end")
    for i, row in enumerate(rows):
        out += text(685, y + 60 + i * 24, str(i + 4), 14, GREEN, 700) + text(706, y + 60 + i * 24, row, 14, TEXT)
    return out


def main() -> None:
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
         f'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif" role="img" '
         f'aria-label="The path of a plan and an apply. terragucci and plywood plan and settle the gate '
         f'in the CI\'s jobs. chant hands a Fly Machine or a CodeBuild build its script and the recorded '
         f'decision. The machine reads the approval, plans again, takes the apply role and applies.">',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         '<defs>']
    for mid, color in (("m", MUTED), ("g", GREEN)):
        p.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                 f'orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker>')
    p.append('</defs>')

    # The CI's jobs.
    p.append(box(30, 60, 320, 395, RULE, BG, dash=True))
    p.append(text(45, 46, "YOUR CI", 13, MUTED, 700, spacing=1.5))
    p.append(text(335, 46, "GitHub, GitLab or Forgejo", 12, MUTED, 400, "end"))
    for x, name, tool, icon in ((45, "terragucci", "Terraform · OpenTofu", icon_svg("terragucci-icon.svg", 97, 82, 36)),
                                (195, "plywood", "Pulumi", icon_png("plywood-icon.png", 247, 82, 36))):
        p.append(box(x, 75, 140, 100))
        p.append(icon)
        p.append(text(x + 70, 140, name, 15, TEXT, 700, "middle"))
        p.append(text(x + 70, 160, tool, 12, MUTED, 400, "middle"))
    p.append(arrow("M190 177 V208", MUTED, "m"))
    p.append(step(214, "1", "Plan", "the job holds a plan role", MUTED))
    p.append(arrow("M190 272 V288", MUTED, "m"))
    p.append(step(294, "2", "Gate", "the approval is recorded in git", MUTED))
    p.append(arrow("M190 352 V368", GREEN, "g"))
    p.append(step(374, "3", "Start a machine", "start credential, no cloud role", GREEN))

    # chant, between.
    p.append(box(385, 180, 230, 180))
    p.append(icon_svg("chant-icon.svg", 472, 192, 56, "#f4f5f8"))
    p.append(text(500, 272, "chant", 20, TEXT, 700, "middle"))
    p.append(text(500, 298, "hands the machine its script", 13, MUTED, 400, "middle"))
    p.append(text(500, 316, "and the recorded decision", 13, MUTED, 400, "middle"))
    p.append(text(500, 342, "terragucci and plywood run on it", 12, MUTED, 400, "middle"))
    p.append(arrow("M335 402 H360 V270 H379", GREEN, "g"))
    p.append(arrow("M615 245 H632 V180 H659", GREEN, "g"))
    p.append(arrow("M615 295 H632 V360 H659", GREEN, "g"))

    # The machines.
    p.append(box(650, 60, 320, 395, RULE, BG, dash=True))
    p.append(text(665, 46, "YOUR ACCOUNT", 13, MUTED, 700, spacing=1.5))
    p.append(text(955, 46, "one machine for each apply", 12, MUTED, 400, "end"))
    p.append(machine(80, "Fly Machine", "Fly"))
    p.append(machine(270, "CodeBuild build", "AWS"))

    # Legend.
    p.append(f'<path d="M45 492 H85" stroke="{MUTED}" stroke-width="2.5"/>' + text(95, 497, "plan", 13, MUTED))
    p.append(f'<path d="M150 492 H190" stroke="{GREEN}" stroke-width="2.5"/>' + text(200, 497, "apply", 13, MUTED))
    p.append(text(955, 497, "The apply role exists on the right alone.", 14, TEXT, 600, "end"))
    p.append("</svg>")
    OUT.write_text("".join(p))
    print(OUT)


LITE_THEMES = {
    "dark": dict(bg=BG, panel=PANEL, rule=RULE, text=TEXT, muted=MUTED, green=GREEN, machine="#0f1a13", ink="#f4f5f8", on="dark"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", rule="#d0d7de", text="#1f2328", muted="#57606a",
                  green="#1a7f37", machine="#f0fff4", ink="#0d0f14", on="light"),
}
LITE_W, LITE_H = 1000, 362
TITLE = "Keep your apply role out of CI"
ALT = ("terragucci and plywood plan, settle the gate and start a machine from the CI. "
       "chant passes the apply to a Fly Machine or a CodeBuild build, which holds the apply role.")


def vendor(name: str, cx: float, y: float, h: float, ratio: float) -> str:
    """A vendor's own wordmark, unaltered, centred on cx."""
    data = base64.b64encode((IMG / "vendors" / name).read_bytes()).decode()
    w = h * ratio
    return (f'<image x="{cx - w / 2:.1f}" y="{y}" width="{w:.1f}" height="{h}" '
            f'href="data:image/svg+xml;base64,{data}"/>')


def lite_body(t: dict) -> str:
    """The path with names alone, on a 1000x350 canvas."""
    p = ['<defs>']
    for mid, color in (("m", t["muted"]), ("g", t["green"])):
        p.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                 f'orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker>')
    p.append('</defs>')

    p.append(box(30, 60, 320, 242, t["rule"], t["bg"], dash=True))
    p.append(text(45, 46, "YOUR CI", 13, t["muted"], 700, spacing=1.5))
    for x, name, icon, mark, ratio in (
            (45, "terragucci", icon_svg("terragucci-icon.svg", 97, 80, 36), "terraform", 275.94 / 72),
            (195, "plywood", icon_png("plywood-icon.png", 247, 80, 36), "pulumi", 425 / 106)):
        p.append(box(x, 75, 140, 112, t["rule"], t["panel"]))
        p.append(icon)
        p.append(text(x + 70, 136, name, 15, t["text"], 700, "middle"))
        p.append(vendor(f'{mark}-on-{t["on"]}.svg', x + 70, 150, 24, ratio))
    for x, name, stroke in ((45, "Plan", t["rule"]), (145, "Gate", t["rule"]), (245, "Start", t["green"])):
        p.append(box(x, 227, 90, 44, stroke, t["panel"]))
        p.append(text(x + 45, 255, name, 15, t["text"], 700, "middle"))
    p.append(arrow("M190 189 V205 H90 V221", t["muted"], "m"))
    p.append(arrow("M135 249 H141", t["muted"], "m"))
    p.append(arrow("M235 249 H241", t["green"], "g"))

    p.append(box(400, 110, 200, 130, t["rule"], t["panel"]))
    p.append(icon_svg("chant-icon.svg", 468, 122, 64, t["ink"]))
    p.append(text(500, 218, "chant", 20, t["text"], 700, "middle"))
    p.append(arrow("M335 249 H368 V175 H394", t["green"], "g"))
    p.append(arrow("M600 160 H625 V128 H659", t["green"], "g"))
    p.append(arrow("M600 190 H625 V234 H659", t["green"], "g"))

    p.append(box(650, 60, 320, 242, t["rule"], t["bg"], dash=True))
    p.append(text(665, 46, "YOUR ACCOUNT", 13, t["muted"], 700, spacing=1.5))
    for y, name, mark in ((86, "Fly Machine", "fly-brandmark.svg"), (192, "CodeBuild build", "aws-codebuild.svg")):
        p.append(box(665, y, 290, 84, t["green"], t["machine"]))
        p.append(vendor(mark, 705, y + 20, 44, 1))
        p.append(text(745, y + 36, name, 17, t["text"], 700))
        p.append(text(745, y + 60, "holds the apply role", 14, t["green"], 600))

    p.append(f'<path d="M45 334 H85" stroke="{t["muted"]}" stroke-width="2.5"/>' + text(95, 339, "plan", 13, t["muted"]))
    p.append(f'<path d="M150 334 H190" stroke="{t["green"]}" stroke-width="2.5"/>' + text(200, 339, "apply", 13, t["muted"]))
    return "".join(p)


FONT = 'font-family="-apple-system, Segoe UI, Helvetica, Arial, sans-serif"'


def lite(theme: str) -> str:
    """The post's hero: the diagram alone."""
    t = LITE_THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LITE_W} {LITE_H}" {FONT} role="img" '
            f'aria-label="{ALT}"><rect width="{LITE_W}" height="{LITE_H}" fill="{t["bg"]}"/>{lite_body(t)}</svg>')


def card(theme: str, w: int, h: int) -> str:
    """The diagram under the post's title, for a link preview or an image post."""
    t = LITE_THEMES[theme]
    scale = 1.14
    x = (w - LITE_W * scale) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" {FONT} '
            f'role="img" aria-label="{ALT}"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
            + text(w / 2, 112, TITLE, 52, t["text"], 800, "middle")
            + f'<g transform="translate({x:.1f} 170) scale({scale})">{lite_body(t)}</g></svg>')


def lite_outputs() -> None:
    import subprocess

    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

    def png(svg: Path, dest: Path, w: int, h: int, scale: int) -> None:
        subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars",
                        f"--force-device-scale-factor={scale}", f"--window-size={w},{h}",
                        f"--screenshot={dest}", f"file://{svg}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    hero = IMG / "apply-role-path-lite.svg"
    hero.write_text(lite("dark"))
    print(hero)

    blog = Path.home() / "Documents/blogs/keep-your-apply-role-out-of-ci"
    blog.mkdir(parents=True, exist_ok=True)
    # The link preview: og:image wants a raster at exactly 1200x630.
    svg = blog / "share.svg"
    svg.write_text(card("dark", 1200, 630))
    share = IMG / "apply-role-path-share.png"
    png(svg, share, 1200, 630, 1)
    print(share)
    # A LinkedIn image post, light, at 2x so it survives recompression.
    svg = blog / "cover-light.svg"
    svg.write_text(card("light", 1200, 627))
    png(svg, blog / "cover-light.png", 1200, 627, 2)
    print(blog / "cover-light.png")


if __name__ == "__main__":
    main()
    lite_outputs()
