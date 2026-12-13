#!/usr/bin/env python3
"""Professional sketch-style (Balsamiq / marker) wireframes of the planned pages."""
from __future__ import annotations
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK = "var(--ink, #00272b)"
PARCHMENT = "var(--parchment, #f8f5f0)"
CORAL = "var(--coral, #fe5f54)"
SW = 2.0


def d(pts, closed=False):
    parts = [f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        parts.append(f"L{x:.2f},{y:.2f}")
    if closed:
        parts.append("Z")
    return " ".join(parts)


def line(p0, p1, rng, amp=1.25, n=None):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1
    if n is None:
        n = max(3, int(length / 28))
    px, py = -dy / length, dx / length
    pts = []
    for i in range(n + 1):
        t = i / n
        # almost none at the ends so corners meet cleanly
        window = math.sin(t * math.pi)
        off = rng.uniform(-amp, amp) * window * 0.9
        pts.append((p0[0] + dx * t + px * off, p0[1] + dy * t + py * off))
    return pts


def rect(x, y, w, h, rng, amp=1.35):
    c = [
        (x, y),
        (x + w, y),
        (x + w, y + h),
        (x, y + h),
    ]
    pts = []
    for i in range(4):
        seg = line(c[i], c[(i + 1) % 4], rng, amp=amp)
        if pts:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def path(pts, closed=False, sw=SW, fill="none", extra=""):
    return (
        f'<path d="{d(pts, closed=closed)}" fill="{fill}" stroke="{INK if fill != CORAL else "none"}" '
        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
    )


def ink_rect(x, y, w, h, rng, amp=1.35, sw=SW, fill="none"):
    stroke = "none" if fill == CORAL else INK
    return (
        f'<path d="{d(rect(x, y, w, h, rng, amp), True)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def squiggle(x, y, length, rng, amp=3.2, wave=11.5, sw=1.85):
    """Even Balsamiq-style sine squiggle — tidy, not messy handwriting."""
    n = max(10, int(length / 3))
    phase = rng.uniform(0, 0.4)
    pts = []
    for i in range(n + 1):
        t = i / n
        xx = x + length * t
        # slight wavelength drift so it doesn't look printed
        yy = y + math.sin(t * length / wave * 2 * math.pi + phase) * amp
        pts.append((xx, yy))
    return path(pts, sw=sw)


def xbox(x, y, w, h, rng, amp=1.2, sw=SW):
    r = ink_rect(x, y, w, h, rng, amp=amp, sw=sw)
    inset = min(w, h) * 0.16
    a = line((x + inset, y + inset), (x + w - inset, y + h - inset), rng, amp=1.0)
    b = line((x + w - inset, y + inset), (x + inset, y + h - inset), rng, amp=1.0)
    return r + path(a, sw=sw) + path(b, sw=sw)


def circleish(cx, cy, r, rng, n=16, amp=0.06, sw=SW, fill="none"):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * (1 + rng.uniform(-amp, amp))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    stroke = "none" if fill == CORAL else INK
    return (
        f'<path d="{d(pts, True)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def wrap(label, body, vb="0 0 800 500"):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{label}" style="--ink:#00272b;--parchment:#f8f5f0;--coral:#fe5f54;--white:#ffffff;background:var(--white, #ffffff)">
  <title>{label}</title>
  <rect width="100%" height="100%" fill="{PARCHMENT}"/>
  {body}
</svg>
'''


def draw_index():
    rng = random.Random(17)
    parts = []
    # filter chips — widths chosen to sit inside the frame with even gaps
    chips = [100, 118, 92, 108, 96]
    x = 40
    y = 32
    h = 30
    for i, w in enumerate(chips):
        if i == 2:
            parts.append(ink_rect(x, y, w, h, rng, fill=CORAL, amp=1.2))
            # parchment bar standing in for the label on the selected chip
            parts.append(
                f'<path d="{d(line((x + 14, y + 15), (x + w - 14, y + 15), rng, amp=0.6), False)}" '
                f'fill="none" stroke="{PARCHMENT}" stroke-width="2.2" stroke-linecap="round"/>'
            )
        else:
            parts.append(ink_rect(x, y, w, h, rng, amp=1.2))
            parts.append(squiggle(x + 12, y + 16, w - 24, rng, amp=2.4, wave=10, sw=1.7))
        x += w + 12

    # map box
    mx, my, mw, mh = 40, 82, 210, 360
    parts.append(ink_rect(mx, my, mw, mh, rng, amp=1.4))
    # Map outline: Phosphor Icons "globe-hemisphere-west" (regular),
    # https://github.com/phosphor-icons/core, MIT License.
    # Fitted to the map box; visual stroke matches the 2.0 sketch stroke.
    s = 170 / 192
    parts.append(
        f'<g transform="translate(145 262) scale({s:.6f}) translate(-128 -128)" fill="none" '
        f'stroke="{INK}" stroke-width="{2.0/s:.4f}" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="128" cy="128" r="96"/>'
        '<path d="M75.88,123.26,89.2,100a8,8,0,0,1,6.94-4h16.71a7.9,7.9,0,0,0,3.86-1L129,88.24a7.12,7.12,0,0,0,1.49-1.07l26.92-24.33A8,8,0,0,0,159,53l-10.5-18.81"/>'
        '<path d="M67.78,53.23,56,81.08A8,8,0,0,0,55.88,87l11.5,30.67a8,8,0,0,0,5.81,5l21.43,4.61a8,8,0,0,1,5.52,4.33l3.8,7.87a8,8,0,0,0,7.2,4.51h13.8"/>'
        '<path d="M213.09,172.48l-52.38-32.22a8.11,8.11,0,0,0-3.12-1.11l-22.82-3.08a8,8,0,0,0-8.38,4.67l-13.7,30.74a8,8,0,0,0,1.44,8.69l19.74,20.33a8,8,0,0,1,2,6.95l-3.17,16.44"/>'
        '</g>'
    )
        # small map-pin mark (ink only; coral is reserved for the selected chip)
    px, py = mx + 112, my + 124
    parts.append(circleish(px, py - 10, 5.2, rng, n=12, amp=0.07, sw=1.6))
    parts.append(path(line((px - 3.2, py - 6), (px, py + 3), rng, amp=0.3, n=2), sw=1.6))
    parts.append(path(line((px + 3.2, py - 6), (px, py + 3), rng, amp=0.3, n=2), sw=1.6))

    # comparison table
    tx, ty, tw, th = 268, 82, 492, 360
    parts.append(ink_rect(tx, ty, tw, th, rng, amp=1.3))
    rows = 6
    rh = th / rows
    cols = [0, 58, 170, 282, 394, tw]
    # header rule + row rules
    for r in range(1, rows):
        yy = ty + r * rh
        parts.append(path(line((tx + 2, yy), (tx + tw - 2, yy), rng, amp=0.9), sw=1.7))
    # faint column ticks at header only, via verticals
    for c in cols[1:-1]:
        parts.append(path(line((tx + c, ty + 2), (tx + c, ty + th - 2), rng, amp=0.8), sw=1.55))
    # header squiggles
    for i, c0, c1 in zip(range(5), cols, cols[1:]):
        cx = tx + c0 + 12
        cw = c1 - c0 - 24
        if cw > 16:
            parts.append(squiggle(cx, ty + rh * 0.5, min(cw, 72 if i else 28), rng, amp=2.3, wave=9, sw=1.8))
    # body cells: first col small boxes, rest squiggles of similar (text) length
    for r in range(1, rows):
        cy = ty + r * rh
        # small placeholder box, not a flag
        parts.append(ink_rect(tx + 16, cy + rh * 0.28, 22, 22, rng, amp=1.0, sw=1.6))
        lengths = [0, 86, 78, 90, 70]
        for i in range(1, 5):
            c0, c1 = cols[i], cols[i + 1]
            cx = tx + c0 + 14
            parts.append(squiggle(cx, cy + rh * 0.52, lengths[i], rng, amp=2.5, wave=10, sw=1.7))
    return wrap(
        "Sketch wireframe of the planned Nomad Countries Index page, not the real site or data.",
        "\n".join(parts),
        "0 0 800 480",
    )


def draw_visas():
    rng = random.Random(29)
    parts = []
    # search bar
    parts.append(ink_rect(40, 32, 580, 36, rng, amp=1.2))
    # small magnifier, part of the field, not a decorative icon
    parts.append(circleish(62, 50, 8, rng, n=12, amp=0.07, sw=1.7))
    parts.append(path(line((68, 56), (76, 64), rng, amp=0.4, n=2), sw=1.7))
    parts.append(squiggle(90, 51, 280, rng, amp=2.4, wave=11, sw=1.7))
    # a filter chip beside the search
    parts.append(ink_rect(634, 32, 126, 36, rng, amp=1.2))
    parts.append(squiggle(650, 51, 94, rng, amp=2.3, wave=10, sw=1.7))

    # stacked entry cards
    cx, cw = 40, 720
    cy = 86
    ch, gap = 90, 12
    for i in range(4):
        parts.append(ink_rect(cx, cy, cw, ch, rng, amp=1.25))
        # title squiggle
        parts.append(squiggle(cx + 20, cy + 22, 280, rng, amp=3.0, wave=12, sw=2.0))
        # term rows: short label + longer value
        for k, (lw, vw) in enumerate(((70, 200), (58, 176), (64, 188))):
            yy = cy + 42 + k * 14
            parts.append(squiggle(cx + 20, yy, lw, rng, amp=2.0, wave=9, sw=1.55))
            parts.append(squiggle(cx + 24 + lw + 16, yy, vw, rng, amp=2.0, wave=10, sw=1.55))
        # stamp-like badge on the right
        bx, by, br = cx + cw - 58, cy + ch / 2, 22
        parts.append(circleish(bx, by, br, rng, n=14, amp=0.05, sw=1.8))
        parts.append(circleish(bx, by, br - 6, rng, n=14, amp=0.05, sw=1.5))
        if i == 0:
            parts.append(circleish(bx, by, 7, rng, n=10, amp=0.06, sw=0, fill=CORAL))
        else:
            parts.append(circleish(bx, by, 6, rng, n=10, amp=0.06, sw=1.5))
        cy += ch + gap
    return wrap(
        "Sketch wireframe of the planned Nomad Visa Database page, not the real site or data.",
        "\n".join(parts),
        "0 0 800 490",
    )


def draw_relocation():
    rng = random.Random(41)
    parts = []
    # 2×2 grid of program cards
    pad, gap = 40, 20
    cw = (800 - pad * 2 - gap) / 2
    ch = 200
    # one coral tag on the first card
    for row in range(2):
        for col in range(2):
            x = pad + col * (cw + gap)
            y = 36 + row * (ch + gap)
            parts.append(ink_rect(x, y, cw, ch, rng, amp=1.3))
            # icon slot
            slot = 56
            parts.append(xbox(x + 22, y + 22, slot, slot, rng, amp=1.15, sw=1.85))
            # title + body squiggles to the right of the icon, then full width below
            parts.append(squiggle(x + 22 + slot + 16, y + 36, cw - slot - 56, rng, amp=3.0, wave=12, sw=2.0))
            parts.append(squiggle(x + 22 + slot + 16, y + 56, cw - slot - 80, rng, amp=2.3, wave=11, sw=1.7))
            parts.append(squiggle(x + 22, y + 98, cw - 80, rng, amp=2.4, wave=11, sw=1.7))
            parts.append(squiggle(x + 22, y + 118, cw - 120, rng, amp=2.3, wave=11, sw=1.7))
            # tag chips, kept inside the card
            tags = [70, 88, 64]
            tx = x + 22
            ty = y + ch - 44
            for ti, tw in enumerate(tags):
                if row == 0 and col == 0 and ti == 0:
                    parts.append(ink_rect(tx, ty, tw, 24, rng, amp=1.05, fill=CORAL, sw=1.7))
                    parts.append(
                        f'<path d="{d(line((tx + 10, ty + 12), (tx + tw - 10, ty + 12), rng, amp=0.5), False)}" '
                        f'fill="none" stroke="{PARCHMENT}" stroke-width="1.8" stroke-linecap="round"/>'
                    )
                else:
                    parts.append(ink_rect(tx, ty, tw, 24, rng, amp=1.05, sw=1.7))
                    parts.append(squiggle(tx + 10, ty + 13, tw - 20, rng, amp=1.8, wave=9, sw=1.5))
                tx += tw + 10
    return wrap(
        "Sketch wireframe of the planned Relocation Programs page, not the real site or data.",
        "\n".join(parts),
        "0 0 800 492",
    )


def main():
    (OUT / "index.svg").write_text(draw_index())
    (OUT / "visas.svg").write_text(draw_visas())
    (OUT / "relocation-programs.svg").write_text(draw_relocation())
    print("wrote wireframes")


if __name__ == "__main__":
    main()
