"""Fill the SVG placeholders in index.src.html and write the deck's index.html.

Usage: python3 -I build.py SRC_HTML REID_JSON OUT_HTML
"""
import json, math, sys, re

SRC, REID, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

INK, INK2, INK3 = "#15171c", "#3c424d", "#565d69"
LINE, LINE2 = "#d5d1c7", "#e6e3db"
ACC, ACC_INK, ACC_SOFT, ACC_LINE, ACC2 = "#1a5fd0", "#114aa8", "#e8effc", "#a9c2ef", "#7da2e6"
WARN, WARN_INK, WARN_SOFT = "#c1352b", "#a3291f", "#fcebe8"
AMB, AMB_INK, AMB_SOFT = "#c98400", "#8a5a00", "#fdf2dc"
PAPER = "#f3f1ec"


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=22, fill=INK, weight=None, anchor=None, mono=False, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    w = f' font-weight="{weight}"' if weight else ""
    c = ' class="mono"' if mono else ""
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}"{w}{a}{c}{extra}>{esc(s)}</text>'


def rect(x, y, w, h, fill="none", stroke=None, sw=2, rx=12, dash=None, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}"{s}{d}{extra}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=2, dash=None, cap=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    c = f' stroke-linecap="{cap}"' if cap else ""
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{sw}"{d}{c}/>'


