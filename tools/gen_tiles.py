"""지역별 지형 조각 모음(game/art/tiles/<지역>.webp)과 땅속 무늬(<지역>_deep.webp). 자리 배치는 game/data/tiles.json"""
import sys
from art import *
Z=24; SC=1.5; AW,AH=700,420
def body(k,q,y0,y1,c0,c1,rim=.9,w=2.6):
    k.fill(q,'',1,sh=k.grad((0,y0),(0,y1),[(c0,1),(c1,1),(mix(K,AIR,.25),1)],[0,.45,1])); mottle(k,q,[HI,K],.16,6,(5,16)); k.outline(q,w,K)
def stone(k,reg,x,y,w,h,up=1):
    """윗면이 y 인 돌 하나. up=0 이면 장식 없이"""
    r=k.r; t,b=mix(AIR,HAZE,.55),mix(AIR,HAZE,.14); u=lambda a:r.uniform(-a,a)
    if reg in('village','lantern','water'):
        c=dict(village=6,lantern=4,water=9)[reg]; q=spline([(x+.8,y+c),(x+c,y-1+u(.6)),(x+w*.5,y-2.4+u(1)),(x+w-c,y-1+u(.6)),(x+w-.8,y+c),(x+w-1.4,y+h-c*.6),(x+w*.5,y+h+u(1)),(x+1.4,y+h-c*.6)],True,6); body(k,q,y-2,y+h,t,b)
        k.line(spline([(x+4,y+.8),(x+w*.5,y-1.4),(x+w-5,y+.8)]),2.8,HI,.95,.2,.05); k.line(spline([(x+2.6,y+4),(x+3,y+h*.7)]),1.5,HI,.4,.8,0)
        for _ in range(int(w/7)): xx=r.uniform(x+5,x+w-5); k.line([(xx,y+r.uniform(3,6)),(xx+u(2.4),y+5+r.uniform(2,8))],1.2,HI,r.uniform(.12,.42),1,0,0)
        if r.rand()<.3 and w>30: xx=r.uniform(x+8,x+w-8); k.line([(xx,y-1),(xx+2,y+4),(xx-1,y+8),(xx+2,y+h)],2.2,K,.9,.9,.2)
        if up and reg=='village':
            for _ in range(int(w/3.4)): xx=r.uniform(x+1,x+w-1); g=r.uniform(4,15); d=u(6); k.line(spline([(xx,y+2),(xx+d*.3,y-g*.6),(xx+d,y-g)],n=4),2.2,K,1,1,0,0); r.rand()<.4 and k.line(spline([(xx,y),(xx+d*.3,y-g*.6),(xx+d,y-g)],n=4),1,HI,.55,.8,0,0)
        if up and reg=='lantern' and r.rand()<.4: [k.line(spline([(x+w-1,y+2),(x+w-1+u(2),y-5),(x+w-1+u(6),y-r.uniform(6,13))],n=4),2.2,K,1,1,0,0) for _ in range(3)]
        if up and reg=='water':
            for _ in range(int(w/5)): xx=r.uniform(x+2,x+w-2); L=r.uniform(5,17); k.line(spline([(xx,y),(xx+u(2),y+L*.6),(xx+u(2),y+L)],n=4),3,mix(HAZE,HI,.25),.75,1,0,0)
            for _ in range(2): xx=r.uniform(x+4,x+w-4); k.fill(ell(xx,y-1.5,3.4,2.6,14),K); k.line(ell(xx,y-1.5,2.4,1.8,10,np.pi,1.8*np.pi),1,HI,.8)
    elif reg=='factory':
        q=[(x+.8,y),(x+w-.8,y),(x+w-.8,y+h),(x+.8,y+h)]; body(k,q,y,y+h,t,b); k.line([(x+2,y+1),(x+w-2,y+1)],2.8,HI,.95,.7,.7); k.line([(x+3,y+h*.42),(x+w-3,y+h*.42)],1.4,HI,.3,.8,.8); k.line([(x+2,y+2),(x+2,y+h-1)],1.6,HI,.5)
        for xx in np.arange(x+6,x+w-3,12): k.fill(ell(xx,y+6,1.9,1.9,10),mix(b,HI,.65)); k.fill(ell(xx+.5,y+6.6,1.1,1.1,8),K,.6); k.fill(ell(xx,y+h-4,1.6,1.6,10),mix(b,HI,.35))
        if w>30 and r.rand()<.6: hatch(k,[(x+8,y+h*.5),(x+w-8,y+h*.5)],7,5,HI,.3,1)
        if up and r.rand()<.35: xx=r.uniform(x+8,x+w-8); k.line(spline([(xx-5,y),(xx-5,y-7),(xx+5,y-7),(xx+5,y)]),3.4,K,1,1,1); k.line(spline([(xx-5,y-1),(xx-5,y-7.6),(xx+5,y-7.6),(xx+5,y-1)]),1.1,HI,.6)
    elif reg=='rail':
        q=spline([(x+.8,y+3),(x+3,y),(x+w-3,y),(x+w-.8,y+3),(x+w-1,y+h-2),(x+1,y+h-1)],True,5); body(k,q,y,y+h,mix(AIR,HAZE,.42),b); k.line([(x+2,y+1.6),(x+w-2,y+1.6)],2.4,HI,.75,.5,.5)
        for v in(.35,.55,.75): k.line(spline([(x+4,y+h*v),(x+w*.5,y+h*v+u(1.6)),(x+w-4,y+h*v)]),1.2,HI,r.uniform(.12,.4),.5,.2)   # 나무결
        for xx in(x+6,x+w-6): k.fill(ell(xx,y+7,2,2,10),K); k.line(ell(xx,y+7,2.2,2.2,10,np.pi,1.7*np.pi),1,HI,.7)
        if up:
            for _ in range(int(w/6)): xx=r.uniform(x+3,x+w-3); s=r.uniform(2,4.4); g=[(xx+s*np.cos(a)*1.3,y-1.4+s*.8*np.sin(a)) for a in np.linspace(0,6.28,6,endpoint=False)+r.rand()]; k.fill(g,mix(b,K,.4)); k.line(ell(xx,y-1.6,s*1.1,s*.8,8,np.pi*1.1,np.pi*1.8),1.1,HI,.7)
    elif reg=='observatory':
        q=[(x+.8,y),(x+w-.8,y),(x+w-.8,y+h),(x+.8,y+h)]; body(k,q,y,y+h,mix(AIR,HAZE,.7),b); k.line([(x+2,y+1),(x+w-2,y+1)],2.6,HI,.95,.8,.8); k.line([(x+2,y+h-3.4),(x+w-2,y+h-3.4)],1.6,AMB,.75,.8,.8); m=x+w/2; s=min(5,w*.16)
        k.outline([(m-s*1.6,y+h*.46),(m,y+h*.46-s),(m+s*1.6,y+h*.46),(m,y+h*.46+s)],1.4,AMB,.8); w>30 and [k.line(spline([(m+d*s*2,y+h*.46),(m+d*w*.3,y+h*.36),(m+d*w*.42,y+h*.52)]),1.3,HI,.5) for d in(-1,1)]
    elif reg=='altar':
        q=spline([(x+.8,y+1.6),(x+2.4,y),(x+w-2.4,y+u(.6)),(x+w-.8,y+1.6),(x+w-1,y+h-1),(x+1,y+h-1)],True,4); body(k,q,y,y+h,mix(AIR,HAZE,.72),b); k.line([(x+3,y+1),(x+w-3,y+1)],2.6,HI,.95,.4,.3); n=max(1,int(w/14))
        for i in range(n):
            xx=x+(i+.5)*w/n; g=r.randint(4); a=.55
            if g==0: k.outline(ell(xx,y+h*.55,3.6,3.6,16),1.3,HI,a); k.fill(ell(xx+1,y+h*.52,1.8,1.8,10),HI,a*.7)
            elif g==1: [k.line([(xx+d,y+h*.36),(xx+d*.6,y+h*.76)],1.3,HI,a) for d in(-3,0,3)]
            elif g==2: k.line(spiral(xx+3,y+h*.55,4,1.3),1.3,HI,a)
            else: k.line([(xx-4,y+h*.42),(xx,y+h*.72),(xx+4,y+h*.42)],1.3,HI,a)
        r.rand()<.35 and k.line([(x+w*.6,y),(x+w*.55,y+5),(x+w*.62,y+h)],2,K,.9)
    else:
        n=max(3,int(w/7)); xs=np.linspace(x,x+w,n); top=[(a,y+(0 if i in(0,n-1) else u(2.2)-.6)) for i,a in enumerate(xs)]; bot=[(a+u(2),y+h+u(3)) for a in xs[::-1]]; q=np.array(top+bot); body(k,q,y,y+h,mix(AIR,HAZE,.8),b); k.line(top,2.6,HI,.9,1,1,.3)
        for i in range(1,n-1): k.line([top[i],((top[i][0]+x+w/2)/2,y+h*.6)],1.3,HI,.4,.9,0)
        if up:
            for _ in range(int(w/12)+(r.rand()<.4)): xx=r.uniform(x+4,x+w-4); g=r.uniform(5,14); d=u(5); k.fill([(xx-2.8,y+1),(xx+d,y-g),(xx+2.8,y+1)],mix(b,HAZE,.5)); k.line([(xx-2,y),(xx+d,y-g)],1.2,HI,.9,.8,0)
