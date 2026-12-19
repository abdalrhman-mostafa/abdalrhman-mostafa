#!/usr/bin/env python3
"""Render the DevOps toolbox card used by the profile README.

Writes devops-toolbox-light.svg and devops-toolbox-dark.svg at the repository
root. Called by .github/workflows/metrics.yml on the same schedule as the
metrics card, and safe to run by hand: python3 .github/metrics/render_toolbox.py

No third-party dependencies; the SVG is plain shapes and text so it renders the
same everywhere, including GitHub's image proxy.
"""

from pathlib import Path

WIDTH = 480
PAD = 12
HEADING = "DevOps toolbox"
FONT = ("-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif,"
        "Apple Color Emoji,Segoe UI Emoji")

# Tools, with the colour of the dot in front of each name.
TOOLS = [
    ("Kubernetes", "#326CE5"),
    ("Docker", "#2496ED"),
    ("Terraform", "#7B42BC"),
    ("Ansible", "#EE0000"),
    ("Jenkins", "#D24939"),
    ("Argo CD", "#EF7B4D"),
    ("Helm", "#0F1689"),
    ("Kustomize", "#326CE5"),
    ("AWS (EKS, ECR)", "#FF9900"),
    ("Prometheus", "#E6522C"),
    ("Grafana", "#F46800"),
    ("GitHub Actions", "#2088FF"),
    ("Linux", "#FCC624"),
    ("Bash", "#4EAA25"),
]

THEMES = {
    "light": {
        "text": "#24292f",
        "heading": "#0366d6",
        "chip_fill": "#f6f8fa",
        "chip_stroke": "#d0d7de",
    },
    "dark": {
        "text": "#c9d1d9",
        "heading": "#0366d6",
        "chip_fill": "#161b22",
        "chip_stroke": "#30363d",
    },
}

CHIP_H = 26
CHIP_GAP = 8
DOT_R = 3.5
DOT_SPACE = 12
TEXT_PAD = 10
FONT_SIZE = 12


def text_width(text, size=FONT_SIZE):
    """Rough advance width for a system sans-serif face, rounded up."""
    narrow = set("iljtfr.,'()[]|!;:")
    wide = set("mwMW")
    total = 0.0
    for ch in text:
        if ch == " ":
            total += 0.30
        elif ch in narrow:
            total += 0.32
        elif ch in wide:
            total += 0.86
        elif ch.isupper():
            total += 0.68
        elif ch.isdigit():
            total += 0.60
        else:
            total += 0.56
    return total * size


def chip_width(name):
    return round(text_width(name) + TEXT_PAD * 2 + DOT_SPACE)


def layout(tools):
    """Wrap the chips into rows that fit the card width."""
    rows, row, x = [], [], 0.0
    usable = WIDTH - PAD * 2
    for name, colour in tools:
        w = chip_width(name)
        if row and x + w > usable:
            rows.append(row)
            row, x = [], 0.0
        row.append((name, colour, w))
        x += w + CHIP_GAP
    if row:
        rows.append(row)
    return rows


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def render(theme):
    t = THEMES[theme]
    rows = layout(TOOLS)
    heading_y = PAD + 13
    chips_top = heading_y + 12
    height = chips_top + len(rows) * (CHIP_H + CHIP_GAP) - CHIP_GAP + PAD

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" '
        f'aria-label="{esc(HEADING)}">'
    )
    out.append(f'  <title>{esc(HEADING)}</title>')
    out.append(
        f'  <text x="{PAD}" y="{heading_y}" font-family="{FONT}" '
        f'font-size="16" font-weight="600" fill="{t["heading"]}">{esc(HEADING)}</text>'
    )

    y = chips_top
    for row in rows:
        x = PAD
        for name, colour, w in row:
            out.append(
                f'  <rect x="{x}" y="{y}" width="{w}" height="{CHIP_H}" rx="4" '
                f'fill="{t["chip_fill"]}" stroke="{t["chip_stroke"]}" stroke-width="1"/>'
            )
            out.append(
                f'  <circle cx="{x + TEXT_PAD + DOT_R}" cy="{y + CHIP_H / 2}" '
                f'r="{DOT_R}" fill="{colour}"/>'
            )
            out.append(
                f'  <text x="{x + TEXT_PAD + DOT_SPACE}" y="{y + CHIP_H / 2 + 4}" '
                f'font-family="{FONT}" font-size="{FONT_SIZE}" fill="{t["text"]}">'
                f'{esc(name)}</text>'
            )
            x += w + CHIP_GAP
        y += CHIP_H + CHIP_GAP

    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    root = Path(__file__).resolve().parents[2]
    for theme in THEMES:
        path = root / f"devops-toolbox-{theme}.svg"
        path.write_text(render(theme), encoding="utf-8")
        print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
