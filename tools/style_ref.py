"""기준 그림: 등불 거리 한 장면(깊이가 다른 층 9장) + 인물 표. 나머지 지역과 인물은 여기서 정한 규칙을 따른다."""
import sys,os
from ink import *
OUT=sys.argv[1] if len(sys.argv)>1 else '.'; S=2; EX=420; LW=1280+EX
K='04050b'; HAZE='4664ae'; HI='a9c0f5'; AMB='ffb65c'; HOT='fff1cf'; AIR='101a40'
def pal(z):
    """z 0=멀리(안개색) 1=가까이(검정)"""
    return dict(f=mix(mix(AIR,HAZE,.38),K,z**.55),f2=mix(mix(AIR,HAZE,.62),K,z**.7),l=mix(HAZE,HI,.25+.3*z),a=.30+.42*z)
def hatch(k,pts,ln,step,c,a,side=1,every=1.):
    """윤곽을 따라 짧은 칼집 선"""
    p=np.asarray(pts,float); d=np.gradient(p,axis=0); L=np.hypot(*d.T)+1e-6; n=np.stack([-d[:,1]/L,d[:,0]/L],1)*side; q=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]); s=step*.6
    while s<q[-1]:
        x,y=np.interp(s,q,p[:,0]),np.interp(s,q,p[:,1]); nx,ny=np.interp(s,q,n[:,0]),np.interp(s,q,n[:,1]); tx,ty=ny,-nx; l=ln*k.r.uniform(.45,1.1)
        if k.r.rand()<every: k.line(spline([(x+nx*2,y+ny*2),(x+nx*l*.6+tx*l*.12,y+ny*l*.6+ty*l*.12),(x+nx*l+tx*l*.4,y+ny*l+ty*l*.4)],n=5),1.5,c,a*k.r.uniform(.6,1),1,0,0)
        s+=step*k.r.uniform(.7,1.4)
def curl(k,x,y,r,a0,d,w,c,a=1,turns=1.35): k.line(spiral(x,y,r,turns,a0,d),w,c,a,.9,.35)
def emblem(k,x,y,r,p,c=None):
    """가려진 해: 이 세계의 문양"""
    c=c or p['l']; k.fill(ell(x,y,r,r),p['f']); k.outline(ell(x,y,r,r),r*.13,c,p['a']); k.fill(ell(x+r*.18,y-r*.1,r*.62,r*.62),c,p['a']*.5); k.fill(ell(x+r*.36,y-r*.2,r*.58,r*.58),p['f'])
    for t in np.linspace(0,2*np.pi,12,endpoint=False): k.line([(x+r*1.12*np.cos(t),y+r*1.12*np.sin(t)),(x+r*1.42*np.cos(t),y+r*1.42*np.sin(t))],r*.12,c,p['a']*.8,1,0,0)
def lantern(k,x,y,s,lit=1.,chain=0,p=None,sw=0):
    p=p or pal(1); c=k.c; c.save(); c.translate(x,y); c.rotate(sw)
    if chain:
        for i in range(int(chain/(6*s))): yy=-18*s-i*6*s; k.outline(ell(0,yy-3*s,1.7*s if i%2 else .8*s,3.4*s,14),1.1*s,p['l'],p['a']*.7,0)
    if lit: k.glow(0,2*s,95*s,AMB,.42*lit); k.glow(0,2*s,34*s,HOT,.38*lit)
    b=spline([(-8*s,-11*s),(-12.5*s,-1*s),(-9*s,11*s),(0,14*s),(9*s,11*s),(12.5*s,-1*s),(8*s,-11*s)],True)
    if lit: k.fill(b,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(0,3*s),15*s,[C(HOT).toColor(),C('ffc56e').toColor(),C('c8692a').toColor()],[0,.45,1]))
    else: k.fill(b,p['f2'])
    ln=K if lit else p['l']
    for q in(-.62,0,.62): k.line(spline([(q*8*s,-11*s),(q*13*s,0),(q*8*s,13*s)]),1.5*s,ln,.9 if lit else p['a'],.7,.7)
    k.outline(b,2*s,K)
    cap=spline([(-15*s,-8*s),(-9*s,-12*s),(-5*s,-19*s),(0,-23*s),(5*s,-19*s),(9*s,-12*s),(15*s,-8*s),(0,-10.5*s)],True); k.fill(cap,K); k.line(spline([(-12*s,-10.5*s),(-7*s,-15*s),(-3*s,-20.5*s)]),1.2*s,p['l'],p['a'],.2,.2)
    for d in(-1,1): curl(k,d*15*s,-8*s,3.6*s,0 if d>0 else np.pi,-d,1.8*s,K); 
    k.fill(spline([(-7*s,12*s),(7*s,12*s),(3*s,17*s),(0,24*s),(-3*s,17*s)],True),K); c.restore()
