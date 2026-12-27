"""지역 색조와 공통 그림 부품. 색은 use(지역)으로 정하고, 그림은 섬세한 판(style_fine)의 규칙을 따른다."""
import os,json,sys
import style_fine as F, style_ref as R
from style_fine import *
from style_ref import pal,hatch,curl,emblem,fog,rope,tuft
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=ROOT+'/game'; KP=skia.BlendMode.kPlus
#        그늘    안개    선      뒤쪽 빛  등불
PAL=dict(village=('171830','666c9c','cfd0ee','e09a84','ffb070'),lantern=('0c1534','4562a6','a9c0f5','8fb0f4','ffb65c'),factory=('1c0f0a','8c5236','f2bd94','ff9c50','ff8a3a'),
 rail=('0d181c','587c84','c2dcdc','cfe6e2','ffd27a'),water=('04201f','2b7a74','a2ecd8','86ecd0','9affd8'),observatory=('140e2a','5c4a98','d0c2f6','f0dca8','ffdf90'),
 altar=('12110e','70695b','ddd4c0','efe4c8','ffd9a0'),moon=('20040a','982032','ff9c92','ff5a50','ff6a5a'))
def use(reg):
    a,h,l,g,m=PAL[reg]
    for M in(R,F,globals(),sys.modules['__main__'].__dict__): 
        d=M if isinstance(M,dict) else M.__dict__; d.update(AIR=a,HAZE=h,HI=l,AMB=m,GLOW=g)
def tile(W,H,fn,seed=0,scale=1.,blur=0,wy=True):
    """가로세로로 끊김 없이 이어지는 그림"""
    k=Ink(8,8,seed); k.w,k.h=W,H; rec=skia.PictureRecorder(); k.c=rec.beginRecording(skia.Rect.MakeLTRB(-W,-H,2*W,2*H)); fn(k); pic=rec.finishRecordingAsPicture(); q=int(48*scale)
    sf=skia.Surface.MakeRasterN32Premul(int(W*scale)+2*q,int(H*scale)+2*q); c=sf.getCanvas(); c.translate(q,q); c.scale(scale,scale)
    for dy in((-H,0,H) if wy else(0,)):
        for dx in(-W,0,W): c.save(); c.translate(dx,dy); c.drawPicture(pic); c.restore()
    im=sf.makeImageSnapshot(); o=skia.Surface.MakeRasterN32Premul(int(W*scale),int(H*scale)); pt=skia.Paint()
    if blur: pt.setImageFilter(skia.ImageFilters.Blur(blur*scale,blur*scale))
    o.getCanvas().drawImage(im,-q,-q,skia.SamplingOptions(),pt); return o.makeImageSnapshot()
def put(im,f,q=90): os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(bytes(im.encodeToData(skia.kWEBP,q)))
# ---- 부품
def rail_(p): return p
def poly(k,pts,p,w=2.2,t0=.4,t1=.4,f=None,a=1): k.fill(pts,f or p['f'],a); k.outline(pts,w,p['l'],p['a']*.8)
def tree(k,x,y,h,p,d=1,dep=0,an=-np.pi/2,w=None):
    """잎 없는 비틀린 나무"""
    w=w or h*.10; r=k.r; e=(x+np.cos(an)*h*.42,y+np.sin(an)*h*.42); m=((x+e[0])/2+r.uniform(-.06,.06)*h,(y+e[1])/2); q=spline([(x,y),m,e],n=8); k.line(q,max(w,1.6),p['f'],1,1,.72)
    if dep<2: k.line(q+np.array([-w*.28,0]),1.4,p['l'],p['a']*.7,.6,.2); dep==0 and hatch(k,q,w*.7,9,p['l'],p['a']*.5,1,.7)
    if dep>=4 or h<16: return
    if dep>=2 and r.rand()<.3: curl(k,e[0],e[1],h*.12,np.pi if r.rand()<.5 else 0,r.choice([-1,1]),max(w*.5,1.6),p['f'],1)
    for s in(-1,1) if r.rand()<.8 else(r.choice([-1,1]),): tree(k,e[0],e[1],h*r.uniform(.60,.78),p,d,dep+1,an+s*r.uniform(.25,.75),w*.64)