def under(k,reg,x,y,w):
    """천장 아래로 늘어지는 것"""
    r=k.r; n=max(1,int(w/9))
    for i in range(n):
        xx=x+(i+r.uniform(.2,.8))*w/n; L=r.uniform(6,20) if r.rand()<.8 else r.uniform(20,40)
        if reg in('village','lantern'): k.line(spline([(xx,y-3),(xx+r.uniform(-3,3),y+L*.5),(xx+r.uniform(-4,4),y+L)],n=5),4.4 if reg=='village' else 6,K,1,1,0,.1); k.line(spline([(xx-1,y),(xx-1+r.uniform(-2,2),y+L*.5)],n=5),1.1,HI,.35,1,0)
        elif reg=='factory': i%2 or (k.fill([(xx-3.6,y-2),(xx+3.6,y-2),(xx+3.6,y+5),(xx+2,y+7),(xx-2,y+7),(xx-3.6,y+5)],K),k.line([(xx-3,y+1),(xx-3,y+5)],1.2,HI,.5),L>20 and k.line([(xx,y+6),(xx,y+L)],1.6,HI,.25,.6,0))
        elif reg=='rail': k.fill([(xx-2.6,y-2),(xx+2.6,y-2),(xx+.4,y+L)],mix(AIR,HAZE,.35)); k.line([(xx-1.6,y),(xx,y+L*.9)],1.2,HI,.7,1,0)
        elif reg=='water': stalac(k,xx,y-1,r.uniform(9,15),L*1.1,dict(f=mix(AIR,K,.4),f2=mix(AIR,HAZE,.3),l=HI,a=.55))
        elif reg=='observatory': k.fill(ell(xx,y+1,w/n*.5,5,14,0,np.pi),mix(AIR,HAZE,.2)); k.line(ell(xx,y+1,w/n*.44,4.4,12,0,np.pi),1.4,HI,.7); k.fill(ell(xx,y+7,1.6,1.6,8),AMB,.8)
        elif reg=='altar': k.line(spline([(xx,y-3),(xx,y+L*.5)],n=5),6,mix(AIR,HAZE,.35),1,1,.55,.1); k.line([(xx-1.4,y),(xx-1.2,y+L*.45)],1.2,HI,.6)
        else: root_(k,xx,y-3,L*1.4,np.pi/2,5,dict(f=mix(AIR,K,.4),l=HI,a=.7),2)
