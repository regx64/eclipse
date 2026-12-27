"""섬세한 판: style_ref 의 장면을 더 가는 선, 붓결, 덩굴·창살·부조, 빛줄기, 더 많은 층으로 다시 그린다."""
import sys
import style_ref as R
from ink import *
from style_ref import K,HI,AMB,HOT,OL,EX,LW,FY,S,ell,hatch,curl,emblem
import style_ref
R.HAZE='4562a6'; R.AIR='0c1534'; HAZE=R.HAZE; AIR=R.AIR
_line=Ink.line
def line(s,pts,w,c,a=1.,t0=.0,t1=.0,wob=.12,blur=0,mode=None):
    k=getattr(s,'thin',1.)
    if w<=3.6: w=w*k
    _line(s,pts,w,c,a,t0,t1,wob,blur,mode)
Ink.line=line; _init=Ink.__init__
def init(s,*a,**k): _init(s,*a,**k); s.thin=.60
Ink.__init__=init
SO=skia.BlendMode.kSrcOver
def mottle(k,pts,cs,a=.12,n=30,r=(10,40),box=None):
    """붓으로 얹은 얼룩"""
    q=np.asarray(pts,float); x0,y0=q.min(0) if box is None else box[:2]; x1,y1=q.max(0) if box is None else box[2:]; k.clip(pts)
    for i in range(n): k.glow(k.r.uniform(x0,x1),k.r.uniform(y0,y1),k.r.uniform(*r),cs[i%len(cs)],a*k.r.uniform(.4,1),SO,k.r.uniform(.5,1.8))
    k.rest()
def leaf(k,x,y,an,l,c,lc=None,a=1.,la=.5):
    d=np.array([np.cos(an),np.sin(an)]); n=np.array([-d[1],d[0]]); o=np.array([x,y]); k.fill(spline([o,o+d*l*.35+n*l*.24,o+d*l*.75+n*l*.14,o+d*l,o+d*l*.7-n*l*.16,o+d*l*.3-n*l*.22],True,5),c,a)
    if lc: k.line([o+d*l*.08,o+d*l*.5+n*l*.03,o+d*l*.92],1.1,lc,la,.7,0,0)
def vine(k,x,y,L,c,lc,s=1.,la=.45,sway=1):
    n=max(4,int(L/16)); ph=k.r.rand()*6; q=spline([(x+sway*5*np.sin(ph+i*.9)*(i/n+.2),y+L*i/n) for i in range(n+1)]); k.line(q,2.6*s,c,1,1,.2); 
    i=6
    while i<len(q)-2: 
        d=1 if k.r.rand()<.5 else -1; leaf(k,q[i][0],q[i][1],np.pi/2-d*k.r.uniform(.5,1.1),k.r.uniform(5,10)*s*(1.15-.5*i/len(q)),c,lc if k.r.rand()<.75 else None,1,la); i+=k.r.randint(3,7)
    leaf(k,q[-1][0],q[-1][1],np.pi/2,8*s,c,lc,1,la)
def fern(k,x,y,h,d,c,lc=None,la=.4,w=2.6):
    q=spline([(x,y),(x+d*h*.10,y-h*.45),(x+d*h*.38,y-h*.86),(x+d*h*.72,y-h*.88)],n=14); k.line(q,w*1.6,c,1,1,.1)
    for i in range(5,len(q)-1,2):
        t=q[i]-q[i-1]; an=np.arctan2(t[1],t[0]); l=h*.24*np.sin(np.pi*min(1,(i/len(q))*.85+.12))
        for sd in(-1,1): leaf(k,q[i][0],q[i][1],an+sd*1.0,l,c,lc,1,la)
