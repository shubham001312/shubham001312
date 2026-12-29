"""Makes the moving title of this profile: light on silk in the colours of SAM Music's Duet card, film grain, and one pair of earphones.

python3 tools/make.py <film.json> <Google Sans Flex (wght) .ttf>      needs fonttools
film.json holds the pictures of the silk (tools/silk.html draws them) and the grain.

A picture in a README can't run scripts or load fonts: letters are outlines, movement is SMIL, and the silk is a few small pictures that melt into each other."""
import json, math, pathlib, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
FILM = json.load(open(sys.argv[1]))
FONTS = {w: instantiateVariableFont(TTFont(sys.argv[2]), {"wght": w}) for w in (450, 640)}
T = 18                                                                         # seconds, one round
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".") if "." in f"{v:.1f}" else f"{v:.1f}"


def text(s, x, y, size, weight=640, at="start", gap=0):
    f = FONTS[weight]; g, cmap, hmtx, k = f.getGlyphSet(), f.getBestCmap(), f["hmtx"], size / f["head"].unitsPerEm
    x -= {"start": 0, "middle": .5, "end": 1}[at] * (sum(hmtx[cmap[ord(c)]][0] * k + gap for c in s) - gap)
    pen = SVGPathPen(g, ntos=n)
    for c in s: g[cmap[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += hmtx[cmap[ord(c)]][0] * k + gap
    return pen.getCommands()


def anim(name, values, dur=T, extra=""): return f'<animate attributeName="{name}" values="{";".join(values)}" dur="{dur}s" repeatCount="indefinite" {extra}/>'


def cord(points, heart, s, tilt, float_):
    """The wire: from one bud to the heart, round it, on to the other bud. It hangs in the air, so all of it moves a little, each part in its own time."""
    left, right = points; frames = []
    for i in range(25):
        t = 2 * math.pi * i / 24
        move = lambda p, k: (p[0] + float_ * math.sin(t + k * 1.1) * .7, p[1] + float_ * math.cos(t + k * .8))
        hx, hy = move(heart, 4); c, q = math.cos(tilt + .035 * math.sin(t)), math.sin(tilt + .035 * math.sin(t))
        at = lambda x, y: (hx + s * (x * c - y * q), hy + s * (x * q + y * c))
        a, b, tip = move(left, 0), move(right, 7), at(0, .95)
        num = lambda *v: " ".join(f"{n(x)} {n(y)}" for x, y in v)
        d = f"M{n(a[0])} {n(a[1])}C" + num((a[0] - s * .12, a[1] + (tip[1] - a[1]) * 1.05), at(-1.15, 1.98), tip)
        d += "C" + num(at(1.55, -.15), at(1, -1.1), at(.45, -.98)) + "C" + num(at(.16, -.92), at(0, -.7), at(0, -.52)) + "C" + num(at(0, -.7), at(-.16, -.92), at(-.45, -.98)) + "C" + num(at(-1, -1.1), at(-1.55, -.15), tip)
        d += "C" + num(at(1.15, 1.98), (b[0] + s * .12, b[1] + (tip[1] - b[1]) * 1.05), b)
        frames.append((d, a, b, (hx, hy)))
    return frames


def bud(track, size, turn, k):
    """An earbud with the light from the upper left."""
    r = size
    return (f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(f"{n(x)} {n(y)}" for x, y in track)}" dur="{T / 2}s" repeatCount="indefinite"/><g transform="rotate({turn})">'
            f'<ellipse cx="{n(r * .5)}" cy="{n(r * 1.1)}" rx="{n(r * 1.5)}" ry="{n(r * 1.2)}" fill="url(#sh)"/><rect x="{n(-r * .3)}" y="{n(-r * .1)}" width="{n(r * .6)}" height="{n(r * 2)}" rx="{n(r * .3)}" fill="url(#stem)"/>'
            f'<circle cy="{n(-r * .25)}" r="{n(r)}" fill="url(#ball)"/><ellipse cx="{n(-r * .1)}" cy="{n(-r * .28)}" rx="{n(r * .5)}" ry="{n(r * .56)}" fill="url(#net)"/><ellipse cx="{n(-r * .42)}" cy="{n(-r * .78)}" rx="{n(r * .3)}" ry="{n(r * .15)}" transform="rotate(-32 {n(-r * .42)} {n(-r * .78)})" fill="#fff" opacity=".9"/></g></g>')


def title(phone):
    w, h = (720, 900) if phone else (1200, 510); pics = FILM["tall" if phone else "wide"]; N = len(pics)
    # the silk: two pictures at a time, one melting into the next
    silk = f'<image width="{w}" height="{h}" preserveAspectRatio="none" href="{pics[0]}"/>'
    for i in range(1, N + 1):
        # each stays whole until the one above it is whole, then goes
        a, b, c = (i - 1) / N, i / N, min(1, (i + 1) / N)
        keys, vals = ([0, a, b, c, 1], [0, 0, 1, 1, 0]) if i < N else ([0, a, 1], [0, 0, 1])
        if i < N: keys, vals = [0, a, b, c, min(1, c + .0001), 1], [0, 0, 1, 1, 0, 0]
        silk += f'<image width="{w}" height="{h}" preserveAspectRatio="none" href="{pics[i % N]}" opacity="0">{anim("opacity", map(str, vals), extra=f"keyTimes={chr(34)}{chr(59).join(f"{k:.5f}".rstrip("0").rstrip(".") or "0" for k in keys)}{chr(34)}")}</image>'
    if phone:
        F = cord(((112, 520), (612, 470)), (362, 540), 124, -.07, 9); size = 27; thick = 10
        name = text("Shubham", 50, 166, 139, gap=-4) + text("Mallick", 50, 298, 139, gap=-4); small = text("Founder of ImuTechz and SAM Music", 56, 842, 32, 450)
    else:
        F = cord(((672, 292), (1132, 150)), (905, 232), 112, .09, 8); size = 24; thick = 9.5
        name = text("Shubham", 56, 196, 158, gap=-5) + text("Mallick", 56, 342, 158, gap=-5); small = text("Founder of ImuTechz and SAM Music", 64, 442, 29, 450)
    half = T / 2; d = [f[0] for f in F]
    defs = (f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{40 if phone else 34}"/></clipPath><path id="w" d="{d[0]}">{anim("d", d, half)}</path>'
            '<radialGradient id="sh"><stop offset="0" stop-opacity=".5"/><stop offset="1" stop-opacity="0"/></radialGradient><radialGradient id="ball" cx=".34" cy=".26" r=".85"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#eef2f1"/><stop offset=".8" stop-color="#a9b8b8"/><stop offset="1" stop-color="#6d8083"/></radialGradient>'
            '<linearGradient id="stem"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#dfe6e5"/><stop offset="1" stop-color="#87999b"/></linearGradient><radialGradient id="net"><stop offset="0" stop-color="#20282b"/><stop offset=".8" stop-color="#39474a"/><stop offset="1" stop-color="#7d8d8f"/></radialGradient>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset=".35" stop-color="#fff" stop-opacity=".2"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="dim" x1="0" y1="0" x2="{0 if phone else 1}" y2="{1 if phone else 0}"><stop offset="0" stop-color="#02181c" stop-opacity=".34"/><stop offset=".62" stop-color="#02181c" stop-opacity="0"/></linearGradient>'
            f'<pattern id="gr" width="220" height="220" patternUnits="userSpaceOnUse"><image width="220" height="220" href="{FILM["grain"]}"/></pattern>'
            # the opening: far out of focus, then sharp, as a camera finds it
            '<filter id="rack" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="0"><animate attributeName="stdDeviation" values="26;26;0" keyTimes="0;.12;1" calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1" dur="2.6s"/></feGaussianBlur></filter>')
    line = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    track = lambda k: [f[k] for f in F]
    # a beat of light runs through the wire; in the heart it blooms
    beat = (f'<path d="{d[0]}" pathLength="1000" {line} stroke="#FFE3C4" stroke-width="{n(thick * .62)}" stroke-dasharray="70 1200" stroke-dashoffset="80">{anim("d", d, half)}{anim("stroke-dashoffset", ["80", "-1010"], 4.5)}</path>')
    bloom = f'<circle r="{150 if phone else 135}" fill="url(#glow)" opacity="0"><animateTransform attributeName="transform" type="translate" values="{";".join(f"{n(x)} {n(y)}" for x, y in track(3))}" dur="{half}s" repeatCount="indefinite"/>{anim("opacity", ["0", "0", ".85", "0", "0"], 4.5, "keyTimes=" + chr(34) + "0;.3;.52;.85;1" + chr(34))}</circle>'
    wire = (f'<g {line} stroke="#000" stroke-opacity=".07" transform="translate(12 24)">{"".join(f'<use href="#w" stroke-width="{n(thick * k)}"/>' for k in (.8, 1.6, 2.5, 3.5, 4.6, 5.8))}</g>{bloom}'
            f'<use href="#w" {line} stroke="#5f7478" stroke-width="{n(thick)}"/><use href="#w" {line} stroke="#dfe7e5" stroke-width="{n(thick * .74)}" transform="translate(-.7 -1)"/><use href="#w" {line} stroke="#fff" stroke-width="{n(thick * .3)}" transform="translate(-1.6 -2.2)"/>{beat}')
    grain = f'<g opacity=".5" style="mix-blend-mode:overlay"><rect x="-220" y="-220" width="{w + 440}" height="{h + 440}" fill="url(#gr)">{"<animateTransform attributeName=" + chr(34) + "transform" + chr(34) + " type=" + chr(34) + "translate" + chr(34) + " calcMode=" + chr(34) + "discrete" + chr(34) + " values=" + chr(34) + "0 0;-91 63;47 -118;-133 -37;88 104;-29 -160;140 21;-70 131" + chr(34) + " dur=" + chr(34) + ".8s" + chr(34) + " repeatCount=" + chr(34) + "indefinite" + chr(34) + "/>"}</rect></g>'
    label = "Shubham Mallick, founder of ImuTechz and SAM Music"
    inside = (f'<g>{silk}</g><rect width="{w}" height="{h}" fill="url(#dim)"/><g filter="url(#rack)"><path d="{name}" fill="#fff"/><path d="{small}" fill="#fff" fill-opacity=".92"/></g>{wire}{bud(track(1), size, 6, 0)}{bud(track(2), size, -6, 1)}{grain}')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><title>{label}</title><defs>{defs}</defs><g clip-path="url(#card)">{inside}</g></svg>'


# ---- under the title: one long cloth, cut into links. The cuts are not seen, for nothing stands between two pictures.
ICONS = {"portfolio": "M-15 -5V-15H15V-5M-19 -5H19V17H-19ZM0 3V9", "linkedin": "M-15 -4V17M-15 -15V-14.5M-4 17V-4M-4 5C-4 -7 14 -7 14 5V17", "instagram": "M-9 -17H9A8 8 0 0 1 17 -9V9A8 8 0 0 1 9 17H-9A8 8 0 0 1 -17 9V-9A8 8 0 0 1 -9 -17ZM-8 0A8 8 0 1 0 8 0A8 8 0 1 0 -8 0M10 -10V-9.6", "youtube": "M-12 -14H12A8 8 0 0 1 20 -6V6A8 8 0 0 1 12 14H-12A8 8 0 0 1 -20 6V-6A8 8 0 0 1 -12 -14ZM-5 -6L6 0L-5 6Z", "mail": "M-19 -13H19V13H-19ZM-19 -13L0 3L19 -13"}
ROWS = [("sam", "SAM Music", ["A free music app. One song", "on two phones, at the same moment"]), ("imutechz", "ImuTechz", ["A store of open-source", "agent skills and AI tools"]), ("imurun", "IMURUN", ["A coding agent that runs", "on your own machine"])]
SMALL = [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("instagram", "Instagram"), ("youtube", "YouTube"), ("mail", "Email")]


def sign(kind, x, y):
    """One small thing that lives in each row."""
    chalk = 'fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "sam":                                                          # the song
        return "".join(f'<path {chalk} d="M{x + 19 * i} {y - a}V{y + a}">{anim("d", [f"M{x + 19 * i} {y - q}V{y + q}" for q in (a, 34 - a, a * .5 + 5, 38 - a * .7, a)], 1.3 + .17 * i)}</path>' for i, a in enumerate((8, 22, 31, 17, 26, 10)))
    if kind == "imutechz":                                                     # it lands on your computer
        return f'<path {chalk} d="M{x + 12} {y + 16}V{y + 32}H{x + 84}V{y + 16}"/><g><animateTransform attributeName="transform" type="translate" values="0 -9;0 7;0 -9" dur="2.4s" calcMode="spline" keySplines=".5 0 .3 1;.5 0 .3 1" repeatCount="indefinite"/><path {chalk} d="M{x + 48} {y - 30}V{y + 10}M{x + 32} {y - 6}L{x + 48} {y + 10}L{x + 64} {y - 6}"/></g>'
    return f'<path {chalk} d="M{x + 8} {y - 22}L{x + 32} {y}L{x + 8} {y + 22}"/><path {chalk} d="M{x + 48} {y + 24}H{x + 84}">{anim("opacity", ["1", "0"], 1.1, "calcMode=" + chr(34) + "discrete" + chr(34))}</path>'


def piece(w, h, pic, inside, label, first=False, last="", late=0.0, ox=0, oy=0):
    r = 40 if w == 720 or last else 34; r = r if first or last else 0
    shape = f"M0 0H{w}V{h}H0Z"
    if first: shape = f"M0 {h}V{r}Q0 0 {r} 0H{w - r}Q{w} 0 {w} {r}V{h}Z"
    if last == "left": shape = f"M0 0H{w}V{h}H{r}Q0 {h} 0 {h - r}Z"
    if last == "right": shape = f"M0 0H{w}V{h - r}Q{w} {h} {w - r} {h}H0Z"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><title>{label}</title><defs><clipPath id="card"><path d="{shape}"/></clipPath>'
            f'<pattern id="gr" width="220" height="220" patternUnits="userSpaceOnUse" x="{-ox % 220}" y="{-oy % 220}"><image width="220" height="220" href="{FILM["grain"]}"/></pattern>'
            f'<filter id="rack" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="0"><animate attributeName="stdDeviation" values="16;16;0" keyTimes="0;{late:.2f};1" calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1" dur="2.6s"/></feGaussianBlur></filter></defs>'
            f'<g clip-path="url(#card)"><image width="{w}" height="{h}" preserveAspectRatio="none" href="{pic}"/><rect width="{w}" height="{h}" fill="#0a0508" fill-opacity=".2"/><g filter="url(#rack)">{inside}</g><g opacity=".42" style="mix-blend-mode:overlay"><rect width="{w}" height="{h}" fill="url(#gr)"/></g></g></svg>')


