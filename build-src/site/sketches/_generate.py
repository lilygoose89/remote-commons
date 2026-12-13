#!/usr/bin/env python3
"""Generate hand-drawn, napkin-style coming-soon sketches. Not a UI wireframe."""
from __future__ import annotations
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK = "var(--ink, #00272b)"
PARCHMENT = "var(--parchment, #f8f5f0)"
CORAL = "var(--coral, #fe5f54)"


def d_pts(pts, closed=False) -> str:
    if not pts:
        return ""
    parts = [f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        parts.append(f"L{x:.2f},{y:.2f}")
    if closed:
        parts.append("Z")
    return " ".join(parts)


def wobble_seg(p0, p1, rng, amp, n=None):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1
    if n is None:
        n = max(5, int(length / 10))
    px, py = -dy / length, dx / length
    phase = rng.uniform(0, 2 * math.pi)
    freq = rng.uniform(0.7, 1.8)
    pts = []
    for i in range(n + 1):
        t = i / n
        window = math.sin(t * math.pi)
        wander = math.sin(t * 2 * math.pi * freq + phase) * amp * 0.85
        jitter = rng.uniform(-amp, amp) * 0.55
        off = (wander + jitter) * (0.2 + 0.8 * window)
        pts.append((p0[0] + dx * t + px * off, p0[1] + dy * t + py * off))
    return pts


def wobble_poly(corners, rng, amp=4.0, closed=True, n_per=None):
    pts = []
    last = len(corners) if closed else len(corners) - 1
    for i in range(last):
        a = corners[i]
        b = corners[(i + 1) % len(corners)]
        seg = wobble_seg(a, b, rng, amp, n_per)
        if pts:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def wobble_rect(x, y, w, h, rng, amp=4.0, lean=0.0):
    corners = [
        (x + rng.uniform(-amp, amp) + lean * 0.1, y + rng.uniform(-amp, amp)),
        (x + w + rng.uniform(-amp, amp) + lean, y + rng.uniform(-amp, amp)),
        (x + w + rng.uniform(-amp, amp) + lean * 0.8, y + h + rng.uniform(-amp, amp)),
        (x + rng.uniform(-amp, amp), y + h + rng.uniform(-amp, amp)),
    ]
    return wobble_poly(corners, rng, amp=amp, closed=True)


def blob(cx, cy, rx, ry, rng, n=16, amp=0.22):
    pts = []
    phase = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.12, 0.12)
        rr = (1 + amp * math.sin(a * 2 + phase) + rng.uniform(-amp, amp))
        pts.append((cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr))
    return pts


def scribble(x, y, length, rng, amp=3.4, segs=None):
    segs = segs or max(12, int(length / 5))
    pts = []
    yy = y
    for i in range(segs + 1):
        t = i / segs
        r = rng.random()
        if r < 0.16:
            yy = y - rng.uniform(amp, amp * 2.3)
        elif r < 0.26:
            yy = y + rng.uniform(amp * 0.3, amp * 1.15)
        else:
            yy = y + rng.uniform(-amp, amp)
        pts.append((x + t * length + rng.uniform(-1.4, 1.4), yy))
    return pts