def scroll(k,x,y,s,d,c,a=.8,w=2.):
    """덩굴 부조: S자 줄기에서 소용돌이와 잎눈이 갈라진다"""
    q=spline([(x,y),(x+d*14*s,y-7*s),(x+d*30*s,y+4*s),(x+d*46*s,y-2*s)],n=10); k.line(q,w,c,a,.9,.3)
    for u,sd,r in((.28,-1,6.5),(.62,1,6),(.98,-1,5)):
        p=q[int(u*(len(q)-1))]; k.line(spiral(p[0],p[1],r*s,1.35,np.pi/2*sd,sd*d),w*.85,c,a*.95,.8,.2)
        leaf(k,p[0],p[1],(0 if d>0 else np.pi)+sd*d*.6,7*s,c,None,a*.55)
def rosette(k,x,y,r,c,a=.7):
    for t in np.linspace(0,2*np.pi,8,endpoint=False): leaf(k,x+r*.25*np.cos(t),y+r*.25*np.sin(t),t,r*.75,c,None,a*.5); k.line([(x+r*.3*np.cos(t),y+r*.3*np.sin(t)),(x+r*np.cos(t),y+r*np.sin(t))],1,c,a,.6,0,0)
    k.outline(ell(x,y,r*1.08,r*1.08),1.4,c,a); k.fill(ell(x,y,r*.2,r*.2),c,a)
def bricks(k,x,y,w,h,p,n=16,s=1.):
    for _ in range(n): 
        i=k.r.randint(max(1,int(h/(8*s)))); u=x+k.r.uniform(-w/2,w/2-14*s); v=y+i*8*s; ww=k.r.uniform(9,16)*s; k.outline([(u,v),(u+ww,v),(u+ww,v+6*s),(u,v+6*s)],1.3,p['l'],p['a']*k.r.uniform(.15,.5),.1)
def grille(k,x,y,w,p):
    """쇠 난간 발코니"""
    k.fill(spline([(x-w/2,y),(x+w/2,y),(x+w*.36,y+w*.12),(x,y+w*.2),(x-w*.36,y+w*.12)],True),p['f']); k.line([(x-w/2-2,y),(x+w/2+2,y)],3,p['l'],p['a'],.6,.6); k.line([(x-w/2,y-w*.26),(x+w/2,y-w*.26)],2.2,p['l'],p['a']*.9,.8,.8)
    for i in np.linspace(-.5,.5,9): k.line([(x+i*w,y),(x+i*w,y-w*.26)],1.5,p['l'],p['a']*.8,1,1,0)
    for i in(-.25,.25): k.line(spiral(x+i*w,y-w*.03,w*.075,1.2,np.pi/2,1 if i>0 else -1),1.6,p['l'],p['a'],.8,.2)
_house=R.house
def house(k,x,b,w,h,p,lit=.4,lean=0,sg=1):
    _house(k,x,b,w,h,p,lit,lean,sg); X=lambda u,v:(x+u*w/2+lean*v*h,b-v*h); j=.52
    if w<112: return
    mottle(k,[X(-.86,.0),X(-.86,.5),X(-1,.54),X(-1,1),X(1,1),X(1,.54),X(.86,.5),X(.86,0)],[p['l'],K],p['a']*.16,26,(w*.06,w*.3))
    for u,v in((-.55,.42),(.5,.30),(-.4,.12),(.55,.60)): a,c=X(u,v); bricks(k,a,c,w*.34,h*.10,p,9)
    for sd in(-1,1):   # 엇댄 나무
        a,c=X(sd*.95,.98),X(sd*.42,.565); k.line([a,c],3.2,p['l'],p['a']*.6,.8,.8); k.line([(a[0]-sd*4,a[1]),(c[0]-sd*4,c[1])],1.4,p['l'],p['a']*.35,.8,.8)
    for u in np.linspace(-.85,.85,int(w/11)): a,c=X(u,.545); k.line(ell(a,c-1,w*.026,w*.03,8,0,np.pi),1.4,p['l'],p['a']*.75,.3,.3,0)
    a,c=X(.0 if w<200 else -.28,.63); grille(k,a,c,w*.34,p)
    a,c=X(0,.965); scroll(k,a+3,c,w/170,1,p['l'],p['a']*.8,1.8); scroll(k,a-3,c,w/170,-1,p['l'],p['a']*.8,1.8)
    a,c=X(sg*.9,.5)
    for i in range(3): vine(k,a-sg*i*w*.07,c,k.r.uniform(.12,.34)*h,mix(p['f'],K,.4),p['l'],w/190,p['a']*.7)
    # 지붕창
    a,c=X(-sg*.12,1); c-=w*.20; k.fill(spline([(a-w*.13,c+w*.03),(a-w*.05,c-w*.08),(a,c-w*.2),(a+w*.05,c-w*.08),(a+w*.13,c+w*.03)],n=6),mix(p['f'],K,.5)); k.line(spline([(a-w*.13,c+w*.03),(a-w*.05,c-w*.08),(a,c-w*.2),(a+w*.05,c-w*.08),(a+w*.13,c+w*.03)]),2,p['l'],p['a'],.4,.4); q=np.concatenate([[(a-w*.045,c+w*.09)],ell(a,c+w*.015,w*.045,w*.06,12,np.pi,2*np.pi),[(a+w*.045,c+w*.09)]]); on=k.r.rand()<lit; k.fill(q,'e09a4a' if on else K); on and k.glow(a,c+w*.04,w*.4,AMB,.2); k.outline(q,1.6,K if on else p['l'],1 if on else p['a']); k.line([(a,c-w*.04),(a,c+w*.09)],1.2,K if on else p['l'],.8,1,1)