def house(k,x,b,w,h,p,lit=.4,lean=0,sg=1):
    r=k.r; X=lambda u,v:(x+u*w/2+lean*v*h,b-v*h); j=.52
    body=[X(-.88,0),X(-.86,j),X(-1.02,j+.02),X(-1,1),X(1,1),X(1.02,j+.02),X(.86,j),X(.88,0)]
    k.fill(body,'',1,sh=k.grad((0,b-h),(0,b),[(p['f'],1),(mix(p['f'],p['f2'],.75),1)]))
    for sd in(-1,1): 
        hatch(k,[X(sd*.88,0),X(sd*.86,j)],w*.11,9,p['l'],p['a']*.6,-1 if sd<0 else 1,.8) if sd<0 else hatch(k,[X(.88,0),X(.86,j)],w*.11,9,p['l'],p['a']*.6,-1,.8)
        k.line([X(sd*1.0,1),X(sd*1.02,j+.02)],2,p['l'],p['a'],.5,.7)
        k.line([X(sd*.87,j-.02),X(sd*.87,j*.25)],1.7,p['l'],p['a']*.8,.8,0)
        k.line(spline([X(sd*1.0,j+.01),X(sd*.93,j-.03),X(sd*.87,j-.11)]),2.4,p['l'],p['a']*.8,.6,.1)
    for v in(j+.02,j+.055): k.line([X(-1.02,v),X(1.02,v)],1.8,p['l'],p['a']*(.9 if v>j+.03 else .5),.4,.4)
    # 창
    def win(cx,cy,ww,wh,on):
        a=[(cx-ww,cy+wh)]+[tuple(q) for q in ell(cx,cy-wh*.35,ww,wh*.75,14,np.pi,2*np.pi)]+[(cx+ww,cy+wh)]
        if on: k.glow(cx,cy,ww*7,AMB,.22); k.fill(a,'',1,sh=k.grad((0,cy-wh),(0,cy+wh),[('c46a2c',1),('ffd58a',1)]))
        else: k.fill(a,mix(p['f'],K,.55))
        for q in(-.33,.33): k.line([(cx+q*ww,cy-wh),(cx+q*ww,cy+wh)],1.5,K if on else p['l'],.9 if on else p['a']*.35,1,1,0)
        k.line([(cx-ww,cy),(cx+ww,cy)],1.5,K if on else p['l'],.9 if on else p['a']*.35,1,1,0); k.outline(a,2.2,K if on else p['l'],1 if on else p['a']*.7); k.line(spline([(cx-ww*1.5,cy+wh*1.06),(cx,cy+wh*1.16),(cx+ww*1.5,cy+wh*1.06)]),2.4,p['l'],p['a'],.4,.4)
        k.line(spline([(cx-ww*1.35,cy-wh*.55),(cx-ww*.8,cy-wh*1.15),(cx,cy-wh*1.42),(cx+ww*.8,cy-wh*1.15),(cx+ww*1.35,cy-wh*.55)]),1.8,p['l'],p['a']*.85,.1,.1)
    n=max(1,int(w/64)); rows=[(.8,1)] if h<250 else [(.86,1),(.68,1)]
    for v,_ in rows:
        for i in range(n): cx,cy=X((i+.5)/n*2-1,v); win(cx,cy,w/n*.15+3,h*.045+6,r.rand()<lit)
    for v in np.arange(j-.16,.12,-.2):
        for i in range(n):
            if r.rand()<.7: cx,cy=X(((i+.5)/n*2-1)*.86,v); win(cx,cy,w/n*.12+3,h*.035+6,r.rand()<lit*.7)
    # 지붕: 오목하게 휘어 올라간 처마
    rh=w*r.uniform(.85,1.25); ax,ay=X(0,1); ax+=r.uniform(-.1,.1)*w
    lp=spline([(x-w*.80+lean*h,b-h+w*.02),(x-w*.52+lean*h,b-h-w*.07),(ax-w*.17,ay-rh*.55),(ax,ay-rh)]); rp=spline([(ax,ay-rh),(ax+w*.17,ay-rh*.55),(x+w*.52+lean*h,b-h-w*.07),(x+w*.80+lean*h,b-h+w*.02)])
    roof=np.concatenate([lp,rp,spline([(x+w*.80+lean*h,b-h+w*.02),(x+lean*h,b-h+w*.07),(x-w*.80+lean*h,b-h+w*.02)])]); k.fill(roof,mix(p['f'],K,.35)); k.clip(roof)
    st=max(9,w*.075)
    for i,yy in enumerate(np.arange(b-h+w*.02,ay-rh*.8,-st)):
        for xx in np.arange(x-w*.9+(i%2)*st*.7,x+w*.9,st*1.4):
            if r.rand()<.72: k.line(ell(xx+lean*h,yy,st*.7,st*.62,9,np.pi*.05,np.pi*.95),1.3,p['l'],p['a']*r.uniform(.12,.55),.2,.2,0)
    k.rest(); k.line(lp,2.6,p['l'],p['a'],.7,.5); k.line(rp,1.8,p['l'],p['a']*.7,.5,.7)
    e=w*.055
    for sd in(-1,1): curl(k,x+sd*w*.80+lean*h,b-h+w*.02,e,0 if sd>0 else np.pi,-sd,3,p['l'],p['a'])
    k.line([(ax,ay-rh+3),(ax,ay-rh-w*.2)],3,p['f'],1,1,.2); k.line([(ax-.8,ay-rh+3),(ax-.8,ay-rh-w*.2)],1.3,p['l'],p['a'],1,.2); k.fill(ell(ax,ay-rh-w*.05,w*.022,w*.022),p['f']); k.outline(ell(ax,ay-rh-w*.05,w*.022,w*.022),1.4,p['l'],p['a'])
    if r.rand()<.6: # 굴뚝
        cx=x+sg*w*.33+lean*h; cy=b-h-w*.16; k.fill([(cx-w*.05,cy+w*.14),(cx-w*.045,cy-w*.22),(cx-w*.075,cy-w*.24),(cx-w*.075,cy-w*.28),(cx+w*.075,cy-w*.28),(cx+w*.075,cy-w*.24),(cx+w*.045,cy-w*.22),(cx+w*.05,cy+w*.14)],p['f']); k.line([(cx-w*.075,cy-w*.28),(cx+w*.075,cy-w*.28)],2,p['l'],p['a'],.5,.5); hatch(k,[(cx+w*.045,cy+w*.1),(cx+w*.045,cy-w*.2)],w*.05,8,p['l'],p['a']*.7,-1)
def arcade(k,x0,x1,y,span,p,rail=True):
    """구름다리: 아치, 쐐기돌, 난간"""
    n=int((x1-x0)/span); th=26; path=skia.Path(); path.addRect(skia.Rect.MakeLTRB(x0,y,x1,y+720))
    for i in range(n):
        cx=x0+(i+.5)*span; r=span*.39; h=skia.Path(); h.addPoly([skia.Point(*map(float,q)) for q in [(cx-r,y+1000),*ell(cx,y+th+r*1.02,r,r,40,np.pi,2*np.pi),(cx+r,y+1000)]],True); path=skia.Op(path,h,skia.PathOp.kDifference_PathOp)
    k.fill(path,p['f'])
    for i in range(n):
        cx=x0+(i+.5)*span; r=span*.39; cy=y+th+r*1.02
        k.line(ell(cx,cy,r+3,r+3,50,np.pi,2*np.pi),2.2,p['l'],p['a'],.5,.5); k.line(ell(cx,cy,r+17,r+17,50,np.pi*1.04,np.pi*1.96),1.5,p['l'],p['a']*.6,.2,.2)
        for t in np.linspace(np.pi*1.06,np.pi*1.94,19): k.line([(cx+(r+5)*np.cos(t),cy+(r+5)*np.sin(t)),(cx+(r+15)*np.cos(t),cy+(r+15)*np.sin(t))],1.4,p['l'],p['a']*.5,1,.6,0)
        emblem(k,cx,cy-r-9,10,p)
        px=x0+i*span; w=span*.11
        for sd in(-1,1): k.line([(px+sd*w,cy-2),(px+sd*w,cy+420)],1.8,p['l'],p['a']*.8,.8,.1); hatch(k,[(px+sd*w,cy+4),(px+sd*w,cy+320)],w*.9,11,p['l'],p['a']*.55,sd)
        for dy in(0,7): k.line([(px-w-5,cy+dy),(px+w+5,cy+dy)],1.8,p['l'],p['a']*.8,.5,.5)
        for sd in(-1,1): curl(k,px+sd*(w+4),cy-6,8,0 if sd>0 else np.pi,-sd,2,p['l'],p['a']*.8)
    k.line([(x0,y),(x1,y)],2.6,p['l'],p['a'],1,1); k.line([(x0,y+7),(x1,y+7)],1.3,p['l'],p['a']*.5,1,1)
    if rail:
        for x in np.arange(x0+8,x1,16): k.line(spline([(x,y),(x-3.4,y-9),(x,y-17),(x+3.4,y-9),(x,y)]),2.2,p['f2'],1,1,1,0); k.line(spline([(x,y-1),(x-3,y-9),(x,y-17)]),1.3,p['l'],p['a']*.7,.6,.6,0)
        k.line([(x0,y-19),(x1,y-19)],5,p['f'],1,1,1); k.line([(x0,y-21),(x1,y-21)],1.8,p['l'],p['a'],1,1)