def arrow(x1, y1, x2, y2, color=INK2, sw=3, dash=None, hl=15, hw=8, both=False):
    """A line with explicit polygon arrowheads (no SVG markers, so clones render)."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    ex, ey = x2 - ux * hl * 0.8, y2 - uy * hl * 0.8
    sx, sy = (x1 + ux * hl * 0.8, y1 + uy * hl * 0.8) if both else (x1, y1)
    out = [line(sx, sy, ex, ey, color, sw, dash)]

    def head(tx, ty, ux, uy):
        bx, by = tx - ux * hl, ty - uy * hl
        return (f'<path d="M{f(tx)},{f(ty)} L{f(bx + px * hw)},{f(by + py * hw)} '
                f'L{f(bx - px * hw)},{f(by - py * hw)} Z" fill="{color}"/>')
    out.append(head(x2, y2, ux, uy))
    if both:
        out.append(head(x1, y1, -ux, -uy))
    return "".join(out)


def xbadge(cx, cy, r=14, size=18):
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r}" fill="{WARN}"/>'
            + text(cx, cy + size * 0.36, "✕", size, "#fff", 700, "middle"))


def svg(w, h, label, body, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
            f'<title>{esc(label)}</title>{body}</svg>')


# ---------------------------------------------------------------- slide 3
def plainflow():
    W, H = 1456, 390
    o = []
    o.append(rect(1, 1, 1088, 386, "#fff", "#c9c5bb", 2, 16))
    o.append(f'<path d="M1,47 L1,17 Q1,1 17,1 L1073,1 Q1089,1 1089,17 L1089,47 Z" fill="{PAPER}"/>')
    o.append(line(1, 47, 1089, 47, "#c9c5bb", 2))
    for cx in (26, 48, 70):
        o.append(f'<circle cx="{cx}" cy="24" r="6" fill="#cfcabf"/>')
    o.append(text(96, 32, "Your browser, on the page you are reading", 22, INK2))
    steps = [(22, 300, "1", "Reads local signals"), (368, 320, "2", "Makes a coarse guess"),
             (734, 340, "3", "Blurs it on purpose")]
    for x, w, n, t in steps:
        o.append(rect(x, 62, w, 270, "#f8f7f3", "#e0ddd4", 2, 12))
        o.append(f'<circle cx="{x + 30}" cy="100" r="17" fill="{ACC}"/>')
        o.append(text(x + 30, 108, n, 22, "#fff", 700, "middle"))
        o.append(text(x + 58, 108, t, 24, INK, 700))
    # step 1 items
    x = 22
    for i, s in enumerate(["browser type", "screen size", "languages, time zone", "time of week"]):
        y = 156 + i * 34
        o.append(f'<circle cx="{x + 30}" cy="{y - 7}" r="4" fill="{INK3}"/>')
        o.append(text(x + 44, y, s, 22, INK))
    o.append(text(x + 24, 300, "+ coarse network hint", 22, ACC_INK, 600))
    # step 2 and 3 pills

    def pill(x, y, s, swapped=False):
        w = len(s) * 13.2 + 28
        fill, stroke, ink = (AMB_SOFT, AMB, AMB_INK) if swapped else (ACC_SOFT, ACC_LINE, ACC_INK)
        return rect(x, y, w, 32, fill, stroke, 2, 8) + text(x + 14, y + 23, s, 22, ink, 700, mono=True), w
    o.append(text(368 + 24, 148, "for example", 22, INK3))
    vals = ["Director", "Engineering", "501 to 5,000 staff", "Software"]
    for i, s in enumerate(vals):
        o.append(pill(368 + 24, 182 + i * 38, s)[0])
    o.append(text(734 + 24, 142, "answers swapped at random,", 22, INK3))
    o.append(text(734 + 24, 168, "the same way on every visit", 22, INK3))
    for i, s in enumerate(["Manager"] + vals[1:]):
        p, w = pill(734 + 24, 182 + i * 38, s, swapped=(i == 0))
        o.append(p)
        if i == 0:
            o.append(text(734 + 24 + w + 12, 182 + 23, "swapped", 22, AMB_INK, 600))
    o.append(arrow(326, 197, 364, 197, INK3, 3))
    o.append(arrow(692, 197, 730, 197, INK3, 3))
    # leaving the device
    o.append(arrow(1080, 240, 1156, 240, ACC, 4, hl=16, hw=9))
    o.append(rect(1160, 120, 295, 210, "#fff", INK2, 2, 12))
    o.append(text(1182, 162, "Ad auction", 26, INK, 700))
    o.append(text(1182, 200, "receives only the", 22, INK2))
    o.append(text(1182, 228, "blurred label", 22, INK2))
    o.append(text(1182, 276, "no name, no ID", 22, ACC_INK, 700))
    o.append(xbadge(40, 360, 14, 19))
    o.append(text(62, 368, "Raw signals and the exact guess never leave your device", 22, WARN_INK, 700))
    return svg(W, H, "Diagram: inside your browser, step 1 reads local signals, step 2 makes a coarse guess such as "
               "Director, Engineering, 501 to 5,000 staff, Software, step 3 blurs it by swapping answers at random "
               "the same way on every visit. Only the blurred label goes to the ad auction, with no name and no ID. "
               "Raw signals never leave the device.", "".join(o))


# ---------------------------------------------------------------- slide 4
def tiers():
    W, H = 1456, 604
    o = []
    o.append(rect(533, 0, 390, 76, PAPER, LINE, 2, 12))
    o.append(text(553, 32, "Vendor origin", 24, INK, 700))
    o.append(text(553, 62, "model (hash-pinned), IP context", 22, INK2))
    o.append(rect(1, 104, 1454, 366, "#eef3fc", ACC_LINE, 2, 16))
    o.append(text(20, 133, "Browser on the publisher's site", 22, INK3))
    o.append(arrow(728, 78, 728, 148, ACC, 3))
    o.append(text(742, 125, "the only vendor fetch", 22, INK3))
    boxes = [
        (20, "T0 · Publisher page", ("policy: publisher's CSP", INK3, False),
         ["Prebid plug-in, SRI-pinned", "reads consent, SharedID", "writes the label into the", "+bid request"],
         [("small, rarely changes", INK3, None)], dict(stroke="#b9b5ab", sw=2, dash=None)),
        (533, "T1 · Bridge iframe", ("policy: vendor's own headers", INK3, False),
         ["fetches the pinned model", "reads device signals", "applies the noise", "validates T2's output"],
         [("small, auditable, pinned", INK3, None)], dict(stroke=ACC, sw=3, dash=None)),
        (1046, "T2 · Sealed worker", ("default-src 'none'", ACC_INK, True),
         ["runs the Wasm model", "inputs by postMessage only", "one value per axis,", "+once per weekly epoch"],
         [("megabytes, updated weekly", INK3, None), ("no network at all", WARN_INK, 700)],
         dict(stroke=ACC, sw=3, dash="11 7")),
    ]
    for x, title, pol, bullets, bottom, st in boxes:
        o.append(rect(x, 150, 390, 296, "#fff", st["stroke"], st["sw"], 12, st["dash"]))
        o.append(text(x + 20, 188, title, 24, INK, 700, mono=True))
        o.append(text(x + 20, 222, pol[0], 22, pol[1], 600 if pol[2] else None, mono=pol[2]))
        for i, b in enumerate(bullets):
            y = 262 + i * 32
            if b.startswith("+"):
                o.append(text(x + 40, y, b[1:], 22, INK))
            else:
                o.append(f'<circle cx="{x + 26}" cy="{y - 7}" r="4" fill="{INK3}"/>')
                o.append(text(x + 40, y, b, 22, INK))
        ys = [430] if len(bottom) == 1 else [398, 430]
        for (s, c, w), y in zip(bottom, ys):
            o.append(text(x + 20, y, s, 22, c, w))
    # arrows between tiers
    o.append(arrow(412, 252, 531, 252, INK2, 3))
    o.append(text(471.5, 238, "context", 22, INK3, anchor="middle"))
    o.append(arrow(531, 318, 412, 318, ACC, 4))
    o.append(text(471.5, 348, "noised", 22, ACC_INK, 700, "middle"))
    o.append(text(471.5, 374, "label", 22, ACC_INK, 700, "middle"))
    o.append(arrow(925, 252, 1044, 252, INK2, 3))
    o.append(text(984.5, 238, "features", 22, INK3, anchor="middle"))
    o.append(arrow(1044, 318, 925, 318, INK2, 3))
    o.append(text(984.5, 348, "one value", 22, INK3, anchor="middle"))
    o.append(text(984.5, 374, "per axis", 22, INK3, anchor="middle"))
    # leaves: the bid stream
    o.append(arrow(215, 448, 215, 512, ACC, 4))
    o.append(rect(20, 514, 390, 88, "#fff", INK2, 2, 12))
    o.append(text(40, 549, "Bid stream → B2B buyer", 22, INK, 700))
    o.append(text(40, 583, "one noised label, no new ID", 22, INK2))
    # never leaves
    for cx in (728, 1241):
        o.append(line(cx, 448, cx, 503, WARN, 3, "7 6"))
        o.append(f'<circle cx="{cx}" cy="470" r="15" fill="#fff" stroke="{WARN}" stroke-width="2"/>')
        o.append(text(cx, 478, "✕", 21, WARN, 700, "middle"))
    o.append(rect(533, 504, 903, 98, WARN_SOFT, WARN, 2, 12, "8 6"))
    o.append(xbadge(566, 541, 16, 21))
    o.append(text(592, 549, "Never leaves the device", 24, WARN_INK, 700))
    o.append(text(553, 585, "device signals · signals fused with the IP context · the model's raw output",
                  22, INK))
    return svg(W, H, "Diagram of the three tiers inside the browser on the publisher's site. T0, the publisher page "
               "with a pinned Prebid plug-in, sends context to T1 and receives the noised label, which it writes "
               "into the bid stream. T1, the bridge iframe on the vendor origin, is the only tier that fetches from "
               "the vendor (the hash-pinned model and IP context); it reads device signals, applies the noise and "
               "validates T2's output. T2, the sealed worker with default-src 'none', runs the Wasm model with no "
               "network. Device signals, signals fused with the IP context, and the model's raw output never leave "
               "the device.", "".join(o))


# ---------------------------------------------------------------- slide 8
def reid(data):
    W, H = 980, 570
    L, R, T, B = 96, 960, 20, 490
    LMAX = math.log10(50000)

    def X(n):
        return L + (R - L) * math.log10(n) / LMAX

    def Y(v):
        return B - (B - T) * v
    centers = data["centers"]
    mech = {m["name"]: m for m in data["mechs"]}
    base = mech["Organisation only (baseline)"]["series"]
    clear = mech["Unnoised (S,F)"]["series"]
    naive = [m for k, m in mech.items() if k.startswith("Value-dependent")][0]["series"]
    sif3 = mech["Definition 1, $\\varepsilon$=3"]["series"]
    sif2 = mech["Definition 1, $\\varepsilon$=2"]["series"]
    o = []
    for v in (0, .25, .5, .75, 1):
        o.append(line(L, Y(v), R, Y(v), LINE2 if v else LINE, 1 if v else 2))
        o.append(text(L - 12, Y(v) + 8, f"{int(v * 100)}%", 22, INK3, anchor="end"))
    for n, s in ((1, "1"), (10, "10"), (100, "100"), (1000, "1,000"), (10000, "10,000")):
        o.append(line(X(n), B, X(n), B + 8, LINE, 2))
        o.append(text(X(n), B + 32, s, 22, INK3, anchor="middle"))
    o.append(text((L + R) / 2, 562, "organisation size, employees (log scale)", 22, INK3, anchor="middle"))
    o.append(f'<text x="26" y="{(T + B) / 2}" font-size="22" fill="{INK3}" text-anchor="middle" '
             f'transform="rotate(-90 26 {(T + B) / 2})">employees unique within their organisation</text>')
    # zoom region marker on the main chart
    o.append(rect(X(20), Y(0.06), X(2000) - X(20), Y(0) - Y(0.06), "none", INK3, 1.5, 2, "4 4"))

    def path(series, xs, Xf, Yf):
        pts = [(Xf(c), Yf(v)) for c, v in zip(xs, series) if v is not None]
        return "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)

    def series_path(series, stroke, sw, dash, ttl, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<path d="{path(series, centers, X, Y)}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d} '
                f'stroke-linejoin="round" stroke-linecap="{cap}"><title>{esc(ttl)}</title></path>')
    o.append(series_path(base, INK, 6, None, "Organisation only (baseline): 3.7% unique overall"))
    o.append(series_path(sif2, ACC, 3, "3 9", "SIF rule, epsilon 2: 3.7% unique overall"))
    o.append(series_path(sif3, ACC, 3.5, "12 7", "SIF rule, epsilon 3: 3.7% unique overall", "butt"))
    o.append(series_path(clear, WARN, 3.5, "10 6", "Seniority and function in the clear: 16.3% unique overall",
                         "butt"))
    o.append(series_path(naive, AMB, 4.5, "1 8", "Naive: value-dependent suppression, noise over all values: "
                         "4.5% unique overall"))
    # direct labels
    o.append(text(316, 214, "Clear labels:", 22, INK, 700))
    o.append(text(316, 242, "seniority + function", 22, INK))
    o.append(text(186, 380, "one-person", 22, INK2))
    o.append(text(186, 406, "firms", 22, INK2))
    o.append(line(600, 392, 640, 392, INK, 6, cap="round"))
    o.append(text(652, 400, "Baseline (company known)", 22, INK, 700))
    o.append(line(600, 430, 640, 430, ACC, 4, "12 6"))
    o.append(text(652, 438, "SIF, ε = 3 and ε = 2", 22, INK, 700))
    # inset
    IX0, IY0, IW, IH = 548, 22, 402, 312
    IL, IR, IT, IB = 626, 930, 104, 284
    lo, hi = math.log10(20), math.log10(2000)

    def XI(n):
        return IL + (IR - IL) * (math.log10(n) - lo) / (hi - lo)

    def YI(v):
        return IB - (IB - IT) * v / 0.06
    o.append(rect(IX0, IY0, IW, IH, "#fff", INK3, 1.5, 10))
    o.append(text(IX0 + 18, IY0 + 32, "Zoom: 20 to 2,000 staff, 0 to 6%", 22, INK2, 600))
    o.append(rect(XI(100), IT, XI(499) - XI(100), IB - IT, AMB_SOFT, None, 0, 0))
    o.append(text((XI(100) + XI(499)) / 2, IT - 10, "100 to 499", 22, AMB_INK, 700, "middle"))
    for v in (0, .02, .04, .06):
        o.append(line(IL, YI(v), IR, YI(v), LINE2 if v else LINE, 1 if v else 2))
        o.append(text(IL - 10, YI(v) + 8, f"{int(round(v * 100))}%", 22, INK3, anchor="end"))
    for n, s in ((20, "20"), (100, "100"), (1000, "1,000")):
        o.append(text(XI(n), IB + 28, s, 22, INK3, anchor="middle"))
    pts = [(c, v) for c, v in zip(centers, naive) if 20 <= c <= 2000]
    pts_b = [(c, v) for c, v in zip(centers, base) if 20 <= c <= 2000]
    pts_s = [(c, v) for c, v in zip(centers, sif3) if 20 <= c <= 2000]

    def ipath(p):
        return "M" + " L".join(f"{f(XI(c))},{f(YI(v))}" for c, v in p)
    o.append(f'<path d="{ipath(pts_b)}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<path d="{ipath(pts_s)}" fill="none" stroke="{ACC}" stroke-width="3.5" stroke-dasharray="12 7"/>')
    o.append(f'<path d="{ipath(pts)}" fill="none" stroke="{AMB}" stroke-width="3" stroke-linejoin="round"/>')
    for c, v in pts:
        o.append(f'<circle cx="{f(XI(c))}" cy="{f(YI(v))}" r="5.5" fill="{AMB}" stroke="#fff" stroke-width="2"/>')
    o.append(text(IL + 8, IT + 40, "naive noise", 22, INK, 700))
    return svg(W, H, "Line chart: share of employees unique within their organisation, by organisation size on a log "
               "scale from 1 to 50,000. Organisation only (baseline): unique only in one-person firms, 3.7% overall. "
               "Seniority and function in the clear: high in small firms, 16.3% overall and 75.8% in firms under "
               "20. Naive suppression with noise over all values: a bump in firms of 100 to 499, 4.5% overall. "
               "SIF at epsilon 3 and 2 lies on the baseline, 3.7% overall.", "".join(o))


# ---------------------------------------------------------------- slide 9
def crawl():
    W, H = 1000, 566
    X0, SPAN = 380, 540
    o = []
    o.append(rect(0, 8, 30, 20, ACC2, None, 0, 4))
    o.append(text(42, 26, "Tranco top 10k (7,969)", 22, INK))
    o.append(rect(330, 8, 30, 20, ACC, None, 0, 4))
    o.append(text(372, 26, "B2B and news publishers (431)", 22, INK))
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 64, x, 528, LINE2 if v else LINE, 1 if v else 2))
        o.append(text(x, 556, f"{v}%", 22, INK3, anchor="middle"))
    rows = [("Vendor frame permitted", "frame-src chain", 88.8, 86.8, True),
            ("Page Wasm blocked", "dynamic probe", 3.7, 4.9, False),
            ("SIF rescues", "Wasm blocked, frame permitted", 0.8, 1.6, False),
            ("SIF inert", "both blocked", 2.9, 3.2, False)]
    for i, (name, sub, a, b, hl) in enumerate(rows):
        gt = 76 + i * 116
        o.append(text(0, gt + 32, name, 24, INK, 700))
        o.append(text(0, gt + 62, sub, 22, INK3))
        for j, (v, c, who) in enumerate(((a, ACC2, "Tranco top 10k"), (b, ACC, "B2B and news publishers"))):
            y = gt + 8 + j * 34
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


# ---------------------------------------------------------------- backup: per-cell
def percell():
    W, H = 1400, 470
    X0, SPAN = 400, 860
    o = [text(0, 30, "Probability that the true value is kept, at ε = 3", 24, INK2, 600)]
    for v in (0, 25, 50, 75, 100):
        x = X0 + SPAN * v / 100
        o.append(line(x, 56, x, 432, LINE2 if v else LINE, 1 if v else 2))
        o.append(text(x, 462, f"{v}%", 22, INK3, anchor="middle"))
    rows = [("Size", "4 values", 87, ACC), ("Seniority", "5 values", 83, ACC), ("Function", "10 values", 69, ACC),
            ("Industry", "20 values", 51, ACC), ("Joint cell", "4,000 values", 0.5, WARN)]
    for i, (name, sub, v, c) in enumerate(rows):
        y = 72 + i * 72
        o.append(text(0, y + 26, name, 26, INK, 700))
        o.append(text(170, y + 26, sub, 22, INK3))
        w = max(SPAN * v / 100, 4)
        o.append(f'<path d="M{X0},{y} L{f(X0 + w - 4)},{y} Q{f(X0 + w)},{y} {f(X0 + w)},{y + 4} '
                 f'L{f(X0 + w)},{y + 36} Q{f(X0 + w)},{y + 40} {f(X0 + w - 4)},{y + 40} L{X0},{y + 40} Z" '
                 f'fill="{c}"/>')
        o.append(text(X0 + w + 12, y + 29, f"{v}%", 24, INK, 700))
    return svg(W, H, "Bar chart at epsilon 3: per-axis noise keeps size 87%, seniority 83%, function 69%, industry "
               "51%; noise over the 4,000 joint cells keeps the true cell 0.5% of the time.", "".join(o))


# ---------------------------------------------------------------- backup: parties
def parties():
    W, H = 920, 604
    o = []
    o.append(rect(330, 0, 290, 72, PAPER, LINE, 2, 12))
    o.append(text(346, 30, "Vendor origin", 22, INK, 700))
    o.append(text(346, 58, "model, IP context", 22, INK2))
    o.append(rect(1, 100, 639, 230, "#eef3fc", ACC_LINE, 2, 14))
    o.append(text(18, 128, "Browser on the publisher's site", 22, INK3))
    o.append(rect(20, 148, 250, 162, "#fff", "#b9b5ab", 2, 10))
    o.append(text(36, 182, "T0 publisher page", 22, INK, 700))
    o.append(text(36, 214, "Prebid plug-in", 22, INK2))
    o.append(text(36, 244, "consent, SharedID", 22, INK2))
    o.append(rect(360, 148, 260, 162, "#fff", ACC, 3, 10, "10 6"))
    o.append(text(376, 182, "T1 + T2", 22, INK, 700))
    o.append(text(376, 214, "device signals,", 22, INK2))
    o.append(text(376, 244, "model, noise", 22, INK2))
    o.append(arrow(475, 74, 475, 146, ACC, 3))
    o.append(arrow(358, 236, 272, 236, ACC, 3))
    o.append(text(315, 222, "label", 22, ACC_INK, 700, "middle"))
    o.append(rect(680, 100, 239, 230, "#eef3fc", ACC_LINE, 2, 14))
    o.append(text(696, 128, "Advertiser's site", 22, INK3))
    o.append(rect(696, 148, 208, 162, "#fff", "#b9b5ab", 2, 10))
    o.append(text(712, 182, "Insight Tag", 22, INK, 700))
    o.append(text(712, 214, "li_fat_id cookie", 22, INK2))
    o.append(text(712, 244, "(30 days)", 22, INK2))
    o.append(text(712, 274, "runs SIF again", 22, INK2))
    o.append(arrow(642, 215, 678, 215, WARN, 3, "5 4", hl=10, hw=6, both=True))
    o.append(xbadge(186, 372, 14, 19))
    o.append(text(208, 380, "SharedID and li_fat_id are never joined", 22, WARN_INK, 700))
    o.append(rect(20, 440, 250, 84, PAPER, LINE, 2, 12))
    o.append(text(36, 474, "SSP", 22, INK, 700))
    o.append(text(36, 506, "header bidding", 22, INK2))
    o.append(arrow(145, 312, 145, 438, ACC, 3))
    o.append(text(158, 422, "user.data", 22, ACC_INK, 700, mono=True))
    o.append(rect(520, 440, 399, 162, PAPER, LINE, 2, 12))
    o.append(text(536, 474, "B2B DSP", 22, INK, 700))
    o.append(text(536, 506, "bids on the cohort", 22, INK2))
    o.append(text(536, 536, "li_fat_id → bid-time cohort", 22, INK2))
    o.append(text(536, 566, "floors: 300 total, 30/segment", 22, INK2))
    o.append(arrow(272, 482, 518, 482, INK2, 3, both=True))
    o.append(text(395, 468, "bid request / bid", 22, INK3, anchor="middle"))
    o.append(arrow(720, 438, 720, 332, INK2, 3))
    o.append(text(732, 402, "click", 22, INK3))
    o.append(arrow(880, 332, 880, 438, INK2, 3))
    o.append(text(868, 426, "conversion", 22, INK3, anchor="end"))
    diagram = svg(W, H, "Parties and data flows: the vendor origin serves the model and IP context to T1 in the "
                  "browser on the publisher's site; T1 and T2 pass only the noised label to T0, which sends it in "
                  "OpenRTB user.data through the SSP to the B2B DSP. A click carries li_fat_id to the advertiser's "
                  "site, whose Insight Tag stores it and returns it with the conversion. SharedID and li_fat_id are "
                  "never joined.", "".join(o))
    side = ('<div class="card box compact"><h3>Supply side</h3><ul>'
            '<li>Cohort in OpenRTB <code>user.data</code>, vendor <code>segtax</code></li>'
            '<li>Model version in <code>segclass</code>; noise parameters in <code>ext.noise</code></li>'
            '<li>Nothing in <code>user.eids</code></li></ul>'
            '<h3 style="margin-top:22px">Demand side</h3><ul>'
            '<li><code>li_fat_id</code>: click ID, first-party cookie for 30 days</li>'
            '<li>At click time the server records <code>li_fat_id</code> → bid-time cohort</li>'
            '<li>Conversions by cohort with Laplace noise, under floors of 300 total and 30 per segment</li>'
            '</ul></div>')
    return f'<div class="two" style="grid-template-columns:920px 1fr">{diagram}{side}</div>'


def main():
    src = open(SRC, encoding="utf-8").read()
    data = json.load(open(REID))
    parts = {"plainflow": plainflow(), "tiers": tiers(), "reid": reid(data), "crawl": crawl(),
             "percell": percell(), "parties": parties()}
    for k, v in parts.items():
        tag = f"<!--@svg:{k}-->"
        assert tag in src, k
        src = src.replace(tag, v)
    assert "<!--@svg:" not in src
    for ch in ("—", "–"):
        assert ch not in src, f"dash {hex(ord(ch))} found"
    open(OUT, "w", encoding="utf-8").write(src)
    print("wrote", OUT, len(src), "bytes")


main()
