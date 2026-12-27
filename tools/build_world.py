"""방 151개의 내부 지형·관문·내용물을 만들고 검사해 game/data/world.json 과 game/art/sdf/*.webp 로 저장한다."""
import json,os,sys,zlib,base64,heapq,collections
import numpy as np, cv2
from multiprocessing import Pool
from scipy import ndimage as nd
from solver import *
import chambers
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
RAW=json.load(open(f'{ROOT}/build/world_raw.json')); LAB=np.load(f'{ROOT}/build/world_raw.npz')['lab']
PROPS=json.load(open(f'{ROOT}/game/data/props.json')) if os.path.exists(f'{ROOT}/game/data/props.json') else {}
NAMES={}
for l in open(f'{ROOT}/design/rooms.txt'):
    k,v=l.strip().split(' ',1)
    for i,n in enumerate(v.split('|'),1): NAMES[f'{k}{i:02d}']=n
IDX={r['id']:i for i,r in enumerate(RAW['rooms'])}
C,Lg,E,B,U,AR=CLAW,LEGS,EYE,BACK,LUNGS,ARM
BASE=dict(village=0,lantern=0,factory=C,rail=C|Lg,water=C|Lg,observatory=C|Lg,altar=C|Lg|E,moon=C|Lg|B)
LANTERN_CLAW={'L07','L08','L10','L11','L18','L19','L29','L13','L23'}
DEEP={'F24','F29'}
def base(r): 
    if r in LANTERN_CLAW: return C
    if r in DEEP: return C|Lg
    return BASE[RAW['rooms'][IDX[r]]['region']]
BOSS={'L23':'lamplighter','F23':'foreman','W15':'ferryman','A12':'mother','M01':'moon'}
ASCENT=['A12','A10','A06','A02','L27','L22','L21','L20','L15','L14','L09','V16','V15','V13','V14','O19','O13','O12','O05','O06','O02','O01']
SPECIAL={'V01':'home','V16':'fall','R01':'chase','O01':'dome'}
PAD=14
NEED={'claw':(C,),'legs':(Lg,),'claw+legs':(C|Lg,),'eye':(E,),'eyeplug':(E|C|Lg,),'back':(B,),'lungs+eye':(U|E,),'armplug':(AR,),'armeyeplug':(AR|E,),'engine':(B|C|Lg,),'back|lungs':(B,U)}
# ------------------------------------------------------------------ 관문 조각 (가로 통로로 만든다; 0행이 위)
def strip(kind):
    """왼쪽 끝과 오른쪽 끝이 같은 높이(바닥에서 6칸)로 열린 조각"""
    def blank(w,h): return np.ones((h,w),np.uint8)
    if kind in('claw','back'):
        up=15 if kind=='claw' else 9; wall=SOLID if kind=='claw' else SLICK; h=up+12; w=20; g=blank(w,h)
        f=h-2; g[f-6:f,0:7]=0; g[f-6:f,13:20]=0; g[f-6-up+1:f,3:7]=0; g[f-6-up+1:f,13:17]=0; g[f-up-5:f-up,3:17]=0
        g[f-up:f,7:13]=SOLID
        if kind=='back':
            g[f-up:f,7]=SLICK; g[f-up:f,12]=SLICK; g[f-up-5:f-6,2]=SLICK; g[f-up-5:f-6,17]=SLICK
        return g,f
    if kind=='legs':
        w,h=28,16; g=blank(w,h); f=10; g[f-6:f,:]=0; g[f-6,7:21]=SOLID; g[f,7:21]=0; g[f+1,7:21]=SPIKE; return g,f
    if kind=='claw+legs':
        a,fa=strip('claw'); b,fb=strip('legs'); return join(a,fa,b,fb)
    if kind=='eye':
        w,h=16,12; g=blank(w,h); f=9; g[f-6:f,:]=0; g[f-6:f,6:10]=ILLU; return g,f
    if kind=='lungs':
        w,h=24,22; g=blank(w,h); f=8; g[f-6:f,:]=0; g[f:f+11,3:21]=0; g[f-6:f+7,9:15]=SOLID; g[f+2:f+11,3:21]|=WATER
        g[f-6:f+7,9:15]=SOLID; return g,f
    if kind=='lungs+eye':
        a,fa=strip('lungs'); b,fb=strip('eye'); return join(a,fa,b,fb)
    if kind=='inside':
        w,h=12,10; g=blank(w,h); f=8; g[f-6:f,:]=0; g[f-6:f,5:7]=DOOR; return g,f
    if kind=='back|lungs':
        w,h=26,36; g=blank(w,h); f=20
        g[f-15:f,4:8]=0; g[f-15:f,18:22]=0; g[f-15:f-9,4:22]=0; g[f-9:f-1,8]=SLICK; g[f-9:f-1,17]=SLICK; g[f-15:f-6,3]=SLICK; g[f-15:f-6,22]=SLICK
        g[f-6:f,3]=0; g[f-6:f,22]=0; g[f:f+12,4:8]=0; g[f:f+12,18:22]=0; g[f+7:f+12,4:22]=0
        g[f+1:f+12,4:8]|=WATER; g[f+1:f+12,18:22]|=WATER; g[f+7:f+12,4:22]|=WATER
        o=blank(w+10,h); o[:,5:5+w]=g; o[f-6:f,0:9]=0; o[f-6:f,w+1:]=0; return o,f
    raise KeyError(kind)
def join(a,fa,b,fb):
    up=max(fa,fb); dn=max(a.shape[0]-fa,b.shape[0]-fb); o=np.ones((up+dn,a.shape[1]+b.shape[1]),np.uint8)
    o[up-fa:up-fa+a.shape[0],:a.shape[1]]=a; o[up-fb:up-fb+b.shape[0],a.shape[1]:]=b; return o,up
# 관문을 어느 방에 둘지, 어떤 조각으로 만들지
GATE={('L19','F03'):('L19','claw'),('R15','L10'):('L10','legs'),('W08','L24'):('L24','legs'),('R16','F06'):('F06','legs'),('V14','O19'):('V14','claw+legs'),
 ('O18','R11'):('R11','back'),('L03','O16'):('L03','eyeplug'),('V12','W02'):('V12','armplug'),('L27','A02'):('L27','armeyeplug'),('W22','A08'):('W22','lungs+eye'),
 ('A07','F20'):('A07','inside'),('O01','M04'):('O01','engine'),('V16','L09'):('V16','fallplug'),('F14','F24'):('F24','back|lungs')}