def lamppost(k,x,y,h,s,p,d=1,lit=1):
    pts=spline([(x,y),(x+d*2,y-h*.4),(x-d*4*s,y-h*.75),(x+d*10*s,y-h*1.0),(x+d*36*s,y-h*1.02),(x+d*44*s,y-h*.9)]); k.line(pts,7*s,p['f'],1,1,.45); k.line(pts+np.array([-1.6*s,0]),1.4*s,p['l'],p['a'],.8,.2)
    curl(k,x+d*44*s,y-h*.9,8*s,0 if d>0 else np.pi,d,3*s,p['f']); curl(k,x+d*6*s,y-h*.86,13*s,np.pi if d>0 else 0,-d,2.6*s,p['f']); curl(k,x+d*6*s,y-h*.86,13*s,np.pi if d>0 else 0,-d,1.*s,p['l'],p['a'])
    for yy,w in((0,13),(-7,10),(-20,7),(-h*.42,6)): k.fill(spline([(x-w*s,y+yy),(x-w*s*.7,y+yy-5*s),(x+w*s*.7,y+yy-5*s),(x+w*s,y+yy)],True),p['f']); k.line([(x-w*s,y+yy-3*s),(x+w*s,y+yy-3*s)],1.4*s,p['l'],p['a']*.8,.3,.3)
    lantern(k,x+d*36*s,y-h*.72,s*1.05,lit,0,p)
def rope(k,x0,y0,x1,y1,sag,p,n=5,s=.6,seed=0,lit=1):
    t=np.linspace(0,1,40); xs=x0+(x1-x0)*t; ys=y0+(y1-y0)*t+sag*4*t*(1-t); k.line(np.stack([xs,ys],1),2.2,K,1,1,1); k.line(np.stack([xs,ys-1],1),1,p['l'],p['a']*.6,1,1)
    for i in range(n): u=(i+.6)/n+k.r.uniform(-.03,.03); x,y=np.interp(u,t,xs),np.interp(u,t,ys); q=s*k.r.uniform(.8,1.25); k.line([(x,y),(x,y+9*q)],1.4,K); lantern(k,x,y+28*q,q,lit*(k.r.rand()<.86),0,p,k.r.uniform(-5,5))
def coping(k,x0,x1,y,p,ends=(1,1)):
    """바닥 윗면: 닳은 갓돌 줄"""
    x=x0
    while x<x1-6:
        w=min(k.r.uniform(26,64),x1-x); h=k.r.uniform(13,18); q=spline([(x+1,y+3),(x+4,y-1.5),(x+w*.5,y-3+k.r.uniform(-1,1)),(x+w-4,y-1.5),(x+w-1,y+3),(x+w-2,y+h),(x+w*.5,y+h+2),(x+2,y+h)],True,6)
        k.fill(q,'',1,sh=k.grad((0,y-3),(0,y+h),[(mix(AIR,HAZE,.42),1),('090d1e',1)])); k.outline(q,2.2,K); k.line(spline([(x+4,y),(x+w*.5,y-1.8),(x+w-5,y)]),2.4,HI,.85,.2,.1)
        for _ in range(int(w/11)): xx=k.r.uniform(x+5,x+w-5); k.line([(xx,y+k.r.uniform(3,6)),(xx+k.r.uniform(-3,3),y+k.r.uniform(8,13))],1.2,HI,.28,1,0,0)
        x+=w
    x=x0+k.r.uniform(4,14)
    while x<x1-14:
        w=k.r.uniform(18,42); h=k.r.uniform(10,16); yy=y+19; k.outline(spline([(x+2,yy),(x+w-2,yy),(x+w,yy+h*.5),(x+w-4,yy+h),(x+4,yy+h),(x,yy+h*.5)],True,5),1.6,HAZE,k.r.uniform(.12,.5)); x+=w+k.r.uniform(0,26)
def tuft(k,x,y,s,c=K,a=1,hi=True):
    for i in range(k.r.randint(4,8)): d=k.r.uniform(-1,1); h=k.r.uniform(9,24)*s; q=spline([(x+d*7*s,y+2),(x+d*10*s,y-h*.6),(x+d*22*s,y-h)],n=6); k.line(q,3*s,c,a,1,0); hi and k.rand if False else (hi and k.line(q,1*s,HI,.35,.6,0))
def bracket(k,x,y,d,s,p):
    """처마 밑 소용돌이 받침"""
    q=spline([(x,y),(x+d*8*s,y+26*s),(x+d*30*s,y+52*s),(x+d*34*s,y+92*s)]); k.fill(np.concatenate([q,[(x+d*60*s,y+70*s),(x+d*60*s,y)]]),K); k.line(q,2.4,HI,.55,.2,.1); hatch(k,q,18*s,9,HAZE,.55,-d)
    curl(k,x+d*34*s,y+34*s,15*s,np.pi if d>0 else 0,d,3*s,HAZE,.8); curl(k,x+d*2*s,y+4*s,8*s,0 if d<0 else np.pi,d,2.4*s,HI,.6)
def slab(k,x0,x1,y,p,chains=True):
    """떠 있는 발판: 장식 난간받침과 사슬"""
    w=x1-x0; m=(x0+x1)/2; under=spline([(x0+4,y+14),(x0+w*.1,y+34),(m-w*.18,y+38),(m,y+62),(m+w*.18,y+38),(x1-w*.1,y+34),(x1-4,y+14)]); k.fill(np.concatenate([under,[(x1-4,y),(x0+4,y)]]),K); k.line(under,2.2,HI,.55,.3,.3); hatch(k,under,13,8,HAZE,.5,-1); emblem(k,m,y+34,13,pal(.9),HI)
    for d in(-1,1): curl(k,m+d*w*.20,y+27,9,np.pi if d>0 else 0,-d,2.2,HI,.6); curl(k,m+d*w*.42,y+24,8,0 if d>0 else np.pi,d,2.2,HI,.5)
    if chains:
        for x in(x0+14,x1-14):
            for i in range(80): yy=y-6-i*9.5; k.outline(ell(x,yy-4,2.8 if i%2 else 1.1,5.2,14),1.8,K,1,0); k.line([(x-2.4,yy-2),(x-2.4,yy-7)],1,HI,.35) if i%2 else None
    coping(k,x0,x1,y,p)
# ---------------------------------------------------------------- 인물 (발밑이 0,0 / 키 약 90)
OL='05060c'
def eyes(k,x,y,s,c=OL,gap=8.2,h=5.6,sl=0): 
    for d,w in((0,2.7),(gap,2.3)): k.fill(ell(x+d,y+sl*d,w*s,h*s),c)
def shade(k,pts,cols,box): k.fill(pts,'',1,sh=k.grad((0,box[0]),(0,box[1]),cols))
def hand_claw(k,x,y,s,d=1,n=3,L=17):
    k.fill(ell(x,y,4.8*s,5.4*s),'0c0c16')
    for i in range(n):
        q=(i-(n-1)/2); b=(x+q*3*s,y+3*s); t=(x+q*5*s+d*5*s,y+(L-abs(q)*2)*s); m=(x+q*6.6*s-d*1.2*s,y+(L*.55)*s); c=spline([b,m,t],n=8); k.line(c,4.6*s,OL,1,1,0,0); k.line(c[8:],1.7*s,'e8ddd0',.9,.6,0,0)