_arc=R.arcade
def arcade(k,x0,x1,y,span,p,rail=True):
    _arc(k,x0,x1,y,span,p,rail); n=int((x1-x0)/span); r=span*.39; cy=y+26+r*1.02
    for i in range(n+1):
        px=x0+i*span; cx=px+span/2
        # 삼각 벽: 장미 문양과 덩굴 부조
        rosette(k,px,y+34,13,p['l'],p['a']*.85); scroll(k,px+20,y+20,.62,1,p['l'],p['a']*.75,1.7); scroll(k,px-20,y+20,.62,-1,p['l'],p['a']*.75,1.7)
        mottle(k,[(px-span*.11,cy),(px+span*.11,cy),(px+span*.11,cy+330),(px-span*.11,cy+330)],[p['l'],K],.10,18,(8,36))
        for u in(-.06,-.02,.02,.06): k.line([(px+u*span,cy+16),(px+u*span,cy+260)],1.4,p['l'],p['a']*.4,.9,0)
        for u in(-.075,-.025,.025,.075): leaf(k,px+u*span,cy+16,-np.pi/2+u*4,15,p['f2'],p['l'],1,p['a'])
        # 안쪽 테두리 장식과 늘어진 덩굴
        for t in np.linspace(np.pi*1.05,np.pi*1.95,15):
            a=(cx+(r-1)*np.cos(t),cy+(r-1)*np.sin(t)); k.fill(ell(a[0],a[1],5.2,5.2,14),p['f']); k.line(ell(a[0]-3*np.cos(t),a[1]-3*np.sin(t),4.6,4.6,12,t+np.pi*.55,t+np.pi*1.45),1.3,p['l'],p['a']*.7,.3,.3,0)
        for _ in range(4): t=k.r.uniform(np.pi*1.12,np.pi*1.88); vine(k,cx+r*np.cos(t),cy+r*np.sin(t)-2,k.r.uniform(18,80),p['f'],p['l'],.8,p['a']*.7)
    for x in np.arange(x0+8,x1,64): k.fill(spline([(x-4,y),(x-3,y-22),(x,y-30),(x+3,y-22),(x+4,y)]),p['f']); k.fill(ell(x,y-31,3,3,12),p['f']); k.line([(x-1.6,y-2),(x-1.4,y-24)],1.2,p['l'],p['a'],.6,.6)