def hill(k,W,y,amp,p,seed,h=700,ln=True):
    r=np.random.RandomState(seed); t=np.linspace(0,1,120); v=sum(amp/(i+1)*np.sin(2*np.pi*(i+1)*t+r.rand()*6) for i in range(4)); q=np.stack([t*W,y+v],1); k.fill(np.concatenate([q,[(W,y+h),(0,y+h)]]),'',1,sh=k.grad((0,y-amp),(0,y+h),[(p['f'],1),(p['f2'],1),(p['f2'],0)],[0,.45,1]))
    if ln:
        k.line(q,2.4,p['l'],p['a'],1,1); hatch(k,q,amp*.5+10,22,p['l'],p['a']*.45,1,.6)
        for j in(1,2,3): k.line(q+np.array([0,j*22]),1.4,p['l'],p['a']*.22/j,1,1)
    return lambda x: float(np.interp(x%W,q[:,0],q[:,1]))
def gear(k,x,y,r,p,n=None,sp=6,hole=.18):
    n=n or int(r/6)+8; a=[]
    for i in range(n):
        t=2*np.pi*i/n; s=np.pi/n
        for o,rr in((-.62,.88),(-.36,1),(.36,1),(.62,.88)): a.append((x+rr*r*np.cos(t+o*s),y+rr*r*np.sin(t+o*s)))
    P=k.P(a)
    for i in range(sp):
        t=2*np.pi*i/sp; g=2*np.pi/sp*.36; q=[(x+rr*r*np.cos(t+s),y+rr*r*np.sin(t+s)) for rr,s in((.34,-g*.7),(.70,-g),(.72,0),(.70,g),(.34,g*.7))]; P=skia.Op(P,k.P(spline(q,True,6)),skia.PathOp.kDifference_PathOp)
    k.c.drawPath(P,k.paint(p['f'])); k.outline(a,2.2,p['l'],p['a'],.1)
    for i in range(sp):
        t=2*np.pi*i/sp; g=2*np.pi/sp*.36; q=[(x+rr*r*np.cos(t+s),y+rr*r*np.sin(t+s)) for rr,s in((.34,-g*.7),(.70,-g),(.72,0),(.70,g),(.34,g*.7))]; k.outline(spline(q,True,6),1.6,p['l'],p['a']*.7)
    for q in(.80,.26): k.outline(ell(x,y,r*q,r*q),1.5,p['l'],p['a']*.7)
    k.fill(ell(x,y,r*hole*.6,r*hole*.6),mix(p['f'],K,.6)); k.outline(ell(x,y,r*hole*.6,r*hole*.6),2,p['l'],p['a'])
    for i in range(sp): t=2*np.pi*(i+.5)/sp; k.fill(ell(x+.52*r*np.cos(t),y+.52*r*np.sin(t),2.2,2.2,10),p['l'],p['a']*.8)
def pipe(k,pts,w,p,fl=110):
    """꺾인 관과 이음매"""
    q=np.asarray(pts,float); k.line(q,w+3,mix(p['f'],K,.5),1,1,1,0); k.line(q,w,p['f'],1,1,1,0)
    for i in range(len(q)-1):
        a,b=q[i],q[i+1]; L=np.hypot(*(b-a)); d=(b-a)/(L+1e-6); n=np.array([-d[1],d[0]]); n=n if (n[0]+n[1])<0 else -n
        k.line([a+n*w*.30,b+n*w*.30],2.4,p['l'],p['a']*.8,.8,.8); k.line([a+n*w*.12,b+n*w*.12],1.2,p['l'],p['a']*.35,.8,.8); k.line([a-n*w*.46,b-n*w*.46],1.4,p['l'],p['a']*.35,1,1)
        for s in np.arange(fl*.5,L,fl): 
            c=a+d*s; k.line([c-n*w*.66,c+n*w*.66],9,p['f'],1,1,1,0)
            for o in(-4.6,4.6): k.line([c+d*o-n*w*.66,c+d*o+n*w*.66],1.5,p['l'],p['a'],.8,.8)
            for v in(-.42,0,.42): k.fill(ell(*(c+n*w*v),1.5,1.5,8),p['l'],p['a'])