def father(k,x,y,s=1.,st=0,flip=1):
    """st: 얻은 능력 수(표준 순서 손톱·다리·눈·등·허파·팔)"""
    c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s); G=lambda *a:spline(a,True,8); coat,co2,ln='46568a','1d2546','93a8e2'
    if st>=4:  # 등: 꺾인 뼈와 막
        for i,(bx,by,mx,my,tx,ty) in enumerate([(-6,-60,-30,-86,-52,-66),(-7,-54,-34,-66,-55,-42),(-7,-48,-30,-50,-46,-22)]):
            q=spline([(bx,by),(mx,my),(tx,ty)]); k.line(q,6.4,OL,1,1,0); k.line(q+np.array([-.6,-1.2]),1.4,'b06a8a',.8,.3,0)
        for a,b in(((-30,-86),(-34,-66)),((-34,-66),(-30,-50))): k.fill(G((-8,-56),a,(a[0]-8,(a[1]+b[1])/2+2),b),'1a1226',.96)
    # 다리
    if st>=2:
        for dx,o in((-7,0),(6,1)):
            q=spline([(dx,-30),(dx+7,-19),(dx-3,-10),(dx+1,-2)]); k.line(q,8.4,OL,1,1,.65,0); k.line(q+np.array([1.4,0]),1.3,'8a5a80',.7,.2,.1)
            for t in(0,1,2): k.line(spline([(dx,-3),(dx+5+t*3,-4),(dx+7+t*4,1)]),3.6,OL,1,1,0,0); k.line([(dx+4+t*3.6,-2.6),(dx+7+t*4,.8)],1.2,'e8ddd0',.8,.6,0,0)
    else:
        for dx in(-6,6): k.fill(G((dx-3.4,-24),(dx+3.4,-24),(dx+3,-5),(dx+9,-2.4),(dx+9,0),(dx-3.6,0)),OL); k.line([(dx+3.6,-3),(dx+8,-2)],1.1,ln,.7)
    # 뒤팔
    if st>=1: k.line(spline([(-9,-58),(-16,-44),(-15,-30)]),8,OL,1,1,.8); hand_claw(k,-15,-28,.9,-1)
    else: k.line(spline([(-9,-58),(-16,-44),(-14,-31)]),9,OL,1,1,.8); k.line(spline([(-9,-58),(-16,-44),(-14,-32)]),6,co2,1,1,.8); k.fill(ell(-14,-28,3.4,4),OL)
    # 외투: 종 모양, 뒤로 끌리는 자락
    hem=[(-31,-7),(-25,-12),(-21,-4),(-15,-12),(-9,-5),(-2,-13),(5,-6),(11,-13),(16,-7),(21,-13)] if st<2 else [(-28,-18),(-21,-24),(-18,-12),(-12,-22),(-6,-14),(0,-23),(6,-15),(11,-24),(15,-17),(20,-24)]
    up=spline([(20,hem[-1][1]),(14,-38),(12.5,-52),(11,-64),(0,-69),(-11,-64),(-13,-50),(-18,-32),hem[0]],n=8); body=np.concatenate([up,hem[1:-1]]); shade(k,body,[(coat,1),(mix(coat,co2,.7),1),(co2,1)],(-70,-8)); k.clip(body)
    for a,b,cx in((-4,-14,-9),(1,-3,-1),(6,7,6),(10,15,11)): k.line(spline([(a,-52),(cx,-34),(b,-8)]),2.6,OL,.55,0,1); 
    k.fill(G((-22,-60),(-9,-62),(-12,-36),(-22,-10),(-36,-4)),OL,.42)
    if st<4: k.fill([(-14,-34),(-3,-36),(-1,-25),(-13,-22)],'8f8a9a'); [k.line([(u,v),(u+1.6,v+3)],1.1,OL,.9,1,1,0) for u,v in((-13,-35),(-9,-36),(-5,-37),(-12,-24),(-7,-25),(-3,-27))]   # 정연이 기워 준 자리
    k.rest(); k.outline(body,2.9,OL); k.line(up[2:26],1.5,ln,.85,.1,.1); k.line([(3,-60),(4,-20)],1.4,OL,.8)
    for yy in(-52,-43,-34): k.fill(ell(6.4,yy,1.4,1.4),'d9c08a')
    if st>=5: # 허파: 가슴의 아가미
        for i in range(3): q=spline([(0,-58+i*6.4),(6,-55.5+i*6.4),(11.5,-58+i*6.4)]); k.line(q,3.8,OL,1,.2,.2,0); k.line(q,1.8,'7fe0d0',1,.1,.1,0); 
        k.glow(6,-52,20,'5fd0c4',.35)
    # 머리
    hx,hy=4,-81
    if st<5: q=G((-13,-72),(-12.5,-60),(-2,-57),(5,-60),(12,-58),(15.5,-69),(8,-65),(-4,-65)); k.fill(q,co2); k.outline(q,2.4,OL); k.line(spline([(-11,-70),(-4,-63.6),(8,-63.4),(14,-67.6)]),1.4,ln,.9,.1,.1); k.fill([(3,-64),(9,-64),(7,-52),(5,-52)],'b8aa8c'); k.line([(6,-64),(5.8,-52)],1.2,OL,.7)
    else: 
        for d in(-1,1): 
            for i in range(3): k.line(spline([(d*7+1,-68+i*2.5),(d*(13+i)+1,-71+i*4),(d*(18-i*2)+1,-67+i*5)]),3,OL,1,1,0,0); k.line(spline([(d*7+1,-68.6+i*2.5),(d*(13+i)+1,-71.8+i*4)]),1.1,'7fe0d0',.8,.6,0,0)
    sk='e6d8c8' if st<3 else 'cfc4c4'
    k.fill(G((hx-15,hy+2),(hx-15,hy-9),(hx-9,hy-16),(hx+1,hy-17),(hx+6,hy-12),(hx-2,hy-2),(hx-5,hy+11),(hx-11,hy+9)),'161827')
    f=G((hx-8,hy-9),(hx+1,hy-13),(hx+8.6,hy-9),(hx+10,hy-3.4),(hx+13.6,hy+2.4),(hx+10.4,hy+4.4),(hx+9.4,hy+10),(hx+3,hy+13.6),(hx-5,hy+9),(hx-8.6,hy)); k.fill(f,sk); k.clip(f); k.fill(G((hx-14,hy-14),(hx-4,hy-9),(hx-4.6,hy+4),(hx+1,hy+18),(hx-16,hy+14)),'7d7f9c',.55)
    k.fill(G((hx-9,hy+5),(hx-2,hy+5.6),(hx+4,hy+7.4),(hx+11,hy+5.4),(hx+13,hy+15),(hx+1,hy+18),(hx-9,hy+14)),'5d6078'); k.line(spline([(hx+3.4,hy+8.4),(hx+7,hy+9.4),(hx+10,hy+8)]),1.3,OL,.9,.2,.2); k.rest(); k.outline(f,2.4,OL)
    if st<3: eyes(k,hx+2.2,hy+.4,.72,gap=6.2,h=4.6)
    else: k.fill(ell(hx+1.6,hy+.4,1.8,3.1),OL); k.glow(hx+8,hy,26,'ffb84a',.55); k.fill(ell(hx+8,hy,4.9,5.2),OL); k.fill(ell(hx+8,hy,3.6,3.9),'ffcf6c'); k.fill(ell(hx+8,hy,2.2,2.5),OL); [k.line(spline([(hx+6-i*3,hy+6),(hx+4-i*3,hy+9),(hx+4-i*4,hy+13)]),1.3,OL,.8,.6,0,0) for i in(0,1)]
    k.line(spline([(hx-.4,hy-4.6),(hx+2.6,hy-6),(hx+5,hy-5)]),2.3,'2a2c3e',1,.4,.4); st<3 and k.line(spline([(hx+7,hy-5.2),(hx+9.6,hy-5)]),2,'2a2c3e',1,.4,.4)
    k.fill(ell(hx-6.6,hy+1.6,2.6,3.8),sk); k.outline(ell(hx-6.6,hy+1.6,2.6,3.8),1.7,OL)
    h=G((hx-12,hy+7),(hx-16,hy-2),(hx-14.5,hy-11),(hx-6,hy-18),(hx+3,hy-19.5),(hx+11,hy-15.5),(hx+13,hy-11.6),(hx+7,hy-12.4),(hx+1,hy-9.4),(hx-4.4,hy-3),(hx-9,hy+1),(hx-9,hy+7)); k.fill(h,'1b1e30'); k.outline(h,2.2,OL)
    for q in([(hx-13.4,hy-3),(hx-9,hy-12),(hx-1,hy-17)],[(hx-10,hy+3),(hx-8.6,hy-5),(hx-1,hy-12.6)]): k.line(spline(q),1.4,'7f8bb4',.85,.1,.1)
    k.line(spline([(hx-8.6,hy-2.4),(hx-4,hy-8.6),(hx+4,hy-14),(hx+10.6,hy-14)]),2.4,'c6cadb',.95,.1,.1); k.line(spline([(hx+3,hy-17.4),(hx+10,hy-17),(hx+15,hy-13.4)]),2.6,OL,1,1,0,0)
    # 앞팔과 쇠지렛대
    if st<6:
        bar=spline([(-12,-20),(10,-28),(38,-38),(45,-38.4),(47,-33)],n=10); k.line(bar,6.4,OL,1,1,.8,0); k.line(bar,3.4,'c4cde6',1,1,.7,0); k.line(bar+np.array([0,-.9]),1,'ffffff',.8,.4,.4,0)
        q=spline([(8,-60),(15,-47),(12,-31)]); k.line(q,11,OL,1,1,.85,0); k.line(q,7.4,coat,1,1,.85,0); k.line(q+np.array([2.2,-.6]),1.3,ln,.9,.2,.1)
        hand_claw(k,12,-28,.95) if st>=1 else (k.fill(ell(12,-28,4.2,4.6),OL),k.fill(ell(12,-28.3,2.6,3),'5a6696'))
    else:
        A=G((2,-68),(14,-75),(27,-71),(37,-57),(42,-40),(41,-22),(35,-12),(22,-13),(18,-22),(21,-36),(17,-46),(7,-50),(0,-58)); 
        for i,(u,v,e,g) in enumerate([(14,-73,15,-88),(24,-71,31,-85),(33,-62,45,-73),(39,-49,53,-57),(41,-35,55,-38)]): k.fill(spline([(u-5,v+4),(e,g),(u+5,v+7)],n=6),OL); k.line([(u-1,v+1),(e-.6,g+3)],1.2,'c06a8c',.8,.8,0)
        k.fill(A,'',1,sh=k.grad((0,-75),(0,-12),[('3a2440',1),('140d1c',1)])); k.clip(A)
        for p_ in([(6,-66),(18,-62),(29,-66)],[(14,-54),(24,-51),(36,-58)],[(18,-42),(28,-39),(42,-44)],[(18,-28),(29,-26),(43,-30)]): k.line(spline(p_),3,OL,.9,.1,.1); k.line(spline(p_)+np.array([0,2]),1.2,'a05a80',.8,.1,.1)
        k.rest(); k.outline(A,3,OL); k.line(spline([(16,-73),(28,-68),(38,-52),(41,-36)]),1.6,'d88aa8',.85,.1,.1)
        for i in range(4): cl=spline([(22+i*5,-15),(19+i*8,-7),(25+i*7.4,1)]); k.line(cl,7,OL,1,1,0,0); k.line(cl[8:],2.2,'e8ddd0',.9,.5,0,0)
    c.restore()
