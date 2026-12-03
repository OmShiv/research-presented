"""Fill the figure placeholders in index.src.html and write the deck's index.html.

Usage (from the deck folder):
  python3 -I _build/build.py _build/index.src.html _build/reid_series.json index.html

Reads _build/qr_arxiv.json (written by make_qr.py) for the QR code on the last slide.
Every figure is inline SVG in one flat style: filled shapes with no outlines, large corner
radii, pill chips, squircle icon tiles with white glyphs, and 4px connectors with round caps
and chevron heads. Colours carry meaning: blue for SIF and the vendor, grey for what the
publisher owns, red for blocked or never leaves, green for kept, orange for naive or partial,
indigo for the privacy mechanism.
"""
import json, math, os, sys

SRC, REID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(SRC))

# iOS system colours (light), with darker text inks that pass WCAG AA on their tints
LABEL, SEC, TER = "#1C1C1E", "#636366", "#48484A"
BG, G1, G2, G3, G4 = "#F2F2F7", "#EBEBF0", "#E5E5EA", "#D1D1D6", "#77777C"  # G4: connectors, 3:1 or more on BG
BLUE, BLUE_DEEP, BLUE_INK, BLUE_T, BLUE_T2 = "#007AFF", "#0060DF", "#0051C7", "#DBECFF", "#C2DFFF"
INDIGO, INDIGO_INK, INDIGO_T = "#5856D6", "#3634A3", "#E8E7F9"
PURPLE = "#AF52DE"
RED, RED_INK, RED_T = "#FF3B30", "#C5141C", "#FFE4E2"
ORANGE, ORANGE_INK, ORANGE_T = "#FF9500", "#B04400", "#FFF0DB"
YELLOW = "#FFCC00"
GREEN, GREEN_INK, GREEN_T = "#34C759", "#1F7A35", "#E3F7E8"
TEAL, CYAN, MINT, PINK = "#30B0C7", "#32ADE6", "#00C7BE", "#FF2D55"
WHITE = "#FFFFFF"
R_CARD, R_REGION, R_TILE = 32, 36, 0.28   # card radius, region radius, tile radius as a share of size


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=22, fill=LABEL, weight=None, anchor=None, mono=False, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="mono"' if mono else ""
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}"{w}{a}{c}{extra}>{esc(s)}</text>'


with open(os.path.join(HERE, "googlesans_widths.json"), encoding="utf-8") as _fh:
    WIDTHS = json.load(_fh)  # Google Sans advance widths per weight, in thousandths of the size (make_widths.py)


def tw(s, size=22, mono=False, weight=400):
    """Text width for layout: Google Sans advances for sans text, a flat estimate for monospace."""
    if mono:
        return len(s) * size * 0.6
    table = WIDTHS[min(WIDTHS, key=lambda w: abs(int(w) - weight))]
    return sum(table.get(ch, 600) for ch in s) * size / 1000


def box(x, y, w, h, fill, rx=R_CARD, extra=""):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{fill}"{extra}/>'


def pill(x, y, s, fill, ink, size=22, weight=600, mono=False, h=40, padx=18):
    w = tw(s, size, mono, weight) + 2 * padx
    return box(x, y, w, h, fill, h / 2) + text(x + padx, y + h / 2 + size * 0.36, s, size, ink, weight, mono=mono), w


