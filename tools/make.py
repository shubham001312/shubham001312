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


for name, phone in (("title", False), ("title-phone", True)):
    s = title(phone); (OUT / f"{name}.svg").write_text(s, encoding="utf-8"); print(name, len(s) // 1024, "KB")