def small(k,x,y,s,coat,co2,kind,flip=1):
    """은하, 이수"""
    c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s); G=lambda *a:spline(a,True,8); ln=mix(coat,'ffffff',.45)
    for dx in(-5,5): k.fill(G((dx-2.8,-18),(dx+2.8,-18),(dx+2.4,-4),(dx+7,-2),(dx+7,0),(dx-3,0)),OL)
    k.line(spline([(-7,-46),(-14,-36),(-12,-26)]),8,OL,1,1,.8); k.line(spline([(-7,-46),(-14,-36),(-12,-27)]),4.6,co2,1,1,.8)
    b=np.concatenate([spline([(18,-12),(12,-30),(9,-48),(0,-53),(-9,-48),(-13,-30),(-20,-9)],n=8),[(-13,-13),(-8,-8),(-2,-13),(4,-9),(10,-14)]]); shade(k,b,[(coat,1),(co2,1)],(-54,-8)); k.clip(b); [k.line(spline([(a,-40),(m,-26),(e,-9)]),2.2,OL,.5,0,1) for a,m,e in((-4,-7,-11),(1,1,0),(6,8,10))]; k.fill(G((-20,-50),(-7,-50),(-10,-26),(-24,-6)),OL,.35); k.rest(); k.outline(b,2.7,OL); k.line(b[2:22],1.4,ln,.9,.1,.1)
    hx,hy=2,-64; hr,hl='241a28','a493b4'
    if kind=='eunha': # 뒷머리: 턱선에서 끝나는 단발
        q=G((hx-13,hy-7),(hx-3,hy-17),(hx+7,hy-15),(hx+9,hy),(hx+4,hy+9),(hx-6,hy+13),(hx-12,hy+10),(hx-18,hy+13),(hx-15.6,hy+3)); k.fill(q,hr); k.outline(q,2.2,OL)
    f=G((hx-8.6,hy-8),(hx,hy-12),(hx+8.6,hy-8),(hx+9.8,hy-2.6),(hx+12,hy+1.8),(hx+9.6,hy+3.6),(hx+7.4,hy+9),(hx+1,hy+11.6),(hx-6,hy+8),(hx-9,hy)); k.fill(f,'f0e3d3'); k.clip(f); k.fill(G((hx-14,hy-14),(hx-4.6,hy-10),(hx-5,hy+4),(hx,hy+16),(hx-16,hy+14)),'8a86a2',.5); k.rest(); k.outline(f,2.3,OL)
    eyes(k,hx+1.8,hy+.8,.74,gap=6,h=4.8); k.line(spline([(hx+5,hy+7),(hx+7.4,hy+7.2)]),1.2,OL,.9,.4,.4)
    if kind=='eunha':
        q=G((hx-13.6,hy+8),(hx-15,hy-5),(hx-10,hy-15),(hx,hy-18.6),(hx+9,hy-14.6),(hx+12.4,hy-5),(hx+9,hy-5.6),(hx+7,hy-9),(hx+4,hy-4.8),(hx+1,hy-8.6),(hx-3,hy-4),(hx-6,hy+3),(hx-6.4,hy+10),(hx-10,hy+12)); k.fill(q,hr); k.outline(q,2.2,OL)
        for q in([(hx-12.4,hy+2),(hx-10.6,hy-8),(hx-2,hy-15.6)],[(hx-9,hy+7),(hx-7.4,hy-2),(hx-2,hy-10)],[(hx+2,hy-15),(hx+7,hy-12),(hx+9.6,hy-7)]): k.line(spline(q),1.4,hl,.85,.1,.1)
        k.line(spline([(hx-10,hy-4),(hx-5,hy-9)]),3.4,'d8a45a',1,.7,.7,0); k.line(spline([(hx+1,hy-4),(hx+4.4,hy-4.6)]),1.4,hr,1,.4,.4)
        s_=G((-11,-56),(0,-51),(11,-56),(12,-49),(0,-44),(-12,-48)); k.fill(s_,'d8c9a4'); k.outline(s_,2.2,OL); t=G((-8,-49),(-20,-44),(-34,-47),(-32,-40),(-18,-38),(-6,-43)); k.fill(t,'b9a67e'); k.outline(t,2.2,OL)
    else:
        for q in([(hx-9,hy-6),(hx-13,hy+2),(hx-9,hy+6)],[(hx-7,hy-6),(hx-8,hy+4),(hx-4,hy+8)]): k.line(spline(q),5,OL,1,1,0,0)
        q=G((hx-14,hy-3),(hx-15,hy-12),(hx-4,hy-21),(hx+9,hy-18),(hx+13,hy-8),(hx+20,hy-5),(hx+18,hy-2),(hx+3,hy-5)); k.fill(q,'5a4a4a'); k.outline(q,2.4,OL); k.line(spline([(hx-12,hy-10),(hx-3,hy-18),(hx+7,hy-16)]),1.4,'c0a890',.9,.1,.1)
    k.line(spline([(6,-46),(13,-36),(12,-26)]),9,OL,1,1,.8,0); k.line(spline([(6,-46),(13,-36),(12,-27)]),5.4,coat,1,1,.8,0); k.fill(ell(12.4,-24,3,3.4),OL)
    if kind=='isu': k.line([(12,-24),(24,-34)],2.6,OL); lantern(k,25,-18,.62,1)
    c.restore()
