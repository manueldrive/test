"""Build the Red Thread logo as outlined SVG (full + flat)."""
import math, sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

FONT = TTFont('/home/claude/logo/package/files/playfair-display-latin-900-normal.woff2')
GS = FONT.getGlyphSet(); CMAP = FONT.getBestCmap(); UPM = FONT['head'].unitsPerEm; HMTX = FONT['hmtx']

class Flat(BasePen):
    def __init__(s, gs): super().__init__(gs); s.rings = []; s.cur = []
    def _moveTo(s, p): s.cur = [p]
    def _lineTo(s, p): s.cur.append(p)
    def _curveToOne(s, a, b, c):
        p0 = s.cur[-1]
        for i in range(1, 13):
            t = i / 12; u = 1 - t
            s.cur.append((u*u*u*p0[0] + 3*u*u*t*a[0] + 3*u*t*t*b[0] + t*t*t*c[0], u*u*u*p0[1] + 3*u*u*t*a[1] + 3*u*t*t*b[1] + t*t*t*c[1]))
    def _qCurveToOne(s, a, b):
        p0 = s.cur[-1]
        for i in range(1, 9):
            t = i / 8; u = 1 - t
            s.cur.append((u*u*p0[0] + 2*u*t*a[0] + t*t*b[0], u*u*p0[1] + 2*u*t*a[1] + t*t*b[1]))
    def _closePath(s):
        if len(s.cur) > 2: s.rings.append(s.cur)
        s.cur = []
    _endPath = _closePath

def glyph(ch):
    g = CMAP[ord(ch)]; pen = Flat(GS); GS[g].draw(pen)
    def area(r): return sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))/2
    rings = [(area(r), Polygon(r).buffer(0)) for r in pen.rings]
    big = max(rings, key=lambda a: abs(a[0]))[0]
    outer = unary_union([p for a, p in rings if (a > 0) == (big > 0)])
    holes = unary_union([p for a, p in rings if (a > 0) != (big > 0)])
    return outer.difference(holes), HMTX[g][0]

def word(text, size, track):
    k = size / UPM; x = 0; parts = []
    for i, ch in enumerate(text):
        g, adv = glyph(ch)
        g = affinity.scale(g, k, -k, origin=(0, 0)); g = affinity.translate(g, x, 0)
        parts.append(g); x += adv * k + (track if i < len(text) - 1 else 0)
    return parts

# ---- layout (pre-rotation, y down, baseline at 0) ----
RED = word('RED', 132, 4)
redU = unary_union(RED); rb = redU.bounds; redW = rb[2] - rb[0]
# THREAD sized so both words share one width
probe = unary_union(word('THREAD', 70, 3)); pw = probe.bounds[2] - probe.bounds[0]
tsize = 70 * redW / pw * 1.0
THR = word('THREAD', tsize, 3 * tsize / 70)
thrU = unary_union(THR); tb = thrU.bounds
# centre both on x=0; THREAD below RED
dxR = -(rb[0] + rb[2]) / 2; RED = [affinity.translate(g, dxR, 0) for g in RED]
gap = 20
dyT = rb[3] + gap - tb[1]; dxT = -(tb[0] + tb[2]) / 2
THR = [affinity.translate(g, dxT, dyT) for g in THR]
redU = unary_union(RED); thrU = unary_union(THR); rb = redU.bounds; tb = thrU.bounds

def pathd(geom, nd=1):
    f = lambda v: f'{v:.{nd}f}'.rstrip('0').rstrip('.')
    out = []
    geoms = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for p in geoms:
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)[:-1]
            out.append('M' + ' '.join(f'{f(x)} {f(y)}' for x, y in pts) + 'Z')
    return ''.join(out)

# ---- thread: S-curve, over R, under E, over D ----
top, bot = rb[1], rb[3]; H = bot - top
cx = [ (g.bounds[0] + g.bounds[2]) / 2 for g in RED ]
gapRE = (RED[0].bounds[2] + RED[1].bounds[0]) / 2; gapED = (RED[1].bounds[2] + RED[2].bounds[0]) / 2
mid = top + H * .5
pinL = (rb[0] - 40, mid + 6); pinR = (rb[2] + 40, mid - 6)
pts = [pinL, (rb[0] + 8, top - 4), (gapRE, bot + 4), (gapED, top - 4), (rb[2] - 8, bot + 4), pinR]
def catmull(P, n=24):
    P = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        for j in range(n):
            t = j / n; t2 = t*t; t3 = t2*t
            out.append(tuple(.5 * ((2*p1[k]) + (-p0[k]+p2[k])*t + (2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t2 + (-p0[k]+3*p1[k]-3*p2[k]+p3[k])*t3) for k in (0, 1)))
    out.append(P[-2]); return out
TP = catmull(pts)
td = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in TP)
# over zones: R and D columns, bounded at the letter gaps
y0, y1 = top - 60, bot + 60
overR = (pinL[0] - 30, RED[0].bounds[2] + 12); overD = (gapED, pinR[0] + 30)

