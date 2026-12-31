"""Draws assets/banner-{dark,light}.svg and an avatar: two wave sources interfering, sampled on a dot grid.
Dot size is the interference amplitude at that point, and the dots pulse with the true phase of the wave.
Needs fonttools and Inter font files. Run by hand when the design changes:
  python3 scripts/banner.py InterDisplay-Bold.otf Inter-Medium.otf"""
import sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

GROUPS, PERIOD = 24, 3.2
def text(font, t, x, y, size, fill, track=0):
    gs, cm, k = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    out, cx = '', 0
    for ch in t:
        g = gs[cm[ord(ch)]]; p = SVGPathPen(gs, lambda v: f'{v:.0f}'); g.draw(p)
        if p.getCommands(): out += f'<path transform="translate({cx:.0f} 0)" d="{p.getCommands()}"/>'
        cx += g.width + track / k
    return f'<g transform="translate({x} {y}) scale({k:.5f} {-k:.5f})" fill="{fill}">{out}</g>'

def field(W, H, s1, s2, lam, step, rmax, fade):
    """One path per phase group, so only GROUPS elements animate however many dots there are."""
    paths = [''] * GROUPS; k = 2 * math.pi / lam; row = 0; y = step / 2
    while y < H:
        x = step / 2 + (step / 2 if row % 2 else 0)
        while x < W:
            r1, r2 = math.hypot(x - s1[0], y - s1[1]), math.hypot(x - s2[0], y - s2[1])
            r = rmax * abs(math.cos(k * (r1 - r2) / 2)) ** .8 * fade(x, y)
            if r > .45 and min(r1, r2) > step * 1.1:
                ph = k * (r1 + r2) / 2 + (math.pi if math.cos(k * (r1 - r2) / 2) < 0 else 0)
                g = int(ph / (2 * math.pi) * GROUPS) % GROUPS
                paths[g] += f'M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0'
            x += step
        y += step * .866; row += 1
    return paths

def draw(paths, dot, still=False):
    o = ''
    for g, d in enumerate(paths):
        if not d: continue
        f = g / GROUPS; op = .22 + .78 * (.5 + .5 * math.cos(2 * math.pi * f))
        o += f'<path d="{d}" fill="{dot}" opacity="{op:.2f}"/>' if still else f'<path class="w" style="animation-delay:{(f - 1) * PERIOD:.2f}s" d="{d}" fill="{dot}" opacity="{op:.2f}"/>'
    return o

CSS = f'.w{{animation:w {PERIOD}s ease-in-out infinite}}@keyframes w{{0%,100%{{opacity:1}}50%{{opacity:.22}}}}@media(prefers-reduced-motion:reduce){{.w{{animation:none}}}}'
def hero(dark, bold, med):
    bg, ink, dim, dot, src = ('#0d1b2a', '#f8f6ef', '#a9bccf', '#6ea3ff', '#f7c21a') if dark else ('#e6edf4', '#0d1b2a', '#41556b', '#1f55c4', '#d9263a')
    W, H, s1, s2 = 1200, 380, (985, 128), (985, 252)
    smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - a) / (b - a))))
    paths = field(W, H, s1, s2, 62, 15, 6.2, lambda x, y: smooth(670, 900, x + 60 * abs(y - 190) / 190))
    o = draw(paths, dot) + ''.join(f'<circle cx="{x}" cy="{y}" r="10" fill="{src}"/>' for x, y in (s1, s2))
    o += text(bold, 'Henry White', 64, 196, 112, ink, -2.6)
    o += text(med, 'Mac apps, study games, debate tools,', 70, 252, 29, dim) + text(med, 'and websites people use', 70, 291, 29, dim)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Henry White"><title>Henry White</title><style>{CSS}</style><clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{bg}"/>{o}</g></svg>'

def avatar():
    n, st, o, row, y = 500, 42, '', 0, -9.0
    while y < n + st:
        x = 250 - 7 * st + (st / 2 if row % 2 else 0)
        while x < n + st:
            r = math.hypot(x - 250, y - 245.6)
            if r > 20:
                a = .5 + .5 * math.cos(2 * math.pi * r / 118 - 2.2)
                o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5 + 13.5 * a:.1f}" fill="#6ea3ff" opacity="{.3 + .7 * a:.2f}"/>'
            x += st
        y += st * .866; row += 1
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}"><rect width="{n}" height="{n}" fill="#0d1b2a"/>{o}<circle cx="250" cy="245.6" r="34" fill="#f7c21a"/></svg>'

if __name__ == '__main__':
    bold, med = TTFont(sys.argv[1]), TTFont(sys.argv[2])
    for n, d in (('dark', 1), ('light', 0)): open(f'assets/banner-{n}.svg', 'w').write(hero(d, bold, med))
    open('/tmp/avatar.svg', 'w').write(avatar())
