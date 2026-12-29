"""Draws the cards of this profile. Two people, one pair of earphones, and a heart in the wire, as in SAM Music's Duet.

python3 tools/make.py <Google Sans Flex (wght) .ttf>      needs fonttools

A picture in a README can't run scripts or load fonts: every letter is an outline and every movement is SMIL.
The faces and the wire are worked out frame by frame, so the wire never leaves an ear."""
import math, pathlib, random, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FONTS = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (500, 700, 800)}
T, FPS, BEAT = 24, 10, 2.4                      # one round, pictures a second, one sway (four beats)
SKIES = [("#0F5F6B", "#86DDB4"), ("#B02E58", "#FF9D7E"), ("#26387A", "#F08AAE"), ("#B4431A", "#FFC45A")]
SONGS = [("Founder of ImuTechz", "Open-source tools, built in public"), ("Maker of SAM Music", "A free music app for Android"),
         ("AI Developer intern", "Potion Labs, Kolkata"), ("B.Tech CSE (AI)", "MAKAUT, West Bengal")]
COAL, INK = "#2B1020", "#1D1D22"
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"
ease = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))


def text(s, x, y, size, weight=700, fill="#fff", at="start", extra="", gap=0):
    f = FONTS[weight]; g, cmap, hmtx, k = f.getGlyphSet(), f.getBestCmap(), f["hmtx"], size / f["head"].unitsPerEm
    wide = sum(hmtx[cmap[ord(c)]][0] * k + gap for c in s) - gap
    x -= {"start": 0, "middle": wide / 2, "end": wide}[at]
    pen = SVGPathPen(g, ntos=lambda v: n(v))
    for c in s:
        g[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += hmtx[cmap[ord(c)]][0] * k + gap
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


def width(s, size, weight=700):
    f = FONTS[weight]; return sum(f["hmtx"][f.getBestCmap()[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm


def arc(x, y, w, h, start, sweep):
    a, b = math.radians(start), math.radians(start + sweep); rx, ry = w / 2, h / 2; cx, cy = x + rx, y + ry
    return f"M{n(cx + rx * math.cos(a))} {n(cy + ry * math.sin(a))}A{n(rx)} {n(ry)} 0 {int(sweep > 180)} 1 {n(cx + rx * math.cos(b))} {n(cy + ry * math.sin(b))}"


def anim(name, values, dur=T, kind=None, extra=""):
    v = ";".join(values)
    if kind: return f'<animateTransform attributeName="transform" type="{kind}" values="{v}" dur="{dur}s" repeatCount="indefinite" {extra}/>'
    return f'<animate attributeName="{name}" values="{v}" dur="{dur}s" repeatCount="indefinite" {extra}/>'


def dots(count, seed, w, h, x0=0, y0=0, dark=True):
    """Specks: many in the lower right corner, fewer towards the upper left. The light ones the other way round."""
    by, d = random.Random(seed), ""
    while count:
        x, y = by.random(), by.random()
        if by.random() > ((x + y) / 2) ** 4 * 1.1 + .02: continue
        if not dark: x, y = 1 - x, 1 - y
        d += f"M{n(x0 + x * w)} {n(y0 + y * h)}h0"; count -= 1
    return d


def blob(r, wob, phase=1.3, k=48):
    p = [(r * (1 + wob * math.sin(3 * a + phase) + wob * .6 * math.sin(5 * a - phase))) for a in (2 * math.pi * i / k for i in range(k))]
    return "M" + "L".join(f"{n(q * math.cos(2 * math.pi * i / k))} {n(q * math.sin(2 * math.pi * i / k))}" for i, q in enumerate(p)) + "Z"


# ---- the two, drawn as in the app
def person(name, skin, hair, r, eyes_open, ear):
    line = f'fill="none" stroke="{COAL}" stroke-width="{n(r * .075)}" stroke-linecap="round"'
    out = f'<radialGradient id="{name}s" gradientUnits="userSpaceOnUse" cx="{n(-r * .7)}" cy="{n(-r * .85)}" r="{n(r * 1.7)}"><stop offset="0" stop-color="#fff" stop-opacity=".62"/><stop offset=".5" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    if hair == 0: out += f'<path {line} d="' + "".join(f"M{n(k * r * .1)} {n(-r * .9)}L{n(k * r * .3)} {n(-r * (1.24 - .06 * k * k))}" for k in (-1, 0, 1)) + '"/>'
    else: out += f'<path {line} d="' + "".join(arc(-r * .02, -r * (1.2 - .1 * k), r * .74, r * .6, 180 + 8 * k, 78) for k in (0, 1)) + '"/>'
    shape = blob(r, .012)
    out += f'<path d="{shape}" fill="{skin}"/><path d="{shape}" fill="url(#{name}s)"/>'
    by, specks = random.Random(5), ""
    for _ in range(130):
        a, q = by.random() * 2 * math.pi, r * .93 * math.sqrt(by.random())
        if by.random() < (math.cos(a - .78) * q / r + 1) / 2: specks += f"M{n(q * math.cos(a))} {n(q * math.sin(a))}h0"
    out += f'<path d="{specks}" stroke="{COAL}" stroke-opacity=".28" stroke-width="{n(r * .025)}" stroke-linecap="round"/>'
    cheeks = "".join(f"M{n(k * r * .56 + z * r * .1 - r * .04)} {n(r * .32)}L{n(k * r * .56 + z * r * .1 + r * .05)} {n(r * .15)}" for k in (-1, 1) for z in (-1, 0, 1))
    out += f'<path d="{cheeks}" stroke="#EF5F82" stroke-opacity=".62" stroke-width="{n(r * .062)}" stroke-linecap="round"/>'
    shut = "".join(arc(k * r * .33 - r * .15, -r * .12, r * .3, r * .26, 200, 140) for k in (-1, 1)) + arc(-r * .21, r * .08, r * .42, r * .34, 18, 144)
    wide = "".join(f'<ellipse cx="{n(k * r * .33 + ear * r * .06)}" cy="{n(-r * .05)}" rx="{n(r * .1)}" ry="{n(r * .14)}" fill="{COAL}"/><circle cx="{n(k * r * .33 + ear * r * .06 + r * .03)}" cy="{n(-r * .11)}" r="{n(r * .04)}" fill="#fff"/>' for k in (-1, 1)) + f'<ellipse cx="0" cy="{n(r * .3)}" rx="{n(r * .1)}" ry="{n(r * .13)}" fill="{COAL}"/>'
    out += f'<g><path {line} d="{shut}"/>{switch([0 if e else 1 for e in eyes_open])}</g><g opacity="0">{wide}{switch([1 if e else 0 for e in eyes_open])}</g>'
    return out


def switch(states):
    """Opacity that jumps, written only where it changes."""
    ts, vs = [0], [states[0]]
    for i, s in enumerate(states):
        if s != vs[-1]: ts.append(i / len(states)); vs.append(s)
    return "" if len(vs) == 1 else anim("opacity", map(str, vs), extra=f'calcMode="discrete" keyTimes="{";".join(f"{t:.4f}" for t in ts)}"')


def heart(cx, cy, s, start=True):
    p = [(1.5, -.15, .95, -1.05, .42, -.95), (.15, -.9, 0, -.65, 0, -.5), (0, -.65, -.15, -.9, -.42, -.95), (-.95, -1.05, -1.5, -.15, 0, .9)]
    return (f"M{n(cx)} {n(cy + .9 * s)}" if start else "") + "".join("C" + " ".join(f"{n(cx + q[i] * s)} {n(cy + q[i + 1] * s)}" for i in (0, 2, 4)) for q in p)


def wire(a, b, c, s, drop, sway):
    tx, ty = c[0], c[1] + .9 * s
    return (f"M{n(a[0])} {n(a[1])}C{n(a[0] + s * .2 + sway)} {n(a[1] + drop)} {n(tx - 1.35 * s + sway * .5)} {n(ty + .95 * s)} {n(tx)} {n(ty)}" + heart(c[0], c[1], s, False) +
            f"C{n(tx + 1.35 * s + sway * .5)} {n(ty + .95 * s)} {n(b[0] - s * .2 + sway)} {n(b[1] + drop)} {n(b[0])} {n(b[1])}")


def stage(cx, py, r):
    """Everything that sways. Every six seconds another song: they look up, and at each change they do something else."""
    s, cy, far = r * .89, py + r * .86, r * 2.12
    P = {"a": [], "b": []}; W, H, open_ = [], [], []
    for i in range(T * FPS + 1):
        t = i / FPS; sway = math.sin(2 * math.pi * t / BEAT); nod = abs(math.sin(4 * math.pi * t / BEAT)); q = t % 6; song = int(t // 6) % 4; ears = {}
        up = math.sin(math.pi * min(1, q / .6)) if q < .6 and 0 < t < T else 0                    # the hop at every change
        big = math.sin(math.pi * ease((q - 3) / 1.2)) if 3 < q < 4.2 else 0
        for name, side in (("a", -1), ("b", 1)):
            x, y, turn = cx + side * far, py - r * .09 * nod - r * .3 * up, sway * 4.5
            if song == 1: x -= side * r * .34 * big; turn += side * 9 * big                         # closer, heads together
            if song == 2: y -= r * .62 * big; turn += side * 360 * ease((q - 3) / 1.2)             # a somersault
            if song == 3: y -= r * .5 * abs(math.sin(math.pi * ease((q - 3) / 1.2) * 2 + (0 if side < 0 else math.pi / 2))) * (big > 0) * min(1, big * 3)  # by turns
            k = math.radians(turn); ex, ey = -side * r * .97, r * .04
            ears[name] = (x + ex * math.cos(k) - ey * math.sin(k), y + ex * math.sin(k) + ey * math.cos(k))
            P[name].append((x, y, turn))
        beat = 1 + .05 * nod + .16 * up + .13 * big
        W.append(wire(ears["a"], ears["b"], (cx, cy), s * beat, r * 1.05, sway * r * .1)); H.append(heart(cx, cy, s * beat)); open_.append(q < .55 and 0 < t < T)
    # a turn that ends at 360 is the same as one that ends at 0: the jump back is not seen
    def body(name, skin, hair, ear):
        v = P[name]
        turns = [f"{n(x[2])}" for x in v]
        return (f'<g>{anim("", [f"{n(x[0])} {n(x[1])}" for x in v], kind="translate")}<g>{anim("", turns, kind="rotate")}{person(name, skin, hair, r, open_, ear)}'
                f'<circle cx="{n(ear * r * .97)}" cy="{n(r * .04)}" r="{n(r * .17)}" fill="#fff"/><circle cx="{n(ear * r * .97)}" cy="{n(r * .04)}" r="{n(r * .055)}" fill="{COAL}"/></g></g>')
    w = r * .105
    fill = "".join(f'M{n(cx - 1.2 * s)} {n(cy + s * (1.5 - 3.1 * k / 16) + .42 * s)}L{n(cx + 1.2 * s)} {n(cy + s * (1.5 - 3.1 * k / 16) - .42 * s)}' for k in range(17))
    out = f'<defs><clipPath id="hc"><path d="{H[0]}">{anim("d", H)}</path></clipPath><path id="wire" d="{W[0]}">{anim("d", W)}</path></defs>'
    # the heart is coloured in with chalk, stroke by stroke, while they hold it, once in every song
    long = math.hypot(2.4 * s, .84 * s)
    out += f'<g clip-path="url(#hc)"><path d="{fill}" stroke="#FFB9CB" stroke-width="{n(s * .17)}" stroke-linecap="round" pathLength="17" stroke-dasharray="17 40" stroke-dashoffset="17">{anim("stroke-dashoffset", ["17", "17", "0", "0", "17"], 6, extra=chr(107) + "eyTimes=" + chr(34) + "0;.3;.5;.86;1" + chr(34))}</path></g>'
    out += f'<g fill="none" stroke-linecap="round"><use href="#wire" stroke="#000" stroke-opacity=".16" stroke-width="{n(w * 1.25)}" transform="translate(0 {n(w * .7)})"/><use href="#wire" stroke="#fff" stroke-opacity=".94" stroke-width="{n(w)}"/><use href="#wire" stroke="#10363c" stroke-opacity=".3" stroke-width="{n(w * .34)}" stroke-dasharray="1 {n(w * 2)} {n(w * .5)} {n(w * 3.3)} 2 {n(w * 1.4)}"/></g>'
    out += body("a", "#FFB9CB", 0, 1) + body("b", "#FFC9A8", 1, -1)
    # chalk dust and small hearts fly from the heart when the song changes
    by = random.Random(3); puffs = ""
    for k in range(26):
        a, q = by.random() * 2 * math.pi, r * (1.3 + by.random() * 1.7); size = r * (.03 + .05 * by.random())
        puffs += f'<circle r="{n(size)}" cx="{n(cx)}" cy="{n(cy)}" fill="#fff" opacity="0">' + anim("cx", [n(cx), n(cx + q * math.cos(a)), n(cx + q * math.cos(a) * 1.05)], 6, extra='keyTimes="0;.2;1" calcMode="spline" keySplines=".1 .7 .3 1;0 0 1 1"') + anim("cy", [n(cy), n(cy + q * math.sin(a) * .8), n(cy + q * math.sin(a) * .8 + r * .4)], 6, extra='keyTimes="0;.2;1" calcMode="spline" keySplines=".1 .7 .3 1;0 0 1 1"') + anim("opacity", ["0", ".95", "0", "0"], 6, extra='keyTimes="0;.02;.22;1"') + "</circle>"
    for k in range(7):
        x, tall, late = cx + r * (-.9 + .3 * k), r * (1.9 + .5 * by.random()), .5 + .055 * k; size = r * (.1 + .07 * by.random())
        puffs += f'<path d="{heart(0, 0, size)}" fill="#fff" opacity="0">' + anim("", [f"{n(cx)} {n(cy)}", f"{n(cx)} {n(cy)}", f"{n((cx + x) / 2 + r * .15)} {n(cy - tall / 2)}", f"{n(x)} {n(cy - tall)}", f"{n(x)} {n(cy - tall)}"], 6, "translate", f'keyTimes="0;{late:.3f};{late + .1:.3f};{late + .2:.3f};1"') + anim("opacity", ["0", "0", "1", "0", "0"], 6, extra=f'keyTimes="0;{late:.3f};{late + .05:.3f};{late + .2:.3f};1"') + "</path>"
    return out + puffs


def note(x, y, size, dur, late, blur=False):
    d = f"M{n(size * .3)} 0V{n(-size)}c{n(size * .1)} {n(size * .3)} {n(size * .5)} {n(size * .25)} {n(size * .42)} {n(size * .68)}"
    return (f'<g opacity="0">{anim("opacity", ["0", "1", "1", "0"], dur, extra=f"begin={chr(34)}-{late}s{chr(34)}")}<g>{anim("", [f"{n(x)} {n(y)}", f"{n(x + size * .8)} {n(y - size * 1.6)}", f"{n(x - size * .3)} {n(y - size * 3.2)}", f"{n(x + size * .6)} {n(y - size * 5)}"], dur, "translate", f"begin={chr(34)}-{late}s{chr(34)}")}'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{n(size * .14)}" stroke-linecap="round"/><ellipse rx="{n(size * .32)}" ry="{n(size * .24)}" transform="rotate(-20)" fill="#fff"/></g></g>')


def paper(w, h, cx, cy):
    """The walls. The next colour flows out of the heart when another song begins, and light moves over them, out of focus."""
    far, out, defs = math.hypot(max(cx, w - cx), max(cy, h - cy)) * 1.1, "", ""
    for k in range(5):
        back, blush = SKIES[k % 4]
        if k < 4: defs += f'<radialGradient id="g{k}" gradientUnits="userSpaceOnUse" cx="{n(w * .16)}" cy="{n(h * .08)}" r="{n(max(w, h) * .78)}">' + "".join(f'<stop offset="{o}" stop-color="{blush}" stop-opacity="{a}"/>' for o, a in ((0, .9), (.25, .76), (.5, .45), (.75, .14), (1, 0))) + f'</radialGradient><radialGradient id="l{k}"><stop offset="0" stop-color="{blush}" stop-opacity=".75"/><stop offset=".5" stop-color="{blush}" stop-opacity=".26"/><stop offset="1" stop-color="{blush}" stop-opacity="0"/></radialGradient>'
        lights = "".join(f'<circle r="{n(R)}" fill="url(#l{k % 4})">{anim("", [f"{n(x * w)} {n(y * h)}" for x, y in way], 12, "translate")}</circle>' for R, way in ((h * .55, ((.95, .1), (.7, .45), (.98, .8), (.95, .1))), (h * .4, ((.3, 1), (.55, .75), (.2, .85), (.3, 1)))))
        wall = f'<rect width="{w}" height="{h}" fill="{back}"/><rect width="{w}" height="{h}" fill="url(#g{k % 4})"/>{lights}'
        if k:
            t0, t1 = (6 * k if k < 4 else 22.6) / T, (6 * k + 1.3 if k < 4 else 23.9) / T
            keys = f'keyTimes="0;{t0:.4f};{t1:.4f};1" calcMode="spline" keySplines="0 0 1 1;.5 0 .3 1;0 0 1 1"'
            defs += f'<clipPath id="c{k}"><path d="{flow(cx, cy, 0, k)}">{anim("d", [flow(cx, cy, 0, k), flow(cx, cy, 0, k), flow(cx, cy, far, k), flow(cx, cy, far, k)], extra=keys)}</path></clipPath>'
            # a chalk ring runs ahead of the colour
            ring = f'<path d="{flow(cx, cy, 0, k)}" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-dasharray="26 9 3 7 40 11" opacity="0">{anim("d", [flow(cx, cy, 0, k), flow(cx, cy, 0, k), flow(cx, cy, far, k), flow(cx, cy, far, k)], extra=keys)}{anim("opacity", ["0", "0", ".85", "0", "0"], extra=f"keyTimes={chr(34)}0;{t0:.4f};{t0 + .004:.4f};{t1:.4f};1{chr(34)}")}</path>'
            wall = f'<g clip-path="url(#c{k})">{wall}</g>{ring}'
        out += wall
    grain = f'<path d="{dots(430, 11, w, h)}" stroke="#14060F" stroke-opacity=".3" stroke-width="2.6" stroke-linecap="round"/><path d="{dots(150, 12, w, h, dark=False)}" stroke="#fff" stroke-opacity=".42" stroke-width="2.3" stroke-linecap="round"/>'
    by = random.Random(21)                                                     # chalk dust that glitters by turns
    for k in range(4): grain += f'<path d="{"".join(f"M{n(by.random() * w)} {n(by.random() * h)}h0" for _ in range(16))}" stroke="#fff" stroke-width="3.4" stroke-linecap="round" opacity=".1">{anim("opacity", [".08", ".9", ".08"], 3 + k * .7, extra=f"begin={chr(34)}-{k}s{chr(34)}")}</path>'
    # out of focus and near the eye: big soft rounds that drift past
    defs += '<radialGradient id="bk"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".72" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
    for k in range(9):
        x, y, R = by.random() * w, by.random() * h, h * (.04 + .1 * by.random())
        grain += f'<circle r="{n(R)}" fill="url(#bk)">{anim("", [f"{n(x)} {n(y)}", f"{n(x + 70)} {n(y - 60)}", f"{n(x - 40)} {n(y - 20)}", f"{n(x)} {n(y)}"], 12 if k % 2 else 24, "translate")}</circle>'
    return defs, out + grain


def flow(cx, cy, r, phase, k=20):
    """A round edge as a hand would pour it. The same number of points at every size, so it can grow."""
    p = [(cx + q * math.cos(a), cy + q * math.sin(a)) for a, q in ((2 * math.pi * i / k, r * (1 + .06 * math.sin(3 * 2 * math.pi * i / k + phase) + .04 * math.sin(5 * 2 * math.pi * i / k - phase))) for i in range(k))]
    mid = [((p[i][0] + p[(i + 1) % k][0]) / 2, (p[i][1] + p[(i + 1) % k][1]) / 2) for i in range(k)]
    return f"M{n(mid[-1][0])} {n(mid[-1][1])}" + "".join(f"Q{n(p[i][0])} {n(p[i][1])} {n(mid[i][0])} {n(mid[i][1])}" for i in range(k)) + "Z"


def player(x, y, w, h, size):
    """What plays now: a song for each thing about him, and the song line as a wave."""
    disc, tx = h / 2, x + h * 1.02; out = f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(h * .36)}" fill="{INK}"/>'
    out += f'<g transform="translate({n(x + disc)} {n(y + disc)})"><circle r="{n(h * .34)}" fill="#33333b"/><g fill="none" stroke="#fff" stroke-linecap="round"><g>{anim("", ["0", "360"], 4.8, "rotate")}<path d="{arc(-h * .25, -h * .25, h * .5, h * .5, 0, 70)}{arc(-h * .25, -h * .25, h * .5, h * .5, 180, 70)}" stroke-width="{n(h * .03)}" stroke-opacity=".55"/><path d="{arc(-h * .16, -h * .16, h * .32, h * .32, 90, 60)}{arc(-h * .16, -h * .16, h * .32, h * .32, 270, 60)}" stroke-width="{n(h * .03)}" stroke-opacity=".4"/></g><path d="{arc(-h * .34, -h * .34, h * .68, h * .68, -90, 359.9)}" stroke-width="{n(h * .045)}" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100">{anim("stroke-dashoffset", ["100", "0"], 6)}</path></g><path d="{heart(0, -h * .005, h * .075)}" fill="#FFB9CB"/></g>'
    out += '<filter id="rack" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="0">' + anim("stdDeviation", ["9", "0", "0", "9"], 6, extra='keyTimes="0;.09;.95;1"') + "</feGaussianBlur></filter><g filter=\"url(#rack)\">"
    for k, (a, b) in enumerate(SONGS):
        on = ["1" if j == k else "0" for j in range(4)]
        out += f'<g opacity="{on[0]}">{anim("opacity", on, extra=f"calcMode={chr(34)}discrete{chr(34)}")}{text(a, tx, y + h * .46, size, 700)}{text(b, tx, y + h * .46 + size * 1.02, size * .66, 500, "#c9c6d4")}</g>'
    out += "</g>"
    u = h * (.1 if w > 800 else .08); bx = x + w - u * 9.5                                            # pause, next
    out += f'<path d="M{n(bx - u * .7)} {n(y + h / 2 - u * 1.5)}v{n(u * 3)}M{n(bx + u * .7)} {n(y + h / 2 - u * 1.5)}v{n(u * 3)}" stroke="#fff" stroke-width="{n(u * .8)}" stroke-linecap="round"/><path d="M{n(bx + u * 3.6)} {n(y + h / 2 - u * 1.3)}l{n(u * 2)} {n(u * 1.3)}l{n(-u * 2)} {n(u * 1.3)}zM{n(bx + u * 6.2)} {n(y + h / 2 - u * 1.3)}v{n(u * 2.6)}" fill="#fff" stroke="#fff" stroke-width="{n(u * .5)}" stroke-linecap="round" stroke-linejoin="round"/>'
    return out


def wave(x0, x1, y, amp):
    """The song line: behind the knob it swings, before it lies still."""
    long = 46; step = long / 2; d = f"M{n(x0 - long)} {n(y)}" + "".join(f"q{n(step / 2)} {n(amp * (-1) ** i * 2)} {n(step)} 0" for i in range(int((x1 - x0 + 2 * long) / step) + 2))
    return (f'<clipPath id="wl"><rect x="{n(x0 - 4)}" y="{n(y - amp * 3)}" width="0" height="{n(amp * 6)}">{anim("width", ["4", n(x1 - x0 + 4)], 6)}</rect></clipPath><path d="M{n(x0)} {n(y)}H{n(x1)}" stroke="#fff" stroke-opacity=".22" stroke-width="6" stroke-linecap="round"/>'
            f'<g clip-path="url(#wl)"><path d="{d}" fill="none" stroke="#FFB9CB" stroke-width="6" stroke-linecap="round">{anim("", ["0 0", f"{long} 0"], 1.2, "translate")}</path></g><circle cy="{n(y)}" r="10" fill="#fff">{anim("cx", [n(x0), n(x1)], 6)}</circle>')


def svg(w, h, label, defs, inside, rx=44):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><title>{label}</title><defs><clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs><g clip-path="url(#card)">{inside}</g></svg>'


def hero(phone):
    w, h = (680, 1010) if phone else (1200, 640); r = 82 if phone else 84
    cx, py = (340, 520) if phone else (872, 196); cy = py + r * .86
    defs, walls = paper(w, h, cx, cy); far = r * 2.12
    if phone: words = text("Hey, I’m", 52, 104, 38, 700) + text("Shubham", 47, 206, 112, 800, gap=-2) + text("Mallick", 47, 316, 112, 800, gap=-2); bar = player(34, 800, 612, 124, 31); line = wave(56, 624, 963, 7)
    else: words = text("Hey, I’m", 66, 128, 36, 700) + text("Shubham", 61, 236, 112, 800, gap=-2) + text("Mallick", 61, 346, 112, 800, gap=-2) + text("Kolkata, India", 66, 402, 30, 500, "#fff", extra='opacity=".9"'); bar = player(40, 468, 1120, 112, 34); line = wave(66, 1134, 608, 7)
    names = text("You", cx - far, py + r * 1.62, r * .33, 700, at="middle") + text("Shubham", cx + far, py + r * 1.62, r * .33, 700, at="middle")
    notes = note(cx - far - r * 1.35, py + r * .2, r * .3, 5, 0) + note(cx + far + r * 1.1, py - r * .1, r * .3, 6, 2) + note(cx - far - r * .9, py - r * .2, r * .24, 7, 4) + note(cx + far + r * 1.35, py + r * .7, r * .24, 5.5, 1)
    shot = f'<g>{anim("", ["0 0", f"{-w * .012:.1f} {-h * .012:.1f}", "0 0"], 24, "translate")}<g>{anim("", ["1", "1.025", "1"], 12, "scale")}{notes}{stage(cx, py, r)}{names}</g></g>'      # the camera breathes
    return svg(w, h, "Shubham Mallick, Kolkata: founder of ImuTechz, maker of SAM Music, AI Developer intern at Potion Labs, B.Tech CSE (AI) at MAKAUT", defs, walls + words + shot + bar + line)


def tile(k, x, y, w, h, title, sub, art):
    back, blush = SKIES[k]
    return (f'<radialGradient id="t{k}" gradientUnits="userSpaceOnUse" cx="{n(w * .16)}" cy="{n(h * .08)}" r="{n(w * .95)}"><stop offset="0" stop-color="{blush}" stop-opacity=".9"/><stop offset=".5" stop-color="{blush}" stop-opacity=".45"/><stop offset="1" stop-color="{blush}" stop-opacity="0"/></radialGradient>'
            f'<g transform="translate({n(x)} {n(y)})"><g>{anim("", ["0 0", "0 -7", "0 0"], 2.4, "translate", f"begin={chr(34)}-{k * .6}s{chr(34)} calcMode={chr(34)}spline{chr(34)} keySplines={chr(34)}.4 0 .6 1;.4 0 .6 1{chr(34)}")}<rect width="{w}" height="{h}" rx="34" fill="{back}"/><rect width="{w}" height="{h}" rx="34" fill="url(#t{k})"/>'
            f'<path d="{dots(90, 30 + k, w - 20, h - 20, 10, 10)}" stroke="#14060F" stroke-opacity=".3" stroke-width="2.4" stroke-linecap="round"/><path d="{dots(30, 40 + k, w - 20, h - 20, 10, 10, False)}" stroke="#fff" stroke-opacity=".45" stroke-width="2.2" stroke-linecap="round"/>'
            f'<g transform="translate({n(w / 2)} 78)" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{art}</g>{text(title, w / 2, h - 58, 30, 700, at="middle")}{text(sub, w / 2, h - 27, 19, 500, at="middle")}</g></g>')


def draws(d, late=0):
    """A chalk line that is drawn, stays, and is wiped away."""
    return f'<path d="{d}" pathLength="100" stroke-dasharray="100" stroke-dashoffset="0">{anim("stroke-dashoffset", ["100", "0", "0", "-100"], 6, extra=f"keyTimes={chr(34)}0;.22;.86;1{chr(34)} begin={chr(34)}-{late}s{chr(34)}")}</path>'


def what(phone):
    w, h = (680, 520) if phone else (1200, 256); a, b = (324, 240) if phone else (282, 226)
    pop = lambda x, y, late, r=7: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="none">{anim("r", [str(r), str(r * 1.9), str(r)], 1.2, extra=f"begin={chr(34)}-{late}s{chr(34)}")}</circle>'
    arts = [draws("M-52 -40H52V-12H-52ZM-52 12H52V40H-52Z", 1) + pop(-32, -26, 0, 5) + pop(-32, 26, .6, 5) + draws("M-8 -26H32M-8 26H32", 3),
            draws("M0 0L-52 -30M0 0L52 -30M0 0L-40 38M0 0L40 38", 2) + pop(0, 0, 0, 12) + pop(-52, -30, .3) + pop(52, -30, .6) + pop(-40, 38, .9) + pop(40, 38, .15),
            draws("M-46 -40H46V22H-46ZM-64 40H64", 4) + f'<path d="{heart(0, -8, 17)}" fill="#fff" stroke="none">{anim("", ["1", "1.25", "1"], 1.2, "scale")}</path>',
            "".join(f'<path d="M{x} {-q}V{q}">{anim("d", [f"M{x} {-m}V{m}" for m in (q, 40 - q * .6, q * .4 + 6, 44 - q * .3, q)], 1.2 + abs(x) / 90)}</path>' for x, q in ((-56, 12), (-34, 30), (-12, 42), (12, 22), (34, 38), (56, 14)))]
    words = (("Backend", "FastAPI services"), ("AI systems", "RAG and LLM products"), ("Local-first AI", "models on your own machine"), ("In the open", "building ImuTechz"))
    inside = "".join(tile(k, *((2 + (k % 2) * (a + 28), 12 + (k // 2) * (b + 20)) if phone else (2 + k * (a + 22.6), 14)), a, b, *words[k], arts[k]) for k in range(4))
    return svg(w, h, "What I do: backend with FastAPI, AI systems with RAG and LLMs, local-first AI, and ImuTechz in the open", "", inside, 0)


def pill(words, k):
    w = round(width(words, 21) + 56); back, blush = SKIES[k]
    return svg(w, 48, words, f'<linearGradient id="p" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{blush}"/><stop offset=".55" stop-color="{back}"/></linearGradient><linearGradient id="s"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
               f'<rect width="{w}" height="48" fill="{back}"/><rect width="{w}" height="48" fill="url(#p)" opacity=".62"/><path d="{dots(26, 50 + k, w, 48)}" stroke="#14060F" stroke-opacity=".3" stroke-width="2" stroke-linecap="round"/><rect y="-10" width="46" height="70" fill="url(#s)">{anim("", [f"-80 0", f"{w + 40} 0", f"{w + 40} 0"], 6, "translate", f"keyTimes={chr(34)}0;.22;1{chr(34)} begin={chr(34)}{k * .5}s{chr(34)}")}</rect>{text(words, w / 2, 31, 21, 700, at="middle")}', 24)


PILLS = {"imutechz": ("imutechz.in", 0), "sam": ("SAM Music", 1), "founder": ("Founder page", 2), "imurun": ("IMURUN", 3), "learnify": ("Learnify", 0), "portfolio": ("Portfolio", 1), "linkedin": ("LinkedIn", 2), "instagram": ("Instagram", 3), "youtube": ("YouTube", 1), "mail": ("Email me", 0)}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, phone in (("duet", False), ("duet-phone", True)):
        s = hero(phone); (OUT / f"{name}.svg").write_text(s, encoding="utf-8"); print(name, len(s) // 1024, "KB")
        s = what(phone); (OUT / f"{name.replace('duet', 'what')}.svg").write_text(s, encoding="utf-8"); print("what", len(s) // 1024, "KB")
    for name, (words, k) in PILLS.items(): (OUT / f"link-{name}.svg").write_text(pill(words, k), encoding="utf-8")