_post=R.lamppost
def lamppost(k,x,y,h,s,p,d=1,lit=1):
    _post(k,x,y,h,s,p,d,lit)
    if s<1: return
    for yy in np.arange(y-h*.40,y-h*.12,6): k.line(spline([(x-3*s,yy+2),(x,yy),(x+4*s,yy-2)]),1.4,p['l'],p['a']*.55,.2,.2)
    for sd in(-1,1): k.line(spiral(x+sd*3*s,y-20*s,9*s,1.3,0 if sd<0 else np.pi,sd),2.,p['l'],p['a']*.7,.8,.2); leaf(k,x,y-h*.42,-np.pi/2+sd*.7,15*s,p['f'],p['l'],1,p['a'])
    curl(k,x+d*26*s,y-h*1.02,9*s,0,-d,2.4*s,p['f']); curl(k,x+d*26*s,y-h*1.02,9*s,0,-d,1.3*s,p['l'],p['a']*.7); leaf(k,x+d*10*s,y-h,-np.pi/2-d*.3,14*s,p['f'],p['l'],1,p['a'])
_lan=R.lantern
def lantern(k,x,y,s,lit=1.,chain=0,p=None,sw=0):
    _lan(k,x,y,s,lit,chain,p,sw); c=k.c; c.save(); c.translate(x,y); c.rotate(sw)
    if s>.5:
        for v in(-6,5): k.line(spline([(-11*s,v*s),(0,(v+2.4)*s),(11*s,v*s)]),1.5*s,K if lit else HAZE,.85,.8,.8)
        for u in(-1,0,1): k.outline(ell(u*7.6*s,-.6*s,2.5*s,3.4*s,14),1.1*s,K if lit else HAZE,.7)
        if lit: k.fill(spline([(0,9*s),(-3*s,4*s),(0,-5*s),(3*s,4*s)],True),'fffbe8',.9)
        k.line(spline([(-10*s,-9.4*s),(0,-11.4*s),(10*s,-9.4*s)]),1.2*s,AMB if lit else HI,.8,.1,.1); k.fill(ell(0,-24.5*s,1.9*s,1.9*s,12),K)
    c.restore()
def coping(k,x0,x1,y,p,ends=(1,1)):
    x=x0; rr=k.r
    while x<x1-6:
        w=min(rr.uniform(24,72),x1-x); w=w if x1-x-w>12 else x1-x; h=rr.uniform(12,17); q=spline([(x+1,y+3),(x+4,y-1.2),(x+w*.3,y-2.4+rr.uniform(-.8,.8)),(x+w*.7,y-2.2+rr.uniform(-.8,.8)),(x+w-4,y-1.2),(x+w-1,y+3),(x+w-1.6,y+h),(x+w*.5,y+h+1.6),(x+1.6,y+h)],True,6)
        k.fill(q,'',1,sh=k.grad((0,y-3),(0,y+h),[(mix(AIR,HAZE,.50),1),(mix(AIR,HAZE,.12),1),('060918',1)],[0,.4,1])); mottle(k,q,[HI,K],.18,7,(5,16)); k.outline(q,2.6,K)
        k.line(spline([(x+3,y+.6),(x+w*.5,y-1.6),(x+w-4,y+.6)]),2.9,HI,.92,.2,.05); k.line(spline([(x+2.6,y+3),(x+3,y+h*.7)]),1.6,HI,.4,.8,0)
        for _ in range(int(w/6)): xx=rr.uniform(x+5,x+w-5); l=rr.uniform(2,8); k.line([(xx,y+rr.uniform(2.4,6)),(xx+rr.uniform(-2.4,2.4),y+4+l)],1.2,HI,rr.uniform(.12,.42),1,0,0)
        if rr.rand()<.35: xx=rr.uniform(x+8,x+w-8); k.line([(xx,y-1),(xx+2,y+4),(xx-1,y+7),(xx+2,y+h)],2.2,K,.9,.9,.2)
        if rr.rand()<.45:
            for _ in range(3): xx=x+w+rr.uniform(-3,3); hh=rr.uniform(4,12); k.line(spline([(xx,y+1),(xx+rr.uniform(-2,2),y-hh*.6),(xx+rr.uniform(-6,6),y-hh)],n=5),2.4,K,1,1,0); 
        x+=w
    for row,(dy,al) in enumerate(((19,.5),(35,.26),(52,.13),(72,.06))):
        x=x0+rr.uniform(2,20)
        while x<x1-14:
            w=rr.uniform(16,46); h=rr.uniform(9,14); yy=y+dy
            if x+w<x1-3 and rr.rand()<.82: k.outline(spline([(x+2,yy),(x+w-2,yy+rr.uniform(-1,1)),(x+w,yy+h*.5),(x+w-3,yy+h),(x+3,yy+h),(x,yy+h*.5)],True,5),1.8,HAZE,al*rr.uniform(.4,1)); rr.rand()<.4 and hatch(k,[(x+4,yy+2),(x+w-4,yy+2)],5,5,HAZE,al*.7,1)
            x+=w+rr.uniform(1,14)