def star_pts(cx, cy, r_out, r_in, rng, n=5, rot=-math.pi / 2, jitter=1.2):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        r = r_out if i % 2 == 0 else r_in
        r += rng.uniform(-jitter, jitter)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def path_el(d, sw=2.0, fill="none", extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def overdraw(pts, rng, sw, closed=False, fill="none"):
    """Draw twice, slightly offset, for a pencil-overdrawn look."""
    d1 = d_pts(pts, closed=closed)
    ox, oy = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
    d2 = d_pts([(x + ox, y + oy) for x, y in pts], closed=closed)
    return path_el(d1, sw=sw, fill=fill) + path_el(d2, sw=sw * rng.uniform(0.55, 0.85), fill="none")


def scribble_lines(x, y, widths, rng, gap=11, amp=3.0, sw=1.6):
    out = []
    for i, w in enumerate(widths):
        pts = scribble(x + rng.uniform(-2, 2), y + i * gap + rng.uniform(-1.2, 1.2), w, rng, amp=amp)
        out.append(path_el(d_pts(pts), sw=sw * rng.uniform(0.85, 1.2)))
    return "".join(out)


def arrow(x1, y1, x2, y2, rng, sw=2.2, head=14):
    pts = wobble_seg((x1, y1), (x2, y2), rng, amp=5.5, n=10)
    # mid bulge
    d = d_pts(pts)
    ang = math.atan2(y2 - y1, x2 - x1)
    a1 = ang + math.pi * 0.78
    a2 = ang - math.pi * 0.78
    h1 = (x2 + math.cos(a1) * head + rng.uniform(-1, 1), y2 + math.sin(a1) * head + rng.uniform(-1, 1))
    h2 = (x2 + math.cos(a2) * head + rng.uniform(-1, 1), y2 + math.sin(a2) * head + rng.uniform(-1, 1))
    head_d = d_pts([h1, (x2, y2), h2])
    return path_el(d, sw=sw) + path_el(head_d, sw=sw)


def coral_blob(cx, cy, rx, ry, rng, n=14, opacity=0.92):
    pts = blob(cx, cy, rx, ry, rng, n=n, amp=0.28)
    return path_el(d_pts(pts, closed=True), sw=0, fill=CORAL, extra=f'opacity="{opacity}" stroke="none"')


def pin(cx, cy, rng, scale=1.0, fill=True):
    h = 36 * scale
    w = 16 * scale
    # teardrop pointing down
    top = (cx, cy - h)
    # approximate teardrop as blob + point
    head = blob(cx, cy - h * 0.62, w * 0.72, w * 0.68, rng, n=12, amp=0.18)
    # point
    left = head[int(len(head) * 0.35)]
    right = head[int(len(head) * 0.65)]
    # rebuild: circle-ish head + triangle tip
    tip = (cx + rng.uniform(-1.5, 1.5), cy + rng.uniform(-1, 1))
    body = wobble_poly(
        [
            (cx - w * 0.7 + rng.uniform(-1, 1), cy - h * 0.7),
            (cx + w * 0.7 + rng.uniform(-1, 1), cy - h * 0.7),
            tip,
        ],
        rng,
        amp=2.0 * scale,
        closed=True,
        n_per=6,
    )
    # nicer classic pin: circle + triangle
    circ = blob(cx, cy - h * 0.72, w * 0.62, w * 0.6, rng, n=14, amp=0.14)
    tri = wobble_poly(
        [
            (cx - w * 0.55, cy - h * 0.55),
            (cx + w * 0.55, cy - h * 0.55),
            tip,
        ],
        rng,
        amp=1.8 * scale,
        closed=True,
        n_per=5,
    )
    # merge visually by drawing filled triangle + circle
    out = ""
    if fill:
        out += path_el(d_pts(tri, True), sw=0, fill=CORAL, extra='stroke="none"')
        out += path_el(d_pts(circ, True), sw=0, fill=CORAL, extra='stroke="none"')
    out += overdraw(tri, rng, sw=1.8 * scale, closed=True)
    out += overdraw(circ, rng, sw=1.9 * scale, closed=True)
    # inner hole
    hole = blob(cx, cy - h * 0.74, w * 0.22, w * 0.22, rng, n=10, amp=0.12)
    out += path_el(d_pts(hole, True), sw=1.5 * scale, fill=PARCHMENT)
    return out


def compass(cx, cy, r, rng):
    outer = blob(cx, cy, r, r * 0.98, rng, n=22, amp=0.06)
    inner = blob(cx, cy, r * 0.72, r * 0.7, rng, n=18, amp=0.07)
    out = overdraw(outer, rng, sw=2.4, closed=True)
    out += overdraw(inner, rng, sw=1.6, closed=True)
    # ticks
    for ang in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
        jitter = rng.uniform(-0.08, 0.08)
        a = ang + jitter
        p0 = (cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78)
        p1 = (cx + math.cos(a) * r * 0.96, cy + math.sin(a) * r * 0.96)
        out += path_el(d_pts(wobble_seg(p0, p1, rng, amp=1.2, n=3)), sw=2.0)
    # needle: north coral, south stroke
    ntip = (cx + rng.uniform(-2, 2), cy - r * 0.62 + rng.uniform(-2, 2))
    stip = (cx + rng.uniform(-2, 2), cy + r * 0.58 + rng.uniform(-2, 2))
    left = (cx - r * 0.12 + rng.uniform(-1, 1), cy + rng.uniform(-2, 2))
    right = (cx + r * 0.12 + rng.uniform(-1, 1), cy + rng.uniform(-2, 2))
    north = wobble_poly([ntip, left, right], rng, amp=1.6, closed=True, n_per=4)
    south = wobble_poly([stip, left, right], rng, amp=1.6, closed=True, n_per=4)
    out += path_el(d_pts(north, True), sw=1.7, fill=CORAL)
    out += overdraw(south, rng, sw=1.7, closed=True)
    # star at north
    out += path_el(d_pts(star_pts(cx, cy - r * 1.18, 7.5, 3.2, rng, jitter=0.8), True), sw=1.5, fill=CORAL)
    # pivot
    pivot = blob(cx, cy, 4.2, 4.0, rng, n=8, amp=0.1)
    out += path_el(d_pts(pivot, True), sw=1.4, fill=INK)
    return out


def pencil(x, y, length, rng, rot=-28):
    # local coords, then rotate
    w = 11
    tip = 16
    body = wobble_rect(0, -w / 2, length - tip, w, rng, amp=1.4)
    point = wobble_poly(
        [(length - tip, -w / 2), (length, 0), (length - tip, w / 2)],
        rng,
        amp=1.1,
        closed=True,
        n_per=4,
    )
    eraser = wobble_rect(-10, -w / 2, 12, w, rng, amp=1.3)
    band = wobble_rect(0, -w / 2, 6, w, rng, amp=1.0)
    lead = wobble_seg((length - tip + 2, 0), (length + 2, 0), rng, amp=0.5, n=2)
    parts = overdraw(body, rng, sw=1.9, closed=True)
    parts += path_el(d_pts(point, True), sw=1.7, fill=PARCHMENT)
    parts += overdraw(point, rng, sw=1.7, closed=True)
    parts += path_el(d_pts(eraser, True), sw=1.7, fill=CORAL)
    parts += overdraw(band, rng, sw=1.5, closed=True)
    parts += path_el(d_pts(lead), sw=1.8)
    # graphite scribble near tip
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot})">{parts}</g>'