def wick(k,x,y,s=1.,flip=1):
    """적: 머리가 등이 된 사람"""
    c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s); G=lambda *a:spline(a,True,8)
    for dx,e in((-8,-3),(6,2)): k.line(spline([(dx,-26),(dx+6,-14),(dx+e,-2)]),6,OL,1,1,.6); k.line(spline([(dx+e-1,-2),(dx+e+5,-3),(dx+e+9,0)]),4,OL,1,1,0)
    b=np.concatenate([spline([(17,-20),(17,-36),(14,-52),(2,-60),(-12,-54),(-20,-36),(-24,-14)],n=8),[(-17,-20),(-14,-10),(-8,-20),(-3,-12),(3,-21),(8,-13),(12,-22)]]); shade(k,b,[('5a4256',1),('1a1424',1)],(-60,-10)); k.outline(b,2.8,OL); k.line(b[14:38],1.4,'c79ab0',.7,.1,.1)
    for q in([(-10,-46),(-13,-30),(-18,-16)],[(0,-48),(0,-32),(-3,-16)],[(8,-46),(10,-32),(8,-18)]): k.line(spline(q),2.2,OL,.6,0,1)
    for a in([(-12,-50),(-22,-34),(-14,-18)],[(12,-50),(26,-42),(32,-24)]): k.line(spline(a),6.4,OL,1,1,.6); hand_claw(k,a[-1][0],a[-1][1],.72,1,3,15)
    lantern(k,12,-64,1.15,1.15,0,pal(1),14); k.fill(ell(9.6,-61,2,3.4),OL); k.fill(ell(17,-59.4,1.8,3.2),OL); c.restore()