# ---- extrusion ----
def stack(name, d, n, c0, c1):
    """smooth extrusion: many sub-pixel copies, colour runs near -> far"""
    out = []
    for i in range(n, 0, -1):
        t = i / n
        col = '#' + ''.join(f'{round(a + (b - a) * t):02x}' for a, b in zip(c0, c1))
        out.append(f'<use href="#{name}" x="{d[0]*t:.2f}" y="{d[1]*t:.2f}" fill="{col}"/>')
    return ''.join(out)
hexrgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

ROT = -5
allU = unary_union([redU, thrU])
rot = affinity.rotate(unary_union([allU, Polygon([(pinL[0]-12, pinL[1]-12), (pinR[0]+12, pinR[1]-12), (pinR[0]+12, top-20), (pinL[0]-12, top-20)])]), ROT, origin=(0, 0))
bx = rot.bounds; M = 26
VB = (bx[0] - M, bx[1] - M, bx[2] - bx[0] + 2*M + 14, bx[3] - bx[1] + 2*M + 20)

def svg(full=True):
    dR, dT = (7, 9), (5, 6.5)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB[0]:.1f} {VB[1]:.1f} {VB[2]:.1f} {VB[3]:.1f}" width="{VB[2]:.0f}" height="{VB[3]:.0f}" role="img" aria-label="Red Thread">',
         '<defs>',
         f'<path id="r" d="{pathd(redU)}"/>', f'<path id="t" d="{pathd(thrU)}"/>', f'<path id="e" d="{pathd(RED[1])}"/>', f'<path id="th" d="{td}"/>',
         '<linearGradient id="gR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF8F2"/><stop offset="1" stop-color="#E9E2D5"/></linearGradient>',
         '<linearGradient id="gT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF4A5C"/><stop offset="1" stop-color="#E8293D"/></linearGradient>',
         '<radialGradient id="pin" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#FF9AA4"/><stop offset=".35" stop-color="#FF3B4E"/><stop offset="1" stop-color="#8E1322"/></radialGradient>',
         '<filter id="soft" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>',
         '<filter id="tsh" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="1.6"/></filter>',
         f'<clipPath id="over"><rect x="{overR[0]:.1f}" y="{y0:.1f}" width="{overR[1]-overR[0]:.1f}" height="{y1-y0:.1f}"/><rect x="{overD[0]:.1f}" y="{y0:.1f}" width="{overD[1]-overD[0]:.1f}" height="{y1-y0:.1f}"/></clipPath>',
         '</defs>', f'<g transform="rotate({ROT})">']
    def thread(w):
        return (f'<use href="#th" fill="none" stroke="#7E0F1C" stroke-width="{w+1.6}" stroke-linecap="round"/>'
                f'<use href="#th" fill="none" stroke="#FF3B4E" stroke-width="{w}" stroke-linecap="round"/>'
                + (f'<use href="#th" x="-.5" y="-.9" fill="none" stroke="#FFB3BB" stroke-opacity=".55" stroke-width="{w*.28:.2f}" stroke-linecap="round"/>' if full else ''))
    if full:
        s.append(f'<g filter="url(#soft)" opacity=".6"><use href="#r" x="{dR[0]+8}" y="{dR[1]+12}" fill="#000"/><use href="#t" x="{dT[0]+8}" y="{dT[1]+12}" fill="#000"/></g>')
    # thread, under layer (behind the letters)
    s.append(thread(4.2 if full else 5))
    if full:
        s.append(stack('t', dT, 26, hexrgb('#C02436'), hexrgb('#3E0A11')))
        s.append(stack('r', dR, 34, hexrgb('#B3AA9B'), hexrgb('#3B352E')))
    s.append('<use href="#t" fill="url(#gT)"/><use href="#r" fill="url(#gR)"/>')
    # thread, over layer with a cast shadow on the letters
    s.append('<g clip-path="url(#over)">')
    if full: s.append('<use href="#th" x="3" y="4.5" fill="none" stroke="#000" stroke-opacity=".45" stroke-width="5" stroke-linecap="round" filter="url(#tsh)"/>')
    s.append(thread(4.2 if full else 5) + '</g>')
    # the E sits on top of the thread, so it dives under it cleanly
    if full: s.append(stack('e', dR, 34, hexrgb('#B3AA9B'), hexrgb('#3B352E')))
    s.append('<use href="#e" fill="url(#gR)"/>')
    # pins
    for (x, y) in (pinL, pinR):
        if full:
            s.append(f'<ellipse cx="{x+3:.1f}" cy="{y+5:.1f}" rx="9" ry="7" fill="#000" opacity=".45" filter="url(#tsh)"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="url(#pin)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="none" stroke="#5A0B15" stroke-opacity=".6" stroke-width="1"/>'
                     f'<ellipse cx="{x-2.8:.1f}" cy="{y-3.2:.1f}" rx="2.6" ry="1.7" fill="#fff" opacity=".8" transform="rotate(-30 {x-2.8:.1f} {y-3.2:.1f})"/>')
        else:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#FF3B4E"/>')
    s.append('</g></svg>')
    return ''.join(s)

open(sys.argv[1] + '/logo.svg', 'w').write(svg(True))
open(sys.argv[1] + '/logo-flat.svg', 'w').write(svg(False))
print('viewBox', [round(v) for v in VB], 'THREAD size', round(tsize, 1))
