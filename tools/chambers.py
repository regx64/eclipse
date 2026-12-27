"""방 안을 '크기가 다른 공간'과 그것을 잇는 짧은 통로로 만든다.
방 모양을 여러 칸으로 나누고(전부 땅으로 채운 뒤) 칸마다 공간 하나를 파낸다. 공간의 바닥과 천장은 계단처럼 높이가 달라진다.
이웃한 공간은 옆이면 문(통로), 위아래면 구멍으로 잇고, 모든 공간이 이어지게 하되 돌아가는 길을 몇 개 더 낸다."""
import numpy as np
from scipy import ndimage as nd
from solver import *
# 지역마다 다른 비율: 칸의 최대/최소 크기, 벽 두께, 바닥 굴곡, 더 내는 길의 비율, 난간 비율
# asp: 세로로 자르기 시작하는 가로세로비(작으면 높은 갱, 크면 긴 굴)  form: 바닥과 천장의 모양  head: 최소 높이  pas: 옆 통로 높이
STYLE=dict(lantern=dict(big=(66,40),small=(19,17),wall=(2,4),step=3,extra=.30,rail=.6),
 village=dict(big=(84,36),small=(23,19),wall=(1,4),step=3,extra=.45,rail=.35,asp=1.9,seg=(13,27),lim=(.6,.85,1.0),head=16,pas=(9,13)),
 factory=dict(big=(38,74),small=(17,20),wall=(2,5),step=3,extra=.35,rail=.5,asp=.62,lim=(.75,1.0,1.25),isl=9,head=13,pas=(8,12)),
 rail=dict(big=(170,30),small=(40,19),wall=(2,4),step=2,extra=.40,rail=.4,asp=4.5,seg=(26,46),isl=9,lim=(.7,1.0,1.0),head=14,pas=(9,12)),
 water=dict(big=(74,48),small=(22,19),wall=(2,5),step=3,extra=.40,rail=.2,asp=1.5,isl=9,head=12,pas=(8,12),form='cave'),
 observatory=dict(big=(70,44),small=(26,20),wall=(2,4),step=3,extra=.30,rail=.6,asp=1.7,seg=(10,20),head=13,pas=(8,12),isl=9,form='stair'),
 altar=dict(big=(84,46),small=(30,22),wall=(3,5),step=3,extra=.25,rail=.4,asp=1.6,head=15,pas=(9,13),isl=9,form='vault'),
 moon=dict(big=(130,80),small=(34,24),wall=(1,3),step=3,extra=.5,rail=0,asp=1.5,head=16,pas=(10,14),form='cave'))
HEAD=11         # 공간의 천장은 바닥에서 적어도 이만큼
def split(r,box,M,st,out):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; m=M[y0:y1,x0:x1]
    if m.mean()<.10: return
    # 방 모양에 맞게 줄인다
    xs=np.where(m.mean(0)>.12)[0]; ys=np.where(m.mean(1)>.12)[0]
    if len(xs)<12 or len(ys)<11: return
    x0,x1,y0,y1=x0+xs[0],x0+xs[-1]+1,y0+ys[0],y0+ys[-1]+1; w,h=x1-x0,y1-y0
    (bw,bh),(sw,sh)=st['big'],st['small']; cw,ch=w>=2*sw,h>=2*sh
    lim=r.choice(st.get('lim',(.5,.75,1.0)),p=[.22,.28,.50])
    if not(cw or ch) or (w<=bw*lim and h<=bh*lim): out.append((x0,y0,x1,y1)); return
    v=cw and (not ch or w/h>st.get('asp',1.5)*r.uniform(.6,1.5)); f=r.choice([r.uniform(.2,.36),r.uniform(.64,.8),r.uniform(.42,.58)])
    if v: c=x0+int(np.clip(w*f,sw,w-sw)); split(r,(x0,y0,c,y1),M,st,out); split(r,(c,y0,x1,y1),M,st,out)
    else: c=y0+int(np.clip(h*f,sh,h-sh)); split(r,(x0,y0,x1,c),M,st,out); split(r,(x0,c,x1,y1),M,st,out)