_slab=R.slab
def slab(k,x0,x1,y,p,chains=True):
    _slab(k,x0,x1,y,p,chains); m=(x0+x1)/2
    for d in(-1,1): scroll(k,m+d*24,y+24,1.25,d,HI,.7,1.9)
    for x in np.linspace(x0+24,x1-24,7): 
        if abs(x-m)>26: k.line([(x,y+36-abs(x-m)*.02),(x,y+46)],1.6,HI,.5); vine(k,x,y+36,k.r.uniform(14,52),K,HI,.8,.35)
    k.line([(m,y+62),(m,y+84)],2,K); k.fill(spline([(m-5,y+84),(m,y+80),(m+5,y+84),(m,y+100)],True),K); k.line([(m-1.4,y+84),(m-.6,y+97)],1.2,HI,.6)
# ---- 층 다시 짜기
def rays(k,cx,cy,a=.10,n=9):
    for _ in range(n): t=np.pi/2+k.r.uniform(-.95,.95); w=k.r.uniform(.02,.07); L=900; k.fill([(cx,cy),(cx+L*np.cos(t-w),cy+L*np.sin(t-w)),(cx+L*np.cos(t+w),cy+L*np.sin(t+w))],'9ab8ff',a*k.r.uniform(.3,1),blur=9,mode=skia.BlendMode.kPlus)
def L_sky(k):
    k.c.drawRect(skia.Rect.MakeWH(k.w,k.h),k.paint('',1,0,None,k.grad((0,0),(0,720),[('04060f',1),(AIR,1),('16265a',1),('0c1434',1)],[0,.32,.75,1])))
    k.glow(k.w*.5,360,540,'4f70c4',.60,sq=.95); k.glow(k.w*.5,340,250,'8fb0f4',.50,sq=1.25); k.glow(k.w*.5,330,110,'d4e2ff',.42,sq=1.3)
    for _ in range(70): k.glow(k.r.uniform(0,k.w),k.r.uniform(60,620),k.r.uniform(30,150),['5f80d2',K][k.r.randint(2)],k.r.uniform(.03,.14),SO,k.r.uniform(.3,.9))
def L_dome(k):
    """가장 먼 층: 거대한 종탑과 부벽의 실루엣"""
    c=k.w/2; f='2a4286'; l='8fabee'
    for d in(-1,1):
        for i,(x,w,h) in enumerate(((190,46,420),(310,60,500),(440,40,380),(540,72,560),(690,50,430))):
            X=c+d*x; q=[(X-w/2,720),(X-w/2,720-h),(X-w*.34,720-h-20),(X-w*.12,720-h-w*1.3),(X,720-h-w*2.1),(X+w*.12,720-h-w*1.3),(X+w*.34,720-h-20),(X+w/2,720-h),(X+w/2,720)]; k.fill(q,f,.8-.07*i); k.line(q[1:5],1.8,l,.5,.3,.3); k.line([(X,720-h-w*2.1),(X,720-h-w*2.5)],1.6,l,.6)
            for v in range(0,int(h),58): k.fill(np.concatenate([[(X-w*.13,720-h+v+44)],ell(X,720-h+v+22,w*.13,16,12,np.pi,2*np.pi),[(X+w*.13,720-h+v+44)]]),AIR,.6)
            if i<4: xx=c+d*(190,310,440,540,690)[i+1]; k.line(spline([(X,720-h+70),((X+xx)/2,720-h+18),(xx,720-h+96)]),5,f,.9,1,1); k.line(spline([(X,720-h+68),((X+xx)/2,720-h+16),(xx,720-h+94)]),1.4,l,.45,.5,.5)
    R.fog(k,300,720,.85,'3b579f')