def suitcase(cx, cy, rng, scale=1.0, rot=-8):
    w, h = 70 * scale, 48 * scale
    body = wobble_rect(cx - w / 2, cy - h / 2, w, h, rng, amp=2.8 * scale)
    handle = wobble_poly(
        [
            (cx - 14 * scale, cy - h / 2),
            (cx - 12 * scale, cy - h / 2 - 14 * scale),
            (cx + 12 * scale, cy - h / 2 - 14 * scale),
            (cx + 14 * scale, cy - h / 2),
        ],
        rng,
        amp=1.6 * scale,
        closed=False,
        n_per=4,
    )
    stripe = wobble_rect(cx - 6 * scale, cy - h / 2 + 4, 12 * scale, h - 8, rng, amp=1.4)
    out = overdraw(body, rng, sw=2.1, closed=True)
    out += path_el(d_pts(handle), sw=2.0)
    out += path_el(d_pts(stripe, True), sw=1.5, fill=CORAL, extra='opacity="0.95"')
    # clasp
    clasp = blob(cx, cy, 4 * scale, 3.5 * scale, rng, n=8, amp=0.15)
    out += path_el(d_pts(clasp, True), sw=1.4, fill=INK)
    return f'<g transform="rotate({rot} {cx} {cy})">{out}</g>'