def exits_of(r):
    out=[]
    for e in RAW['links']+RAW['gates']:
        if r not in(e['a'],e['b']): continue
        me,ot=('a','b') if e['a']==r else('b','a'); p,q=e['p'+me],e['p'+ot]; key=(e['a'],e['b']) if (e['a'],e['b']) in GATE else (e['b'],e['a'])
        dx,dy=q[0]-p[0],q[1]-p[1]; o=e.get('o') or ('h' if abs(dx)>abs(dy) else 'v')
        d=('R' if dx>0 else 'L') if o=='h' else('D' if dy>0 else 'U')
        g=GATE.get(key); out.append(dict(to=e[ot],dir=d,p=p,gate=g[1] if g and g[0]==r else None,key=e['a']+e['b']))
    return out
# ------------------------------------------------------------------ 방 만들기
class Room:
    def __init__(s,rid,seed=0):
        s.id=rid; s.R=RAW['rooms'][IDX[rid]]; s.reg=s.R['region']; s.rng=np.random.RandomState(1000+IDX[rid]*17+seed)
        x0,y0,x1,y1=s.R['box']; s.ex=exits_of(rid); pad=dict(L=PAD,R=PAD,U=PAD,D=PAD)
        for e in s.ex:
            if e['gate'] and e['gate'] in('claw','back','legs','claw+legs','eye','lungs','lungs+eye','inside','back|lungs'):
                k,f=strip(e['gate']); e['strip']=(k,f)
                if e['dir'] in 'LR': pad[e['dir']]=max(pad[e['dir']],k.shape[1]+6); pad['U']=max(pad['U'],k.shape[0]+2); pad['D']=max(pad['D'],20)
                else: pad[e['dir']]=max(pad[e['dir']],k.shape[0]+14); pad['L']=max(pad['L'],30); pad['R']=max(pad['R'],30)
            elif e['gate']: pad[e['dir']]=26
        s.ox,s.oy=x0-pad['L'],y0-pad['U']; s.W=x1-x0+pad['L']+pad['R']; s.H=y1-y0+pad['U']+pad['D']
        m=np.zeros((s.H,s.W),bool); m[pad['U']:pad['U']+y1-y0,pad['L']:pad['L']+x1-x0]=LAB[y0:y1,x0:x1]==IDX[rid]+1
        m=nd.binary_opening(m,np.ones((3,3))); l,n=nd.label(m); 
        if n>1: m=l==np.argmax(np.bincount(l.ravel())[1:])+1
        s.M=nd.binary_fill_holes(m); s.g=np.where(s.M,AIR,SOLID).astype(np.uint8); s.ent=[]; s.lock=np.zeros_like(s.M); s.notes=[]
        for e in s.ex: e['x'],e['y']=int(np.clip(e['p'][0]-s.ox,4,s.W-5)),int(np.clip(e['p'][1]-s.oy,4,s.H-5))
    def fill(s,x0,y0,x1,y1,v,only=None):
        x0,y0,x1,y1=max(x0,1),max(y0,1),min(x1,s.W-1),min(y1,s.H-1)
        if x1<=x0 or y1<=y0: return
        a=s.g[y0:y1,x0:x1]; k=~s.lock[y0:y1,x0:x1]&s.M[y0:y1,x0:x1]
        if only is not None: k&=(a&15)==only
        a[k]=v
    # ---- 출구
    def carve_exits(s):
        s.hold=[]
        for e in s.ex:
            d,x,y=e['dir'],e['x'],e['y']; g=s.g; L=s.lock
            if d in 'LR':
                col=x; step=1 if d=='R' else -1
                # 방 안쪽까지의 접점을 찾는다
                cx=int(np.clip(x,1,s.W-2)); 
                while 0<cx<s.W-1 and not s.M[y,cx]: cx-=step
                if not 0<cx<s.W-1: cx=x
                while 0<cx<s.W-1 and s.M[y,cx]: cx+=step
                f=y+3; f=min(f,s.H-5); e['floor']=f
                if e.get('strip'):
                    k,ff=e['strip']; k=k if d=='R' else k[:,::-1]; w=k.shape[1]; h=k.shape[0]
                    xs=cx+2*step if d=='R' else cx-2-w+1; xs=max(0,min(xs,s.W-w)); y0=f-ff
                    s.paste(k,xs,y0); a,b=(cx-4,xs) if d=='R' else(xs+w,cx+5); s.open(a,f-6,b,f)
                    a,b=(xs+w,s.W) if d=='R' else(0,xs); s.open(a,f-6,b,f)
                else:
                    a,b=(cx-3,s.W) if d=='R' else(0,cx+4); s.open(a,f-6,b,f)
                # 문턱 바닥
                a,b=(cx-7,cx+1) if d=='R' else(cx,cx+8); s.M[f:f+2,max(a,1):b]=True; 
                r=g[f:f+2,max(a,1):b]; r[~L[f:f+2,max(a,1):b]]=SOLID; L[f-5:f+2,max(a,1):b]=True
                e['rect']=[s.W-2,f-6,2,6] if d=='R' else[0,f-6,2,6]; e['spawn']=[s.W-6,f-1] if d=='R' else[4,f-1]
                e['in']=[cx-5,f-1] if d=='R' else[cx+4,f-1]
            else:
                step=1 if d=='D' else -1; cy=int(np.clip(y,1,s.H-2))
                while 0<cy<s.H-1 and not s.M[cy,x]: cy-=step
                if not 0<cy<s.H-1: cy=y
                while 0<cy<s.H-1 and s.M[cy,x]: cy+=step
                x=int(np.clip(x,8,s.W-9)); a,b=x-3,x+3; e['cy']=cy
                if d=='U':
                    top=cy
                    if e.get('strip'):
                        k,ff=e['strip']; w=k.shape[1]; h=k.shape[0]; left=x-3; 
                        if left+w+6>s.W: k=k[:,::-1]; left=x+3-w
                        y0=max(5,cy-6-h); f=y0+ff; s.paste(k,left,y0)
                        s.open(a,f-1,b,cy+3,True); x2=left+w-3 if left==x-3 else left+3
                        s.open(x2-3,0,x2+3,f-5,True); s.ladder(x2,1,f); s.ladder(x,f,cy+3)
                        g[f,a:b]=ONEWAY; s.hold.append((a,b,f)); e['rect']=[x2-3,0,6,2]; e['spawn']=[x2-1,4]; 
                    else:
                        s.open(a,0,b,cy+3); (s.ladder(x,1,cy+3) if e['gate']!='engine' else None); e['rect']=[a,0,6,2]; e['spawn']=[x-1,4]
                    e['in']=[x-1,cy+4]
                else:
                    s.open(a,cy-3,b,s.H); e['rect']=[a,s.H-2,6,2]; e['spawn']=[x-1,s.H-5]; e['in']=[x-1,cy-2]; e['hx']=x
                    if e['gate'] in('armplug','armeyeplug','fallplug'):
                        k=dict(armplug=BREAK,armeyeplug=BREAK,fallplug=DOOR)[e['gate']]; g[cy+1:cy+4,a:b]=k
                        if e['gate']=='armeyeplug': g[cy+6:cy+9,a:b]=ILLU
                        if e['gate']!='fallplug': s.ladder(x,cy+9 if 'eye' in e['gate'] else cy+4,s.H-1)
                    elif not(s.id=='V16'): s.ladder(x,cy,s.H-1)
                    if e['gate']!='fallplug': g[cy,a:b]=ONEWAY; s.hold.append((a,b,cy))
                    s.M[cy,a-6:b+6]=True
                    for q in(slice(a-6,a),slice(b,b+6)): 
                        z=g[cy:cy+2,q]; z[~L[cy:cy+2,q]]=SOLID
                    L[cy-4:cy+2,a-6:b+6]=True
                if e['gate']=='eyeplug':
                    pass
                    for yy in range(1,cy-1): g[yy,a-1]=g[yy,b]=SLICK
                    for i,yy in enumerate(range(3,cy)): 
                        if (g[yy,a:b]==ONEWAY).any(): g[yy,a:b]=np.where(g[yy,a:b]==ONEWAY,HIDDEN,g[yy,a:b])
                    q=[yy for yy in range(3,cy) if (g[yy,a:b]==HIDDEN).any()]; z=q[len(q)//2]; g[z+1:z+3,a:b]=ILLU
                if e['gate']=='engine':
                    for yy in range(1,cy-1): g[yy,a-1]=g[yy,b]=SLICK
    def ladder(s,x,y0,y1):
        i=0
        for y in range(y1-5,y0+1,-5): 
            q=slice(x-3,x) if i%2 else slice(x,x+3); s.g[y,q]=np.where((s.g[y,q]&15)==AIR,ONEWAY|(s.g[y,q]&0xf0),s.g[y,q]); i+=1
    def open(s,x0,y0,x1,y1,force=False):
        x0,y0,x1,y1=max(int(x0),0),max(int(y0),0),min(int(x1),s.W),min(int(y1),s.H); a=s.g[y0:y1,x0:x1]; k=~s.lock[y0:y1,x0:x1]|force; a[k]=0; s.lock[y0:y1,x0:x1]=True
    def paste(s,k,x,y):
        h,w=k.shape; y=max(0,y); a=s.g[y:y+h,x:x+w]; b=~s.M[y:y+h,x:x+w]; kk=k[:a.shape[0],:a.shape[1]]; a[:]=np.where(b|(kk!=SOLID),kk,a); s.lock[y:y+h,x:x+w]=True
        for e in s.ent: pass
        ys,xs=np.where((kk&15)==DOOR)
    # ---- 지역별 내부
    def runs(s,y,minw=6):
        r=s.M[y]; d=np.diff(np.r_[0,r.astype(int),0]); return [(a,b) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>=minw]
    def slab(s,y,x0,x1,t=2,v=SOLID): s.fill(x0,y,x1,y+t,v)
    def strata(s,gap,t,hole,jit=2,v=SOLID,walls=0):
        ys=np.where(s.M.any(1))[0]; y=ys[0]+gap+2; r=s.rng; k=r.randint(2)
        while y<ys[-1]-5:
            for a,b in s.runs(y,12):
                n=max(1,int(round((b-a)/46))); c=[a+(b-a)*(i+ (.18 if (k+i)%2 else .82))/n for i in range(n)]; x=a
                for h in sorted(c):
                    w=r.randint(*hole); s.slab(y+r.randint(-1,2),x,int(h-w/2),t,v); x=int(h+w/2)
                s.slab(y,x,b,t,v)
                if walls:
                    for _ in range(int((b-a)/walls)):
                        x=r.randint(a+4,b-4); s.fill(x,y-gap+t,x+2,y,SOLID); s.fill(x,y-5,x+2,y,AIR)
            y+=gap+r.randint(-jit,jit+1); k+=1
    def g_village(s):
        r=s.rng; ys=np.where(s.M.any(1))[0]; H=ys[-1]-ys[0]
        s.strata(int(np.clip(H/ max(1,round(H/27)),18,30)),3,(8,12),1)
        # 집: 지붕은 걸어 오를 수 있는 경사, 안은 비어 있다
        fl=collections.defaultdict(list)
        for x in range(2,s.W-2):
            for y in range(4,s.H-2):
                if s.g[y,x]==SOLID and s.g[y-1,x]==AIR and s.M[y-1,x]: fl[y].append(x)
        n=0
        for y,xs in sorted(fl.items(),key=lambda t:-len(t[1])):
            xs=np.array(xs); 
            for seg in np.split(xs,np.where(np.diff(xs)>1)[0]+1):
                a,b=seg[0]+3,seg[-1]-2; x=a+r.randint(0,4)
                while x+15<b and n<5:
                    w=r.randint(14,min(24,b-x)+1); h=r.randint(7,11); top=y-h; rh=w//4
                    zone=(slice(max(top-rh-4,0),y),slice(x-1,x+w+1))
                    if s.M[zone].all() and (s.g[zone]==AIR).all() and not s.lock[zone].any():
                        for i in range(w//2+1):
                            yy=top-min(i//2,rh); s.fill(x+i-1,yy,x+i,yy+1,SOLID); s.fill(x+w-i,yy,x+w-i+1,yy+1,SOLID); s.fill(x+i-1,yy+1,x+i,top+1,SOLID); s.fill(x+w-i,yy+1,x+w-i+1,top+1,SOLID)
                        s.fill(x,top,x+1,y-5,SOLID); s.fill(x+w-1,top,x+w,y-5,SOLID)
                        if h>8: s.fill(x+2,y-4,x+w//2,y-3,ONEWAY)
                        s.ent.append(dict(t='house',x=x,y=y,w=w,h=h)); n+=1; x+=w+r.randint(8,14)
                    else: x+=3
    def g_lantern(s): chambers.build(s,'lantern')
    def g_factory(s):
        r=s.rng; xs=np.where(s.M.any(0))[0]; ys=np.where(s.M.any(1))[0]; x=xs[0]+r.randint(12,17); k=r.randint(2)
        while x<xs[-1]-10:
            w=r.randint(3,6); col=np.where(s.M[:,min(x+1,s.W-1)])[0]
            if len(col)>20:
                a,b=col[0],col[-1]+1; L=b-a
                if k%2: s.fill(x,a+max(8,int(L*r.uniform(.16,.3))),x+w,b,SOLID)
                else: s.fill(x,a,x+w,b-max(8,int(L*r.uniform(.16,.3))),SOLID)
                m=a+int(L*r.uniform(.42,.6)); s.fill(x,m,x+w,m+6,AIR)
            x+=w+r.randint(12,19); k+=1
        y=ys[0]+r.randint(10,14)
        while y<ys[-1]-6:
            for a,b in s.runs(y,8):
                x=a
                while x<b-4:
                    w=r.randint(6,13)
                    if r.rand()<.62: s.fill(x,y,x+w,y+1,ONEWAY if r.rand()<.8 else SOLID,only=AIR)
                    x+=w+r.randint(2,6)
            y+=r.randint(9,13)
    def g_rail(s):
        r=s.rng; ys=np.where(s.M.any(1))[0]; H=ys[-1]-ys[0]; lev=max(1,round(H/30)); 
        for k in range(1,lev): 
            y=ys[0]+int(H*k/lev)
            for a,b in s.runs(y,20):
                h=a+(b-a)*(.12 if k%2 else .85); s.slab(y,a,int(h-5),4); s.slab(y,int(h+5),b,4)
        # 끊긴 선로 구덩이
        for a0,b0,y in s.floors(26):
            x=a0+r.randint(12,20)
            while x<b0-20:
                w=r.randint(7,11); z=(slice(y,y+5),slice(x,x+w))
                if not s.lock[y-3:y+6,x-2:x+w+2].any():
                    if s.M[y+5:y+7,x:x+w].all(): pass
                    s.M[z]=True; s.g[z]=AIR; s.g[y+4,x:x+w]=SPIKE; s.g[y+5,x:x+w]=SOLID
                x+=w+r.randint(22,40)
            for _ in range((b0-a0)//40):
                x=r.randint(a0+4,b0-12); s.fill(x,y-r.randint(5,8),x+r.randint(6,12),y-4,ONEWAY,only=AIR) if r.rand()<.5 else s.fill(x,y-3,x+r.randint(5,9),y,SOLID,only=AIR)
        s.g[(s.g==ONEWAY)&(np.roll(s.g,1,0)==ONEWAY)&~s.lock]=AIR
    def floors(s,minw=8):
        out=[]
        for y in range(4,s.H-2):
            ok=((s.g[y]&15)==SOLID)&((s.g[y-1]&15)==AIR)&((s.g[y-3]&15)==AIR)&s.M[y-1]; d=np.diff(np.r_[0,ok.astype(int),0])
            out+=[(a,b,y) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>=minw]
        return out
    def g_water(s):
        r=s.rng; n=cv2.resize(r.rand(s.H//9+3,s.W//14+3).astype(np.float32),(s.W,s.H),interpolation=cv2.INTER_CUBIC)
        d=nd.distance_transform_edt(s.M); k=(n>.72)&s.M&(d>5)&~s.lock; k=nd.binary_opening(k,np.ones((2,4))); s.g[k]=SOLID
        for y in range(8,s.H-6,11):
            for a,b in s.runs(y,14):
                for _ in range(max(1,(b-a)//34)):
                    x=r.randint(a,b-6); w=r.randint(7,14); yy=y+r.randint(-3,4)
                    if (s.g[yy-4:yy+1,x:x+w]&15).sum()==0: s.fill(x,yy,x+w,yy+(1 if r.rand()<.5 else 2),ONEWAY if r.rand()<.5 else SOLID)
        s.g[(s.g==ONEWAY)&(np.roll(s.g,1,0)==ONEWAY)&~s.lock]=AIR
    def flood(s):
        """지역의 아래쪽 절반을 물로 채운다. 가로 출구는 물에 잠기지 않고, 아래쪽 출구는 물막이 관으로 감싼다"""
        ys=np.where(s.M.any(1))[0]; lv=ys[0]+int((ys[-1]-ys[0])*.5)
        for e in s.ex:
            if e['dir'] in 'LR': lv=max(lv,e['floor']+1)
            if e['dir']=='U': lv=max(lv,e['cy']+12)
        if lv>ys[-1]-4: s.wl=None; return
        s.wl=lv; w=s.M&~((s.g&15==SOLID)); w[:lv]=False; dry=np.zeros_like(w)
        for e in s.ex:
            if e['dir']=='D':
                x,cy=e['hx'],e['cy']; a,b=x-3,x+3; 
                for q in((a-2,a),(b,b+2)):
                    z=s.g[lv-1:cy+1,q[0]:q[1]]; z[:]=SOLID; s.lock[lv-1:cy+1,q[0]:q[1]]=True
                s.g[lv-1:cy,a:b]=AIR; s.g[lv-1,a:b]=ONEWAY; s.lock[lv-1:cy,a:b]=True; dry[lv-1:,a-2:b+2]=True; s.ladder(x,lv,cy+1); s.M[lv-1:cy,a-2:b+2]=True
                for i in range(1,4): 
                    for q in(slice(a-2-i*3,a-2-i*3+3),slice(b+2+i*3-3,b+2+i*3)):
                        if i==1: s.g[lv-1+i*0,q]=np.where(s.g[lv-1,q]==AIR,ONEWAY,s.g[lv-1,q])
        w&=~dry; s.g[w]|=WATER
    def g_observatory(s):
        r=s.rng; ys=np.where(s.M.any(1))[0]; H=ys[-1]-ys[0]; g=r.randint(13,17); s.strata(g,2,(8,12),1)
        for a,b,y in s.floors(20):     # 층계
            if r.rand()<.6:
                n=r.randint(5,10); x=r.randint(a+2,max(a+3,b-n-4)); d=r.choice([-1,1])
                for i in range(n): s.fill(x+i,y-(i+1 if d>0 else n-i),x+i+1,y,SOLID,only=AIR)
                xx=x+n if d>0 else x-6; s.fill(xx,y-n,xx+6,y-n+1,ONEWAY,only=AIR)
    def g_altar(s):
        r=s.rng; xs=np.where(s.M.any(0))[0]; c=(xs[0]+xs[-1])//2; s.strata(r.randint(17,22),3,(9,13),1)
        for off in range(14,(xs[-1]-xs[0])//2-4,r.randint(17,23)):
            for x in(c-off,c+off):
                for a,b,y in s.floors(10):
                    if a+3<x<b-5 and r.rand()<.7: h=r.randint(3,9); s.fill(x,y-h,x+3,y,SOLID,only=AIR)
        for a,b,y in s.floors(24):
            if r.rand()<.55:
                w=r.randint(9,13); x=r.randint(a+5,b-w-4)
                if not s.lock[y-2:y+7,x-1:x+w+1].any() and s.g[y:y+2,x:x+w].min()==SOLID:
                    s.M[y:y+5,x:x+w]=True; s.g[y:y+5,x:x+w]=AIR; s.g[y+4,x:x+w]=SPIKE; s.g[y+5,x:x+w]=SOLID; s.g[y,x+w//2-2:x+w//2+2]=CRUMBLE
    def g_moon(s):
        r=s.rng
        for _ in range(s.R['area']//420):
            x,y=r.randint(4,s.W-14),r.randint(6,s.H-6); w=r.randint(6,13)
            if s.M[y-3:y+3,x:x+w].all() and (s.g[y-5:y+5,x:x+w]==AIR).all(): s.fill(x,y,x+w,y+r.randint(2,4),SOLID)
    # ---- 특별한 방
    def arena(s):
        ys=np.where(s.M.any(1))[0]; best=max(range(ys[0]+20,ys[-1]+1),key=lambda y:s.M[y-16:y].all(0).sum()*1.0+ (y-ys[0])*.25)
        for e in s.ex:
            if e['dir']=='D': best=min(best,e['cy'])
        if s.id=='M01': best=ys[-1]-26
        f=best; s.g[(s.g&15==AIR)&(np.arange(s.H)[:,None]>=f)&~s.lock]=SOLID; s.floor=f
        for e in s.ex:
            if e['dir']=='D': s.g[f:e['cy']+1,e['hx']-3:e['hx']+3]=AIR; s.g[f,e['hx']-3:e['hx']+3]=ONEWAY; s.ladder(e['hx'],f,e['cy']+2); s.lock[f-3:f+2,e['hx']-6:e['hx']+6]=True
        a,b=max(s.runs(f-3,10),key=lambda t:t[1]-t[0]); s.ar=(int(a),int(b))
        for q in(.2,.8): x=int(a+(b-a)*q); s.fill(x-5,f-6,x+5,f-5,ONEWAY,only=AIR)
    def g_chase(s):
        """기차가 뒤에서 쫓아오는 긴 선로"""
        r=s.rng; fy=max(e['floor'] for e in s.ex if e['dir'] in 'LR'); xs=np.where(s.M.any(0))[0]
        for x in range(xs[0],xs[-1]+1):
            s.g[fy-13:fy,x][~s.lock[fy-13:fy,x]]=AIR; s.M[fy-13:fy+6,x]=True; s.g[fy:fy+6,x][~s.lock[fy:fy+6,x]]=SOLID
        x=xs[-1]-46; s.floor=fy; k=0
        while x>xs[0]+34:
            t=k%4
            if t in(0,2): 
                w=r.randint(7,11); z=(slice(fy,fy+5),slice(x-w,x)); 
                if not s.lock[fy:fy+5,x-w:x].any(): s.g[z]=AIR; s.g[fy+4,x-w:x]=SPIKE
            elif t==1: s.fill(x-6,fy-3,x,fy,SOLID)
            else: s.fill(x-14,fy-5,x-3,fy-4,ONEWAY); s.fill(x-12,fy-1,x-5,fy,SPIKE)
            x-=r.randint(26,34); k+=1
    def g_dome(s):
        ys=np.where(s.M.any(1))[0]; f=s.dome_floor=max(e['cy'] for e in s.ex if e['dir']=='D'); xs=np.where(s.M[f-10])[0]; c=(xs[0]+xs[-1])//2; s.c=c
        s.g[(np.arange(s.H)[:,None]>=f)&(s.g==AIR)&~s.lock]=SOLID
        # 가운데 퍼즐 단, 오른쪽 위 관측실, 천장 장치로 오르는 길
        s.fill(c-26,f-4,c+26,f,SOLID); [s.fill(c-26-i,f-4+i,c+26+i,f,SOLID) for i in range(5)]
        rx=xs[-1]-58; s.obs=[rx,f-46]; s.fill(rx,f-46,xs[-1]+1,f-44,SOLID); s.fill(rx,f-60,xs[-1]+1,f-58,SOLID); s.fill(rx,f-60,rx+2,f-52,SOLID); s.fill(rx,f-52,rx+2,f-46,DOOR)
        for i,(dx,y) in enumerate([(-46,9),(-70,15),(-46,21),(-20,27),(6,33),(32,39),(58,44)]): s.fill(c+dx-6,f-y-4+3,c+dx+7,f-y,ONEWAY if i%3 else SOLID)
        s.g[(s.g==ONEWAY)&(np.roll(s.g,1,0)==ONEWAY)&~s.lock]=AIR
        s.fill(rx-10,f-46,rx,f-45,ONEWAY)
        # 달로 가는 장치: 아래 입구로만 들어가고, 안쪽 단은 두 번 뛰어야 오른다
        X=xs[-1]-34; s.fill(X,f-26,xs[-1]+1,f-24,SOLID); s.fill(X,f-24,X+2,f-5,SOLID); s.fill(X+12,f-11,xs[-1]+1,f,SOLID); s.fill(X+12,f-11,X+13,f,SLICK); s.fill(X+2,f-24,X+3,f-5,SLICK); s.engine=[int(X+22),int(f-12)]
    def g_home(s): s.g_village()
    def g_fall(s): s.g_village()
    # ---- 검사와 보수
    def reach(s,e,ab,opt=0): return solve(s.g,ab,[e['spawn'][0]],[e['spawn'][1]],opt)
    def hit(s,out,e):
        x,y=e['spawn']
        if e['dir']=='U': return out[3,max(x-2,0):x+3].any()
        return out[max(y-3,0):y+2,max(x-2,0):x+3].any()
    def fitmap(s,ab):
        so,ow,cl,bad,wa=tables(s.g,ab); f=np.ones_like(so,bool); b=(so|bad).astype(bool)
        for i in range(2):
            for j in range(3): f&=~np.roll(np.roll(b,-i,1),j,0)
        f[:3]=False; f[-1:]=False; f[:,-2:]=False; return f
    def path(s,src,goal,ab):
        """닿은 곳에서 목표(칸 하나 또는 지도)까지: 공중은 값싸게, 안쪽 벽은 비싸게 뚫는 최단로"""
        so,ow,cl,bad,wa=tables(s.g,ab); H,W=s.g.shape; hard=(~s.M&(s.g!=AIR)&(s.g&15!=ONEWAY))|(s.lock&(so>0))
        if isinstance(goal,np.ndarray): G=goal>0
        else: G=np.zeros((H,W),bool); G[(slice(3,4) if goal[1]==4 else slice(max(goal[1]-2,0),goal[1]+3)),max(goal[0]-1,0):goal[0]+2]=True
        inner=(so>0)&~hard; c=np.zeros((H,W),np.float32); h=np.zeros((H,W),bool)
        for i in range(2):
            for j in range(3): c+=np.roll(np.roll(inner|((bad>0)&~s.lock),-i,1),j,0)*5; h|=np.roll(np.roll(hard|((bad>0)&s.lock),-i,1),j,0)
        if not ab&U: c+=np.roll(wa,2,0)*6
        D=np.full((H,W),np.inf,np.float32); P={}; q=[]
        for y,x in zip(*np.where(src>0)): D[y,x]=0; q.append((0.,y,x))
        heapq.heapify(q)
        while q:
            d,y,x=heapq.heappop(q)
            if d>D[y,x]: continue
            if G[y,x]: break
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):
                b,a=y+dy,x+dx
                if 3<=b<H-1 and 1<=a<W-2 and not h[b,a]:
                    n=d+1+c[b,a]+(1.2 if dy<0 else 0)
                    if n<D[b,a]: D[b,a]=n; P[(b,a)]=(y,x); heapq.heappush(q,(n,b,a))
        else: return None
        p=[(y,x)]
        while p[-1] in P: p.append(P[p[-1]])
        return p[::-1]
    def carve(s,p,T,done=None,keep=False):
        """길을 따라 벽을 뚫고, 발 디딜 곳이 없으면 T칸마다 넓은 발판을 놓는다. 바꾼 것이 있으면 True"""
        ch=False; last=p[0][0]; gap=0
        for i,(y,x) in enumerate(p):
            b=s.g[y-2:y+1,x:x+2]; k=((b&15)==SOLID)|((b&15)==SPIKE)
            if k.any():
                sl=(slice(max(y-3,1),y+1),slice(max(x-1,1),x+3)); z=s.g[sl]; q=s.M[sl]&~s.lock[sl]
                if not keep: z[q&(((z&15)==SOLID)|((z&15)==SPIKE))]&=0xf0
                b[k&~s.lock[y-2:y+1,x:x+2]]&=0xf0; ch=True
            if np.isin(s.g[y+1,x:x+2]&15,(SOLID,ONEWAY)).any(): last=y; gap=0; continue
            gap+=1
            if last-y>=T or y-last>=T or gap>=(9 if T>4 else 5):
                w=s.rng.randint(8,13) if T>4 else s.rng.randint(5,8); s.zig=not getattr(s,'zig',False); a=max(1,x-(w-2 if s.zig else 0)); z=s.g[y+1,a:a+w]; m=(z&15)==AIR
                if keep: m&=~s.lock[y+1,a:a+w]
                if m.any() and (T<=4 or not ((s.g[y,a:a+w]&15)==ONEWAY).any()):
                    z[m]=ONEWAY|(z[m]&0xf0); ch=True; last=y; gap=0
                    if done and i%3==0 and done(): break
        return ch
    def repair(s,ab):
        T=RISE
        for it in range(70):
            fail=None
            for e in s.ex:
                if e.get('oneway_in'): continue
                o=s.reach(e,ab)
                for t in s.ex:
                    if t is not e and not s.hit(o,t) and not s.gated(e,t,ab): fail=(e,t,o); break
                if fail: break
            if not fail: return True
            e,t,o=fail; src=(o&2)|((o>0)&(((s.g&WATER)>0)|((np.roll(s.g,2,0)&WATER)>0))); p=s.path(src,t['spawn'],ab)
            if p is None: s.notes.append(f"길없음 {e['to']}->{t['to']}"); return False
            if not s.carve(p,T,lambda:s.hit(s.reach(e,ab),t)):
                if T==2: s.notes.append(f"못고침 {e['to']}->{t['to']}"); return False
                T-=1
        return False
    # ---- 갇힘: 설 수 있는 모든 자리에서 어떤 문으로든 나갈 수 있어야 한다
    def spawns(s): return [(*e['spawn'],int(e['dir']=='U')) for e in s.ex]
    def stuck(s,ab): return stuck(s.g,ab,s.spawns())
    def abs_all(s): b=s.ab; return [a for a in range(64) if a&b==b]
    def unstick(s,ab):
        T=RISE; prev=None
        for it in range(90):
            bad=s.stuck(ab)
            if not bad: return True
            if bad==prev: T-=1
            if T<2: s.notes.append(f'갇힘 {ab} {bad[:3]}'); return False
            prev=bad; a,b,y=max(bad,key=lambda q:q[1]-q[0]); o=solve(s.g,ab,[(a+b)//2],[y]); G=np.zeros_like(s.g)
            for e in s.ex: x,yy=e['spawn']; G[(slice(3,4) if e['dir']=='U' else slice(max(yy-2,0),yy+2)),max(x-1,0):x+2]=1
            # 나갈 수 있는 자리도 목표가 된다
            for e in s.ex: G|=s.reach(e,ab)&2
            for q in bad: G[q[2],q[0]:q[1]]=0
            G[o>0]=0; p=s.path((o&2)|((o>0)&((s.g&WATER)>0)),G,ab)
            if p is None:
                s.fillin(a,b,y); continue
            s.carve(p,T)
        return False
    def fillin(s,a,b,y):
        """이을 수 없는 구멍은 메운다"""
        for yy in range(y,max(y-3,1),-1):
            z=s.g[yy,a:b+1]; m=s.M[yy,a:b+1]&~s.lock[yy,a:b+1]; z[m]=SOLID
    def pockets(s,ab):
        """어떻게 해도 못 들어가는 빈 곳: 크면 길을 내고, 작으면 메운다"""
        for it in range(8):
            o=np.zeros_like(s.g)
            for e in s.ex: o|=s.reach(e,ab if it<7 else 63)
            seen=nd.binary_dilation(o>0,np.ones((7,5))); air=s.M&((s.g&15)==AIR)&~s.lock; l,n=nd.label(air); rest=air&~seen
            big=[]
            for i in range(1,n+1):
                c=l==i
                if (c&seen).any(): continue
                if c.sum()<260 or it==7: s.g[c]=SOLID
                else: big.append(c)
            if not big: return
            c=max(big,key=lambda c:c.sum()); f=s.fitmap(ab)&c; G=(f&~np.roll(f,-1,0)).astype(np.uint8)
            p=s.path(o&2,G,ab) if G.any() else None
            if p is None or not s.carve(p,RISE): s.g[c]=SOLID
    def floors(s,ab):
        """이어진 빈 곳인데도 못 올라서는 바닥이 없게 한다(문이 하나뿐인 방도 여기서 걸러진다)"""
        dead=np.zeros_like(s.M)
        for it in range(60):
            o=np.zeros_like(s.g)
            for e in s.ex: o|=s.reach(e,ab)
            so=np.isin(s.g&15,(SOLID,ONEWAY)); st=s.fitmap(ab)&(np.roll(so,-1,0)|np.roll(np.roll(so,-1,0),-1,1)); st&=~((o&2)>0)&~s.lock&~dead; c=[(b-a,a,b,y) for y in range(4,s.H-2) for a,b in runs1(st[y]) if b-a>=3]
            if not c: return
            _,a,b,y=max(c); G=np.zeros_like(s.g); G[y,a:b]=1; p=s.path(o&2,G,ab)
            if p is None or not s.carve(p,RISE-it//25): dead[y,a:b]=True
    def notches(s):
        """한두 칸짜리 좁은 홈과 틈을 메운다"""
        for _ in range(12):
            so=np.isin(s.g&15,(SOLID,SLICK)); ch=0
            for y in range(4,s.H-2):
                for a,b in runs1(((s.g[y]&15)==AIR)&s.M[y]&~s.lock[y]):
                    if b-a<=2 and so[y,a-1] and so[y,min(b,s.W-1)] and (so[y+1,a:b].all() or so[y-1,a:b].all()): s.g[y,a:b]=SOLID; ch=1
                for a,b in runs1((s.g[y]&15)==ONEWAY):
                    if so[y-1,a:b].all() and so[y+1,a:b].all() and not s.lock[y,a:b].any(): s.g[y,a:b]=SOLID; ch=1
            if not ch: break
    # ---- 없어도 되는 발판 지우기, 남은 발판은 두꺼운 턱으로
    def plats(s):
        out=[]
        for y in range(1,s.H-1):
            for a,b in runs1((s.g[y]&15)==ONEWAY):
                if any(e['dir']=='D' and y==e.get('cy') and a>=e['hx']-3 and b<=e['hx']+3 for e in s.ex): continue
                out.append((int(a),int(b),y))
        return out
    def state(s,abs_):
        """문끼리 이어진 짝과, 닿는 땅의 넓이"""
        pairs=set(); area=0; floor=np.roll(np.isin(s.g&15,(SOLID,SLICK)),-1,0)
        for ab in abs_:
            A=np.zeros_like(s.g)
            for i,e in enumerate(s.ex):
                o=s.reach(e,ab); A|=o; pairs|={(ab,i,j) for j,t in enumerate(s.ex) if j!=i and s.hit(o,t)}
            area+=int((((A&2)>0)&floor).sum())
        return pairs,area
    def prune(s):
        abs_=sorted({s.ab}|{s.ab|q for e in s.ex if e['gate'] for q in NEED.get(e['gate'],(63,))}); P0,A0=s.state(abs_); r=s.rng
        def fine():
            P,A=s.state(abs_); return P>=P0 and A>=A0*(.985 if s.reg=='lantern' else .96) and not any(s.stuck(a) for a in abs_)
        # 방 넓이에 맞춰 넓고 서로 떨어진 것 몇 개만 남기고, 나머지는 길이 끊기지 않는 한 모두 지운다
        # 관문 앞 도움닫기 자리와 아래쪽 문을 덮는 바닥은 남긴다(걷다가 떨어지지 않게)
        held=lambda q: any(q[2]==y and q[0]<b and q[1]>a for a,b,y in s.hold)
        L=sorted([q for q in s.plats() if not held(q)],key=lambda q:(q[0]-q[1],q[2])); keep=[]; n=max(1,int(s.M.sum()/1100))
        for q in L:
            if len(keep)<n and q[1]-q[0]>=7 and all(abs(q[2]-k[2])+abs((q[0]+q[1]-k[0]-k[1])/2)*.6>=18 for k in keep): keep.append(q)
        def cut(L):
            if not L: return
            sv=s.g.copy()
            for a,b,y in L: z=s.g[y,a:b]; z[(z&15)==ONEWAY]&=0xf0
            if fine(): return
            s.g[:]=sv
            if len(L)>1: cut(L[:len(L)//2]); cut(L[len(L)//2:])
        cut(sorted([q for q in L if q not in keep],key=lambda q:(q[2],q[0])))
        so=lambda: np.isin(s.g&15,(SOLID,SLICK))
        for a,b,y in s.plats():       # 바닥에서 가까운 발판은 땅에 붙은 단으로
            if s.lock[y:y+7,a:b].any() or held((a,b,y)) or s.reg!='lantern': continue
            q=so()[y+1:y+8,a:b]; 
            if not q.any(0).all() or q.argmax(0).max()>5: continue
            sv=s.g.copy()
            for x in range(a,b): n=int(q[:,x-a].argmax()); s.fill(x,y,x+1,y+1+n,SOLID)
            if not fine(): s.g[:]=sv
        for a,b,y in s.plats():       # 벽이 가까우면 벽에 붙은 턱으로 넓힌다
            if s.lock[y,a:b].any() or held((a,b,y)): continue
            if s.reg=='lantern' and (so()[y+1:y+7,a:b].any()): continue      # 아래가 낮으면 얇은 채로 둔다
            for x0,x1,t in((a-6,b+6,3),(a-6,b,3),(a,b+6,3),(a-2,b+2,2),(a,b,2)):
                x0,x1=max(x0,1),min(x1,s.W-1); sl=(slice(y,min(y+t,s.H-1)),slice(x0,x1)); z=s.g[sl]; m=s.M[sl]&~s.lock[sl]&np.isin(z&15,(AIR,ONEWAY)); sv=z.copy()
                if x1-x0>b-a+4 and not (((s.g[y,x0]&15)==SOLID) or ((s.g[y,x1-1]&15)==SOLID)): continue
                z[m]=SOLID|(z[m]&0); 
                if fine(): break
                z[:]=sv
    def link(s,goal,ab):
        """모든 출구에서 특정 지점까지 닿게 발판을 놓는다"""
        for e in s.ex:
            t=dict(gate=None,oneway_in=True,spawn=[goal[0],goal[1]],to='지점'); T=[t]
            for _ in range(8):
                o=s.reach(e,ab)
                if (o[goal[1]-1:goal[1]+1,max(goal[0]-2,0):goal[0]+3]&2).any(): break
                p=s.path((o&2)|((o>0)&((s.g&WATER)>0)),[goal[0],goal[1]],ab)
                if p is None: return False
                s.carve(p,RISE-_//3,keep=True)
            else: return False
        return True
    def gated(s,e,t,ab):
        """능력 관문이 있는 출구는 그 능력까지 갖춘 상태로 따로 검사한다"""
        for q in(e,t):
            if q['gate']: return True
        return False
    def check_gates(s,ab):
        need={'claw':C,'legs':Lg,'claw+legs':C|Lg,'eye':E,'eyeplug':E|C|Lg,'back':B,'lungs+eye':U|E,'armplug':AR,'armeyeplug':AR|E,'engine':B|C|Lg}
        res=[]
        for e in s.ex:
            if not e['gate']: continue
            if e['gate']=='engine':
                t=[t for t in s.ex if t is not e][0]; x,y=s.engine; f=lambda a:bool(s.reach(t,a)[y,x])
                res+=[('engine','M04',C|Lg|B,True,f(C|Lg|B)),('engine','M04',63&~B,False,not bool(s.reach(t,63&~B,1)[y,x]))]; continue
            o0=[t for t in s.ex if t is not e]
            if not o0: continue
            t=o0[0]
            if e['gate']=='back|lungs': tests=[(ab,False),(ab|B,True),(ab|U,True)]
            elif e['gate'] in('inside','fallplug'):
                g=s.g.copy(); a=s.hit(s.reach(t,63),e); s.g[(s.g&15)==DOOR]=AIR; b=s.hit(s.reach(t,ab|C|Lg),e); s.g=g; res.append((e['gate'],e['to'],(not a) and b)); continue
            else:
                n=need[e['gate']]; allb=[1<<i for i in range(6)]; tests=[(ab|n,True)]+[((63&~q),False) for q in allb if q&n and not(e['gate']=='eyeplug' and q!=E) and not(e['gate']=='engine' and q!=B)]
            for a,w in tests:
                r=s.hit(s.reach(t,a,0 if w else 1),e); 
                if r!=w and w and e['gate'] not in('inside',): s.fix_gate(t,e,a); r=s.hit(s.reach(t,a),e)
                res.append((e['gate'],e['to'],a,w,r==w))
        return res
    def fix_gate(s,t,e,ab):
        for _ in range(12):
            o=s.reach(t,ab)
            if s.hit(o,e): return
            p=s.path(o&2,e['in'] if not o[e['in'][1],e['in'][0]] else e['spawn'],ab)
            if p is None: return
            ch=s.carve(p,RISE-_//4,keep=True)
            if not ch: return
    def build(s):
        s.carve_exits(); k=SPECIAL.get(s.id)
        if s.id in BOSS: s.arena()
        elif k: getattr(s,'g_'+k)()
        else: getattr(s,'g_'+s.reg)()
        if s.reg=='water' and s.id not in BOSS: s.flood()
        if s.id=='V12' : pass
        ab=base(s.id); s.ab=ab; ok=s.repair(ab)
        if s.id=='O01': o=s.reach(s.ex[0] if s.ex[0]['dir']=='D' else s.ex[1],C|Lg); ok=ok and bool((o[s.obs[1]-3:s.obs[1]+1,s.obs[0]-9:s.obs[0]-2]&2).any())
        if s.id not in BOSS and s.id not in('R01','O01'): s.pockets(ab); s.reg=='lantern' and (s.notches(),s.floors(ab),s.notches()); ok=s.repair(ab) and ok
        s.gates=s.check_gates(ab); before=len(s.plats())
        for a in sorted({ab,ab|C,ab|C|Lg,63}): ok=s.unstick(a) and ok
        if s.id!='R01' and s.id not in BOSS: s.prune()      # 추격전 길과 보스 방은 손으로 짠 그대로 둔다
        if s.reg=='lantern' and s.id not in BOSS: s.notches(); s.pockets(ab)
        if s.id=='V01': s.slab(65,146,153)      # 첫 방: 동쪽 끝에서 지붕으로 바로 올라가는 디딤돌
        for a in s.abs_all():
            if s.stuck(a): ok=s.unstick(a) and ok
        left=[a for a in s.abs_all() if s.stuck(a)]; ok=ok and not left and s.repair(ab)
        if left: s.notes.append(f'갇힘남음 {left[:4]}')
        s.notes.append(f'발판 {before}->{len(s.plats())}'); s.gates=s.check_gates(ab); s.ok=ok; return s
def make(rid):
    best=None
    for seed in range(8):
        s=Room(rid,seed*977).build(); bad=(not s.ok)*10+sum(not g[-1] for g in s.gates)
        if best is None or bad<best[0]: best=(bad,s)
        if bad==0: break
    return best[1]
from content import *
if __name__=='__main__':
    ids=[r['id'] for r in RAW['rooms']]
    if len(sys.argv)>1: ids=sys.argv[1].split(',')
    make(ids[0])
    with Pool(4) as p: rs=p.map(make,ids,chunksize=2)
    import pickle; pickle.dump(rs,open(f'{ROOT}/build/rooms.pkl','wb')) if len(ids)>100 else None
    for s in rs:
        g=[x for x in s.gates if not x[-1]]
        if not s.ok or g or len(ids)<20: print(s.id,s.g.shape,'OK' if s.ok else 'FAIL',s.notes,'관문문제',g)
    if len(ids)>100: export(rs)
    print('방',len(rs),'통과',sum(s.ok for s in rs),'관문 검사',sum(len(s.gates) for s in rs),'실패',sum(not x[-1] for s in rs for x in s.gates))