def below(phone):
    w = 720 if phone else 1200; top, row, end = (456, 214, 150) if phone else (290, 164, 132); pics = FILM["cloth-tall" if phone else "cloth-wide"]; out = {}
    put = lambda d, a=1: f'<path d="{d}" fill="#fff" fill-opacity="{a}"/>'
    hair = lambda y, a=0, b=w: f'<path d="M{a} {y}H{b}" stroke="#fff" stroke-opacity=".28" stroke-width="2"/>'
    if phone: words = "".join(put(text(s, 54, 106 + 64 * i, 54, gap=-1)) for i, s in enumerate(("I build AI systems", "and the backends under", "them, from Kolkata."))) + put(text("AI Developer intern at Potion Labs", 54, 338, 33, 450), .94) + put(text("B.Tech CSE (AI) at MAKAUT", 54, 384, 33, 450), .94)
    else: words = put(text("I build AI systems and the backends", 62, 104, 58, gap=-1)) + put(text("under them, from Kolkata.", 62, 172, 58, gap=-1)) + put(text("AI Developer intern at Potion Labs. Studying B.Tech CSE (AI) at MAKAUT.", 64, 236, 28, 450), .94)
    out["about"] = piece(w, top, pics[0], words, "I build AI systems and the backends under them, from Kolkata. AI Developer intern at Potion Labs, studying B.Tech CSE (AI) at MAKAUT.", first=True)
    for i, (k, name, about) in enumerate(ROWS):
        y = top + i * row
        if phone: inside = hair(1, 54, w - 54) + put(text(name, 54, 82, 58, gap=-1)) + "".join(put(text(a, 54, 132 + 40 * j, 32, 450), .94) for j, a in enumerate(about)) + sign(k, 566, 66)
        else: inside = hair(1, 62, w - 62) + put(text(name, 62, 106, 66, gap=-1)) + "".join(put(text(a, 500, 74 + 38 * j, 28, 450), .94) for j, a in enumerate(about)) + sign(k, 1036, row // 2 + 2)
        out[k] = piece(w, row, pics[1 + i], inside, f"{name}: {' '.join(about)}", late=.1 + .1 * i, oy=y)
    cell = w // 5
    for i, (k, name) in enumerate(SMALL):
        inside = hair(1, 54 if phone and not i else 62 if not i else 0, cell - (54 if phone else 62) if i == 4 else cell) + f'<path transform="translate({cell / 2} {58 if phone else 50}) scale({1.1 if phone else .95})" d="{ICONS[k]}" fill="none" stroke="#fff" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>' + put(text(name, cell / 2, 116 if phone else 102, 26 if phone else 23, 640, "middle"))
        out[k] = piece(cell, end, pics[4 + i], inside, name, last={0: "left", 4: "right"}.get(i, ""), late=.4, ox=cell * i, oy=top + 3 * row)
    return out


for phone in (False, True):
    for k, s in below(phone).items(): (OUT / f"{k}{'-phone' if phone else ''}.svg").write_text(s, encoding="utf-8")
for name, phone in (("title", False), ("title-phone", True)):
    s = title(phone); (OUT / f"{name}.svg").write_text(s, encoding="utf-8"); print(name, len(s) // 1024, "KB")