def stick_figure(cx, cy, rng, scale=1.0, lean=12):
    # cy is foot line
    h = 86 * scale
    head_r = 11 * scale
    hx, hy = cx + lean * 0.4, cy - h
    head = blob(hx, hy, head_r, head_r * 0.96, rng, n=14, amp=0.1)
    neck = (hx + rng.uniform(-1, 1), hy + head_r * 0.9)
    hip = (cx + lean * 0.15, cy - h * 0.42)
    body = wobble_seg(neck, hip, rng, amp=2.2 * scale, n=6)
    # walking legs
    foot_l = (cx - 16 * scale + lean * 0.2, cy + rng.uniform(-1, 2))
    foot_r = (cx + 20 * scale + lean * 0.3, cy - 4 * scale)
    knee_l = (cx - 8 * scale, cy - h * 0.2)
    knee_r = (cx + 14 * scale, cy - h * 0.22)
    # arms: left swinging back, right holding suitcase ahead
    sh = (hx + 1, hy + head_r + 8 * scale)
    hand_back = (cx - 22 * scale, cy - h * 0.48)
    hand_front = (cx + 28 * scale, cy - h * 0.38)
    out = overdraw(head, rng, sw=2.0 * scale, closed=True)
    out += path_el(d_pts(body), sw=2.3 * scale)
    out += path_el(d_pts(wobble_seg(hip, knee_l, rng, 2, 4) + wobble_seg(knee_l, foot_l, rng, 2, 4)[1:]), sw=2.2 * scale)
    out += path_el(d_pts(wobble_seg(hip, knee_r, rng, 2, 4) + wobble_seg(knee_r, foot_r, rng, 2, 4)[1:]), sw=2.2 * scale)
    out += path_el(d_pts(wobble_seg(sh, hand_back, rng, 2.4, 5)), sw=2.1 * scale)
    out += path_el(d_pts(wobble_seg(sh, hand_front, rng, 2.4, 5)), sw=2.1 * scale)
    return out, hand_front


def house(cx, cy, rng, w=70, h=54, rot=-4):
    # cy is baseline
    eaves = 6
    roof_top = (cx + rng.uniform(-3, 3), cy - h - 28 + rng.uniform(-3, 3))
    bl = (cx - w / 2, cy)
    br = (cx + w / 2, cy)
    tl = (cx - w / 2, cy - h)
    tr = (cx + w / 2, cy - h)
    walls = wobble_rect(cx - w / 2, cy - h, w, h, rng, amp=2.6)
    roof = wobble_poly(
        [(cx - w / 2 - eaves, cy - h + 4), roof_top, (cx + w / 2 + eaves, cy - h + 4)],
        rng,
        amp=2.4,
        closed=False,
        n_per=6,
    )
    door = wobble_rect(cx - 8, cy - 28, 16, 28, rng, amp=1.6)
    win = wobble_rect(cx + 12, cy - h + 12, 16, 14, rng, amp=1.4)
    # window cross
    out = overdraw(walls, rng, sw=2.0, closed=True)
    out += path_el(d_pts(roof), sw=2.3)
    # second roof stroke
    out += overdraw(door, rng, sw=1.6, closed=True)
    out += path_el(d_pts(door, True), sw=0, fill=CORAL, extra='opacity="0.85" stroke="none"')
    out += overdraw(win, rng, sw=1.5, closed=True)
    mid = wobble_seg((cx + 12, cy - h + 19), (cx + 28, cy - h + 19), rng, 1, 3)
    mid2 = wobble_seg((cx + 20, cy - h + 12), (cx + 20, cy - h + 26), rng, 1, 3)
    out += path_el(d_pts(mid), sw=1.3) + path_el(d_pts(mid2), sw=1.3)
    return f'<g transform="rotate({rot} {cx} {cy})">{out}</g>'


def stamp(cx, cy, rng, r=36, rot=18, coral_star=False):
    outer = blob(cx, cy, r, r * 0.96, rng, n=22, amp=0.07)
    inner = blob(cx, cy, r * 0.78, r * 0.76, rng, n=20, amp=0.08)
    out = overdraw(outer, rng, sw=2.3, closed=True)
    out += overdraw(inner, rng, sw=1.5, closed=True)
    # broken inner dashes (hand-drawn ticks)
    for i in range(14):
        a = 2 * math.pi * i / 14 + rng.uniform(-0.08, 0.08)
        if rng.random() < 0.12:
            continue
        p0 = (cx + math.cos(a) * r * 0.58, cy + math.sin(a) * r * 0.58)
        p1 = (cx + math.cos(a) * r * 0.70, cy + math.sin(a) * r * 0.70)
        out += path_el(d_pts(wobble_seg(p0, p1, rng, 0.8, 2)), sw=1.5)
    st = star_pts(cx, cy, r * 0.36, r * 0.16, rng, jitter=1.0, rot=rng.uniform(-0.4, 0.4) - math.pi / 2)
    if coral_star:
        out += path_el(d_pts(st, True), sw=1.5, fill=CORAL)
    else:
        out += overdraw(st, rng, sw=1.6, closed=True)
    return f'<g transform="rotate({rot} {cx} {cy})">{out}</g>'


