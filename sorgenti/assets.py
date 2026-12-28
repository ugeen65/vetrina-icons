#!/usr/bin/env python3
"""Draws labels, screens and silhouettes (all original) used by the 3D objects."""
import subprocess, numpy as np, struct, io, math, sys
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
OUT='../assets/'
def ras(svg,w,h):
    r=subprocess.run(['rsvg-convert','-w',str(w),'-h',str(h)],input=svg.encode(),capture_output=True,check=True)
    return np.array(Image.open(io.BytesIO(r.stdout)).convert('RGBA'))
def tex(n,body,w=512,h=512,scale=2):
    a=ras(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>',w*scale,h*scale)
    open(OUT+n+'.tex','wb').write(struct.pack('ii',a.shape[1],a.shape[0])+a.tobytes())
def shape(n,body,N=256):  # drawn in viewBox -100..100
    a=ras(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><g fill="#000" stroke="none">{body}</g></svg>',N*4,N*4)[...,3]>127
    d=(edt(~a)-edt(a))/(N*4)*2; d=d.reshape(N,4,N,4).mean((1,3)).astype('f4')
    if N>256:
        from scipy.ndimage import gaussian_filter as gf; d=gf(d,5)
    open(OUT+n+'.shp','wb').write(struct.pack('i',N)+d.tobytes())
def st(p,w=14,extra=''): return f'<path d="{p}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def gear(n,R,r,hole,w=.5):
    pts=[]
    for i in range(n):
        for f,q in ((-.5*w-.12,r),(-.5*w+.02,R),(.5*w-.02,R),(.5*w+.12,r)):
            a=2*math.pi*(i+f)/n; pts.append(f'{q*math.cos(a):.2f},{q*math.sin(a):.2f}')
    c=f'M{hole},0A{hole},{hole} 0 1 0 {-hole},0A{hole},{hole} 0 1 0 {hole},0Z' if hole else ''
    return f'<path fill-rule="evenodd" d="M{" L".join(pts)}Z{c}"/>'
T=lambda x,y,s,t,f='DejaVu Sans',c='#222',w='normal',a='start',e='':f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" fill="{c}" font-weight="{w}" text-anchor="{a}" {e}>{t}</text>'
# ---------------------------------------------------------------- silhouettes
shape('note','<ellipse cx="-42" cy="58" rx="30" ry="22" transform="rotate(-20 -42 58)"/><ellipse cx="44" cy="40" rx="30" ry="22" transform="rotate(-20 44 40)"/><path d="M-26,58V-62L74,-84V40H58V-46L-10,-31V58Z"/>')
shape('image','<path fill-rule="evenodd" d="M-90,-68H90V68H-90ZM-74,-52V52H74V-52Z"/><path d="M-66,46L-24,-14L6,24L26,2L66,46Z"/><circle cx="34" cy="-24" r="13"/>')
shape('down','<path d="M-20,-84H20V-4H58L0,58L-58,-4H-20Z"/><rect x="-66" y="68" width="132" height="18" rx="4"/>')
shape('up','<path d="M-20,84H20V-10H62L0,-80L-62,-10H-20Z"/>')
shape('doc','<path fill-rule="evenodd" d="M-62,-90H24L62,-52V90H-62ZM-46,-74V74H46V-44H16V-74Z"/><rect x="-32" y="-24" width="64" height="11"/><rect x="-32" y="4" width="64" height="11"/><rect x="-32" y="32" width="44" height="11"/>')
shape('film','<path fill-rule="evenodd" d="M-88,-62H88V62H-88ZM-52,-46V46H52V-46Z'+''.join(f'M{x},{y}h14v14h-14Z' for x in(-78,64) for y in(-50,-24,2,28))+'"/><path d="M-20,-28L32,0L-20,28Z"/>')
shape('home','<path fill-rule="evenodd" d="M0,-84L94,2H66V78H-66V2H-94ZM-18,78H18V24H-18Z"/><rect x="42" y="-74" width="22" height="40"/>')
star=' '.join(f'{(88 if i%2==0 else 40)*math.sin(i*math.pi/5):.1f},{-(88 if i%2==0 else 40)*math.cos(i*math.pi/5)+6:.1f}' for i in range(10))
shape('star',f'<polygon points="{star}" stroke="#000" stroke-width="10" stroke-linejoin="round"/>')
shape('monitor','<path fill-rule="evenodd" d="M-90,-72H90V44H-90ZM-74,-56V28H74V-56Z"/><path d="M-14,44H14L20,70H44V82H-44V70H-20Z"/>')
shape('template','<path d="M-66,60L-66,-70L64,60Z M-40,34V-8L2,34Z" fill-rule="evenodd"/><path d="M10,-40L58,-88L76,-70L28,-22L4,-16Z"/>')
shape('people','<circle cx="-34" cy="-34" r="27"/><path d="M-84,66Q-84,2 -34,2Q16,2 16,66Z"/><circle cx="44" cy="-20" r="21"/><path d="M28,66Q28,30 12,16Q24,10 44,10Q86,10 86,66Z"/>')
shape('globe',st('M-80,0A80,80 0 1 0 80,0A80,80 0 1 0 -80,0M-80,0H80M0,-80V80M-34,0A34,80 0 1 0 34,0A34,80 0 1 0 -34,0M-68,-42H68M-68,42H68',10))
shape('clock',st('M-78,0A78,78 0 1 0 78,0A78,78 0 1 0 -78,0M0,-48V4L34,24',14))
shape('branch',st('M-40,-44V44M-40,20Q40,20 40,-24',13)+'<circle cx="-40" cy="-60" r="22"/><circle cx="-40" cy="60" r="22"/><circle cx="40" cy="-42" r="22"/>')
shape('pad','<path fill-rule="evenodd" d="M-50,-44H50Q88,-44 94,34Q92,66 64,54L36,24H-36L-64,54Q-92,66 -94,34Q-88,-44 -50,-44ZM-54,-26V-14H-66V-2H-54V10H-42V-2H-30V-14H-42V-26ZM38,-8a10,10 0 1 0 20,0a10,10 0 1 0 -20,0ZM58,-22a9,9 0 1 0 18,0a9,9 0 1 0 -18,0Z"/>')
shape('gear12',gear(12,92,74,26)); shape('gear9',gear(9,94,70,24)); shape('gear8',gear(8,92,66,30))
shape('gearhole',gear(14,94,78,18)+'')
shape('heart','<path d="M0,80C-110,10 -92,-72 -44,-72C-16,-72 0,-50 0,-36C0,-50 16,-72 44,-72C92,-72 110,10 0,80Z"/>')
shape('A',T(0,72,200,'A','DejaVu Serif','#000','bold','middle'))
shape('play','<path d="M-52,-76L78,0L-52,76Z" stroke="#000" stroke-width="16" stroke-linejoin="round"/>')
shape('check',st('M-62,4L-18,50L66,-52',30))
shape('question',T(0,72,200,'?','DejaVu Sans','#000','bold','middle'))
shape('info',T(0,74,205,'i','DejaVu Serif','#000','bold','middle'))
shape('excl','<path d="M-20,-86H20L12,26H-12Z"/><circle cx="0" cy="62" r="19"/>')
shape('x',st('M-56,-56L56,56M56,-56L-56,56',34))
shape('key','<path fill-rule="evenodd" d="M-90,0A38,38 0 1 1 -20,-14H88V14H74V40H56V14H44V32H28V14H-20A38,38 0 0 1 -90,0ZM-72,0A15,15 0 1 0 -42,0A15,15 0 1 0 -72,0Z"/>')
shape('cloud','<circle cx="-46" cy="22" r="36"/><circle cx="-10" cy="-14" r="46"/><circle cx="42" cy="8" r="40"/><rect x="-46" y="10" width="92" height="48" rx="20"/>')
shape('bubble','<path d="M-60,-66H60Q92,-66 92,-34V22Q92,54 60,54H-10L-52,90V54H-60Q-92,54 -92,22V-34Q-92,-66 -60,-66Z"/>')
def arc(a0,a1,R): 
    p=[(R*math.cos(math.radians(a0+(a1-a0)*i/24)),R*math.sin(math.radians(a0+(a1-a0)*i/24))) for i in range(25)]
    return 'M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in p)
def hd(a,R,s=34):
    x,y=R*math.cos(math.radians(a)),R*math.sin(math.radians(a));return f'<path transform="translate({x:.1f} {y:.1f}) rotate({a+90:.1f})" d="M-4,-{s}L{s*1.3:.0f},0L-4,{s}Z"/>'
shape('sync',''.join(f'<path d="{arc(a,a+118,62)}" fill="none" stroke="#000" stroke-width="26"/>'+hd(a+116,62) for a in(200,20)))
shape('puzzle','<path d="M-70,-40H-22C-34,-62 -24,-84 -2,-84C20,-84 30,-62 18,-40H66V4C88,-8 98,8 98,22C98,40 84,52 66,42V84H-70V42C-50,52 -36,40 -36,22C-36,4 -50,-8 -70,4Z"/>')
shape('leaf','<path d="M-70,70C-90,-40 0,-90 84,-80C90,10 40,90 -46,62L-62,84Z"/>')
shape('cross','<path d="M-24,-76H24V-24H76V24H24V76H-24V24H-76V-24H-24Z"/>')
shape('bell','<path d="M0,-86C10,-86 12,-78 12,-72C46,-62 54,-34 54,0C54,30 64,42 78,54H-78C-64,42 -54,30 -54,0C-54,-34 -46,-62 -12,-72C-12,-78 -10,-86 0,-86Z"/><path d="M-20,64H20A20,20 0 0 1 -20,64Z"/>')
# world map, lon/lat, rough hand-made outlines
W=[[(-165,65),(-155,71),(-125,70),(-95,72),(-82,68),(-95,60),(-82,54),(-78,62),(-64,59),(-56,52),(-66,45),(-75,38),(-81,31),(-80,25),(-84,30),(-97,27),(-97,20),(-88,21),(-88,16),(-83,10),(-78,8),(-86,12),(-105,20),(-114,31),(-124,40),(-124,48),(-135,58),(-152,59)],
[(-77,8),(-62,10),(-50,1),(-35,-6),(-39,-16),(-48,-26),(-57,-37),(-66,-45),(-68,-54),(-75,-50),(-72,-30),(-70,-18),(-81,-5)],
[(-52,60),(-42,60),(-20,70),(-18,80),(-40,83),(-62,80),(-55,70)],
[(-16,14),(-17,22),(-6,35),(10,37),(20,31),(33,31),(43,12),(51,11),(40,-4),(40,-16),(33,-26),(27,-34),(18,-34),(12,-16),(9,2),(-8,4)],
[(-9,37),(-9,43),(-1,44),(-4,48),(4,52),(9,54),(9,57),(6,59),(6,62),(16,69),(28,71),(42,66),(60,69),(80,73),(105,77),(130,72),(160,70),(178,68),(178,64),(162,60),(157,52),(154,60),(136,54),(140,48),(130,42),(127,36),(122,40),(118,38),(121,30),(114,22),(107,20),(109,12),(103,10),(103,2),(98,10),(94,17),(88,22),(80,14),(77,8),(72,20),(62,25),(56,26),(48,30),(58,20),(52,15),(43,13),(35,28),(36,36),(27,37),(23,37),(19,42),(13,45),(18,40),(16,38),(10,44),(3,43),(0,38)],
[(114,-22),(114,-34),(124,-33),(136,-34),(147,-39),(153,-30),(146,-18),(142,-11),(136,-14),(130,-12)],
[(-6,50),(1,51),(-2,56),(-4,58),(-6,56)],[(44,-14),(50,-16),(47,-25),(43,-22)],[(131,32),(140,35),(142,44),(138,37)],[(96,5),(106,-5),(102,-3)],[(109,1),(117,6),(117,-3),(110,-2)],[(132,-2),(148,-7),(140,-8)],[(172,-35),(178,-38),(168,-46),(172,-41)],[(-24,65),(-14,65),(-16,63.5),(-22,63.5)]]
def poly(p,n=5): 
    q=[]
    for i,(a,b) in enumerate(p):
        c,d=p[(i+1)%len(p)]
        for k in range(n):
            t=k/n; j=1.6*math.sin(i*12.9898+k*78.233)*(1 if k else 0); q.append((a+(c-a)*t+j*.7,b+(d-b)*t+j*.5))
    return 'M'+' L'.join(f'{x+180:.2f},{90-y:.2f}' for x,y in q)+'Z'
a=ras('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180" preserveAspectRatio="none">'+f'<path d="{" ".join(poly(p) for p in W)} M0,180V163L60,160L120,164L200,159L300,157L360,162V180Z" fill="#000"/></svg>',2048,1024)[...,3]>127
from scipy.ndimage import gaussian_filter
d=gaussian_filter((edt(~a)-edt(a)).clip(-20,20),2.2); m=np.clip(128-d*6,0,255).astype('u1'); m=np.stack([m]*3+[m*0+255],-1)
open(OUT+'world.tex','wb').write(struct.pack('ii',2048,1024)+m.tobytes())
exec(open('decals.py').read())