def gauge_(k,x,y,r,p,v=.4,on=False):
    k.fill(ell(x,y,r,r),mix(p['f'],K,.4)); on and k.glow(x,y,r*3,AMB,.25); k.fill(ell(x,y,r*.8,r*.8),mix(p['f2'],AMB,.35 if on else .06)); k.outline(ell(x,y,r,r),r*.12,p['l'],p['a'])
    for t in np.linspace(np.pi*.8,np.pi*2.2,9): k.line([(x+r*.62*np.cos(t),y+r*.62*np.sin(t)),(x+r*.76*np.cos(t),y+r*.76*np.sin(t))],1.5,K if on else p['l'],.9 if on else p['a'],1,1,0)
    t=np.pi*(.8+1.4*v); k.line([(x-r*.15*np.cos(t),y-r*.15*np.sin(t)),(x+r*.6*np.cos(t),y+r*.6*np.sin(t))],2.6,K if on else p['l'],1,1,0,0); k.fill(ell(x,y,r*.1,r*.1),K if on else p['l'])
def truss(k,x0,x1,y,h,p,n=None):
    """철골 보"""
    n=n or max(2,int((x1-x0)/h/1.0)); s=(x1-x0)/n
    for i in range(n):
        a=x0+i*s; k.line([(a,y),(a+s,y+h)],h*.12,p['f'],1,1,1,0); k.line([(a+s,y),(a,y+h)],h*.12,p['f'],1,1,1,0); k.line([(a,y),(a+s,y+h)],1.4,p['l'],p['a']*.6,1,1); k.line([(a+s,y),(a,y+h)],1.4,p['l'],p['a']*.4,1,1); k.line([(a,y),(a,y+h)],h*.10,p['f'],1,1,1,0)
    for v in(0,h): k.line([(x0,y+v),(x1,y+v)],h*.2,p['f'],1,1,1,0); k.line([(x0,y+v-h*.08),(x1,y+v-h*.08)],2.2,p['l'],p['a'],1,1); k.line([(x0,y+v+h*.08),(x1,y+v+h*.08)],1.3,p['l'],p['a']*.4,1,1)
    for i in range(n*3): k.fill(ell(x0+(i+.5)*s/3,y,1.7,1.7,8),p['l'],p['a']); k.fill(ell(x0+(i+.5)*s/3,y+h,1.7,1.7,8),p['l'],p['a'])
def gothic(k,x,b,w,h,p,lit=0,c=None):
    """뾰족 아치 창"""
    a=spline([(x-w/2,b-h*.55),(x-w*.42,b-h*.78),(x-w*.2,b-h*.93),(x,b-h)],n=8); c2=np.stack([2*x-a[:,0],a[:,1]],1)[::-1]; q=np.concatenate([[(x-w/2,b)],a,c2,[(x+w/2,b)]])
    k.fill(q,'',1,sh=k.grad((0,b-h),(0,b),[(c or mix(p['f2'],GLOW,.12+.3*lit),1),(mix(p['f2'],GLOW,.45*lit),1)])); k.outline(q,3.4,p['f']); k.outline(q,1.8,p['l'],p['a'])
    o=(q-np.array([x,b-h*.4]))*np.array([1.18,1.07])+np.array([x,b-h*.4]); k.line(o[1:-1],1.6,p['l'],p['a']*.7,.6,.6)
    for u in(-.17,.17): k.line([(x+u*w,b),(x+u*w,b-h*.72)],2.6,p['f'],1,1,1); k.line([(x+u*w-1,b),(x+u*w-1,b-h*.72)],1.1,p['l'],p['a']*.7,1,1)
    for v in(.22,.44): k.line([(x-w/2,b-h*v),(x+w/2,b-h*v)],2.2,p['f'],1,1,1)
    for u in(-.33,0,.33): k.line(ell(x+u*w,b-h*.70,w*.165,w*.22,14,np.pi,2*np.pi),1.6,p['l'],p['a']*.8,.6,.6)
    k.outline(ell(x,b-h*.82,w*.13,w*.13),1.8,p['l'],p['a']); k.line([(x-w*.62,b+2),(x+w*.62,b+2)],4,p['f'],1,1,1); k.line([(x-w*.62,b),(x+w*.62,b)],1.8,p['l'],p['a'])