_far,_mid,_larc,_near,_play=R.L_far,R.L_mid,R.L_arc,R.L_near,R.L_play
def L_mid2(k): _mid(k); rays(k,k.w*.5,250,.05,8)
def L_near2(k):
    _near(k); p=dict(f='05070f',f2='0f1838',l='8eaaf0',a=.66)
    for x in(420,980,1500): k.fill(spline([(x-16,590),(x-10,500),(x-20,470),(x+20,470),(x+10,500),(x+16,590)]),p['f']); emblem(k,x,455,17,p); hatch(k,[(x-10,500),(x-13,585)],12,5,p['l'],.5,-1)   # 돌기둥 이정표
    for x in range(120,k.w,140): fern(k,x+k.r.uniform(-40,40),580,k.r.uniform(26,56),k.r.choice([-1,1]),p['f'],p['l'],.4)
def L_play2(k):
    _play(k); W=k.w; o=EX/2
    for x in range(20,W,46):
        if k.r.rand()<.8: vine(k,x+k.r.uniform(-15,15),70+30*np.sin(x*.0043+1),k.r.uniform(26,120),K,HI,k.r.uniform(.7,1.15),.28)
    for x,d in((o+165,1),(o+182,1),(o+455,-1),(o+700,1),(o+1010,-1),(o+1112,-1),(o+1096,-1)): fern(k,x,FY+1,k.r.uniform(24,46),d,K,HI,.38)
    for x0,x1,y in((o+150,o+260,150),(o+1040,o+1130,140)):   # 거미줄
        pass
def L_actors2(k):
    o=EX/2; k.glow(o+430,FY-46,190,'8fb0ff',.10); father(k,o+430,FY-2,1.0,1); wick(k,o+905,FY-2,1.02,-1); small(k,o+250,FY-2,.86,'9c6c3a','2e1e1a','isu',1); wick(k,o+700,FY-130,.9,-1)
def L_fg2(k):
    for x,d,h in((235,1,190),(1470,-1,205),(820,1,100)): fern(k,x,770,h,d,K,HAZE,.25,5)
    for x,L in((300,330),(345,190),(1410,300),(1370,170),(980,110)): vine(k,x,-6,L,K,HAZE,2.4,.25,2)
def L_front2(k):
    for x,d in((-10,1),(k.w+10,-1)): k.fill(spline([(x,-60),(x+d*170,-40),(x+d*96,150),(x+d*128,380),(x+d*92,600),(x+d*250,770),(x,790)],True),K)
    k.fill(spline([(300,770),(560,700),(820,712),(1180,704),(1420,770)],True),K)
    for x,d,h in((150,1,250),(k.w-150,-1,270)): fern(k,x,770,h,d,K,None,0,9)
    for x,L in((190,250),(k.w-200,210)): vine(k,x,-20,L,K,None,3.6,0,2)
R.L_front0=R.L_front
# ---- 인물: 가는 선 위에 천 결, 바느질, 머리카락 결
_f,_s,_w,_l=R.father,R.small,R.wick,R.lamplighter
def cloth(k,x,y,s,flip,pts,c,a=.35,n=22,rng=(-20,18),v=(-60,-12)):
    k.c.save(); k.c.translate(x,y); k.c.scale(s*flip,s); k.clip(pts)
    for i in range(n): u=k.r.uniform(*rng); h=k.r.uniform(6,22); vv=k.r.uniform(*v); k.line(spline([(u*.7,vv),(u*.85,vv+h*.5),(u,vv+h)],n=5),1.1,c,a*k.r.uniform(.3,1),.2,0,0)
    k.rest(); k.c.restore()
