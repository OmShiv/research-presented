"""Fill the figure placeholders in index.src.html and write the deck's index.html.

Usage (from the deck folder):
  python3 -I _build/build.py _build/index.src.html _build/reid_series.json index.html

Reads _build/qr_arxiv.json (written by make_qr.py) for the QR code on the last slide.
Every figure is inline SVG, drawn in one style: 2px outlines (3px for emphasis), radius 14,
one arrowhead shape, 2.5px line icons on a 48px grid.
"""
import json, math, os, sys

SRC, REID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(SRC))

INK, INK2, INK3 = "#15171c", "#3c424d", "#565d69"
LINE, LINE2 = "#d5d1c7", "#e6e3db"
ACC, ACC_INK, ACC_SOFT, ACC_LINE, ACC2 = "#1a5fd0", "#114aa8", "#e8effc", "#a9c2ef", "#7da2e6"
WARN, WARN_INK, WARN_SOFT = "#c1352b", "#a3291f", "#fcebe8"
AMB, AMB_INK, AMB_SOFT = "#c98400", "#8a5a00", "#fdf2dc"
GREEN = "#1e7b3c"
PAPER, BG = "#f3f1ec", "#f6f5f1"
PUB_FILL, PUB_LINE, PUB_INK = "#ebe7de", "#a8a293", "#5b564c"
R = 14            # corner radius for boxes
SW, SW_EM = 2, 3  # outline widths


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=22, fill=INK, weight=None, anchor=None, mono=False, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="mono"' if mono else ""
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}"{w}{a}{c}{extra}>{esc(s)}</text>'


def tw(s, size=22, mono=False, bold=False):
    """Rough text width for layout checks."""
    k = 0.6 if mono else (0.48 if bold else 0.46)
    return len(s) * size * k


def rect(x, y, w, h, fill="none", stroke=None, sw=SW, rx=R, dash=None, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}"{s}{d}{extra}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=SW, dash=None, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')