def column(k,x,y0,y1,w,p,kind=0):
    k.fill([(x-w/2,y0),(x+w/2,y0),(x+w/2,y1),(x-w/2,y1)],'',1,sh=k.grad((x-w/2,0),(x+w/2,0),[(mix(p['f2'],p['f'],.3),1),(p['f'],1),(mix(p['f'],K,.4),1)]))
    for u in np.linspace(-.36,.36,5): k.line([(x+u*w,y0+w*.5),(x+u*w,y1-w*.5)],1.5,p['l'],p['a']*(.65-.5*abs(u)),.7,.7)
    for u in(-.5,.5): k.line([(x+u*w,y0),(x+u*w,y1)],2.,p['l'],p['a']*(.9 if u<0 else .4),.7,.7)
    for y,s in((y0,1),(y1,-1)):
        q=spline([(x-w*.5,y+s*w*.5),(x-w*.62,y+s*w*.26),(x-w*.86,y+s*w*.12),(x-w*.86,y)]); q2=np.stack([2*x-q[:,0],q[:,1]],1)[::-1]; k.fill(np.concatenate([q,q2]),p['f']); k.line(q,1.8,p['l'],p['a'],.5,.5); k.line(q2,1.4,p['l'],p['a']*.5,.5,.5)
        for d in(-1,1): curl(k,x+d*w*.84,y+s*w*.2,w*.15,0 if d>0 else np.pi,-d*s,1.8,p['l'],p['a']*.9)
        for u in(-.3,0,.3): leaf(k,x+u*w,y+s*w*.55,-s*np.pi/2+u*.9,w*.34,p['f2'],p['l'],1,p['a'])
        k.line([(x-w*.9,y),(x+w*.9,y)],3,p['l'],p['a'],.5,.5)
    for i in range(int(abs(y1-y0)/90)):
        v=k.r.uniform(y0+w,y1-w); k.line(spline([(x+k.r.uniform(-.4,.4)*w,v),(x+k.r.uniform(-.3,.3)*w,v+10),(x+k.r.uniform(-.4,.4)*w,v+24)]),1.3,p['l'],p['a']*.5)
def chain_(k,x,y0,y1,p,s=1.):
    n=int((y1-y0)/(9.5*s))
    for i in range(n): yy=y0+i*9.5*s; k.outline(ell(x,yy+4*s,2.9*s if i%2 else 1.1*s,5.4*s,14),2*s,p['f'],1,0); i%2 and k.line([(x-2.6*s,yy+1),(x-2.6*s,yy+7*s)],1,p['l'],p['a']*.8)
def bell_(k,x,y,s,p):
    q=spline([(x-4*s,y),(x-14*s,y+6*s),(x-18*s,y+26*s),(x-22*s,y+42*s),(x-32*s,y+54*s)]); q=np.concatenate([q,np.stack([2*x-q[:,0],q[:,1]],1)[::-1]]); k.fill(ell(x,y+56*s,7*s,7*s),p['f']); k.fill(q,'',1,sh=k.grad((x-30*s,0),(x+30*s,0),[(p['f2'],1),(p['f'],1)])); k.outline(q,2.2,p['l'],p['a'])
    for v,w in((12,16),(40,21),(46,25)): k.line(spline([(x-w*s,y+v*s),(x,y+(v+4)*s),(x+w*s,y+v*s)]),1.6,p['l'],p['a']*.7,.4,.4)
    emblem(k,x,y+27*s,6.5*s,p); k.outline(ell(x,y-5*s,4*s,5*s),2,p['l'],p['a'])
def rock(k,pts,p,n=8,c=None):
    """바위: 채움 + 결 + 가장자리 빛"""
    q=spline(pts,True,8); k.fill(q,c or p['f']); mottle(k,q,[p['l'],K],p['a']*.10,14,(10,44)); k.outline(q,2.2,p['l'],p['a']*.7); m=q.mean(0)
    for _ in range(n): i=k.r.randint(len(q)); a=q[i]; t=k.r.uniform(.15,.4); b=a+(m-a)*t; k.line(spline([a,(a+b)/2+k.r.uniform(-6,6,2),b]),1.5,p['l'],p['a']*k.r.uniform(.25,.7),.8,0)
def stalac(k,x,y,w,h,p,s=1):
    """종유석(s=1 아래로, -1 위로)"""
    q=[(x-w/2,y-4*s),(x-w*.30,y+s*h*.22),(x-w*.16,y+s*h*.55),(x-w*.04,y+s*h),(x+w*.05,y+s*h*.97),(x+w*.14,y+s*h*.6),(x+w*.32,y+s*h*.2),(x+w/2,y-4*s)]; e=spline(q,n=7); k.fill(e,'',1,sh=k.grad((0,y),(0,y+s*h),[(p['f'],1),(mix(p['f'],p['f2'],.6),1)])); k.line(e,2,p['l'],p['a']*.8,.4,.4)
    for i in range(1,int(h/22)): v=i*22/h; ww=w*.5*(1-v)**1.3; k.line(spline([(x-ww,y+s*h*v),(x,y+s*(h*v+5)),(x+ww,y+s*h*v)]),1.3,p['l'],p['a']*.45,.2,.2)