def father(k,x,y,s=1.,st=0,flip=1):
    _f(k,x,y,s,st,flip); hem=-8 if st<2 else -19; b=spline([(19,hem-6),(13,-38),(11,-60),(0,-66),(-11,-62),(-13,-50),(-19,-32),(-29,hem),(-12,hem-4),(4,hem-5)],True)
    cloth(k,x,y,s,flip,b,'a9bcf0',.42,34,(-26,17),(-60,hem-14)); c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s)
    k.clip(b); [k.line([(u,hem-8),(u+2.2,hem-8.4)],1.2,'d9c08a',.7,1,1,0) for u in range(-26,18,5)]; k.rest()   # 단 박음질
    k.line(spline([(-11,-61),(-14,-48),(-19,-32),(-28,hem-1)]),1.6,'b9ccff',.9,.1,.1); hx,hy=4,-81
    for i in range(7): k.line(spline([(hx-13+i*2.1,hy+1-i*1.5),(hx-9+i*1.6,hy-9-i*.9),(hx+1+i*1.3,hy-15.6+i*.2)]),1.,'aab6da',.55,.1,.1,0)
    c.restore()
def small(k,x,y,s,coat,co2,kind,flip=1):
    _s(k,x,y,s,coat,co2,kind,flip); b=spline([(16,-14),(11,-30),(8,-47),(0,-51),(-8,-47),(-12,-30),(-18,-11)],True); cloth(k,x,y,s,flip,b,mix(coat,'ffffff',.6),.45,24,(-17,14),(-46,-20)); c=k.c; c.save(); c.translate(x,y); c.scale(s*flip,s)
    for i in range(6): u=-14+i*5; k.line([(u,-16),(u+2,-16.4)],1.1,'e8d8b0',.7,1,1,0)
    if kind=='eunha':
        for i in range(6): k.line(spline([(-11+i*1.7,-58+i),(-11+i*2,-68-i*.8),(-3+i*2.2,-79+i*.4)]),1,'c9b6d8',.5,.1,.1,0)
        for i in range(5): k.line([(-32+i*1.2,-46+i*1.2),(-35+i*.8,-44.5+i*1.3)],1.2,'8a7a56',1,1,0,0)
    c.restore()
def wick(k,x,y,s=1.,flip=1):
    _w(k,x,y,s,flip); b=spline([(16,-22),(16,-36),(13,-52),(2,-59),(-12,-53),(-19,-36),(-22,-18),(0,-22)],True); cloth(k,x,y,s,flip,b,'e0b4cc',.38,30,(-22,16),(-54,-26))
def lamplighter(k,x,y,s=1.,flip=1):
    _l(k,x,y,s,flip); b=spline([(-12,-146),(-38,-132),(-46,-96),(-50,-58),(-57,-26),(-14,-34),(-14,-60),(-16,-100)],True); cloth(k,x,y,s,flip,b,'e6c6e0',.4,60,(-70,-8),(-140,-44))
for n in 'house arcade lamppost lantern coping slab father small wick lamplighter'.split(): setattr(R,n,globals()[n])
R.LAY=[('sky',L_sky,.05,0),('dome',L_dome,.10,1.6),('far',_far,.18,.9),('mid',L_mid2,.34,.25),('arc',_larc,.55,0),('near',L_near2,.8,0),('play',L_play2,1.,0),('actors',L_actors2,1.,0),('fg',L_fg2,1.45,2.2),('front',L_front2,2.1,6)]
if __name__=='__main__':
    O=sys.argv[1]; what=sys.argv[2]
    if what=='sheet': R.sheet().save(f'{O}/sheet_fine.png')
    else:
        ls=R.layers(); R.comp(ls,0).save(f'{O}/scene_fine.png')
        if what=='video':
            import subprocess; from multiprocessing.pool import ThreadPool
            p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s','1280x720','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17',f'{O}/parallax_fine.mp4'],stdin=subprocess.PIPE)
            with ThreadPool(4) as t:
                for b in t.imap(lambda f:R.comp(ls,-90*np.cos(f/240*2*np.pi),f/30,1).arr().tobytes(),range(240)): p.stdin.write(b)
            p.stdin.close(); p.wait()