def line(x1, y1, x2, y2, stroke=LABEL, sw=4, dash=None, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')


def arrow(x1, y1, x2, y2, color=G4, sw=4, head=13, both=False):
    """A thick connector with round caps and a rounded chevron head (no SVG markers)."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    a = math.radians(40)

    def chev(tx, ty, ux, uy):
        bx, by = -ux, -uy
        p1 = (tx + head * (bx * math.cos(a) - by * math.sin(a)), ty + head * (bx * math.sin(a) + by * math.cos(a)))
        p2 = (tx + head * (bx * math.cos(a) + by * math.sin(a)), ty + head * (-bx * math.sin(a) + by * math.cos(a)))
        return (f'<path d="M{f(p1[0])},{f(p1[1])} L{f(tx)},{f(ty)} L{f(p2[0])},{f(p2[1])}" fill="none" '
                f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')
    sx, sy = (x1 + ux * sw * 0.6, y1 + uy * sw * 0.6) if both else (x1, y1)
    ex, ey = x2 - ux * sw * 0.6, y2 - uy * sw * 0.6
    out = [line(sx, sy, ex, ey, color, sw), chev(x2, y2, ux, uy)]
    if both:
        out.append(chev(x1, y1, -ux, -uy))
    return "".join(out)


def badge(cx, cy, ok, r=14):
    """Filled circle with a white check or cross drawn as strokes."""
    c = GREEN if ok else RED
    s = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{c}"/>'
    w = max(2.4, r * 0.2)
    if ok:
        d = f"M{f(cx - r * .42)},{f(cy + r * .02)} L{f(cx - r * .1)},{f(cy + r * .34)} L{f(cx + r * .45)},{f(cy - r * .32)}"
    else:
        k = r * .34
        d = f"M{f(cx - k)},{f(cy - k)} L{f(cx + k)},{f(cy + k)} M{f(cx + k)},{f(cy - k)} L{f(cx - k)},{f(cy + k)}"
    return s + (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{f(w)}" stroke-linecap="round" '
                f'stroke-linejoin="round"/>')


def svg(w, h, label, body, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title>{body}</svg>')


# ---------------------------------------------------------------- glyphs on a 48px grid
def _dots(pts, r, color):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="none"/>' for x, y in pts)


def glyph_body(name, color):
    if name == "cookie":
        return ('<path d="M24 6 A18 18 0 1 0 42 24 Q36 25 33.5 20.5 Q28 19 27.5 13 Q23.5 10.5 24 6 Z"/>'
                + _dots([(17, 19), (25, 31), (15, 31), (32, 29), (21, 24)], 2.6, color))
    if name == "browser":
        return ('<rect x="5" y="9" width="38" height="30" rx="6"/><path d="M5 17 H43"/>'
                + _dots([(10.5, 13), (15, 13), (19.5, 13)], 1.6, color))
    if name == "tag":
        return '<path d="M9 9 L25 9 L41 25 L25 41 L9 25 Z"/><circle cx="17.5" cy="17.5" r="3.2"/>'
    if name == "building":
        w = "".join(f'<rect x="{x}" y="{y}" width="4" height="4" rx="1"/>' for x in (16, 22, 28) for y in (12, 19, 26))
        return f'<rect x="11" y="6" width="26" height="36" rx="3"/>{w}<path d="M21 42 V35 H27 V42"/>'
    if name == "house":
        return '<path d="M7 23 L24 9 L41 23"/><path d="M12 20 V41 H36 V20"/><path d="M20 41 V30 H28 V41"/>'
    if name == "profile":
        return ('<rect x="4" y="9" width="40" height="30" rx="6"/><circle cx="16" cy="20" r="5"/>'
                '<path d="M8 34 Q16 25 24 34"/><path d="M29 18 H39 M29 24 H37 M29 30 H35"/>')
    if name == "monitor":
        return '<rect x="6" y="9" width="36" height="24" rx="4"/><path d="M24 33 V39 M16 40 H32"/>'
    if name == "globe":
        return ('<circle cx="24" cy="24" r="17"/><ellipse cx="24" cy="24" rx="7.5" ry="17"/>'
                '<path d="M7 24 H41"/>')
    if name == "clock":
        return '<circle cx="24" cy="24" r="17"/><path d="M24 13 V24 L31 28"/>'
    if name == "calendar":
        return ('<rect x="7" y="11" width="34" height="30" rx="5"/><path d="M7 19 H41 M16 7 V14 M32 7 V14"/>'
                + _dots([(15, 27), (24, 27), (33, 27), (15, 34), (24, 34)], 2.1, color))
    if name == "wifi":
        return ('<path d="M8 20 Q24 6 40 20 M13 26 Q24 16 35 26 M18 32 Q24 27 30 32"/>'
                + _dots([(24, 38)], 2.8, color))
    if name == "plug":
        return '<path d="M19 6 V15 M29 6 V15"/><rect x="14" y="15" width="20" height="13" rx="4"/><path d="M24 28 V34 Q24 41 31 41 H40"/>'
    if name == "noplug":
        return ('<path d="M19 6 V15 M29 6 V15"/><rect x="14" y="15" width="20" height="13" rx="4"/>'
                '<path d="M24 28 V34 Q24 41 31 41 H40"/><path d="M8 41 L40 7"/>')
    if name == "calendar-check":
        return '<rect x="7" y="11" width="34" height="30" rx="5"/><path d="M7 19 H41 M16 7 V14 M32 7 V14 M17 30 L22 35 L31 25"/>'
    if name == "shield":
        return '<path d="M24 6 L39 12 V23 Q39 36 24 42 Q9 36 9 23 V12 Z"/><path d="M17 24 L22 29 L31 19"/>'
    if name == "sigma":
        return '<path d="M35 10 H13 L25 24 L13 38 H35"/>'
    raise KeyError(name)


def glyph(name, x, y, size=48, color=LABEL, sw=2.5):
    s = size / 48
    return (f'<g transform="translate({f(x)},{f(y)}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw / s:.2f}" stroke-linecap="round" stroke-linejoin="round">{glyph_body(name, color)}</g>')


def tile(name, x, y, size, color, sw=None):
    """Squircle tile in a solid colour with a white glyph, like an iOS settings icon."""
    inner = size * 0.66
    sw = sw or max(2.2, size * 0.05)
    return box(x, y, size, size, color, size * R_TILE) + glyph(name, x + (size - inner) / 2, y + (size - inner) / 2,
                                                                 inner, "#fff", sw)


def die(x, y, size, color):
    p = size / 48
    s = box(x, y, size, size, color, size * R_TILE)
    for cx, cy in ((15, 15), (33, 15), (24, 24), (15, 33), (33, 33)):
        s += f'<circle cx="{f(x + cx * p)}" cy="{f(y + cy * p)}" r="{f(3.6 * p)}" fill="#fff"/>'
    return s


def tile_svg(name, color, size=60, x_badge=True):
    b = tile(name, 0, 6, size - 6, color)
    if x_badge:
        b += f'<circle cx="{size - 13}" cy="13" r="13" fill="#fff"/>' + badge(size - 13, 13, False, 11)
    return f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">{b}</svg>'


# ---------------------------------------------------------------- slide 1: motif (white on the gradient)
def motif():
    """A browser window: page content on the left, the vendor frame on the right holding the sealed worker
    (two rings) around the model core (a small network on a white tile, with a lock). Only the noised
    label pill leaves the frame, across its bottom edge."""
    W, H = 420, 360
    WH = lambda a: f"rgba(255,255,255,{a})"
    o = [box(0, 0, W, H, WH(0.14), 36),
         # title bar: rounded top corners that follow the window, flat bottom
         f'<path d="M0 36 A36 36 0 0 1 36 0 H{W - 36} A36 36 0 0 1 {W} 36 V58 H0 Z" fill="{WH(0.12)}"/>']
    o += [f'<circle cx="{x}" cy="29" r="6.5" fill="{c}"/>' for x, c in ((30, "#FF5F57"), (51, "#FEBC2E"), (72, "#28C840"))]
    # address bar with a lock and a URL line
    o.append(box(100, 16, 220, 26, WH(0.20), 13))
    o.append(box(116, 28, 10, 8, WH(0.85), 2))
    o.append(f'<path d="M118 28 V25.5 A3 3 0 0 1 124 25.5 V28" fill="none" stroke="{WH(0.85)}" stroke-width="2"/>')
    o.append(box(134, 26, 120, 6, WH(0.50), 3))
    o += [f'<circle cx="{x}" cy="29" r="3" fill="{WH(0.5)}"/>' for x in (366, 378, 390)]
    # page content: headline, text lines, an image card, more lines
    o.append(box(24, 82, 120, 14, WH(0.55), 7))
    for y, w in ((108, 144), (125, 126), (142, 136)):
        o.append(box(24, y, w, 9, WH(0.28), 4.5))
    o.append(box(24, 166, 144, 86, WH(0.20), 18))
    o.append(f'<circle cx="52" cy="190" r="9" fill="{WH(0.55)}"/>')
    o.append(f'<path d="M38 240 L74 206 L96 225 L118 204 L154 240 Z" fill="{WH(0.34)}" stroke="{WH(0.34)}" '
             f'stroke-width="6" stroke-linejoin="round"/>')
    for y, w in ((270, 132), (287, 104), (304, 120)):
        o.append(box(24, y, w, 9, WH(0.28), 4.5))
    # vendor frame (the ad slot) with its origin tag
    o.append(box(188, 78, 208, 254, WH(0.22), 28))
    o.append(box(204, 92, 92, 22, WH(0.9), 11))
    o.append(f'<circle cx="217" cy="103" r="5" fill="{BLUE}"/>')
    o.append(box(228, 100, 54, 6, "rgba(0,122,255,0.45)", 3))
    # sealed worker: two rings around the core
    cx, cy = 292, 206
    o.append(f'<circle cx="{cx}" cy="{cy}" r="74" fill="{WH(0.14)}"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="57" fill="{WH(0.20)}"/>')
    # model core: a small network on a white tile
    o.append(box(cx - 40, cy - 40, 80, 80, WHITE, 24))
    L1, L2, L3 = [(cx - 22, cy - 18), (cx - 22, cy), (cx - 22, cy + 18)], [(cx, cy - 10), (cx, cy + 10)], [(cx + 22, cy)]
    for a in L1:
        for b in L2:
            o.append(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="rgba(0,122,255,0.35)" stroke-width="2"/>')
    for b in L2:
        o.append(f'<path d="M{b[0]} {b[1]} L{L3[0][0]} {L3[0][1]}" stroke="rgba(88,86,214,0.40)" stroke-width="2"/>')
    o += [f'<circle cx="{x}" cy="{y}" r="5" fill="{BLUE}"/>' for x, y in L1]
    o += [f'<circle cx="{x}" cy="{y}" r="5" fill="{INDIGO}"/>' for x, y in L2]
    o += [f'<circle cx="{x}" cy="{y}" r="6" fill="{ORANGE}"/>' for x, y in L3]
    # lock badge on the tile's corner
    lx, ly = cx + 38, cy - 38
    o.append(f'<circle cx="{lx}" cy="{ly}" r="15" fill="{BLUE}"/>')
    o.append(box(lx - 6, ly - 2, 12, 9, WHITE, 2))
    o.append(f'<path d="M{lx - 3.5} {ly - 2} V{ly - 5} A3.5 3.5 0 0 1 {lx + 3.5} {ly - 5} V{ly - 2}" fill="none" '
             f'stroke="#fff" stroke-width="2.2"/>')
    # the only output: a short noised label that crosses the frame's bottom edge
    o.append(f'<path d="M{cx} {cy + 46} V{cy + 104}" stroke="{WH(0.85)}" stroke-width="3.5" stroke-linecap="round" '
             f'stroke-dasharray="0.1 9"/>')
    o.append(box(cx - 52, 318, 104, 32, WHITE, 16))
    for i, c in enumerate((BLUE, BLUE, ORANGE, BLUE)):
        o.append(f'<circle cx="{cx - 33 + i * 22}" cy="334" r="6.5" fill="{c}"/>')
    return svg(W, H, "Motif: a browser page holding a vendor frame, which holds a sealed worker around a small "
               "model behind a lock; only a short noised label leaves the frame.", "".join(o), "motif")


# ---------------------------------------------------------------- slide 2: the identity join, breaking
def join():
    W, H = 1408, 196
    o = [text(0, 24, "How it was learned: matching your identity", 22, SEC, 700)]
    o.append(box(0, 46, 440, 150, WHITE, R_CARD))
    o.append(tile("cookie", 30, 79, 84, ORANGE))
    o.append(text(140, 113, "A cookie on the", 26, LABEL, 700))
    o.append(text(140, 147, "site you read", 26, LABEL, 700))
    o.append(box(968, 46, 440, 150, WHITE, R_CARD))
    o.append(tile("profile", 998, 79, 84, INDIGO))
    o.append(text(1108, 113, "A profile at a platform", 26, LABEL, 700))
    o.append(text(1108, 147, "that knows your job", 26, LABEL, 700))
    y = 121
    o.append(line(470, y, 652, y, G4, 8))
    o.append(line(756, y, 938, y, G4, 8))
    o.append(f'<path d="M652,{y} L664,{y - 10} M652,{y} L666,{y + 8}" stroke="{G4}" stroke-width="5" stroke-linecap="round"/>')
    o.append(f'<path d="M756,{y} L744,{y + 10} M756,{y} L742,{y - 8}" stroke="{G4}" stroke-width="5" stroke-linecap="round"/>')
    o.append(badge(704, y, False, 22))
    o.append(text(704, y - 40, "joined to the same person", 22, SEC, 600, "middle"))
    o.append(text(704, y + 58, "this join is breaking", 22, RED_INK, 700, "middle"))
    return svg(W, H, "Diagram: a cookie on the site you read was joined to a profile at a platform that knows your "
               "job. The link between them is broken.", "".join(o))


# ---------------------------------------------------------------- slide 3: the device region
def device():
    W, H = 1408, 440
    o = []
    o.append(box(0, 0, 1100, 440, RED_T, R_REGION))
    o.append(pill(28, 18, "Your device: signals and the exact guess stay here", RED, WHITE, 22, 700, h=40)[0])
    o.append(box(28, 74, 1044, 340, WHITE, 28))
    o.append(f'<path d="M28,114 V102 Q28,74 56,74 H1044 Q1072,74 1072,102 V114 Z" fill="{BG}"/>')
    for x, c in ((54, "#FF5F57"), (76, "#FEBC2E"), (98, "#28C840")):
        o.append(f'<circle cx="{x}" cy="94" r="7" fill="{c}"/>')
    o.append(text(124, 102, "the page you are reading", 22, SEC))

    def step(cx, n, title):
        return (f'<circle cx="{cx + 16}" cy="150" r="16" fill="{BLUE}"/>' + text(cx + 16, 158, n, 22, WHITE, 700, "middle")
                + text(cx + 42, 158, title, 22, LABEL, 700))
    o.append(step(52, "1", "Signals it already has"))
    sig = (("monitor", "screen size", BLUE), ("globe", "languages", TEAL), ("clock", "time zone", ORANGE),
           ("calendar", "time of week", RED), ("browser", "browser type", INDIGO), ("wifi", "network hint", GREEN))
    for i, (ic, lab, c) in enumerate(sig):
        y = 180 + i * 38
        o.append(tile(ic, 54, y, 30, c, 2.0))
        o.append(text(98, y + 23, lab, 22, LABEL))
    o.append(arrow(330, 296, 388, 296, G4, 4))

    vals = ["Director", "Engineering", "501 to 5,000 staff", "Software"]
    o.append(step(404, "2", "A coarse guess"))
    o.append(text(404, 188, "for example", 22, SEC))
    for i, s in enumerate(vals):
        o.append(pill(404, 202 + i * 48, s, BLUE_T, BLUE_INK, 22, 600)[0])
    o.append(step(786, "3", "Blurred on purpose"))
    o.append(text(786, 188, "same swap on every visit", 22, SEC))
    for i, s in enumerate(["Manager"] + vals[1:]):
        p, w = pill(786, 202 + i * 48, s, ORANGE_T if i == 0 else BLUE_T, ORANGE_INK if i == 0 else BLUE_INK, 22, 600)
        o.append(p)
        if i == 0:
            o.append(text(786 + w + 12, 229, "swapped", 22, ORANGE_INK, 700))
    o.append(arrow(672, 296, 772, 296, G4, 4))
    o.append(die(696, 270, 52, PURPLE))
    # only the blurred label leaves the device
    o.append(arrow(1052, 296, 1132, 296, BLUE, 5, 15))
    o.append(box(1140, 170, 268, 252, WHITE, R_CARD))
    o.append(text(1170, 216, "Ad auction", 28, LABEL, 700))
    o.append(text(1170, 258, "gets one", 22, SEC))
    o.append(text(1170, 288, "blurred label", 22, SEC))
    o.append(text(1170, 344, "no name,", 24, BLUE_INK, 700))
    o.append(text(1170, 376, "no ID", 24, BLUE_INK, 700))
    return svg(W, H, "Diagram: inside a red-tinted region marked your device, the browser reads signals it already "
               "has (screen size, languages, time zone, time of week, browser type, a network hint), makes a coarse "
               "guess such as Director, Engineering, 501 to 5,000 staff, Software, and blurs it: a die swaps one "
               "value, the same way on every visit. Only the blurred label leaves the region for the ad auction, "
               "with no name and no ID.", "".join(o))


# ---------------------------------------------------------------- slide 4: nested tiers
def tiers():
    W, H = 1408, 566
    o = []
    o.append(box(940, 0, 420, 74, BLUE_T, 24))
    o.append(text(964, 33, "Vendor origin", 24, BLUE_INK, 700))
    o.append(text(964, 61, "hash-pinned model, IP context", 22, LABEL))
    # T0: the publisher page holds everything
    o.append(box(0, 104, 1408, 382, G2, R_REGION))
    o.append(text(32, 150, "T0 · Publisher page", 26, LABEL, 700))
    o.append(text(32, 182, "publisher's CSP · small, pinned", 22, SEC))
    for i, s in enumerate(("Prebid plug-in, SRI-pinned", "reads consent, SharedID")):
        y = 238 + i * 36
        o.append(f'<circle cx="40" cy="{y - 7}" r="4.5" fill="{G4}"/>')
        o.append(text(54, y, s, 22, LABEL))
    o.append(pill(150, 348, "noised label", BLUE, WHITE, 22, 700, h=42, padx=24)[0])
    # T1 inside T0
    o.append(box(420, 134, 966, 330, BLUE_T, 30))
    o.append(text(448, 178, "T1 · Bridge iframe", 26, LABEL, 700))
    o.append(text(448, 208, "vendor origin, vendor's own headers · small, pinned", 22, SEC))
    # the never-leaves region inside T1
    o.append(box(436, 226, 934, 222, RED_T, 24))
    for i, s in enumerate(("reads device signals", "applies the noise", "checks T2's output")):
        y = 286 + i * 36
        o.append(f'<circle cx="466" cy="{y - 7}" r="4.5" fill="{G4}"/>')
        o.append(text(480, y, s, 22, LABEL))
    # T2 inside T1: the deepest fill
    o.append(box(822, 242, 532, 170, BLUE_DEEP, 22))
    o.append(text(850, 284, "T2 · Sealed worker", 26, WHITE, 700))
    o.append(text(850, 318, "default-src 'none'", 22, WHITE, 700, mono=True))
    o.append(text(850, 356, "runs the Wasm model", 22, WHITE))
    o.append(text(850, 390, "megabytes, updated weekly", 22, WHITE))
    o.append(tile("noplug", 1300, 256, 40, RED))
    o.append(text(1288, 284, "no network", 22, WHITE, 700, "end"))
    o.append(pill(452, 424, "never leaves: device signals, fused signals, raw model output", WHITE, RED_INK, 22, 700, h=40)[0])
    # the only two network paths
    o.append(arrow(1150, 76, 1150, 130, BLUE, 5, 14))
    o.append(tile("plug", 1138, 148, 36, BLUE))
    o.append(text(1184, 175, "vendor fetch only", 22, BLUE_INK, 700))
    o.append(arrow(452, 369, 352, 369, BLUE, 5, 14))
    o.append(arrow(255, 392, 255, 498, BLUE, 5, 14))
    o.append(tile("plug", 196, 423, 36, BLUE))
    o.append(text(186, 450, "bid request", 22, BLUE_INK, 700, "end"))
    o.append(box(70, 504, 370, 62, WHITE, 31))
    o.append(text(255, 543, "Bid stream → B2B buyer", 22, LABEL, 700, "middle"))
    return svg(W, H, "Nested tiers. T0, the publisher page with its own CSP, holds a pinned Prebid plug-in. Inside it, "
               "T1 is the bridge iframe on the vendor origin with the vendor's own headers; it reads device signals "
               "and applies the noise. Inside T1, T2 is the sealed worker with default-src none and no network; it "
               "runs the Wasm model. A red region inside T1 marks what never leaves: device signals, fused signals "
               "and the raw model output. The only network paths are the vendor fetch into T1 and the noised label "
               "out of T0 in the bid request.", "".join(o))


# ---------------------------------------------------------------- slide 5: who writes each context's policy
def contexts():
    W, H = 920, 566
    o = []
    o.append(box(0, 0, 920, 566, G2, R_REGION))
    o.append(text(28, 44, "Publisher page", 26, LABEL, 700))
    o.append(text(224, 44, "· publisher writes the policy", 22, SEC))
    kids = [(("<script>, eval,", "WebAssembly.compile"), "same policy as the page"),
            (("srcdoc, about:blank,", "blob:, data: frames"), "page's policy, cloned"),
            (("worker made from", "the page"), "page's policy, or gated by it")]
    for i, ((a, b), tag) in enumerate(kids):
        y = 74 + i * 161
        o.append(box(24, y, 332, 150, G3, 26))
        o.append(text(48, y + 42, a, 22, LABEL, 600, mono=True))
        o.append(text(48, y + 72, b, 22, LABEL, 600, mono=True))
        o.append(text(48, y + 122, tag, 22, TER, 700))
    # the navigated cross-origin iframe
    o.append(box(376, 74, 520, 468, BLUE_T, 30))
    o.append(text(404, 116, "iframe navigated to the vendor's origin", 22, LABEL, 700))
    o.append(text(404, 146, "vendor writes the policy · T1", 22, BLUE_INK, 700))
    cx, cy, rx, ry = 636, 369, 200, 153
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{RED_T}"/>')
    o.append(box(cx - 138, cy - 52, 276, 104, BLUE_DEEP, 24))
    o.append(text(cx, cy - 12, "T2 · sealed worker", 22, WHITE, 700, "middle"))
    o.append(text(cx, cy + 26, "default-src 'none'", 22, WHITE, 700, "middle", mono=True))
    apis = [(270, "importScripts"), (312, "WebSocket"), (352, "XHR"), (28, "beacon"), (64, "navigation"),
            (116, "WebRTC"), (152, "import()"), (188, "fetch"), (222, "EventSource")]
    boxes = []
    for ang, name in apis:
        a = math.radians(ang)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        w = tw(name, 22, weight=600) + 52
        x0, y0 = px - w / 2, py - 19
        boxes.append((x0, y0, x0 + w, y0 + 38, name))
        o.append(box(x0, y0, w, 38, WHITE, 19))
        k = 5.5
        o.append(f'<path d="M{f(x0 + 18 - k)},{f(py - k)} L{f(x0 + 18 + k)},{f(py + k)} M{f(x0 + 18 + k)},{f(py - k)} '
                 f'L{f(x0 + 18 - k)},{f(py + k)}" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>')
        o.append(text(x0 + 34, py + 8, name, 22, RED_INK, 600))
    for i in range(len(boxes)):  # layout guard: pills must not overlap and must stay inside the iframe region
        a = boxes[i]
        assert a[0] >= 382 and a[2] <= 892 and a[1] >= 156 and a[3] <= 538, a
        for b in boxes[i + 1:]:
            assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b)
    return svg(W, H, "Nested contexts on a publisher page. Script in the page, srcdoc, about:blank, blob: and data: "
               "frames, and workers made from the page all keep the page's policy or are gated by it. Only the "
               "iframe navigated to the vendor's origin gets a policy the vendor writes. Inside it, the sealed worker "
               "with default-src none is ringed by its blocked network APIs: fetch, XHR, WebSocket, EventSource, "
               "beacon, importScripts, import(), navigation and WebRTC.", "".join(o))


# ---------------------------------------------------------------- slide 6: the 40-person firm
def firm():
    W, H = 1408, 336
    o = []

    def chip(x, y, label, kept):
        w, h = 296, 52
        if kept:
            s = box(x, y, w, h, GREEN_T, h / 2) + badge(x + 28, y + h / 2, True, 14)
            s += text(x + 54, y + 34, label, 24, LABEL, 600)
        else:
            s = box(x, y, w, h, BG, h / 2) + badge(x + 28, y + h / 2, False, 14)
            s += text(x + 54, y + 34, label, 24, SEC)
            s += line(x + 52, y + h / 2, x + 56 + tw(label, 24), y + h / 2, RED, 2.5)
        return s

    def panel(x0, ic, color, title, sub, kept, result, rcolor):
        s = box(x0, 0, 684, 336, WHITE, R_CARD)
        s += tile(ic, x0 + 32, 28, 72, color)
        s += text(x0 + 128, 62, title, 28, LABEL, 700)
        s += text(x0 + 128, 96, sub, 22, SEC)
        for i, ax in enumerate(("Industry", "Seniority", "Function", "Size")):
            s += chip(x0 + 32 + (i % 2) * 320, 128 + (i // 2) * 68, ax, kept[i])
        s += text(x0 + 32, 304, result, 26, rcolor, 700)
        return s
    o.append(panel(0, "building", INDIGO, "40-person firm", "office network, k = 30", (True, False, False, False),
                   "Sends industry only", RED_INK))
    o.append(panel(724, "house", TEAL, "Same person at home", "home network, k = 30", (True, True, True, True),
                   "May send all four axes", GREEN_INK))
    return svg(W, H, "Example with k = 30. A 40-person firm on its office network sends industry only; seniority, "
               "function and size are suppressed. The same person at home may send all four axes.", "".join(o))


# ---------------------------------------------------------------- slide 7: the memoised coin
def coin():
    W, H = 720, 400
    o = [text(0, 24, "coin r = PRF(ID ‖ axis ‖ value), keyed per site", 22, INDIGO_INK, 700, mono=True)]
    rows = [("Request 1", "ID A", "r", "director", "keep"),
            ("Request 2, same ID", "ID A", "r", "director", "same"),
            ("New ID, after a reset", "ID B", "r'", "new draw", "new")]
    for i, (lab, idv, r, out, kind) in enumerate(rows):
        yc = 114 + i * 124
        o.append(text(0, yc - 34, lab, 22, SEC, 700))
        x = 0
        for s in (idv, "seniority", "director"):
            hl = s.startswith("ID")
            p, w = pill(x, yc - 20, s, BLUE_T if hl else WHITE, BLUE_INK if hl else LABEL, 22, 700 if hl else 600,
                        mono=True, h=40, padx=12)
            o.append(p)
            x += w + 6
        o.append(arrow(x + 2, yc, x + 26, yc, G4, 4, 10))
        xp = x + 32
        o.append(box(xp, yc - 22, 70, 44, INDIGO, 22))
        o.append(text(xp + 35, yc + 8, "PRF", 22, WHITE, 700, "middle", mono=True))
        o.append(arrow(xp + 76, yc, xp + 100, yc, G4, 4, 10))
        cxn = xp + 126
        o.append(f'<circle cx="{f(cxn)}" cy="{yc}" r="23" fill="{YELLOW}"/>')
        o.append(text(cxn, yc + 8, r, 22, LABEL, 700, "middle", mono=True))
        o.append(arrow(cxn + 29, yc, cxn + 50, yc, G4, 4, 10))
        xo = cxn + 56
        fill, ink = (ORANGE_T, ORANGE_INK) if kind == "new" else (BLUE_T, BLUE_INK)
        p, w = pill(xo, yc - 20, out, fill, ink, 22, 700, mono=True, h=40, padx=12)
        o.append(p)
        if kind == "same":
            o.append(text(xo + w / 2, yc - 34, "= identical", 22, GREEN_INK, 700, "middle"))
        assert xo + w <= W, (xo + w, W)
    return svg(W, H, "Memoised coin. Request 1 and request 2 carry the same ID, axis and true value, so the PRF gives "
               "the same coin and the same output. A new ID, after a reset, gives an independent draw.", "".join(o))


# ---------------------------------------------------------------- slide 8: re-identification
def reid_series(data):
    mech = {m["name"]: m for m in data["mechs"]}
    return (data["centers"], mech["Organisation only (baseline)"]["series"], mech["Unnoised (S,F)"]["series"],
            [m for k, m in mech.items() if k.startswith("Value-dependent")][0]["series"],
            mech["Definition 1, $\\varepsilon$=3"]["series"], mech["Definition 1, $\\varepsilon$=2"]["series"])


def reid(data):
    W, H = 820, 526
    L, Rr, T, B = 100, 796, 50, 434
    LMAX = math.log10(50000)

    def X(n):
        return L + (Rr - L) * math.log10(n) / LMAX

    def Y(v):
        return B - (B - T) * v
    centers, base, clear, naive, sif3, sif2 = reid_series(data)
    o = [text(L, 24, "closed form over 150,000 employees", 22, SEC)]
    for v in (0, .25, .5, .75, 1):
        o.append(line(L, Y(v), Rr, Y(v), G3 if not v else G2, 2 if not v else 1.5, cap="round"))
        o.append(text(L - 14, Y(v) + 8, f"{int(v * 100)}%", 22, SEC, anchor="end"))
    for n, s in ((1, "1"), (10, "10"), (100, "100"), (1000, "1,000"), (10000, "10,000")):
        o.append(text(X(n), B + 34, s, 22, SEC, anchor="middle"))
    o.append(text((L + Rr) / 2, 512, "organisation size, employees (log scale)", 22, SEC, anchor="middle"))
    o.append(f'<text x="24" y="{(T + B) / 2}" font-size="22" fill="{SEC}" text-anchor="middle" '
             f'transform="rotate(-90 24 {(T + B) / 2})">employees unique in their organisation</text>')
    o.append(box(X(20), Y(0.06), X(2000) - X(20), Y(0) - Y(0.06), "rgba(255,149,0,0.10)", 8))

    def series_path(series, stroke, sw, dash, ttl, cap="round"):
        pts = [(X(c), Y(v)) for c, v in zip(centers, series) if v is not None]
        d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round" '
                f'stroke-linecap="{cap}"><title>{esc(ttl)}</title></path>')
    o.append(series_path(base, LABEL, 6, None, "Organisation only (baseline): 3.7% unique overall"))
    o.append(series_path(sif2, BLUE, 3, "1 8", "SIF rule, epsilon 2: 3.7% unique overall"))
    o.append(series_path(sif3, BLUE, 4, "12 8", "SIF rule, epsilon 3: 3.7% unique overall"))
    o.append(series_path(clear, RED, 4, "11 8", "Seniority and function in the clear: 16.3% unique overall"))
    o.append(series_path(naive, ORANGE, 5, "1 9", "Naive: value-dependent suppression, noise over all values: 4.5% unique overall"))
    o.append(text(292, 209, "Clear labels:", 22, LABEL, 700))
    o.append(text(292, 237, "seniority + function", 22, LABEL))
    o.append(text(184, 346, "one-person", 22, TER))
    o.append(text(184, 372, "firms", 22, TER))
    o.append(line(602, 366, 638, 366, LABEL, 6))
    o.append(line(604, 366, 636, 366, BLUE, 3, "8 6"))
    o.append(text(648, 374, "Baseline = SIF", 22, LABEL, 700))
    o.append(text(648, 402, "ε = 3 and ε = 2", 22, TER))
    return svg(W, H, "Line chart: share of employees unique within their organisation, by organisation size on a log "
               "scale from 1 to 50,000. Organisation only (baseline): unique only in one-person firms, 3.7% "
               "overall. Seniority and function in the clear: high in small firms, 16.3% overall and 75.8% in "
               "firms under 20. Naive suppression with noise over all values: a small bump in firms of 100 to 499, "
               "4.5% overall. SIF at epsilon 3 and 2 lies on the baseline, 3.7% overall.", "".join(o))


def inset(data):
    W, H = 476, 196
    IL, IR, IT, IB = 64, 464, 64, 160
    lo, hi = math.log10(20), math.log10(2000)

    def XI(n):
        return IL + (IR - IL) * (math.log10(n) - lo) / (hi - lo)

    def YI(v):
        return IB - (IB - IT) * v / 0.06
    centers, base, clear, naive, sif3, sif2 = reid_series(data)
    o = [text(0, 22, "Zoom: 20 to 2,000 staff, 0 to 6%", 22, LABEL, 700)]
    o.append(box(XI(100), IT - 4, XI(499) - XI(100), IB - IT + 8, ORANGE_T, 10))
    o.append(text((XI(100) + XI(499)) / 2, IT - 12, "100 to 499", 22, ORANGE_INK, 700, "middle"))
    for v in (0, .03, .06):
        o.append(line(IL, YI(v), IR, YI(v), G3 if not v else G2, 2 if not v else 1.5))
        o.append(text(IL - 10, YI(v) + 8, f"{int(round(v * 100))}%", 22, SEC, anchor="end"))
    for n, s in ((20, "20"), (100, "100"), (1000, "1,000")):
        o.append(text(XI(n), IB + 30, s, 22, SEC, anchor="middle"))

    def ipath(series):
        return "M" + " L".join(f"{f(XI(c))},{f(YI(v))}" for c, v in zip(centers, series) if 20 <= c <= 2000)
    o.append(f'<path d="{ipath(base)}" fill="none" stroke="{LABEL}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<path d="{ipath(sif3)}" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="12 8" stroke-linecap="round"/>')
    o.append(f'<path d="{ipath(naive)}" fill="none" stroke="{ORANGE}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>')
    for c, v in zip(centers, naive):
        if 20 <= c <= 2000:
            o.append(f'<circle cx="{f(XI(c))}" cy="{f(YI(v))}" r="6" fill="{ORANGE}" stroke="#fff" stroke-width="2.5"/>')
    o.append(text(IL + 8, IT + 26, "naive noise", 22, LABEL, 700))
    return svg(W, H, "Zoom on firms of 20 to 2,000 staff, 0 to 6% unique: naive noise rises in firms of 100 to 499 "
               "while the SIF rule stays on the zero baseline.", "".join(o))


# ---------------------------------------------------------------- slide 9: crawl
CRAWL_A, CRAWL_B = TEAL, BLUE


def crawl():
    W, H = 900, 522
    X0, SPAN = 350, 470
    o = [f'<circle cx="12" cy="17" r="10" fill="{CRAWL_A}"/>', text(32, 25, "Tranco top 10k (7,969)", 22, LABEL),
         f'<circle cx="342" cy="17" r="10" fill="{CRAWL_B}"/>', text(362, 25, "B2B and news publishers (431)", 22, LABEL)]
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 62, x, 474, G3 if not v else G2, 2 if not v else 1.5))
        o.append(text(x, 506, f"{v}%", 22, SEC, anchor="middle"))
    rows = [("Vendor frame permitted", "frame-src chain", 88.8, 86.8, True),
            ("Page Wasm blocked", "dynamic probe", 3.7, 4.9, False),
            ("SIF rescues", "Wasm blocked, frame permitted", 0.8, 1.6, False),
            ("SIF inert", "both blocked", 2.9, 3.2, False)]
    for i, (name, sub, a, b, hl) in enumerate(rows):
        gt = 74 + i * 102
        o.append(text(0, gt + 30, name, 24, LABEL, 700))
        o.append(text(0, gt + 60, sub, 22, SEC))
        for j, (v, c, who) in enumerate(((a, CRAWL_A, "Tranco top 10k"), (b, CRAWL_B, "B2B and news publishers"))):
            y = gt + 6 + j * 36
            hgt = 30
            w = max(SPAN * v / 100, 4)
            o.append(f'<rect x="{X0}" y="{y}" width="{f(w)}" height="{hgt}" rx="{f(min(hgt / 2, w / 2))}" fill="{c}">'
                     f'<title>{who}: {v}%</title></rect>')
            o.append(text(X0 + w + 12, y + 23, f"{v}%", 22, LABEL, 700 if hl else 600))
    return svg(W, H, "Bar chart of the CSP crawl, as a share of reachable sites, Tranco top 10k versus B2B and news "
               "publishers. Vendor frame permitted: 88.8% and 86.8%. Page WebAssembly blocked: 3.7% and 4.9%. SIF "
               "rescues (Wasm blocked, frame permitted): 0.8% and 1.6%. SIF inert (both blocked): 2.9% and 3.2%.",
               "".join(o))


# ---------------------------------------------------------------- slide 11: QR code
def qr():
    d = json.load(open(os.path.join(HERE, "qr_arxiv.json")))
    rows = d["rows"]
    n, quiet = len(rows), 4
    size = n + 2 * quiet
    runs = []
    for y, row in enumerate(rows):
        x = 0
        while x < n:
            if row[x] == "1":
                x2 = x
                while x2 < n and row[x2] == "1":
                    x2 += 1
                runs.append(f"M{x + quiet},{y + quiet}h{x2 - x}v1h{-(x2 - x)}z")
                x = x2
            else:
                x += 1
    return (f'<svg class="qr" width="200" height="200" viewBox="0 0 {size} {size}" shape-rendering="crispEdges" '
            f'role="img" aria-label="QR code linking to {esc(d["url"])}"><title>QR code: {esc(d["url"])}</title>'
            f'<rect width="{size}" height="{size}" fill="#fff"/><path d="{"".join(runs)}" fill="{LABEL}"/></svg>')


# ---------------------------------------------------------------- backup: per-cell
def percell():
    W, H = 1344, 440
    X0, SPAN = 400, 800
    o = [text(0, 28, "Probability that the true value is kept, at ε = 3", 24, LABEL, 700)]
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 56, x, 404, G3 if not v else G2, 2 if not v else 1.5))
        o.append(text(x, 434, f"{v}%", 22, SEC, anchor="middle"))
    rows = [("Size", "4 values", 87, INDIGO), ("Seniority", "5 values", 83, INDIGO), ("Function", "10 values", 69, INDIGO),
            ("Industry", "20 values", 51, INDIGO), ("Joint cell", "4,000 values", 0.5, RED)]
    for i, (name, sub, v, c) in enumerate(rows):
        y = 70 + i * 68
        o.append(text(0, y + 26, name, 26, LABEL, 700))
        o.append(text(170, y + 26, sub, 22, SEC))
        w = max(SPAN * v / 100, 4)
        o.append(box(X0, y, w, 36, c, min(18, w / 2)))
        o.append(text(X0 + w + 14, y + 27, f"{v}%", 24, LABEL, 700))
    return svg(W, H, "Bar chart at epsilon 3: per-axis noise keeps size 87%, seniority 83%, function 69%, industry "
               "51%; noise over the 4,000 joint cells keeps the true cell 0.5% of the time.", "".join(o))


# ---------------------------------------------------------------- backup: parties
def parties():
    W, H = 880, 566
    o = []
    o.append(box(330, 0, 290, 68, BLUE_T, 22))
    o.append(text(350, 29, "Vendor origin", 22, BLUE_INK, 700))
    o.append(text(350, 56, "model, IP context", 22, LABEL))
    o.append(box(0, 94, 640, 214, G2, 30))
    o.append(text(22, 128, "Browser on the publisher's site", 22, SEC))
    o.append(box(20, 146, 252, 144, WHITE, 22))
    o.append(text(40, 182, "T0 publisher page", 22, LABEL, 700))
    o.append(text(40, 214, "Prebid plug-in", 22, SEC))
    o.append(text(40, 244, "consent, SharedID", 22, SEC))
    o.append(box(360, 146, 260, 144, BLUE_T, 22))
    o.append(text(380, 182, "T1 + T2", 22, BLUE_INK, 700))
    o.append(text(380, 214, "device signals,", 22, LABEL))
    o.append(text(380, 244, "model, noise", 22, LABEL))
    o.append(arrow(475, 70, 475, 140, BLUE, 4, 12))
    o.append(arrow(356, 230, 278, 230, BLUE, 4, 12))
    o.append(text(317, 214, "label", 22, BLUE_INK, 700, "middle"))
    o.append(box(680, 94, 200, 214, G2, 30))
    o.append(text(698, 128, "Advertiser's site", 22, SEC))
    o.append(box(696, 146, 168, 144, WHITE, 22))
    o.append(text(712, 182, "Insight Tag", 22, LABEL, 700))
    o.append(text(712, 214, "li_fat_id", 22, SEC))
    o.append(text(712, 244, "(30 days)", 22, SEC))
    o.append(text(712, 274, "runs SIF again", 22, SEC))
    o.append(line(646, 200, 674, 200, RED, 4, "1 9"))
    o.append(badge(186, 352, False, 15))
    o.append(text(210, 360, "SharedID and li_fat_id are never joined", 22, RED_INK, 700))
    o.append(box(20, 420, 252, 86, WHITE, 26))
    o.append(text(40, 456, "SSP", 22, LABEL, 700))
    o.append(text(40, 488, "header bidding", 22, SEC))
    o.append(arrow(145, 296, 145, 414, BLUE, 4, 12))
    o.append(text(160, 398, "user.data", 22, BLUE_INK, 700, mono=True))
    o.append(box(500, 420, 380, 146, WHITE, 26))
    o.append(text(520, 456, "B2B DSP", 22, LABEL, 700))
    o.append(text(520, 488, "bids on the cohort", 22, SEC))
    o.append(text(520, 518, "li_fat_id → bid-time cohort", 22, SEC))
    o.append(text(520, 548, "floors: 300 total, 30/segment", 22, SEC))
    o.append(arrow(280, 462, 492, 462, G4, 4, 12, both=True))
    o.append(text(386, 446, "bid request / bid", 22, SEC, anchor="middle"))
    o.append(arrow(720, 414, 720, 314, G4, 4, 12))
    o.append(text(734, 374, "click", 22, SEC))
    o.append(arrow(860, 314, 860, 414, G4, 4, 12))
    o.append(text(846, 400, "conversion", 22, SEC, anchor="end"))
    return svg(W, H, "Parties and data flows: the vendor origin serves the model and IP context to T1 in the browser "
               "on the publisher's site; T1 and T2 pass only the noised label to T0, which sends it in OpenRTB "
               "user.data through the SSP to the B2B DSP. A click carries li_fat_id to the advertiser's site, whose "
               "Insight Tag stores it and returns it with the conversion. SharedID and li_fat_id are never joined.",
               "".join(o))


# ---------------------------------------------------------------- small icon tiles used in HTML
def tile_inline(name, color, size=56):
    return (f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">'
            f'{tile(name, 0, 0, size, color)}</svg>')


def main():
    src = open(SRC, encoding="utf-8").read()
    data = json.load(open(REID))
    parts = {"motif": motif(), "join": join(), "device": device(), "tiers": tiers(), "contexts": contexts(),
             "firm": firm(), "coin": coin(), "reid": reid(data), "inset": inset(data), "crawl": crawl(),
             "qr": qr(), "percell": percell(), "parties": parties()}
    for name, color in (("cookie", ORANGE), ("browser", CYAN), ("tag", PURPLE), ("building", INDIGO)):
        parts["iconx:" + name] = tile_svg(name, color, 64)
    for name, color in (("calendar-check", GREEN), ("sigma", ORANGE), ("shield", BLUE)):
        parts["tile:" + name] = tile_inline(name, color, 52)
    for k, v in parts.items():
        tag = f"<!--@svg:{k}-->"
        assert tag in src, k
        src = src.replace(tag, v)
    assert "<!--@svg:" not in src
    for ch in (chr(0x2014), chr(0x2013)):
        assert ch not in src, f"dash {hex(ord(ch))} found"
    open(OUT, "w", encoding="utf-8").write(src)
    print("wrote", OUT, len(src), "bytes")


main()