def weed(k,x,y,h,p,n=4):
    """물풀"""
    for i in range(n):
        d=k.r.uniform(-1,1); hh=h*k.r.uniform(.5,1); ph=k.r.rand()*6; q=spline([(x+d*14+np.sin(ph+j*1.1)*j*h*.018,y-hh*j/6) for j in range(7)],n=6); w=h*.018+2; k.line(q,w*2,p['f'],1,1,0); k.line(q,1.2,p['l'],p['a']*.7,.8,0)
        for j in range(6,len(q)-3,4): t=q[j+1]-q[j]; an=np.arctan2(t[1],t[0]); leaf(k,q[j][0],q[j][1],an+k.r.choice([-.6,.6]),h*.055+5,p['f'],p['l'] if k.r.rand()<.6 else None,1,p['a']*.7)
def statue_(k,x,b,s,p,kind=0):
    """머리를 숙인 채 두 손을 모은 거대한 석상"""
    X=lambda *q:[(x+u*s,b-v*s) for u,v in q]
    body=spline(X((-46,0),(-44,60),(-38,120),(-44,170),(-30,196),(-12,204),(12,204),(30,196),(44,170),(38,120),(44,60),(46,0)),n=8); k.fill(body,'',1,sh=k.grad((x-46*s,0),(x+46*s,0),[(mix(p['f2'],p['f'],.2),1),(p['f'],1)])); k.outline(body,2.4,p['l'],p['a'])
    for u,e in((-26,-34),(-14,-18),(-4,-5),(8,10),(18,24),(30,37)): k.line(spline(X((u*.8,150),(u,80),(e,4))),1.6,p['l'],p['a']*.6,.2,.8)
    hd=spline(X((-24,196),(-28,226),(-16,254),(6,262),(26,246),(28,220),(20,196)),True); k.fill(hd,p['f']); k.outline(hd,2.2,p['l'],p['a']); fc=spline(X((-13,200),(-16,222),(-4,240),(12,234),(16,214),(8,198)),True); k.fill(fc,mix(p['f'],K,.55)); k.outline(fc,1.5,p['l'],p['a']*.7)
    if kind%2: 
        for t in np.linspace(np.pi*1.05,np.pi*1.95,13): k.line(X((2+44*np.cos(t),236-44*np.sin(t)),(2+(58 if int(t*50)%2 else 52)*np.cos(t),236-(58 if int(t*50)%2 else 52)*np.sin(t))),2,p['l'],p['a'],1,0,0)
        k.line(ell(x+2*s,b-236*s,41*s,41*s,40,np.pi*1.0,np.pi*2.0),2.4,p['l'],p['a'])
    for d in(-1,1): q=spline(X((d*40,172),(d*44,130),(d*22,112),(0,128)),n=8); k.line(q,17*s,p['f'],1,1,.6,0); k.line(q+np.array([0,-6*s]),1.8,p['l'],p['a']*.9,.4,.4)
    hh=spline(X((-9,120),(-5,146),(0,154),(5,146),(9,120)),True); k.fill(hh,p['f2']); k.outline(hh,1.8,p['l'],p['a'])
    for v in(0,10,24): k.line(X((-52,v),(52,v)),2,p['l'],p['a']*.8,.6,.6)
def ring(k,x,y,r,p,tilt=.35,an=0.,w=4):
    k.c.save(); k.c.translate(x,y); k.c.rotate(np.degrees(an)); q=ell(0,0,r,r*tilt,80); k.outline(q,w+2.4,p['f']); k.outline(q+np.array([0,-w*.4]),1.6,p['l'],p['a'])
    for t in np.linspace(0,2*np.pi,48,endpoint=False): a=np.array([r*np.cos(t),r*tilt*np.sin(t)]); k.line([a*.97,a*1.03],1.2,p['l'],p['a']*.7,1,1,0)
    k.c.restore()