def under_rows(k,x,y,w,h):   # 돌 밑의 희미한 줄
    pass
def piece(reg,kind,n,v):
    """(그림 함수, 폭, 높이) 원점은 조각의 왼쪽 위"""
    W=n*Z
    def fl(k): stone(k,reg,0,16,W,k.r.uniform(17,21)); under_rows(k,0,40,W,10)
    def ce(k): k.c.save(); k.c.translate(0,24); k.c.scale(1,-1); stone(k,reg,0,0,W,16,0); k.c.restore(); under(k,reg,0,23,W)
    def wa(k):   # 왼쪽이 단단하고 오른쪽이 빈 벽
        k.c.save(); k.c.translate(28,0); k.c.rotate(90); stone(k,reg,0,0,W,k.r.uniform(14,19),0); k.c.restore()
        if reg in('village','lantern','water') and k.r.rand()<.4: vine(k,29,k.r.uniform(0,W*.5),k.r.uniform(14,W*.7+8),K,HI,.55,.45,.4)
    if kind=='floor': return fl,W,48
    if kind=='ceil': return ce,W,72
    if kind=='wall': return wa,44,W
    p=dict(f=K,f2=mix(AIR,HAZE,.3),l=HI,a=.8)
    if kind=='oneL':
        def f(k):
            stone(k,reg,8,12,Z,13); k.fill(spline([(8,24),(12,34),(24,38),(32,38),(32,22),(8,22)]),K)
            if reg=='factory': k.line([(10,25),(32,42)],5,K,1,1,1); k.line([(10,24),(32,40)],1.4,HI,.7)
            else: curl(k,24,33,6,0,1,2,HI,.7)
        return f,32,56
    if kind=='oneM':
        def f(k):
            stone(k,reg,0,12,Z,13); k.fill([(0,22),(Z,22),(Z,38),(0,38)],K)
            if reg=='factory': k.line([(0,26),(12,37),(24,26)],1.6,HI,.55,1,1); k.fill(ell(12,37,1.8,1.8,8),HI,.7)
            elif reg=='rail': k.line([(2,30),(22,30)],1.3,HI,.5); k.line([(12,26),(12,37)],1.6,HI,.5,1,1)
            elif reg in('altar','observatory'): k.line(ell(12,27,8,8,14,0,np.pi),1.5,HI,.65); k.fill(ell(12,30,1.7,1.7,8),AMB,.8)
            elif reg=='moon': root_(k,k.r.uniform(6,18),34,26,np.pi/2,5,dict(f=K,l=HI,a=.7),2)
            else: k.line(spline([(1,33),(8,28),(16,34),(23,29)]),1.5,HI,.55); v%2 and vine(k,12,36,k.r.uniform(8,18),K,HI,.6,.4)
        return f,Z,56
    if kind=='oneC':
        def f(k):
            stone(k,reg,0,12,Z*3,13); q=spline([(0,38),(14,40),(26,48),(36,54),(46,48),(58,40),(72,38)]); k.fill(np.concatenate([q,[(72,22),(0,22)]]),K); k.line(q,1.8,HI,.7); emblem(k,36,38,8.5,p); [scroll(k,36+d*12,34,.62,d,HI,.7,1.6) for d in(-1,1)]
        return f,Z*3,60
    if kind=='spike':
        def f(k):
            for i in range(3):
                x=4+i*8+k.r.uniform(-1.5,1.5); h=k.r.uniform(17,30); d=k.r.uniform(-4,4); c=mix(AIR,HAZE,.25)
                if reg in('factory','rail'): k.fill([(x-3.4,40),(x+d*.2,40-h),(x+3.4,40)],c); k.outline([(x-3.4,40),(x+d*.2,40-h),(x+3.4,40)],1.6,K); k.line([(x-2,39),(x+d*.2,41-h)],1.4,HI,.95,.9,0)
                else: q=spline([(x-4,40),(x-1.8+d*.3,40-h*.5),(x+d,40-h),(x+1.8+d*.4,40-h*.45),(x+4,40)],n=6); k.fill(q,c); k.outline(q,1.6,K); k.line(q[:13],1.4,HI,.95,.8,0); reg in('village','lantern','water') and leaf(k,x+d*.4,40-h*.4,-.5 if d<0 else np.pi+.5,6,K,HI)
            k.fill(ell(12,41,13,4),K)
        return f,Z,44
    if kind=='slick':
        def f(k):
            q=[(4,0),(28,0),(28,72),(4,72)]; k.fill(q,'',1,sh=k.grad((4,0),(29,0),[(K,1),(mix(AIR,HAZE,.5),1),(mix(HAZE,HI,.55),1)],[0,.6,1])); k.line([(27,0),(27,72)],2.6,'ffffff',.85,1,1,0)
            for y in(12,48): k.line(spline([(10,y),(20,y+5),(26,y-3)]),1.4,HI,.5,.3,.3)
            for y in(0,36): k.line([(6,y),(28,y)],2,K,1,1,1)
        return f,44,72
    if kind=='break':
        def f(k):
            for j in range(3):
                x=-10*(j%2)
                while x<72:
                    w=k.r.uniform(20,32); q=spline([(max(x,0)+1,j*24+3),(max(x,0)+4,j*24+1),(min(x+w,72)-4,j*24+1),(min(x+w,72)-1,j*24+4),(min(x+w,72)-2,j*24+22),(max(x,0)+2,j*24+22)],True,5); body(k,q,j*24,j*24+24,mix(AIR,HAZE,.8),mix(AIR,HAZE,.3)); k.line(spline([(max(x,0)+4,j*24+2),(min(x+w,72)-5,j*24+2)]),1.8,HI,.7); x+=w
            for q in([(10,0),(22,16),(16,30),(34,44),(28,60),(38,72)],[(22,16),(40,22),(58,14),(72,20)],[(34,44),(54,48),(66,62)]): k.line(q,4.2,K,1,1,.5); k.line(np.array(q)+[1.2,.8],1.3,AMB,.9,.8,.1)
        return f,72,72
    if kind=='crumb':
        def f(k): stone(k,reg,0,8,Z,11); [k.line([(a,8),(a+2,13),(a-2,19)],1.8,K,1) for a in(7,17)]; [k.fill(ell(a,24+k.r.uniform(0,5),1.6,1.3,8),K) for a in(5,12,20)]
        return f,Z,36