def paper(x, y, w, h, rng, rot=-7, scribbles=True, stamp_on=False):
    body = wobble_rect(x, y, w, h, rng, amp=3.2)
    out = overdraw(body, rng, sw=2.0, closed=True)
    if scribbles:
        out += scribble_lines(x + 14, y + 22, [w * 0.62, w * 0.7, w * 0.5, w * 0.64, w * 0.4], rng, gap=13, amp=3.0, sw=1.55)
    if stamp_on:
        out += stamp(x + w * 0.7, y + h * 0.7, rng, r=22, rot=rng.uniform(-20, 25), coral_star=True)
    return f'<g transform="rotate({rot} {x + w/2} {y + h/2})">{out}</g>'


def open_passport(cx, cy, rng, rot=-9):
    w, h = 210, 150
    left = wobble_rect(cx - w, cy - h / 2, w, h, rng, amp=3.5)
    right = wobble_rect(cx, cy - h / 2, w, h, rng, amp=3.5)
    spine = wobble_seg((cx, cy - h / 2 + 4), (cx, cy + h / 2 - 4), rng, amp=2.4, n=8)
    out = overdraw(left, rng, sw=2.2, closed=True)
    out += overdraw(right, rng, sw=2.2, closed=True)
    out += path_el(d_pts(spine), sw=2.6)
    # photo box on left with X
    box = wobble_rect(cx - w + 18, cy - h / 2 + 22, 58, 70, rng, amp=2.2)
    out += overdraw(box, rng, sw=1.7, closed=True)
    x1 = wobble_seg((cx - w + 26, cy - h / 2 + 30), (cx - w + 68, cy - h / 2 + 84), rng, 2.2, 5)
    x2 = wobble_seg((cx - w + 68, cy - h / 2 + 30), (cx - w + 26, cy - h / 2 + 84), rng, 2.2, 5)
    out += path_el(d_pts(x1), sw=1.7) + path_el(d_pts(x2), sw=1.7)
    out += scribble_lines(cx - w + 88, cy - h / 2 + 30, [70, 86, 64, 80, 52], rng, gap=14, amp=2.8, sw=1.5)
    out += scribble_lines(cx + 18, cy - h / 2 + 22, [150, 162, 140, 155, 120, 148, 90], rng, gap=14, amp=2.8, sw=1.5)
    return f'<g transform="rotate({rot} {cx} {cy})">{out}</g>'


def bar_chart(x, y, rng, w=260, h=160):
    """Baseline at y+h, bars going up. One coral bar. No numbers."""
    base = wobble_seg((x, y + h), (x + w, y + h + rng.uniform(-3, 3)), rng, amp=3.2, n=14)
    out = path_el(d_pts(base), sw=2.3)
    # short y axis
    axis = wobble_seg((x, y + h), (x + rng.uniform(-4, 4), y + 8), rng, amp=3.0, n=8)
    out += path_el(d_pts(axis), sw=2.1)
    heights = [0.42, 0.68, 0.35, 0.92, 0.55]
    n = len(heights)
    gap = 12
    bw = (w - 30 - gap * (n - 1)) / n
    bx = x + 22
    highlight = 3
    for i, ht in enumerate(heights):
        bh = h * ht
        lean = rng.uniform(-6, 8)
        rx, ry = bx + rng.uniform(-2, 2), y + h - bh + rng.uniform(-3, 3)
        bar = wobble_rect(rx, ry, bw * rng.uniform(0.82, 1.0), bh, rng, amp=2.6, lean=lean)
        if i == highlight:
            out += path_el(d_pts(bar, True), sw=0, fill=CORAL, extra='stroke="none"')
            out += overdraw(bar, rng, sw=1.8, closed=True)
        else:
            out += overdraw(bar, rng, sw=1.9, closed=True)
            # loose hatch
            steps = max(3, int(bh / 14))
            for s in range(steps):
                yy = ry + 8 + s * (bh / (steps + 1)) + rng.uniform(-2, 2)
                hatch = wobble_seg((rx + 3, yy), (rx + bw * 0.7 + lean * 0.4, yy + rng.uniform(-4, 6)), rng, 1.5, 3)
                out += path_el(d_pts(hatch), sw=1.15)
        # scribble label under bar
        out += path_el(d_pts(scribble(rx, y + h + 16 + rng.uniform(-2, 2), bw * 0.85, rng, amp=2.4, segs=8)), sw=1.5)
        bx += bw + gap
    return out