def armillary(k,x,y,r,p,lit=0):
    if lit: k.glow(x,y,r*1.4,GLOW,.25*lit)
    for t,a in((.32,.4),(.55,-.7),(.18,1.2)): ring(k,x,y,r*.94,p,t,a,r*.035+1)
    k.outline(ell(x,y,r,r,80),r*.05+2.4,p['f']); k.outline(ell(x,y,r*1.01,r*1.01,80),1.8,p['l'],p['a']); emblem(k,x,y,r*.18,p); 
    for t,q in((.6,.55),(2.4,.75),(4.2,.62)): k.fill(ell(x+r*q*np.cos(t),y+r*q*np.sin(t)*.6,r*.05+1.5,r*.05+1.5),p['l'],p['a'])
def books(k,x0,x1,y,h,p,cs=None):
    x=x0
    while x<x1-3:
        w=min(k.r.uniform(4,10),x1-x); hh=h*k.r.uniform(.66,.97); t=k.r.uniform(-1.5,1.5) if k.r.rand()<.1 else 0; q=[(x+.5,y),(x+w-.5,y),(x+w-.5+t*3,y-hh),(x+.5+t*3,y-hh)]; k.fill(q,mix(p['f2'],p['f'],k.r.uniform(.1,.9)) if not cs else mix(k.r.choice(cs),p['f'],.45)); k.line([q[0],q[3]],1.2,p['l'],p['a']*.6,1,1); k.line([(x+1,y-hh*.8),(x+w-1,y-hh*.8)],1.1,p['l'],p['a']*.5,1,1); x+=w if k.r.rand()<.93 else w+k.r.uniform(4,18)
def shelf(k,x,b,w,h,p,rows=5,cs=None):
    k.fill([(x-w/2,b),(x+w/2,b),(x+w/2,b-h),(x-w/2,b-h)],p['f'])
    for i in range(rows): y=b-6-i*(h-14)/rows; books(k,x-w/2+6,x+w/2-6,y-3,(h-14)/rows*.82,p,cs); k.line([(x-w/2,y),(x+w/2,y)],4.5,mix(p['f'],K,.3),1,1,1,0); k.line([(x-w/2,y-2),(x+w/2,y-2)],1.5,p['l'],p['a']*.7,1,1)
    for d in(-1,1): k.line([(x+d*w/2,b),(x+d*w/2,b-h)],5,p['f'],1,1,1,0); k.line([(x+d*w/2,b),(x+d*w/2,b-h)],1.8,p['l'],p['a'],.8,.8)
    t=spline([(x-w*.55,b-h),(x-w*.3,b-h-w*.07),(x,b-h-w*.16),(x+w*.3,b-h-w*.07),(x+w*.55,b-h)]); k.fill(t,p['f']); k.line(t,2,p['l'],p['a']); emblem(k,x,b-h-w*.05,w*.05,p); [scroll(k,x+d*w*.1,b-h-3,w/170,d,p['l'],p['a']*.8,1.6) for d in(-1,1)]
def shard(k,x,y,s,p,an=0,n=5,c=None):
    """떠 있는 달 조각"""
    r=k.r; q=[(x+s*np.cos(t+an)*r.uniform(.55,1.1),y+s*1.5*np.sin(t+an)*r.uniform(.6,1.1)) for t in np.linspace(0,2*np.pi,n+3,endpoint=False)]; m=np.mean(q,0)+r.uniform(-.15,.15,2)*s; k.fill(q,c or p['f'])
    for i in range(len(q)): a,b=q[i],q[(i+1)%len(q)]; k.fill([a,b,tuple(m)],p['l'],p['a']*.16*max(0,-np.cos(np.arctan2((a[1]+b[1])/2-m[1],(a[0]+b[0])/2-m[0])-.8))); k.line([a,m],1.2,p['l'],p['a']*.45,1,.2)
    k.outline(q,2,p['l'],p['a'])
def root_(k,x,y,L,an,w,p,dep=0,c=None,lc=None):
    """붉은 달의 뿌리: 갈라지는 핏줄"""
    r=k.r; pts=[(x,y)]; a=an
    for i in range(5): a+=r.uniform(-.45,.45); pts.append((pts[-1][0]+np.cos(a)*L/5,pts[-1][1]+np.sin(a)*L/5))
    q=spline(pts,n=6); k.line(q,w,c or p['f'],1,1,.15,.2); k.line(q+np.array([-w*.2,-w*.2]),max(1.1,w*.12),lc or p['l'],p['a']*.9,.7,0)
    if dep<3:
        for i in(8,15,22): 
            if i<len(q) and r.rand()<.85: root_(k,*q[i],L*r.uniform(.35,.6),a+r.choice([-1,1])*r.uniform(.5,1.1),w*.5,p,dep+1,c,lc)