LIST=[('floor',n,4) for n in(1,2,3)]+[('ceil',n,4) for n in(1,2,3)]+[('wall',n,4) for n in(1,2,3)]+[('oneL',1,1),('oneM',1,4),('oneC',3,1),('spike',1,4),('slick',3,1),('break',3,2),('crumb',1,2)]
def layout():
    o={}; x=y=4; rh=0
    for kd,n,c in LIST:
        for v in range(c):
            _,w,h=piece('lantern',kd,n,v)
            if x+w+8>AW: x=4; y+=rh+10; rh=0
            o.setdefault(f'{kd}{n}',[]).append([x,y,w,h]); x+=w+10; rh=max(rh,h)
    assert y+rh<AH,(y+rh); return o
def deep(k,reg):
    W=512; c=mix(HAZE,HI,.25); r=k.r; p=dict(f=mix(K,AIR,.5),f2=mix(AIR,HAZE,.3),l=c,a=.8)
    if reg in('village','lantern','altar'):
        y=0; j=0
        while y<W-1:
            h=32; x=(j%2)*20
            while x<W+(j%2)*20-4:
                w=min(r.uniform(28,62),W+(j%2)*20-x); w=w if W+(j%2)*20-x-w>18 else W+(j%2)*20-x; cr=3 if reg=='altar' else 9
                if r.rand()<.80:
                    q=spline([(x+2,y+cr),(x+cr,y+3),(x+w-cr,y+3+r.uniform(-1,1)),(x+w-2,y+cr),(x+w-3,y+h-cr),(x+w-cr,y+h-3),(x+cr,y+h-3),(x+3,y+h-cr)],True,5); k.outline(q,1.9,c,r.uniform(.3,.9)); r.rand()<.4 and hatch(k,[(x+cr,y+5),(x+w-cr,y+5)],8,5,c,.5,1); reg=='altar' and r.rand()<.2 and emblem(k,x+w/2,y+h/2,7,p)
                x+=w
            y+=h; j+=1
        reg=='village' and [root_(k,r.uniform(0,W),r.uniform(0,W),130,np.pi/2,7,dict(f=c,l=c,a=.5),1,mix(AIR,HAZE,.4)) for _ in range(5)]
    elif reg=='factory':
        for x in range(0,W,128):
            for y in range(0,W,128):
                k.outline([(x+3,y+3),(x+125,y+3),(x+125,y+125),(x+3,y+125)],1.9,c,.7); [k.fill(ell(x+a,y+b,2,2,8),c,.8) for a in range(12,128,26) for b in(10,118)]; q=r.randint(5)
                if q==0: gear(k,x+64,y+64,44,p,sp=5)
                elif q==1: k.line([(x+10,y+118),(x+118,y+10)],2,c,.6,1,1); k.line([(x+10,y+10),(x+118,y+118)],2,c,.6,1,1)
                elif q==2: gauge_(k,x+64,y+64,24,p,r.rand())
                elif q==3: [k.line([(x+24,y+v),(x+104,y+v)],3,c,.5,1,1) for v in range(36,100,12)]
    elif reg=='rail':
        for y in range(0,W,64):
            t=np.linspace(0,1,40); a=[6*np.sin(2*np.pi*t*n+r.rand()*6) for n in(1,2,3)]; q=np.stack([t*W,y+32+sum(a)],1); k.line(q,2,c,.7,1,1); k.line(q+[0,9],1.2,c,.4,1,1); hatch(k,q,16,18,c,.6,1,.7)
        for _ in range(26): x,y=r.uniform(0,W),r.uniform(0,W); s=r.uniform(6,16); k.outline([(x+s*np.cos(a)*1.3,y+s*np.sin(a)*.8) for a in np.linspace(0,6.28,7,endpoint=False)+r.rand()],1.6,c,.6)
    elif reg=='water':
        for _ in range(30): x,y=r.uniform(0,W),r.uniform(0,W); [k.line(ell(x,y,s,s*.62,30,r.uniform(0,3),r.uniform(4,6)),1.7,c,.7-.012*s) for s in range(int(r.uniform(8,14)),int(r.uniform(20,46)),8)]
        for _ in range(18): x,y=r.uniform(0,W),r.uniform(0,W); k.line(spiral(x,y,r.uniform(6,14),2.1,r.rand()*6,r.choice([-1,1])),1.7,c,.8,.9,.3)
    elif reg=='observatory':
        for x in range(0,W,64):
            for y in range(0,W,64): 
                (x+y)//64%2 or (k.outline([(x+32,y+4),(x+60,y+32),(x+32,y+60),(x+4,y+32)],1.7,c,.7),rosette(k,x+32,y+32,11,c,.7) if r.rand()<.5 else emblem(k,x+32,y+32,8,p)); (x+y)//64%2 and [k.fill(ell(x+32+r.uniform(-24,24),y+32+r.uniform(-24,24),1.6,1.6,8),AMB,.8) for _ in range(3)]
    else:
        for _ in range(8): root_(k,r.uniform(0,W),r.uniform(0,W),260,r.rand()*6,9,dict(f=c,l=c,a=.6),0,mix(AIR,HAZE,.7),HI)
def one(reg):
    use(reg); L=layout(); k=Ink(AW,AH,[*PAL].index(reg)*7+1,SC); 
    for kd,n,c in LIST:
        for v in range(c):
            fn,w,h=piece(reg,kd,n,v); x,y,_,_=L[f'{kd}{n}'][v]; k.c.save(); k.c.translate(x,y); fn(k); k.c.restore()
    put(k.img(),f'{G}/art/tiles/{reg}.webp',92); put(tile(512,512,lambda q:deep(q,reg),5,1.),f'{G}/art/tiles/{reg}_deep.webp',84); return reg
if __name__=='__main__':
    from multiprocessing import Pool
    json.dump(dict(scale=SC,parts=layout()),open(f'{G}/data/tiles.json','w'))
    with Pool(4) as p: print(p.map(one,[*PAL],chunksize=1))