def lamplighter(k,x,y,s=1.,flip=1):
    """보스: 밤마다 등불을 켜던 사람"""
    c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s); G=lambda *a:spline(a,True,10); co,c2,ln='54415e','150f1e','c9a6c4'
    pole=spline([(60,0),(66,-70),(72,-150),(80,-206),(102,-222),(116,-206)],n=12)
    k.glow(12,-84,230,AMB,.42); k.glow(102,-176,150,AMB,.4)
    for a in([(-26,-46),(-14,-24),(-26,-3)],[(14,-46),(28,-24),(18,-3)]): k.line(spline(a),13,OL,1,1,.6); k.line(spline([(a[2][0]-3,-4),(a[2][0]+10,-6),(a[2][0]+18,0)]),8,OL,1,1,0)
    k.line(spline([(-28,-128),(-54,-96),(-46,-52)]),17,OL,1,1,.7); hand_claw(k,-46,-46,1.7,-1,4,19)
    b=np.concatenate([spline([(38,-34),(40,-74),(36,-112),(18,-142),(-14,-150),(-40,-134),(-48,-96),(-52,-58),(-60,-20)],n=10),[(-50,-32),(-42,-14),(-32,-32),(-22,-18),(-10,-34),(2,-20),(12,-35),(22,-22),(30,-38)]]); shade(k,b,[(co,1),(mix(co,c2,.6),1),(c2,1)],(-150,-20)); k.clip(b)
    for q in([(-24,-140),(-36,-90),(-46,-30)],[(-10,-140),(-20,-80),(-24,-26)],[(26,-130),(34,-80),(28,-34)]): k.line(spline(q),4.6,OL,.6,0,1)
    k.fill(G((-60,-150),(-30,-140),(-38,-80),(-58,-10),(-80,-10)),OL,.45); k.rest()
    # 가슴 속 화로
    m=ell(10,-80,21,29); k.fill(m,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(10,-70),30,[C(HOT).toColor(),C('ffad4e').toColor(),C('8a3a1c').toColor()],[0,.4,1])); k.outline(m,5,OL)
    for q in(-12,-4,4,12): k.line(spline([(10+q*.8,-109),(10+q*1.35,-80),(10+q*.8,-52)]),3.2,OL,1,.8,.8,0)
    k.line(spline([(-12,-80),(10,-76),(32,-80)]),3.2,OL,1,1,1,0); k.fill(spline([(10,-58),(3,-68),(9,-84),(10,-96),(15,-82),(18,-68)],True),HOT,.95)
    k.outline(b,4,OL); k.line(b[30:88],2,ln,.8,.1,.1); k.line(b[2:26],1.8,AMB,.7,.1,.1)
    for i,(u,v) in enumerate([(-34,-60),(-20,-40),(28,-42)]): k.line([(u,v-22),(u,v-12)],2,OL); lantern(k,u,v,.85,.8 if i!=1 else 0,0,pal(1),(-6,4,7)[i])
    # 머리: 긴 모자, 흰 수염
    hx,hy=30,-150; f=G((hx-16,hy-12),(hx,hy-18),(hx+15,hy-12),(hx+18,hy-2),(hx+27,hy+6),(hx+19,hy+10),(hx+10,hy+20),(hx-10,hy+16),(hx-17,hy)); k.fill(f,'d8c6b8'); k.clip(f); k.fill(ell(hx-14,hy+4,12,26),'7a6a80',.5); k.rest(); k.outline(f,3.2,OL)
    k.fill(ell(hx+6,hy-1,2.4,4.6),OL); k.fill(ell(hx+15,hy-.6,2,4.2),OL); k.line(spline([(hx+1,hy-7),(hx+7,hy-10),(hx+11,hy-7)]),4.6,'c4c0d0',1,.3,.2); k.line(spline([(hx+13,hy-8),(hx+18,hy-9)]),4,'c4c0d0',1,.3,.2)
    be=np.concatenate([spline([(hx-15,hy-6),(hx-9,hy+6),(hx+2,hy+10),(hx+14,hy+8),(hx+23,hy+11),(hx+27,hy+20),(hx+20,hy+19),(hx+21,hy+34),(hx+15,hy+50)],n=8),spline([(hx+12,hy+38),(hx+7,hy+66),(hx+1,hy+44),(hx-7,hy+52),(hx-8,hy+34),(hx-17,hy+34),(hx-16,hy+14)],n=8)]); k.fill(be,'aca8bc'); k.outline(be,3,OL)
    for q in([(hx-10,hy+10),(hx-11,hy+22),(hx-13,hy+31)],[(hx,hy+14),(hx-3,hy+28),(hx-6,hy+44)],[(hx+8,hy+14),(hx+8,hy+34),(hx+6,hy+58)],[(hx+16,hy+16),(hx+16,hy+30),(hx+14,hy+44)]): k.line(spline(q),2,OL,.6,.5,0); k.line(spline(q)+np.array([2.6,0]),1.4,'e6e2ee',.8,.3,0)
    ht=np.concatenate([spline([(hx-27,hy-9),(hx,hy-15),(hx+30,hy-6)],n=8),spline([(hx+30,hy-10),(hx+17,hy-17)],n=4),spline([(hx+15,hy-40),(hx+22,hy-70),(hx+8,hy-74),(hx-12,hy-72),(hx-13,hy-44),(hx-17,hy-19)],n=8)]); k.fill(ht,'0d0b14'); k.outline(ht,3,OL); k.line(spline([(hx-12,hy-22),(hx-9,hy-44),(hx-8,hy-68)]),2,ln,.7,.1,.1); k.line(spline([(hx-15,hy-22),(hx,hy-26),(hx+16,hy-20)]),5,'8a4a2c',1,1,1); k.line(spline([(hx-25,hy-10),(hx,hy-16),(hx+28,hy-8)]),1.7,ln,.8,.1,.1)
    k.line(pole,7,OL,1,1,.6); k.line(pole+np.array([-1.3,0]),1.8,ln,.7,.6,.3); curl(k,116,-206,9,0,1,4,OL); lantern(k,102,-178,1.8,1.2,0,pal(1),4); k.line([(102,-219),(102,-206)],2.6,OL)
    q=spline([(28,-128),(58,-116),(66,-84)]); k.line(q,18,OL,1,1,.7); k.line(q[4:]+np.array([1,-5]),2,ln,.7,.1,.1); hand_claw(k,67,-80,1.6,-1,4,15); c.restore()
# ---------------------------------------------------------------- 장면의 층
FY=560
def fog(k,y0,y1,a,c=HAZE): k.c.drawRect(skia.Rect.MakeLTRB(0,y0,k.w,y1),k.paint('',1,0,None,k.grad((0,y0),(0,y1),[(c,0),(c,a)])))
def L_sky(k):
    k.c.drawRect(skia.Rect.MakeWH(k.w,k.h),k.paint('',1,0,None,k.grad((0,0),(0,720),[('070a1a',1),(AIR,1),('1d2f66',1),('10183a',1)],[0,.35,.75,1])))
    k.glow(k.w*.50,380,520,'5a7ccf',.60,sq=.95); k.glow(k.w*.50,370,230,'a4c0f8',.50,sq=1.2)
    for _ in range(16): k.glow(k.r.uniform(0,k.w),k.r.uniform(120,560),k.r.uniform(60,190),'6d8ede',k.r.uniform(.04,.12))
    k.fill(ell(k.w*.60,150,54,54),'7a1f2a',.0)
def L_far(k):
    p=dict(f='263a78',f2='3d589f',l='8fabf0',a=.42)
    for x in np.arange(-40,k.w+90,104): house(k,x+k.r.uniform(-22,22),640,k.r.uniform(64,104),k.r.uniform(230,430)*(1.2 if abs(x-k.w*.5)>300 else .72),p,.12,k.r.uniform(-.03,.03))
    fog(k,360,720,.72,'3d58a2')
def L_mid(k):
    p=dict(f='111a3e',f2='22356e',l='86a2ea',a=.62)
    for x in(-10,150,300,470,1130,1290,1440,1600,1720): house(k,x+k.r.uniform(-14,14),690,k.r.uniform(120,168),k.r.uniform(360,500)*(.62 if x in(470,1130) else 1),p,.32,k.r.uniform(-.045,.045),k.r.choice([-1,1]))
    fog(k,400,720,.55,'2f488c')
def L_arc(k):
    p=dict(f='0b112a',f2='16214a',l='7c98e2',a=.55); arcade(k,-60,k.w+60,372,236,p)
    for x,d in((330,1),(870,-1),(1310,1)): lamppost(k,x,352,96,.72,p,d)
    fog(k,470,720,.42,'2b4286')
def L_near(k):
    p=dict(f='060917',f2='10183a',l='8eaaf0',a=.66)
    house(k,70,640,235,470,p,.5,.02,1); house(k,1610,640,250,500,p,.5,-.02,-1); house(k,1390,640,170,300,p,.6,.03,1)
    rope(k,170,150,790,96,64,p,6,.86); rope(k,760,100,1500,190,74,p,7,.82); lamppost(k,560,575,215,1.35,p,1); lamppost(k,1180,575,205,1.3,p,-1)
    fog(k,540,720,.30,'22366f')
