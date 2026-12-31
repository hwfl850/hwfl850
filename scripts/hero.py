"""Draws assets/hero-{dark,light}.svg: a name in International Code of Signals flags on a halyard.
Needs fonttools and an Inter Display font file. Only run by hand when the design changes."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
B,R,Y,W,K='#1f55c4','#d9263a','#f7c21a','#f8f6ef','#14181f'
F=46
rect=lambda x,y,w,h,c:f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}"/>'
def flag(c):
    s=F
    if c=='H':return rect(0,0,s/2,s,W)+rect(s/2,0,s/2,s,R)
    if c=='E':return rect(0,0,s,s/2,B)+rect(0,s/2,s,s/2,R)
    if c=='N':
        q=s/4;return rect(0,0,s,s,W)+''.join(rect(i*q,j*q,q,q,B) for i in range(4) for j in range(4) if (i+j)%2==0)
    if c=='R':return rect(0,0,s,s,R)+rect(s*.4,0,s*.2,s,Y)+rect(0,s*.4,s,s*.2,Y)
    if c=='Y':
        o=rect(0,0,s,s,Y);w=s/5
        for i in range(-5,6,2):o+=f'<path d="M{i*w:g} {s}L{i*w+s:g} 0h{w:g}L{i*w+w:g} {s}z" fill="{R}"/>'
        return o
    if c=='W':return rect(0,0,s,s,B)+rect(s*.2,s*.2,s*.6,s*.6,W)+rect(s*.4,s*.4,s*.2,s*.2,R)
    if c=='I':return rect(0,0,s,s,Y)+f'<circle cx="{s/2}" cy="{s/2}" r="{s*.24:g}" fill="{K}"/>'
    if c=='T':return rect(0,0,s/3,s,R)+rect(s/3,0,s/3,s,W)+rect(2*s/3,0,s/3,s,B)
def text(font,t,x,y,size,fill,track=0):
    gs=font.getGlyphSet();cm=font.getBestCmap();k=size/font['head'].unitsPerEm;out='';cx=0
    for ch in t:
        g=gs[cm[ord(ch)]];p=SVGPathPen(gs,lambda v:f'{v:.0f}');g.draw(p)
        if p.getCommands():out+=f'<path transform="translate({cx:.0f} 0)" d="{p.getCommands()}"/>'
        cx+=g.width+track/k
    return f'<g transform="translate({x} {y}) scale({k:.5f} {-k:.5f})" fill="{fill}">{out}</g>',cx*k
def hero(dark,bold,med):
    bg,ink,dim,line=('#0d1b2a','#f8f6ef','#9fb3c8','#5d7186') if dark else ('#dfe8f1','#0d1b2a','#465a70','#7b8da0')
    sea1,sea2=('#12283d','#173450') if dark else ('#c6d6e5','#aec4d8')
    Wd,H=1200,400;o=''
    letters=list('HENRY')+[None]+list('WHITE');step=94;S=1.62;x0=(Wd-(len(letters)-1)*step-F*S)/2
    rope=lambda x:66+34*(1-((x-Wd/2)/(Wd/2))**2)
    o+=f'<path d="M0 {rope(0):.1f}Q{Wd/2} {rope(Wd/2)*2-rope(0):.1f} {Wd} {rope(Wd):.1f}" fill="none" stroke="{line}" stroke-width="2.5"/>'
    for i,c in enumerate(letters):
        if not c:continue
        x=x0+i*step;y=rope(x+F*S/2)
        o+=f'<g transform="translate({x:.1f} {y:.1f})"><g class="f" style="animation-delay:{-i*.37:.2f}s"><g transform="scale({S})"><svg width="{F}" height="{F}" viewBox="0 0 {F} {F}">{flag(c)}</svg></g></g></g>'
    t,w=text(bold,'Henry White',0,0,78,ink,-1.5);o+=f'<g transform="translate({(Wd-w)/2:.1f} 292)">{t}</g>'
    t,w=text(med,'Mac apps, study games, debate tools, and websites people use',0,0,25,dim);o+=f'<g transform="translate({(Wd-w)/2:.1f} 334)">{t}</g>'
    def wave(y,a,c,cls):
        d=f'M-200 {y}'+''.join(f'q50 {-a} 100 0t100 0' for _ in range(8))+f'V{H}H-200z'
        return f'<path class="{cls}" d="{d}" fill="{c}"/>'
    o+=wave(366,12,sea1,'s1')+wave(380,9,sea2,'s2')
    css='.f{transform-origin:0 0;animation:f 3.6s ease-in-out infinite}@keyframes f{0%,100%{transform:skewY(-2.5deg) scaleX(1)}50%{transform:skewY(3.5deg) scaleX(.93)}}.s1{animation:s 9s linear infinite}.s2{animation:s 6s linear infinite reverse}@keyframes s{to{transform:translateX(200px)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {H}" role="img" aria-label="Henry White, spelled in maritime signal flags"><title>Henry White, spelled in maritime signal flags</title><style>{css}</style><clipPath id="c"><rect width="{Wd}" height="{H}" rx="18"/></clipPath><g clip-path="url(#c)"><rect width="{Wd}" height="{H}" fill="{bg}"/>{o}</g></svg>'
if __name__=='__main__':
    bold,med=TTFont(sys.argv[1]),TTFont(sys.argv[2])
    for n,d in(('dark',1),('light',0)):open(f'assets/hero-{n}.svg','w').write(hero(d,bold,med))