def arrow(x1, y1, x2, y2, color=INK2, sw=3, dash=None, hl=14, hw=7, both=False):
    """Line with explicit polygon arrowheads (no SVG markers, so cloned slides render)."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    ex, ey = x2 - ux * hl * 0.8, y2 - uy * hl * 0.8
    sx, sy = (x1 + ux * hl * 0.8, y1 + uy * hl * 0.8) if both else (x1, y1)
    out = [line(sx, sy, ex, ey, color, sw, dash, "butt")]

    def head(tx, ty, ux, uy):
        bx, by = tx - ux * hl, ty - uy * hl
        return (f'<path d="M{f(tx)},{f(ty)} L{f(bx + px * hw)},{f(by + py * hw)} '
                f'L{f(bx - px * hw)},{f(by - py * hw)} Z" fill="{color}"/>')
    out.append(head(x2, y2, ux, uy))
    if both:
        out.append(head(x1, y1, -ux, -uy))
    return "".join(out)


def badge(cx, cy, ok, r=13):
    c = GREEN if ok else WARN
    g = "✓" if ok else "✕"
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r}" fill="{c}"/>'
            + text(cx, cy + r * 0.45, g, round(r * 1.35), "#fff", 700, "middle"))


def svg(w, h, label, body, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title>{body}</svg>')


# ---------------------------------------------------------------- line icons (48px grid)
def _dots(pts, r, color):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="none"/>' for x, y in pts)


def icon_body(name, color):
    if name == "cookie":
        return ('<path d="M24 6 A18 18 0 1 0 42 24 Q36 25 33.5 20.5 Q28 19 27.5 13 Q23.5 10.5 24 6 Z"/>'
                + _dots([(17, 19), (25, 31), (15, 31), (32, 29), (21, 24)], 2.3, color))
    if name == "browser":
        return ('<rect x="5" y="9" width="38" height="30" rx="5"/><path d="M5 17 H43"/>'
                + _dots([(10, 13), (14.5, 13), (19, 13)], 1.5, color))
    if name == "tag":
        return '<path d="M8 8 L25 8 L42 25 L25 42 L8 25 Z"/><circle cx="17" cy="17" r="3.2"/>'
    if name == "building":
        w = "".join(f'<rect x="{x}" y="{y}" width="4" height="4" rx="0.6"/>' for x in (16, 22, 28) for y in (12, 19, 26))
        return f'<rect x="11" y="6" width="26" height="36" rx="2"/><path d="M5 42 H43"/>{w}<path d="M21 42 V35 H27 V42"/>'
    if name == "house":
        return '<path d="M6 23 L24 8 L42 23"/><path d="M11 20 V41 H37 V20"/><path d="M20 41 V30 H28 V41"/>'
    if name == "profile":
        return ('<rect x="4" y="9" width="40" height="30" rx="5"/><circle cx="16" cy="20" r="5"/>'
                '<path d="M8 34 Q16 25 24 34"/><path d="M29 18 H39 M29 24 H37 M29 30 H35"/>')
    if name == "monitor":
        return '<rect x="6" y="9" width="36" height="24" rx="3"/><path d="M24 33 V39 M16 40 H32"/>'
    if name == "globe":
        return ('<circle cx="24" cy="24" r="17"/><ellipse cx="24" cy="24" rx="7.5" ry="17"/>'
                '<path d="M7 24 H41 M10 15 H38 M10 33 H38"/>')
    if name == "clock":
        return '<circle cx="24" cy="24" r="17"/><path d="M24 13 V24 L31 28"/>'
    if name == "calendar":
        return ('<rect x="7" y="11" width="34" height="30" rx="4"/><path d="M7 19 H41 M16 7 V14 M32 7 V14"/>'
                + _dots([(15, 26), (24, 26), (33, 26), (15, 33), (24, 33)], 1.9, color))
    if name == "wifi":
        return ('<path d="M8 20 Q24 6 40 20 M13 26 Q24 16 35 26 M18 32 Q24 27 30 32"/>'
                + _dots([(24, 38)], 2.5, color))
    if name == "die":
        return ('<rect x="6" y="6" width="36" height="36" rx="8" fill="#fff"/>'
                + _dots([(15, 15), (33, 15), (24, 24), (15, 33), (33, 33)], 3.2, color))
    if name in ("plug", "noplug"):
        b = '<path d="M19 6 V15 M29 6 V15"/><rect x="14" y="15" width="20" height="13" rx="3"/><path d="M24 28 V34 Q24 41 31 41 H40"/>'
        if name == "noplug":
            b += f'<path d="M8 41 L40 7" stroke="{WARN}" stroke-width="3.2"/>'
        return b
    raise KeyError(name)


def icon(name, x, y, size=48, color=INK2, sw=2.5):
    s = size / 48
    return (f'<g transform="translate({f(x)},{f(y)}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw / s:.2f}" stroke-linecap="round" stroke-linejoin="round">{icon_body(name, color)}</g>')


def icon_svg(name, size=52, label=""):
    return (f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">'
            f'{icon(name, 0, 0, size)}</svg>')


def icon_with_x(name, size=52):
    b = icon(name, 0, 4, size - 4) + badge(size - 11, 11, False, 11)
    return f'<svg class="ico" width="{size}" height="{size}" viewBox="0 0 {size} {size}" aria-hidden="true">{b}</svg>'


# ---------------------------------------------------------------- slide 1: motif
def motif():
    W, H = 404, 350
    o = [rect(2, 2, 400, 346, "#fbfaf7", LINE, 2.5, 18),
         f'<path d="M2,42 V20 Q2,2 20,2 H384 Q402,2 402,20 V42 Z" fill="{PAPER}"/>',
         line(2, 42, 402, 42, LINE, 2.5)]
    o += [f'<circle cx="{x}" cy="22" r="5.5" fill="#cfcabf"/>' for x in (24, 42, 60)]
    for y, w in ((66, 132), (90, 104), (114, 124)):
        o.append(rect(24, y, w, 12, LINE2, None, 0, 6))
    o.append(rect(24, 146, 132, 92, LINE2, None, 0, 10))
    for y, w in ((256, 120), (280, 92)):
        o.append(rect(24, y, w, 12, LINE2, None, 0, 6))
    o.append(rect(186, 62, 194, 266, ACC_SOFT, ACC, 3, 16))
    o.append(rect(214, 118, 138, 152, "#fff", ACC, 2.5, 12, "8 6"))
    o.append(f'<circle cx="283" cy="194" r="50" fill="none" stroke="{WARN}" stroke-width="2" stroke-dasharray="3 7"/>')
    o.append(rect(253, 164, 60, 60, ACC, None, 0, 12))
    o.append(rect(24, 302, 112, 30, ACC_SOFT, ACC_LINE, 2, 8))
    for i, c in enumerate((ACC, ACC, AMB, ACC)):
        o.append(rect(34 + i * 24, 310, 18, 14, c, None, 0, 4))
    o.append(arrow(184, 317, 142, 317, ACC, 2.5, hl=11, hw=6))
    return svg(W, H, "Motif: a browser page holding a vendor frame, which holds a sealed worker with a sealed core; "
               "only a small label leaves the frame.", "".join(o), "motif")


# ---------------------------------------------------------------- slide 2: the identity join, breaking
def join():
    W, H = 1408, 196
    o = [text(0, 22, "HOW IT WAS LEARNED: MATCHING YOUR IDENTITY", 22, INK3, 600, mono=True)]
    o.append(rect(1, 50, 440, 144, "#fff", LINE, SW, R))
    o.append(icon("cookie", 28, 86, 72))
    o.append(text(124, 114, "A cookie on the", 26, INK, 700))
    o.append(text(124, 148, "site you read", 26, INK, 700))
    o.append(rect(967, 50, 440, 144, "#fff", LINE, SW, R))
    o.append(icon("profile", 994, 86, 72))
    o.append(text(1090, 114, "A profile at a platform", 26, INK, 700))
    o.append(text(1090, 148, "that knows your job", 26, INK, 700))
    y = 122
    # the join: two halves that no longer meet
    o.append(line(441, y, 650, y, INK2, 6, cap="butt"))
    o.append(f'<path d="M650,{y - 12} L662,{y - 4} L652,{y + 3} L664,{y + 12}" fill="none" stroke="{INK2}" '
             f'stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    o.append(line(758, y, 967, y, INK2, 6, cap="butt"))
    o.append(f'<path d="M758,{y - 12} L746,{y - 4} L756,{y + 3} L744,{y + 12}" fill="none" stroke="{INK2}" '
             f'stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    o.append(badge(704, y, False, 20))
    o.append(text(704, y - 40, "joined to the same person", 22, INK2, anchor="middle"))
    o.append(text(704, y + 56, "this join is breaking", 22, WARN_INK, 700, "middle"))
    return svg(W, H, "Diagram: a cookie on the site you read was joined to a profile at a platform that knows your "
               "job. The link between them is broken.", "".join(o))


# ---------------------------------------------------------------- slide 3: the device boundary
def device():
    W, H = 1408, 440
    o = []
    o.append(rect(2, 20, 1098, 416, "none", WARN, 3, 24, "12 8"))
    lab = "Your device: signals and the exact guess stay here"
    o.append(rect(26, 4, tw(lab, 22, bold=True) + 28, 34, BG, None, 0, 8))
    o.append(text(40, 28, lab, 22, WARN_INK, 700))
    o.append(rect(30, 56, 1042, 352, "#fff", "#c9c5bb", SW, R))
    o.append(f'<path d="M30,96 V70 Q30,56 44,56 H1058 Q1072,56 1072,70 V96 Z" fill="{PAPER}"/>')
    o.append(line(30, 96, 1072, 96, "#c9c5bb", SW))
    o += [f'<circle cx="{x}" cy="76" r="6" fill="#cfcabf"/>' for x in (52, 70, 88)]
    o.append(text(112, 84, "the page you are reading", 22, INK3))

    def step(cx, n, title):
        return (f'<circle cx="{cx + 15}" cy="131" r="15" fill="{ACC}"/>' + text(cx + 15, 139, n, 22, "#fff", 700, "middle")
                + text(cx + 40, 139, title, 22, INK, 700))
    o.append(step(54, "1", "Signals it already has"))
    for i, (ic, lab) in enumerate((("monitor", "screen size"), ("globe", "languages"), ("clock", "time zone"),
                                   ("calendar", "time of week"), ("browser", "browser type"), ("wifi", "network hint"))):
        y = 162 + i * 40
        o.append(icon(ic, 56, y, 30, INK2, 2.2))
        o.append(text(98, y + 22, lab, 22, INK))
    o.append(arrow(334, 287, 392, 287, INK3, 3))

    def pill(x, y, s, swapped=False):
        w = tw(s, 22, mono=True) + 28
        fill, stroke, ink = (AMB_SOFT, AMB, AMB_INK) if swapped else (ACC_SOFT, ACC_LINE, ACC_INK)
        return rect(x, y, w, 34, fill, stroke, SW, 8) + text(x + 14, y + 24, s, 22, ink, 700, mono=True), w
    vals = ["Director", "Engineering", "501 to 5,000 staff", "Software"]
    o.append(step(404, "2", "A coarse guess"))
    o.append(text(404, 168, "for example", 22, INK3))
    for i, s in enumerate(vals):
        o.append(pill(404, 184 + i * 44, s)[0])
    o.append(step(786, "3", "Blurred on purpose"))
    o.append(text(786, 168, "same swap on every visit", 22, INK3))
    for i, s in enumerate(["Manager"] + vals[1:]):
        p, w = pill(786, 184 + i * 44, s, swapped=(i == 0))
        o.append(p)
        if i == 0:
            o.append(text(786 + w + 12, 208, "swapped", 22, AMB_INK, 700))
    o.append(arrow(680, 287, 778, 287, INK3, 3))
    o.append(icon("die", 706, 265, 44, INK, 2.5))
    # only the blurred label crosses the boundary
    o.append(arrow(1060, 287, 1136, 287, ACC, 4, hl=16, hw=8))
    o.append(rect(1140, 168, 266, 236, "#fff", INK2, SW, R))
    o.append(text(1164, 210, "Ad auction", 26, INK, 700))
    o.append(text(1164, 252, "gets one", 22, INK2))
    o.append(text(1164, 280, "blurred label", 22, INK2))
    o.append(text(1164, 332, "no name,", 22, ACC_INK, 700))
    o.append(text(1164, 360, "no ID", 22, ACC_INK, 700))
    return svg(W, H, "Diagram: inside a red boundary marked your device, the browser reads signals it already has "
               "(screen size, languages, time zone, time of week, browser type, a network hint), makes a coarse "
               "guess such as Director, Engineering, 501 to 5,000 staff, Software, and blurs it: a die swaps one "
               "value, the same way on every visit. Only the blurred label crosses the boundary to the ad auction, "
               "with no name and no ID.", "".join(o))


# ---------------------------------------------------------------- slide 4: nested tiers
def tiers():
    W, H = 1408, 576
    o = []
    o.append(rect(940, 0, 420, 72, PAPER, LINE, SW, R))
    o.append(text(962, 32, "Vendor origin", 24, INK, 700))
    o.append(text(962, 60, "hash-pinned model, IP context", 22, INK2))
    # T0: the publisher page holds everything
    o.append(rect(2, 104, 1404, 380, "#fbfaf7", PUB_LINE, SW, 18))
    o.append(text(30, 148, "T0 · Publisher page", 24, INK, 700, mono=True))
    o.append(text(30, 180, "publisher's CSP · small, pinned", 22, INK3))
    for i, s in enumerate(("Prebid plug-in, SRI-pinned", "reads consent, SharedID")):
        y = 236 + i * 36
        o.append(f'<circle cx="36" cy="{y - 7}" r="4" fill="{INK3}"/>')
        o.append(text(50, y, s, 22, INK))
    o.append(rect(150, 348, 210, 40, ACC_SOFT, ACC, SW, 10))
    o.append(text(255, 375, "noised label", 22, ACC_INK, 700, "middle"))
    # T1 inside T0
    o.append(rect(420, 134, 966, 330, ACC_SOFT, ACC, SW_EM, 16))
    o.append(text(446, 176, "T1 · Bridge iframe", 24, INK, 700, mono=True))
    o.append(text(446, 206, "vendor origin, vendor's own headers · small, pinned", 22, INK3))
    # never-leaves boundary inside T1
    o.append(rect(436, 224, 934, 216, "none", WARN, 2.5, 14, "10 7"))
    for i, s in enumerate(("reads device signals", "applies the noise", "checks T2's output")):
        y = 282 + i * 36
        o.append(f'<circle cx="462" cy="{y - 7}" r="4" fill="{INK3}"/>')
        o.append(text(476, y, s, 22, INK))
    # T2 inside T1
    o.append(rect(820, 240, 534, 172, "#fff", ACC, 2.5, R, "9 6"))
    o.append(text(846, 280, "T2 · Sealed worker", 24, INK, 700, mono=True))
    o.append(text(846, 314, "default-src 'none'", 22, ACC_INK, 700, mono=True))
    o.append(text(846, 352, "runs the Wasm model", 22, INK))
    o.append(text(846, 386, "megabytes, updated weekly", 22, INK3))
    o.append(icon("noplug", 1300, 254, 40, WARN, 2.5))
    o.append(text(1288, 281, "no network", 22, WARN_INK, 700, "end"))
    lab = "never leaves: device signals, fused signals, raw model output"
    o.append(rect(452, 425, tw(lab, 22, bold=True) + 24, 30, ACC_SOFT, None, 0, 8))
    o.append(text(464, 447, lab, 22, WARN_INK, 700))
    # the only two network paths
    o.append(arrow(1150, 74, 1150, 132, ACC, 4))
    o.append(icon("plug", 1138, 150, 36, ACC, 2.5))
    o.append(text(1180, 177, "vendor fetch only", 22, ACC_INK, 700))
    o.append(arrow(452, 368, 364, 368, ACC, 4))
    o.append(arrow(255, 390, 255, 512, ACC, 4))
    o.append(icon("plug", 200, 428, 36, ACC, 2.5))
    o.append(text(192, 455, "bid request", 22, ACC_INK, 700, "end"))
    o.append(rect(70, 514, 370, 60, "#fff", INK2, SW, R))
    o.append(text(255, 552, "Bid stream → B2B buyer", 22, INK, 700, "middle"))
    return svg(W, H, "Nested tiers. T0, the publisher page with its own CSP, holds a pinned Prebid plug-in. Inside it, "
               "T1 is the bridge iframe on the vendor origin with the vendor's own headers; it reads device signals "
               "and applies the noise. Inside T1, T2 is the sealed worker with default-src none and no network; it "
               "runs the Wasm model. A red boundary inside T1 marks what never leaves: device signals, fused "
               "signals and the raw model output. The only network paths are the vendor fetch into T1 and the "
               "noised label out of T0 in the bid request.", "".join(o))


# ---------------------------------------------------------------- slide 5: who writes each context's policy
def contexts():
    W, H = 920, 576
    o = []
    o.append(rect(1, 1, 918, 574, PAPER, PUB_LINE, SW, 18))
    o.append(text(26, 40, "Publisher page", 24, INK, 700))
    o.append(text(212, 40, "· publisher writes the policy", 22, PUB_INK))
    kids = [(("<script>, eval,", "WebAssembly.compile"), "same policy as the page"),
            (("srcdoc, about:blank,", "blob:, data: frames"), "page's policy, cloned"),
            (("worker made from", "the page"), "page's policy, or gated by it")]
    for i, ((a, b), tag) in enumerate(kids):
        y = 70 + i * 168
        o.append(rect(24, y, 316, 150, PUB_FILL, PUB_LINE, SW, 12))
        o.append(text(46, y + 40, a, 22, INK, 600, mono=True))
        o.append(text(46, y + 70, b, 22, INK, 600, mono=True))
        o.append(text(46, y + 120, tag, 22, PUB_INK, 700))
    # the navigated cross-origin iframe
    o.append(rect(366, 70, 530, 486, ACC_SOFT, ACC, SW_EM + 0.5, 16))
    o.append(text(390, 110, "iframe navigated to the vendor's origin", 22, INK, 700))
    o.append(text(390, 140, "vendor writes the policy · T1", 22, ACC_INK, 700))
    cx, cy, rx, ry = 631, 372, 205, 158
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{WARN_SOFT}" fill-opacity="0.55" '
             f'stroke="{WARN}" stroke-width="2.5" stroke-dasharray="9 7"/>')
    o.append(rect(cx - 134, cy - 50, 268, 100, "#fff", ACC, 2.5, 12, "9 6"))
    o.append(text(cx, cy - 12, "T2 · sealed worker", 22, INK, 700, "middle"))
    o.append(text(cx, cy + 24, "default-src 'none'", 22, ACC_INK, 700, "middle", mono=True))
    apis = [(270, "importScripts"), (312, "WebSocket"), (352, "XHR"), (28, "beacon"), (64, "navigation"),
            (116, "WebRTC"), (152, "import()"), (188, "fetch"), (222, "EventSource")]
    boxes = []
    for ang, name in apis:
        a = math.radians(ang)
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        w = sum(15 if ch.isupper() else 11.5 for ch in name) + 50
        x0, y0 = px - w / 2, py - 17
        boxes.append((x0, y0, x0 + w, y0 + 34, name))
        o.append(rect(x0, y0, w, 34, "#fff", WARN, SW, 17))
        o.append(text(x0 + 14, py + 8, "✕", 20, WARN, 700))
        o.append(text(x0 + 34, py + 8, name, 22, WARN_INK, 600))
    for i in range(len(boxes)):  # layout guard: pills must not overlap and must stay inside the iframe
        a = boxes[i]
        assert a[0] >= 372 and a[2] <= 890 and a[1] >= 150 and a[3] <= 550, a
        for b in boxes[i + 1:]:
            assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b)
    return svg(W, H, "Nested contexts on a publisher page. Script in the page, srcdoc, about:blank, blob: and data: "
               "frames, and workers made from the page all keep the publisher's policy or are gated by it. Only the "
               "iframe navigated to the vendor's origin gets a policy the vendor writes. Inside it, the sealed worker "
               "with default-src none is ringed by its blocked network APIs: fetch, XHR, WebSocket, EventSource, "
               "beacon, importScripts, import(), navigation and WebRTC.", "".join(o))


# ---------------------------------------------------------------- slide 6: the 40-person firm
def firm():
    W, H = 1408, 336
    o = []

    def chip(x, y, label, kept):
        w, h = 296, 50
        if kept:
            s = rect(x, y, w, h, ACC_SOFT, ACC, SW, 12) + badge(x + 28, y + 25, True, 13)
            s += text(x + 54, y + 33, label, 24, INK, 600)
        else:
            s = rect(x, y, w, h, "#fff", "#b9b5ab", SW, 12, "6 5") + badge(x + 28, y + 25, False, 13)
            s += text(x + 54, y + 33, label, 24, INK3)
            s += line(x + 52, y + 25, x + 56 + tw(label, 24), y + 25, WARN, 2)
        return s

    def panel(x0, ic, title, sub, kept, result, color):
        s = rect(x0 + 1, 1, 682, 334, "#fff", LINE, SW, 16)
        s += icon(ic, x0 + 30, 26, 76, INK2, 2.5)
        s += text(x0 + 126, 64, title, 28, INK, 700)
        s += text(x0 + 126, 98, sub, 22, INK3)
        for i, ax in enumerate(("Industry", "Seniority", "Function", "Size")):
            s += chip(x0 + 30 + (i % 2) * 320, 132 + (i // 2) * 66, ax, kept[i])
        s += text(x0 + 30, 306, result, 26, color, 700)
        return s
    o.append(panel(0, "building", "40-person firm", "office network, k = 30", (True, False, False, False),
                   "Sends industry only", WARN_INK))
    o.append(panel(724, "house", "Same person at home", "home network, k = 30", (True, True, True, True),
                   "May send all four axes", GREEN))
    return svg(W, H, "Example with k = 30. A 40-person firm on its office network sends industry only; seniority, "
               "function and size are suppressed. The same person at home may send all four axes.", "".join(o))


# ---------------------------------------------------------------- slide 7: the memoised coin
def coin():
    W, H = 720, 400
    o = [text(0, 24, "coin r = PRF(ID ‖ axis ‖ value), keyed per site", 22, INK2, 600, mono=True)]
    rows = [("Request 1", "ID A", "r", "director", "keep"),
            ("Request 2, same ID", "ID A", "r", "director", "same"),
            ("New ID, after a reset", "ID B", "r'", "new draw", "new")]
    for i, (lab, idv, r, out, kind) in enumerate(rows):
        yc = 112 + i * 124
        o.append(text(0, yc - 32, lab, 22, INK3, 600))
        x = 0
        for s in (idv, "seniority", "director"):
            w = tw(s, 22, mono=True) + 24
            hl = s.startswith("ID")
            o.append(rect(x, yc - 17, w, 34, ACC_SOFT if hl else "#fff", ACC if hl else LINE, SW, 8))
            o.append(text(x + 12, yc + 7, s, 22, ACC_INK if hl else INK, 700 if hl else 600, mono=True))
            x += w + 6
        o.append(arrow(x, yc, x + 26, yc, INK3, 3, hl=12, hw=6))
        xp = x + 30
        o.append(rect(xp, yc - 24, 72, 48, "#fff", INK2, SW, 10))
        o.append(text(xp + 36, yc + 8, "PRF", 22, INK, 700, "middle", mono=True))
        o.append(arrow(xp + 76, yc, xp + 100, yc, INK3, 3, hl=12, hw=6))
        cxn = xp + 124
        o.append(f'<circle cx="{f(cxn)}" cy="{yc}" r="22" fill="{AMB_SOFT}" stroke="{AMB}" stroke-width="2.5"/>')
        o.append(text(cxn, yc + 8, r, 22, AMB_INK, 700, "middle", mono=True))
        o.append(arrow(cxn + 24, yc, cxn + 48, yc, INK3, 3, hl=12, hw=6))
        xo = cxn + 52
        w = tw(out, 22, mono=True) + 24
        fill, stroke, ink = (AMB_SOFT, AMB, AMB_INK) if kind == "new" else (ACC_SOFT, ACC, ACC_INK)
        o.append(rect(xo, yc - 17, w, 34, fill, stroke, SW, 8))
        o.append(text(xo + 12, yc + 7, out, 22, ink, 700, mono=True))
        if kind == "same":
            o.append(text(xo + w / 2, yc - 44, "= identical", 22, ACC_INK, 700, "middle"))
        assert xo + w <= W, (xo + w, W)
    return svg(W, H, "Memoised coin. Request 1 and request 2 carry the same ID, axis and true value, so the PRF gives "
               "the same coin and the same output. A new ID, after a reset or on another device, gives an "
               "independent draw.", "".join(o))


# ---------------------------------------------------------------- slide 8: re-identification
def reid_series(data):
    mech = {m["name"]: m for m in data["mechs"]}
    return (data["centers"], mech["Organisation only (baseline)"]["series"], mech["Unnoised (S,F)"]["series"],
            [m for k, m in mech.items() if k.startswith("Value-dependent")][0]["series"],
            mech["Definition 1, $\\varepsilon$=3"]["series"], mech["Definition 1, $\\varepsilon$=2"]["series"])


def reid(data):
    W, H = 820, 536
    L, Rr, T, B = 100, 796, 54, 440
    LMAX = math.log10(50000)

    def X(n):
        return L + (Rr - L) * math.log10(n) / LMAX

    def Y(v):
        return B - (B - T) * v
    centers, base, clear, naive, sif3, sif2 = reid_series(data)
    o = [text(L, 24, "closed form over 150,000 employees", 22, INK3)]
    for v in (0, .25, .5, .75, 1):
        o.append(line(L, Y(v), Rr, Y(v), LINE2 if v else LINE, 1 if v else 2, cap="butt"))
        o.append(text(L - 14, Y(v) + 8, f"{int(v * 100)}%", 22, INK3, anchor="end"))
    for n, s in ((1, "1"), (10, "10"), (100, "100"), (1000, "1,000"), (10000, "10,000")):
        o.append(line(X(n), B, X(n), B + 8, LINE, 2, cap="butt"))
        o.append(text(X(n), B + 34, s, 22, INK3, anchor="middle"))
    o.append(text((L + Rr) / 2, 520, "organisation size, employees (log scale)", 22, INK3, anchor="middle"))
    o.append(f'<text x="24" y="{(T + B) / 2}" font-size="22" fill="{INK3}" text-anchor="middle" '
             f'transform="rotate(-90 24 {(T + B) / 2})">employees unique in their organisation</text>')
    o.append(rect(X(20), Y(0.06), X(2000) - X(20), Y(0) - Y(0.06), "none", INK3, 1.5, 2, "4 4"))

    def series_path(series, stroke, sw, dash, ttl, cap="round"):
        pts = [(X(c), Y(v)) for c, v in zip(centers, series) if v is not None]
        d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round" '
                f'stroke-linecap="{cap}"><title>{esc(ttl)}</title></path>')
    o.append(series_path(base, INK, 6, None, "Organisation only (baseline): 3.7% unique overall"))
    o.append(series_path(sif2, ACC, 3, "3 9", "SIF rule, epsilon 2: 3.7% unique overall"))
    o.append(series_path(sif3, ACC, 3.5, "12 7", "SIF rule, epsilon 3: 3.7% unique overall", "butt"))
    o.append(series_path(clear, WARN, 3.5, "10 6", "Seniority and function in the clear: 16.3% unique overall", "butt"))
    o.append(series_path(naive, AMB, 4.5, "1 8", "Naive: value-dependent suppression, noise over all values: 4.5% unique overall"))
    o.append(text(292, 214, "Clear labels:", 22, INK, 700))
    o.append(text(292, 242, "seniority + function", 22, INK))
    o.append(text(184, 352, "one-person", 22, INK2))
    o.append(text(184, 378, "firms", 22, INK2))
    o.append(line(602, 372, 638, 372, INK, 6, cap="butt"))
    o.append(line(602, 372, 638, 372, ACC, 3, "8 5", "butt"))
    o.append(text(648, 380, "Baseline = SIF", 22, INK, 700))
    o.append(text(648, 408, "ε = 3 and ε = 2", 22, INK2))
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
    o = [text(0, 22, "Zoom: 20 to 2,000 staff, 0 to 6%", 22, INK2, 700)]
    o.append(rect(XI(100), IT, XI(499) - XI(100), IB - IT, AMB_SOFT, None, 0, 0))
    o.append(text((XI(100) + XI(499)) / 2, IT - 10, "100 to 499", 22, AMB_INK, 700, "middle"))
    for v in (0, .03, .06):
        o.append(line(IL, YI(v), IR, YI(v), LINE2 if v else LINE, 1 if v else 2, cap="butt"))
        o.append(text(IL - 10, YI(v) + 8, f"{int(round(v * 100))}%", 22, INK3, anchor="end"))
    for n, s in ((20, "20"), (100, "100"), (1000, "1,000")):
        o.append(text(XI(n), IB + 30, s, 22, INK3, anchor="middle"))

    def ipath(series):
        return "M" + " L".join(f"{f(XI(c))},{f(YI(v))}" for c, v in zip(centers, series) if 20 <= c <= 2000)
    o.append(f'<path d="{ipath(base)}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<path d="{ipath(sif3)}" fill="none" stroke="{ACC}" stroke-width="3.5" stroke-dasharray="12 7"/>')
    o.append(f'<path d="{ipath(naive)}" fill="none" stroke="{AMB}" stroke-width="3" stroke-linejoin="round"/>')
    for c, v in zip(centers, naive):
        if 20 <= c <= 2000:
            o.append(f'<circle cx="{f(XI(c))}" cy="{f(YI(v))}" r="5" fill="{AMB}" stroke="#fff" stroke-width="2"/>')
    o.append(text(IL + 8, IT + 26, "naive noise", 22, INK, 700))
    return svg(W, H, "Zoom on firms of 20 to 2,000 staff, 0 to 6% unique: naive noise rises in firms of 100 to 499 "
               "while the SIF rule stays on the zero baseline.", "".join(o))


# ---------------------------------------------------------------- slide 9: crawl
def crawl():
    W, H = 900, 532
    X0, SPAN = 350, 470
    o = [rect(0, 6, 30, 20, ACC2, None, 0, 4), text(42, 24, "Tranco top 10k (7,969)", 22, INK),
         rect(330, 6, 30, 20, ACC, None, 0, 4), text(372, 24, "B2B and news publishers (431)", 22, INK)]
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 62, x, 482, LINE2 if v else LINE, 1 if v else 2, cap="butt"))
        o.append(text(x, 514, f"{v}%", 22, INK3, anchor="middle"))
    rows = [("Vendor frame permitted", "frame-src chain", 88.8, 86.8, True),
            ("Page Wasm blocked", "dynamic probe", 3.7, 4.9, False),
            ("SIF rescues", "Wasm blocked, frame permitted", 0.8, 1.6, False),
            ("SIF inert", "both blocked", 2.9, 3.2, False)]
    for i, (name, sub, a, b, hl) in enumerate(rows):
        gt = 74 + i * 104
        o.append(text(0, gt + 30, name, 24, INK, 700))
        o.append(text(0, gt + 60, sub, 22, INK3))
        for j, (v, c, who) in enumerate(((a, ACC2, "Tranco top 10k"), (b, ACC, "B2B and news publishers"))):
            y = gt + 6 + j * 34
            w = max(SPAN * v / 100, 3)
            r = min(4, w / 2)
            d = (f"M{X0},{y} L{f(X0 + w - r)},{y} Q{f(X0 + w)},{y} {f(X0 + w)},{y + r} "
                 f"L{f(X0 + w)},{y + 32 - r} Q{f(X0 + w)},{y + 32} {f(X0 + w - r)},{y + 32} L{X0},{y + 32} Z")
            o.append(f'<path d="{d}" fill="{c}"><title>{who}: {v}%</title></path>')
            o.append(text(X0 + w + 10, y + 24, f"{v}%", 22, INK, 700 if hl else 600))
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
            f'<rect width="{size}" height="{size}" fill="#fff"/><path d="{"".join(runs)}" fill="{INK}"/></svg>')


# ---------------------------------------------------------------- backup: per-cell
def percell():
    W, H = 1360, 440
    X0, SPAN = 400, 820
    o = [text(0, 28, "Probability that the true value is kept, at ε = 3", 24, INK2, 600)]
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 56, x, 404, LINE2 if v else LINE, 1 if v else 2, cap="butt"))
        o.append(text(x, 434, f"{v}%", 22, INK3, anchor="middle"))
    rows = [("Size", "4 values", 87, ACC), ("Seniority", "5 values", 83, ACC), ("Function", "10 values", 69, ACC),
            ("Industry", "20 values", 51, ACC), ("Joint cell", "4,000 values", 0.5, WARN)]
    for i, (name, sub, v, c) in enumerate(rows):
        y = 70 + i * 68
        o.append(text(0, y + 26, name, 26, INK, 700))
        o.append(text(170, y + 26, sub, 22, INK3))
        w = max(SPAN * v / 100, 4)
        o.append(f'<path d="M{X0},{y} L{f(X0 + w - 4)},{y} Q{f(X0 + w)},{y} {f(X0 + w)},{y + 4} '
                 f'L{f(X0 + w)},{y + 32} Q{f(X0 + w)},{y + 36} {f(X0 + w - 4)},{y + 36} L{X0},{y + 36} Z" fill="{c}"/>')
        o.append(text(X0 + w + 12, y + 27, f"{v}%", 24, INK, 700))
    return svg(W, H, "Bar chart at epsilon 3: per-axis noise keeps size 87%, seniority 83%, function 69%, industry "
               "51%; noise over the 4,000 joint cells keeps the true cell 0.5% of the time.", "".join(o))


# ---------------------------------------------------------------- backup: parties
def parties():
    W, H = 880, 576
    o = []
    o.append(rect(330, 0, 290, 66, PAPER, LINE, SW, R))
    o.append(text(346, 28, "Vendor origin", 22, INK, 700))
    o.append(text(346, 54, "model, IP context", 22, INK2))
    o.append(rect(1, 94, 639, 214, "#fbfaf7", PUB_LINE, SW, 16))
    o.append(text(18, 124, "Browser on the publisher's site", 22, INK3))
    o.append(rect(20, 142, 250, 148, "#fff", PUB_LINE, SW, 12))
    o.append(text(36, 176, "T0 publisher page", 22, INK, 700))
    o.append(text(36, 208, "Prebid plug-in", 22, INK2))
    o.append(text(36, 238, "consent, SharedID", 22, INK2))
    o.append(rect(360, 142, 260, 148, ACC_SOFT, ACC, SW_EM, 12))
    o.append(text(376, 176, "T1 + T2", 22, INK, 700))
    o.append(text(376, 208, "device signals,", 22, INK2))
    o.append(text(376, 238, "model, noise", 22, INK2))
    o.append(arrow(475, 68, 475, 140, ACC, 3))
    o.append(arrow(358, 230, 272, 230, ACC, 3))
    o.append(text(315, 216, "label", 22, ACC_INK, 700, "middle"))
    o.append(rect(680, 94, 199, 214, "#fbfaf7", PUB_LINE, SW, 16))
    o.append(text(696, 124, "Advertiser's site", 22, INK3))
    o.append(rect(696, 142, 168, 148, "#fff", PUB_LINE, SW, 12))
    o.append(text(710, 176, "Insight Tag", 22, INK, 700))
    o.append(text(710, 208, "li_fat_id", 22, INK2))
    o.append(text(710, 238, "(30 days)", 22, INK2))
    o.append(text(710, 268, "runs SIF again", 22, INK2))
    o.append(arrow(642, 200, 678, 200, WARN, 3, "5 4", hl=10, hw=6, both=True))
    o.append(badge(186, 352, False, 14))
    o.append(text(208, 360, "SharedID and li_fat_id are never joined", 22, WARN_INK, 700))
    o.append(rect(20, 430, 250, 84, PAPER, LINE, SW, R))
    o.append(text(36, 464, "SSP", 22, INK, 700))
    o.append(text(36, 496, "header bidding", 22, INK2))
    o.append(arrow(145, 292, 145, 428, ACC, 3))
    o.append(text(158, 408, "user.data", 22, ACC_INK, 700, mono=True))
    o.append(rect(500, 430, 379, 144, PAPER, LINE, SW, R))
    o.append(text(516, 464, "B2B DSP", 22, INK, 700))
    o.append(text(516, 496, "bids on the cohort", 22, INK2))
    o.append(text(516, 526, "li_fat_id → bid-time cohort", 22, INK2))
    o.append(text(516, 556, "floors: 300 total, 30/segment", 22, INK2))
    o.append(arrow(272, 472, 498, 472, INK2, 3, both=True))
    o.append(text(385, 458, "bid request / bid", 22, INK3, anchor="middle"))
    o.append(arrow(720, 428, 720, 310, INK2, 3))
    o.append(text(732, 384, "click", 22, INK3))
    o.append(arrow(860, 310, 860, 428, INK2, 3))
    o.append(text(848, 410, "conversion", 22, INK3, anchor="end"))
    return svg(W, H, "Parties and data flows: the vendor origin serves the model and IP context to T1 in the browser "
               "on the publisher's site; T1 and T2 pass only the noised label to T0, which sends it in OpenRTB "
               "user.data through the SSP to the B2B DSP. A click carries li_fat_id to the advertiser's site, whose "
               "Insight Tag stores it and returns it with the conversion. SharedID and li_fat_id are never joined.",
               "".join(o))


def main():
    src = open(SRC, encoding="utf-8").read()
    data = json.load(open(REID))
    parts = {"motif": motif(), "join": join(), "device": device(), "tiers": tiers(), "contexts": contexts(),
             "firm": firm(), "coin": coin(), "reid": reid(data), "inset": inset(data), "crawl": crawl(),
             "qr": qr(), "percell": percell(), "parties": parties()}
    for name in ("cookie", "browser", "tag", "building"):
        parts["iconx:" + name] = icon_with_x(name, 56)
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