def L_play(k):
    p=pal(1); W=k.w; o=EX/2
    k.fill([(0,FY),(W,FY),(W,720),(0,720)],K); lx=o+150; rx=o+1130
    wall=lambda x,y0,d:(k.fill([(x,y0),(x+d*900,y0),(x+d*900,720),(x,720)],K),coping(k,*(sorted((x,x+d*900))),y0,p),hatch(k,[(x,y0+18),(x,FY-4)],26,10,HAZE,.55,d),k.line([(x,y0+16),(x,FY)],2.4,HI,.6,.5,.2))
    wall(lx,FY-120,-1); wall(rx,FY-168,1); coping(k,lx-4,rx+4,FY,p)
    # 천장: 무너진 아치와 뿌리
    def ceil(x): return 58+34*np.sin(x*.0043+1)+13*np.sin(x*.019)+7*np.sin(x*.053)
    xs=np.arange(-10,W+20,9.); cy=np.stack([xs,[ceil(x)+k.r.uniform(-4,4) for x in xs]],1); k.fill(np.concatenate([[(-10,-10)],cy,[(W+20,-10)]]),K)
    for x in np.arange(10,W,15): 
        h=k.r.uniform(8,30)*(1+1.8*(k.r.rand()<.22)); y=ceil(x); w=k.r.uniform(5,12); k.fill(spline([(x-w,y-8),(x-w*.4,y+h*.4),(x+k.r.uniform(-3,3),y+h),(x+w*.45,y+h*.4),(x+w,y-8)],n=6),K); k.r.rand()<.6 and k.line(spline([(x-w*.5,y-4),(x-w*.28,y+h*.35),(x,y+h*.85)]),1.2,HI,.32,.8,0)
    for x in np.arange(40,W,58):  # 천장 벽돌
        y=ceil(x)-k.r.uniform(16,30); w=k.r.uniform(26,48); k.outline(spline([(x,y),(x+w,y+2),(x+w-1,y+12),(x+1,y+13)],True,5),1.5,HAZE,k.r.uniform(.12,.42))
    slab(k,o+560,o+800,FY-128,p); bracket(k,lx,FY-104,-1,1,p) if 0 else None
    for x in(lx+20,lx+300,rx-60,rx-300,o+640): tuft(k,x,FY-1,k.r.uniform(.7,1.15))
    for x in(lx-60,rx+80): tuft(k,x,(FY-121) if x<lx else FY-169,1)
    # 항아리
    for x,s in((lx+52,1),(lx+76,.72),(rx-40,.95)): q=spline([(x-6*s,FY-27*s),(x-13*s,FY-14*s),(x-8*s,FY-1),(x+8*s,FY-1),(x+13*s,FY-14*s),(x+6*s,FY-27*s)],True); k.fill(q,'0d1430'); k.outline(q,2.4,K); k.line(spline([(x-9*s,FY-20*s),(x-11*s,FY-12*s),(x-7*s,FY-4)]),1.6,HI,.8,.1,.1); k.line(ell(x,FY-27*s,7*s,2.4*s),2,HI,.6); [k.line(spline([(x-12*s,FY-y*s),(x,FY-(y-3)*s),(x+12*s,FY-y*s)]),1.2,HAZE,.8,.2,.2) for y in(17,12)]
def L_actors(k,sway=0):
    o=EX/2; father(k,o+430,FY-2,1.0,1); wick(k,o+905,FY-2,1.02,-1); small(k,o+250,FY-2,.86,'a8743e','3a2620','isu',1); wick(k,o+700,FY-130,.9,-1)
    k.glow(o+430,FY-50,170,'8fb0ff',.13)
def L_fg(k):
    for x,y,s in((330,250,1.35),(1395,330,1.6)): 
        for i in range(60): k.outline(ell(x,y-34*s-i*17,5 if i%2 else 2.2,9.6,14),4,K,1,0)
        q=spline([(x-9*s,y-30*s),(x-15*s,y-8*s),(x-14*s,y+70*s),(x,y+88*s),(x+14*s,y+70*s),(x+15*s,y-8*s),(x+9*s,y-30*s)],True); k.fill(q,K); k.fill(ell(x,y-34*s,8*s,8*s),K); k.line(spline([(x-9*s,y-10*s),(x-10*s,y+30*s),(x-9*s,y+64*s)]),4,HAZE,.5,.2,.2)
    for x in(560,1020): tuft(k,x,724,3.2,K,1,False)
def L_front(k):
    for x,w,d in((-10,230,1),(k.w+10,260,-1)): k.fill(spline([(x,-60),(x+d*w*.8,-40),(x+d*w*.36,190),(x+d*w*.55,420),(x+d*w*.42,600),(x+d*w*1.4,760),(x,780)],True),K)
    k.fill(spline([(300,760),(520,690),(800,706),(1180,696),(1420,760)],True),K)
LAY=[('sky',L_sky,.05,0),('far',L_far,.16,1.3),('mid',L_mid,.34,.35),('arc',L_arc,.55,0),('near',L_near,.8,0),('play',L_play,1.,0),('actors',L_actors,1.,0),('fg',L_fg,1.45,2.),('front',L_front,2.1,11)]
def layers():
    o=[]
    for i,(n,f,z,b) in enumerate(LAY):
        k=Ink(LW,720,11+i,S); f(k); im=k.img()
        if b: q=Ink(LW,720,0,S); q.c.scale(1/S,1/S); q.c.drawImage(im,0,0,skia.SamplingOptions(),skia.Paint(ImageFilter=skia.ImageFilters.Blur(b*S,b*S))); im=q.img()
        o.append((im,z,n))
    return o
def comp(ls,pan,t=0,sc=S,skip=()):
    k=Ink(1280,720,3,sc); r=np.random.RandomState(5)
    for im,z,n in ls:
        if n in skip: continue
        k.c.drawImageRect(im,skia.Rect.MakeXYWH(-EX/2-pan*z,0,LW,720),skia.SamplingOptions(skia.CubicResampler.Mitchell()),skia.Paint())
        if n in('mid','near','fg'):
            for _ in range(22): x,y,q=r.uniform(-100,1400),r.uniform(0,720),r.uniform(1,2.4); k.glow((x-pan*z+10*np.sin(t*.8+x))%1400-60,(y-t*r.uniform(5,16))%720,q*3.6,'cfe0ff',.55*r.uniform(.4,1))
    k.c.drawRect(skia.Rect.MakeWH(1280,720),skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(640,390),820,[C(K,0).toColor(),C(K,.10).toColor(),C(K,.80).toColor()],[0,.52,1]))); return k
def sheet():
    W,H=1600,900; k=Ink(W,H,4,S); k.c.drawRect(skia.Rect.MakeWH(W,H),k.paint('',1,0,None,k.grad((0,0),(0,H),[('16204a',1),('3b569f',1),('16204a',1)]))); k.glow(W*.5,H*.42,760,'7898e6',.35,sq=.6)
    for y in(330,846): k.fill([(0,y),(W,y),(W,y+44),(0,y+44)],K); coping(k,0,W,y,pal(1))
    for i in range(7): father(k,130+i*215,329,2.15,i)
    small(k,150,845,2.0,'8c4654','2e1624','eunha'); small(k,370,845,1.75,'a8743e','3a2620','isu'); wick(k,620,845,2.1); lamplighter(k,1130,845,1.95,-1)
    return k
if __name__=='__main__':
    what=sys.argv[2] if len(sys.argv)>2 else 'all'
    if what in('all','sheet'): sheet().save(f'{OUT}/sheet.png')
    if what in('all','scene','video'):
        ls=layers(); comp(ls,0).save(f'{OUT}/scene.png')
        if what!='scene':
            import subprocess; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s','1280x720','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',f'{OUT}/parallax.mp4'],stdin=subprocess.PIPE)
            for f in range(240): p.stdin.write(comp(ls,-90*np.cos(f/240*2*np.pi),f/30,1).arr().tobytes())
            p.stdin.close(); p.wait()