def island(cx, cy, rng, rx=70, ry=42):
    land = blob(cx, cy, rx, ry, rng, n=20, amp=0.22)
    # inner coastline
    inner = blob(cx + rng.uniform(-4, 4), cy + rng.uniform(-3, 3), rx * 0.55, ry * 0.5, rng, n=14, amp=0.2)
    out = overdraw(land, rng, sw=2.1, closed=True)
    out += path_el(d_pts(inner, True), sw=1.3)
    return out, land


def signpost(cx, cy, rng, h=110):
    pole = wobble_seg((cx, cy), (cx + rng.uniform(-4, 6), cy - h), rng, amp=2.8, n=8)
    out = path_el(d_pts(pole), sw=2.6)
    boards = [
        (-4, cy - h + 18, 64, 20, -8),
        (6, cy - h + 46, 72, 20, 7),
        (-2, cy - h + 74, 54, 18, -4),
    ]
    for ox, by, bw, bh, rot in boards:
        x = cx + ox - (bw / 2 if ox < 0 else 0)
        if ox > 0:
            x = cx + ox
        else:
            x = cx + ox - bw
        board = wobble_rect(x, by, bw, bh, rng, amp=2.0)
        g = overdraw(board, rng, sw=1.7, closed=True)
        g += path_el(d_pts(scribble(x + 8, by + bh * 0.55, bw * 0.7, rng, amp=2.2, segs=8)), sw=1.4)
        out += f'<g transform="rotate({rot} {cx} {by + bh/2})">{g}</g>'
    return out


def filter_def(fid, seed, scale=6.2):
    return f'''<filter id="{fid}" x="-12%" y="-12%" width="124%" height="124%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.035 0.04" numOctaves="3" seed="{seed}" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="{scale}" xChannelSelector="R" yChannelSelector="G"/>
    </filter>'''


def svg_wrap(view, label, fid, seed, content, scale=6.0):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{label}" style="--ink:#00272b;--parchment:#f8f5f0;--coral:#fe5f54;background:{PARCHMENT}">
  <title>{label}</title>
  <defs>{filter_def(fid, seed, scale)}</defs>
  <rect width="100%" height="100%" fill="{PARCHMENT}"/>
  <g filter="url(#{fid})">
  {content}
  </g>