class Ch:
    """공간 하나: 열마다 천장 첫 빈칸 ce 와 바닥 첫 막힌 칸 fl"""
    def __init__(s,x0,ce,fl,seg): s.x0=x0; s.ce=ce; s.fl=fl; s.seg=seg; s.x1=x0+len(fl); s.links=[]; s.door=0
    def at(s,x): return s.ce[x-s.x0],s.fl[x-s.x0]
def chamber(r,b,M,st):
    x0,y0,x1,y1=b; HEAD=st.get('head',11); form=st.get('form'); a=lambda: r.randint(st['wall'][0],st['wall'][1]+1)
    x0+=a(); x1-=a(); y0+=a(); y1-=a()+1
    if x1-x0<10 or y1-y0<HEAD: return None
    m=M[y0:y1,x0:x1]; tops=np.full(x1-x0,-1); bots=np.full(x1-x0,-1)
    for i in range(x1-x0):      # 열마다 가장 긴 빈 구간
        q=runs1(m[:,i])
        if q: t,u=max(q,key=lambda q:q[1]-q[0]); tops[i],bots[i]=y0+t,y0+u
    ok=(tops>=0)&(bots-tops>=HEAD); q=runs1(ok)
    if not q: return None
    p,e=max(q,key=lambda q:q[1]-q[0])
    if e-p<10: return None
    x0,tops,bots=x0+p,tops[p:e],bots[p:e]; n=e-p; H=y1-y0; seg=[]; i=0
    while i<n:
        sg=st.get('seg',(7,17)); w=int(r.randint(*sg)) if n>16 else n
        if n-i-w<max(6,sg[0]//2): w=n-i
        seg.append([i,i+w]); i+=w
    if form=='vault' and n>=24:      # 좌우가 맞는 세 단
        w=max(6,int(n*r.uniform(.18,.28))); seg=[[0,w],[w,n-w],[n-w,n]]
    k=len(seg); F=[]; C=[]; lift=0; up=int(r.randint(2,st['step']+2))*(1 if r.rand()<.75 else 0) if form=='vault' else 0
    for (i,j) in seg:
        lift=int(np.clip(lift+r.choice([-1,1])*r.randint(1,st['step']+1),0,max(0,min(st['step']+3,(H-HEAD)//2)))) if k>1 else 0
        if form=='vault' and k==3: lift=0 if i==seg[1][0] else min(up,max(0,H-HEAD))
        t,u=int(tops[i:j].max()),int(bots[i:j].min()); u-=lift
        d=r.randint(0,max(1,min(5,(u-t-HEAD)//3+1))) if u-t>HEAD+3 else 0
        F.append(u); C.append(t+d)
    # 옆 바닥과 다섯 칸 넘게 차이 나지 않게, 머리 위는 넉넉하게
    for _ in range(k):
        for i in range(k):
            for j in(i-1,i+1):
                if 0<=j<k and F[i]>F[j]+5: F[i]=F[j]+5
    for i,(p,e) in enumerate(seg):
        for j in(i-1,i+1):       # 이웃 구간 사이로 지나갈 수 있어야 한다
            if 0<=j<k: C[i]=min(C[i],min(F[i],F[j])-6)
        C[i]=max(min(C[i],F[i]-HEAD),y0-3)
    ce=np.zeros(n,int); fl=np.zeros(n,int)
    for (i,j),f,c in zip(seg,F,C): fl[i:j]=f; ce[i:j]=c
    if form=='vault' and k==3: fl[:]=np.where((np.arange(n)>=seg[1][0])&(np.arange(n)<seg[1][1]),F[1],min(F[0],F[2])); ce[:]=max(min(C),y0-1)
    if form in('vault','stair') and n>=20:      # 가운데가 높은 둥근 천장
        d=int(fl.min()-ce.min()); a=min(9,max(0,d-9)); q=np.abs(np.arange(n)-(n-1)/2)/((n-1)/2); ce=np.maximum(ce,(ce.min()+a*(1-np.sqrt(np.maximum(0,1-q**2.6)))).round().astype(int))
    if form=='stair':      # 높이가 다른 바닥을 층계로 잇는다
        for (i,j) in seg[1:]:
            g=int(fl[i]-fl[i-1])
            if 2<=abs(g): 
                for q in range(1,abs(g)):
                    z=i-q*2 if g<0 else i+(abs(g)-q)*2-2
                    if g<0: z=slice(max(0,i-q*2),max(0,i-q*2+2)); fl[z]=np.minimum(fl[z],fl[i]+q)
                    else: z=slice(min(n,i+q*2-2),min(n,i+q*2)); fl[z]=np.minimum(fl[z],fl[i-1]+q)
    if form=='cave':      # 물결치는 바닥과 천장: 한 칸에 한 단 넘게 바뀌지 않는다
        def wave(a,lo,am):
            w=np.interp(np.arange(n),np.arange(0,n+9,7),r.uniform(-am,am,len(np.arange(0,n+9,7)))); a=np.convolve(np.pad(a.astype(float),4,'edge'),np.ones(9)/9,'valid')+w; return a.round().astype(int)
        f0,c0=fl.copy(),ce.copy(); fl=np.minimum(wave(fl,0,2.2),bots); ce=np.maximum(wave(ce,0,2.8),tops-2)
        q=np.minimum(np.arange(n),np.arange(n)[::-1]); m=min(5,n//3); fl[:m]=fl[m]; fl[n-m:]=fl[n-m-1]; ce=ce+np.maximum(0,4-q)
        ce=np.minimum(ce,fl-9)
    return Ch(x0,ce,fl,seg)
def carve(s,x0,y0,x1,y1): s.fill(x0,y0,x1,y1,AIR)
def level(c,side,f):
    """공간의 한쪽 끝 바닥을 문턱 높이에 맞춘다"""
    i,j=c.seg[-1] if side>0 else c.seg[0]
    if len(c.seg)>1 and abs(int(c.fl[i])-f)<=6 and f-c.ce[i]>=7:
        q=c.fl[i-1] if side>0 else c.fl[j]
        if abs(int(q)-f)<=6: c.fl[i:j]=f; return True
    return False
def build(s,style):
    st=STYLE[style]; r=s.rng; M=s.M; s.g[M&~s.lock]=SOLID; ys,xs=np.where(M); out=[]
    split(r,(xs.min()+1,ys.min()+1,xs.max(),ys.max()),M,st,out); cs=[c for c in (chamber(r,b,M,st) for b in out) if c]; s.ch=cs
    # 옆문과 높이를 맞춘다
    for e in s.ex:
        if e['dir'] in 'LR':
            f=e['floor']; sd=1 if e['dir']=='R' else -1; q=[c for c in cs if (c.x1-1<=e['in'][0]+6 if sd>0 else c.x0>=e['in'][0]-6) and c.at(c.x1-1 if sd>0 else c.x0)[0]<=f-4 and c.at(c.x1-1 if sd>0 else c.x0)[1]>=f-3]
            if q: c=min(q,key=lambda c:abs((c.x1 if sd>0 else c.x0)-e['in'][0])); level(c,sd,f)
    # 이웃 찾기
    E=[]
    for i,a in enumerate(cs):
        for j,b in enumerate(cs):
            if i==j: continue
            if 0<=b.x0-a.x1<=18:
                (ca,fa),(cb,fb)=a.at(a.x1-1),b.at(b.x0); f=min(fa,fb); lo=max(ca,cb)
                if f-lo>=5: E.append((r.rand()*.9+max(0,abs(int(fa)-int(fb))-5)*.08,i,j,'h',(a.x1,b.x0,int(f))))
            p,q=max(a.x0,b.x0),min(a.x1,b.x1)
            if q-p>=9:
                best=[]
                for x in range(p+1,q-7):
                    f=a.fl[x-a.x0:x-a.x0+7]; c=b.ce[x-b.x0:x-b.x0+7]; g=c.max()-f.min()
                    if f.max()-f.min()<=(2 if st.get('form')=='cave' else 0) and 0<=g<=20 and all(M[f.min():c.max()+1,x:x+7].all(1)): 
                        wall=min(x-b.x0,b.x1-7-x); best.append((g*.6+wall*.35+r.rand()*3,x,int(f.min()),int(c.max())))
                if best: _,x,y0,y1=min(best); E.append((.35+r.rand(),i,j,'v',(x,y0,y1)))
    par=list(range(len(cs)))
    def root(i):
        while par[i]!=i: i=par[i]
        return i
    use=[]
    for q in sorted(E):
        a,b=root(q[1]),root(q[2])
        if a!=b: par[a]=b; use.append(q)
        elif r.rand()<st['extra']: use.append(q)
    tun=[]
    for _ in range(len(cs)):
        gr={}
        for i in range(len(cs)): gr.setdefault(root(i),[]).append(i)
        if len(gr)<2: break
        A=min(gr.values(),key=len); B=[i for i in range(len(cs)) if i not in A]
        def dist(i,j): a,b=cs[i],cs[j]; return max(0,b.x0-a.x1,a.x0-b.x1)+1.4*max(0,int(b.ce.min()-a.fl.max()),int(a.ce.min()-b.fl.max()))
        i,j=min(((i,j) for i in A for j in B),key=lambda q:dist(*q)); par[root(i)]=root(j); tun.append((i,j))
    # 파낸다
    for c in cs:
        for i,x in enumerate(range(c.x0,c.x1)): carve(s,x,int(c.ce[i]),x+1,int(c.fl[i]))
    for _,i,j,k,q in use:
        cs[i].links.append(j); cs[j].links.append(i)
        if k=='h': x0,x1,f=q; carve(s,x0-1,f-int(r.randint(*st.get('pas',(7,11)))),x1+1,f)
        else: x,y0,y1=q; carve(s,x,y0,x+7,y1)
    for i,j in tun:
        a,b=sorted((cs[i],cs[j]),key=lambda c:c.fl.max()); cs[i].links.append(j); cs[j].links.append(i)      # a 가 위
        ax=a.x1-1 if b.x0>a.x0 else a.x0; f=int(a.at(ax)[1]); tx=int(np.clip(ax+(5 if b.x0>a.x0 else -5),b.x0+5,b.x1-6)); y1=int(b.at(tx)[1])
        t=st.get('pas',(7,))[0]; carve(s,min(ax,tx-3),f-t,max(ax,tx+3)+1,f); carve(s,tx-3,min(f,y1)-t,tx+4,max(f,y1))
    # 문턱과 바닥의 차이가 크면 벽 쪽에 계단을 쌓는다
    for _,i,j,k,q in use:
        if k!='h': continue
        x0,x1,f=q
        for c,x,d in((cs[i],x0-1,-1),(cs[j],x1,1)):
            g=int(c.at(x)[1])-f
            if 5<g<=15 and c.x1-c.x0>=26:
                for m,yy in enumerate(range(f+1,f+g,3)): 
                    a,b=sorted((x+d*m*3,x+d*(m*3+3))); 
                    for xx in range(a+(d<0),b+(d<0)): 
                        if c.x0<=xx<c.x1: s.fill(xx,yy,xx+1,int(c.at(xx)[1]),SOLID)
    # 문에서 가장 가까운 공간까지
    for e in s.ex:
        x,y=e['in']; d=e['dir']
        if d in 'LR':
            q=-1 if d=='R' else 1; f=e['floor']
            for n in range(1,90):
                a=x+q*n
                if not 3<a<s.W-4: break
                if not s.lock[f-3,a] and (s.g[f-5:f-1,a]==AIR).all(): 
                    carve(s,min(x,a),f-st.get('pas',(6,))[0],max(x,a)+1,f); z=range(min(x,a)+12,max(x,a)-10,17)
                    if abs(x-a)>30:       # 긴 굴은 천장을 높이고 바닥에 낮은 단을 둔다
                        for m in z: carve(s,m,f-11,m+9,f-6); s.fill(m+2,f-1,m+7,f,SOLID)
                    break
        else:
            q=1 if d=='U' else -1; cx=x+1
            for n in range(1,90):
                a=y+q*n
                if not 3<a<s.H-4: break
                if not s.lock[a,cx] and (s.g[a,cx-3:cx+3]==AIR).all(): carve(s,cx-3,min(y-3,a),cx+3,max(y+3,a)+1); break
    for c in cs: DECO.get(style,furnish)(s,c,st,r)
    s.dead=[(int((c.x0+c.x1)//2),int(c.fl[len(c.fl)//2]-1)) for c in cs if len(set(c.links))==1 and not any(c.x0-4<=e['in'][0]<=c.x1+4 and c.ce.min()-6<=e['in'][1]<=c.fl.max()+6 for e in s.ex)]
def furnish(s,c,st,r):
    """넓은 공간에만 하나둘: 벽에 붙은 턱, 가운데 섬, 난간, 낮은 기둥"""
    n=c.x1-c.x0; h=int((c.fl-c.ce).max())
    def free(x0,y0,x1,y1): return x0>=c.x0-1 and x1<=c.x1+1 and (s.g[y0:y1,max(x0,c.x0):min(x1,c.x1)]==AIR).mean()>.97 and not s.lock[y0:y1,x0:x1].any()
    def put(x0,y,x1,t,v): s.fill(x0,y,x1,y+t,v)
    if n>=24 and h>=14:      # 벽 쪽의 높은 단
        for sd in r.permutation([-1,1]):
            w=int(r.randint(6,11)); x0=c.x0 if sd<0 else c.x1-w; f=int(c.fl[x0-c.x0:x0-c.x0+w].min()); y=f-int(r.randint(3,6))
            if r.rand()<.6 and free(x0,y-7,x0+w,f): 
                for xx in range(x0,x0+w): s.fill(xx,y,xx+1,int(c.at(xx)[1]),SOLID)
                break
    want=int(round(n*max(0,h-13)/300)) if n>=20 and h>=11+st.get('isl',6) else 0; put_=[]
    for _ in range(60):
        if len(put_)>=min(want,6): break
        w=int(r.randint(7,14)); x=int(r.randint(c.x0+4,max(c.x0+5,c.x1-w-3))); f=int(c.fl[x-c.x0:x-c.x0+w].min()); lo=st.get('isl',6); y=f-int(r.randint(lo,max(lo+1,h-6)))
        if free(x-3,y-6,x+w+3,y+5) and all(abs(y-b)>=5 and abs(y-b)*1.6+abs(x-a)>=15 for a,b in put_): put(x,y,x+w,2,SOLID); put(x+2,y+2,x+w-2,1,SOLID); put_.append((x,y))
    if h>=16 and n>=16 and r.rand()<st['rail']:
        for _ in range(10):
            w=int(r.randint(6,10)); x=int(r.randint(c.x0+1,max(c.x0+2,c.x1-w-1))); f=int(c.fl[x-c.x0:x-c.x0+w].min()); y=f-int(r.choice([6,11] if h>=20 else [6]))
            if free(x-1,y-5,x+w+1,y+5): put(x,y,x+w,1,ONEWAY); break
    if n>=26 and r.rand()<.35:
        for _ in range(8):
            w=int(r.randint(3,6)); x=int(r.randint(c.x0+8,c.x1-w-7)); f=int(c.fl[x-c.x0:x-c.x0+w].min()); g=int(r.randint(2,5))
            if free(x-3,f-g-7,x+w+3,f) and c.fl[x-c.x0:x-c.x0+w].max()==f: put(x,f-g,x+w,g,SOLID); break

# ------------------------------------------------------------------ 지역마다 다른 살림
def ok(s,c,x0,y0,x1,y1): return x0>=c.x0 and x1<=c.x1 and y0>1 and (s.g[y0:y1,x0:x1]==AIR).all() and not s.lock[y0:y1,x0:x1].any()
def flats(c,mn):
    """바닥 높이가 같은 구간"""
    n=len(c.fl); i=0; out=[]
    while i<n:
        j=i
        while j<n and c.fl[j]==c.fl[i]: j+=1
        if j-i>=mn: out.append((c.x0+i,c.x0+j,int(c.fl[i])))
        i=j
    return out
def pit(s,x,y,w,d=4,top=None):
    """가시 구덩이. 아래가 막혀 있을 때만"""
    if s.lock[y-3:y+d+3,x-2:x+w+2].any() or not (s.g[y:y+d+3,x-1:x+w+1]==SOLID).all() or y+d+4>=s.H: return False
    s.M[y:y+d+1,x:x+w]=True; s.g[y:y+d+1,x:x+w]=AIR; s.g[y+d,x:x+w]=SPIKE
    if top: s.g[y,x+w//2-2:x+w//2+2]=top
    return True
def d_village(s,c,st,r):
    """집: 지붕은 걸어 오를 수 있는 경사, 안은 비어 있다"""
    n=0
    for a,b,y in flats(c,20):
        x=a+int(r.randint(2,6))
        while x+15<b-1 and n<3:
            w=int(r.randint(14,min(24,b-1-x)+1)); h=int(r.randint(11,13)); rh=w//4; top=y-h
            if ok(s,c,x-1,top-rh-4,x+w+1,y):
                for i in range((w+3)//2):
                    yy=top-min(i//2,rh)
                    for q in(x+i-1,x+w-i): s.fill(q,yy,q+1,yy+2,SOLID)
                s.ent.append(dict(t='house',x=x,y=y,w=w,h=h)); n+=1; x+=w+int(r.randint(12,22))
            else: x+=4
    if not n: furnish(s,c,st,r)
def d_factory(s,c,st,r):
    """높은 갱에는 양쪽 벽에서 번갈아 나온 두꺼운 턱, 넓은 곳에는 천장에서 내려온 굴뚝"""
    n=c.x1-c.x0; h=int((c.fl-c.ce).max()); f=int(c.fl.min()); t=int(c.ce.max())
    if h>=28 and n>=14:
        sd=int(r.choice([-1,1])); y=f-int(r.randint(9,13))
        while y>t+9:
            w=int(np.clip(n*r.uniform(.3,.46),5,14)); x=c.x0 if sd<0 else c.x1-w
            if ok(s,c,x,y-6,x+w,y+6): s.fill(x,y,x+w,y+3,SOLID)
            y-=int(r.randint(11,17)); sd=-sd
    elif n>=30 and h>=15:
        x=int(r.randint(c.x0+9,c.x1-13)); w=int(r.randint(3,6)); q=int(c.ce[x-c.x0:x-c.x0+w].min()); L=int(np.clip((h-10)*r.uniform(.5,1),0,12))
        if L>=3 and not s.lock[q:q+L,x:x+w].any(): s.fill(x,q,x+w,q+L,SOLID)
        furnish(s,c,st,r)
    else: furnish(s,c,st,r)
def d_rail(s,c,st,r):
    """끊긴 선로 구덩이와 멈춘 화차 같은 낮은 상자"""
    for a,b,y in flats(c,24):
        x=a+int(r.randint(8,14)); k=int(r.randint(2))
        while x<b-13:
            if k%2==0: w=int(r.randint(6,10)); pit(s,x,y,w)
            else:
                w=int(r.randint(8,14)); h=int(r.randint(3,5))
                if x+w<b-4 and ok(s,c,x-1,y-h-7,x+w+1,y): s.fill(x,y-h,x+w,y,SOLID)
            x+=w+int(r.randint(18,34)); k+=1
    if (c.fl-c.ce).max()>=18: furnish(s,c,dict(st,rail=.8),r)
def d_altar(s,c,st,r):
    """좌우가 맞는 돌기둥, 가운데에는 부서지는 다리가 놓인 구덩이"""
    n=c.x1-c.x0; h=int((c.fl-c.ce).max()); m=(c.x0+c.x1)//2
    F=flats(c,16)
    if not F: return furnish(s,c,st,r)
    a,b,y=max(F,key=lambda q:q[1]-q[0]); m=(a+b)//2; did=False
    if b-a>=26 and r.rand()<.55: w=int(r.randint(9,13)); did=pit(s,m-w//2,y,w,4,CRUMBLE)
    off=int((b-a)*r.uniform(.3,.4))
    if b-a>=30 and h>=15:
        g=int(r.randint(3,6))
        for x in(m-off-1,m+off-2):
            if ok(s,c,x-1,y-g-7,x+4,y): s.fill(x,y-g,x+3,y,SOLID)
    if h>=20 and n>=30:      # 기둥 위의 상단
        w=int(r.randint(9,15)); yy=y-int(r.randint(6,8))
        if ok(s,c,m-w//2-2,yy-7,m+w//2+3,yy+5): s.fill(m-w//2,yy,m+w//2+1,yy+2,SOLID); s.fill(m-w//2+2,yy+2,m+w//2-1,yy+3,SOLID)
def d_moon(s,c,st,r):
    """허공에 뜬 둥근 바위 몇 개"""
    P=[]
    for _ in range(60):
        if len(P)>=(c.x1-c.x0)//24: break
        w=int(r.randint(8,15)); x=int(r.randint(c.x0+5,max(c.x0+6,c.x1-w-5))); f=int(c.fl[x-c.x0:min(x-c.x0+w,len(c.fl))].min()); y=f-int(r.randint(6,14))
        if ok(s,c,x-3,y-7,x+w+3,y+6) and all(abs(x-a)>=18 for a,_ in P): s.fill(x,y,x+w,y+2,SOLID); s.fill(x+2,y+2,x+w-2,y+4,SOLID); P.append((x,y))
DECO=dict(village=d_village,factory=d_factory,rail=d_rail,altar=d_altar,moon=d_moon)

# ------------------------------------------------------------------ 머리 위 여유
ROOM=10      # 제자리에서 끝까지 뛰어도 머리가 닿지 않는 칸 수(몸 셋, 뛰는 높이 여섯, 여유 하나)
def low(s):
    """바닥에서 천장까지 ROOM칸이 안 되는 곳은 천장을 파 올린다. 위층 바닥은 두 칸은 남긴다"""
    k=s.g&15; so=np.isin(k,(SOLID,SLICK)); st=np.isin(k,(SOLID,ONEWAY)); H,W=k.shape; Z=np.zeros((H,W),bool)
    for x in range(4,W-4):
        for y in range(ROOM+4,H-3):      # y 는 발이 있는 칸
            if not st[y+1,x] or so[y,x] or so[y-1,x] or so[y-2,x]: continue
            c=y
            while c>y-ROOM and not so[c,x]: c-=1
            if c<=y-ROOM: continue
            t=c
            while t>2 and so[t-1,x]: t-=1      # 덩어리의 윗면
            lo=max(y-ROOM+1,t+2 if t>2 else 4)
            if lo<=c: Z[lo:c+1,x]=True
    Z|=np.roll(Z,1,1)|np.roll(Z,-1,1); Z&=(k==SOLID)&~s.lock
    # 파고 나서 위에 한 칸짜리 껍질이 남거나 옆방과의 벽이 뚫리는 곳은 그대로 둔다
    a=~so&~Z
    Z&=~(np.roll(a,1,0)|np.roll(a,2,0))
    for y in range(4,H-3):
        for p,q in runs1(Z[y]):
            for sd,x in((-1,p),(1,q-1)):
                n=0
                while n<3 and (not 0<=x+sd*(n+1)<W or so[y,x+sd*(n+1)]): n+=1
                if 0<n<2: Z[y,p:q]=False
    Z&=nd.binary_opening(~so|Z,np.ones((1,5)))      # 좁은 홈은 만들지 않는다
    Z[:4]=False; l,n=nd.label(Z,np.ones((3,3))); return [l==i for i in range(1,n+1)]
def thin(s):
    """머리 위에 낮게 걸린 짧은 턱은 아래에서 뚫고 올라설 수 있는 얇은 발판으로 바꾼다"""
    k=s.g&15; so=np.isin(k,(SOLID,SLICK)); H,W=k.shape; out=[]
    for y in range(6,H-6):
        for a,b in runs1((k[y]==SOLID)&~so[y-1]&~so[y-2]):
            if not 4<=b-a<=17 or s.lock[y:y+4,a:b].any(): continue
            t=np.array([next((i for i in range(1,6) if not so[y+i,x]),9) for x in range(a,b)])
            if t.max()>4: continue
            near=False      # 아래 바닥이 가까운가
            for x in range(a,b):
                f=next((i for i in range(1,ROOM+1) if y+int(t[x-a])-1+i<H and so[y+int(t[x-a])-1+i,x]),99)
                if 3<f<=ROOM: near=True; break
            if near: out.append((a,b,y,t))
    return out
def roomier(s,fine):
    def turn(L):
        if not L: return
        sv=s.g.copy()
        for a,b,y,t in L:
            for x in range(a,b): s.g[y:y+int(t[x-a]),x]&=0xf0
            s.g[y,a:b]|=ONEWAY
        if fine(): return
        s.g[:]=sv
        if len(L)>1: turn(L[:len(L)//2]); turn(L[len(L)//2:])
    turn(thin(s))
    did=[0]
    def dig(L):
        if not L: return
        sv,m=s.g.copy(),s.M.copy(); Z=np.any(L,0); s.M|=Z; s.g[Z]&=0xf0
        if fine(): did[0]+=len(L); return
        s.g[:]=sv; s.M[:]=m
        if len(L)>1: dig(L[:len(L)//2]); dig(L[len(L)//2:])
    for _ in range(3):
        did[0]=0; dig(low(s))
        if not did[0]: break