</svg>
'''


def draw_index():
    rng = random.Random(16)
    parts = []
    # compass, upper left
    parts.append(compass(130, 150, 62, rng))
    # three islands
    parts.append(coral_blob(355, 168, 90, 58, rng, opacity=0.55))
    isle1, _ = island(250, 250, rng, rx=68, ry=38)
    isle2, _ = island(400, 160, rng, rx=80, ry=44)
    isle3, _ = island(530, 250, rng, rx=58, ry=34)
    parts += [isle1, isle2, isle3]
    parts.append(pin(262, 248, rng, scale=0.85))
    parts.append(pin(412, 150, rng, scale=1.05))
    parts.append(pin(538, 248, rng, scale=0.8))
    # little star
    parts.append(path_el(d_pts(star_pts(470, 96, 11, 4.5, rng, jitter=1.0), True), sw=1.5, fill=CORAL))
    # arrow from highlighted island toward chart
    parts.append(arrow(455, 200, 575, 275, rng, sw=2.4, head=16))
    # bar chart
    parts.append(bar_chart(545, 230, rng, w=250, h=160))
    # pencil in the margin
    parts.append(pencil(90, 400, 150, rng, rot=-36))
    # a couple loose sparkle ticks
    parts.append(path_el(d_pts(wobble_seg((90, 90), (104, 92), rng, 1.2, 3)), sw=1.8))
    parts.append(path_el(d_pts(wobble_seg((97, 83), (97, 100), rng, 1.2, 3)), sw=1.8))
    label = "Hand-drawn sketch of the planned Nomad Countries Index, a playful mock-up, not a real interface or data."
    return svg_wrap("0 0 860 520", label, "rough-index", 21, "\n".join(parts), scale=6.4)


def draw_visas():
    rng = random.Random(29)
    parts = []
    # open passport, slightly left
    parts.append(open_passport(310, 270, rng, rot=-8))
    # stamp on the right page of the passport
    parts.append(coral_blob(455, 300, 52, 48, rng, opacity=0.5))
    parts.append(stamp(448, 295, rng, r=40, rot=-16, coral_star=True))
    # floating stamps
    parts.append(stamp(700, 130, rng, r=44, rot=22, coral_star=False))
    parts.append(stamp(780, 300, rng, r=30, rot=-28, coral_star=False))
    # fan of tilted papers on the right
    parts.append(paper(620, 200, 150, 200, rng, rot=10, scribbles=True))
    parts.append(paper(650, 230, 150, 200, rng, rot=18, scribbles=True, stamp_on=False))
    # extra loose stamp overlapping the papers
    parts.append(stamp(790, 430, rng, r=28, rot=12, coral_star=False))
    # pencil / pen
    parts.append(pencil(80, 430, 170, rng, rot=-18))
    # arrow and stars
    parts.append(arrow(520, 140, 620, 180, rng, sw=2.1, head=14))
    parts.append(path_el(d_pts(star_pts(150, 100, 12, 5, rng, jitter=1.1), True), sw=1.5, fill=CORAL))
    parts.append(path_el(d_pts(star_pts(580, 80, 8, 3.4, rng, jitter=0.8), True), sw=1.4))
    label = "Hand-drawn sketch of the planned Nomad Visa Database, a playful mock-up, not a real interface or data."
    return svg_wrap("0 0 860 520", label, "rough-visas", 44, "\n".join(parts), scale=6.2)


def draw_relocation():
    rng = random.Random(47)
    parts = []
    # wobbly ground / path
    path_pts = wobble_seg((70, 390), (700, 250), rng, amp=14, n=22)
    # hand-drawn dashes along the path
    dashes = []
    i = 0
    while i < len(path_pts) - 1:
        take = rng.randint(1, 2)
        chunk = path_pts[i : i + take + 1]
        dashes.append(path_el(d_pts(chunk), sw=2.3))
        i += take + rng.randint(1, 2)
    parts += dashes
    # stick figure + suitcase
    fig, hand = stick_figure(200, 400, rng, scale=1.15, lean=16)
    parts.append(fig)
    parts.append(suitcase(hand[0] + 28, hand[1] + 8, rng, scale=0.95, rot=-14))
    # destination cluster
    parts.append(coral_blob(690, 175, 95, 70, rng, opacity=0.5))
    parts.append(house(640, 230, rng, w=72, h=52, rot=-6))
    parts.append(house(730, 245, rng, w=62, h=46, rot=5))
    parts.append(pin(690, 175, rng, scale=1.15))
    # signpost along the way
    parts.append(signpost(420, 355, rng, h=120))
    # a tilted flyer / sticky note, not a UI card
    flyer = paper(70, 80, 150, 130, rng, rot=-11, scribbles=True)
    parts.append(flyer)
    # pushpin on the flyer
    parts.append(pin(100, 95, rng, scale=0.55))
    # stars and arrow toward the place
    parts.append(arrow(500, 200, 620, 170, rng, sw=2.2, head=15))
    parts.append(path_el(d_pts(star_pts(780, 90, 12, 5, rng, jitter=1.1), True), sw=1.5, fill=CORAL))
    parts.append(path_el(d_pts(star_pts(560, 100, 8, 3.3, rng, jitter=0.8), True), sw=1.4))
    # little sparkle
    parts.append(path_el(d_pts(wobble_seg((140, 60), (154, 62), rng, 1.2, 3)), sw=1.8))
    parts.append(path_el(d_pts(wobble_seg((147, 53), (147, 70), rng, 1.2, 3)), sw=1.8))
    label = "Hand-drawn sketch of the planned Relocation Programs page, a playful mock-up, not a real interface or data."
    return svg_wrap("0 0 860 520", label, "rough-relo", 63, "\n".join(parts), scale=6.3)


def main():
    (OUT / "index.svg").write_text(draw_index())
    (OUT / "visas.svg").write_text(draw_visas())
    (OUT / "relocation-programs.svg").write_text(draw_relocation())
    print("wrote", OUT / "index.svg", OUT / "visas.svg", OUT / "relocation-programs.svg")


if __name__ == "__main__":
    main()
