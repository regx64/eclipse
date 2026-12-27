"""방 안을 '크기가 다른 공간'과 그것을 잇는 짧은 통로로 만든다.
방 모양을 여러 칸으로 나누고(전부 땅으로 채운 뒤) 칸마다 공간 하나를 파낸다. 공간의 바닥과 천장은 계단처럼 높이가 달라진다.
이웃한 공간은 옆이면 문(통로), 위아래면 구멍으로 잇고, 모든 공간이 이어지게 하되 돌아가는 길을 몇 개 더 낸다."""
import numpy as np
from solver import *
# 지역마다 다른 비율: 칸의 최대/최소 크기, 벽 두께, 바닥 굴곡, 더 내는 길의 비율, 난간 비율, 섬 비율
STYLE=dict(lantern=dict(big=(66,40),small=(19,17),wall=(2,4),step=3,extra=.30,rail=.6))
HEAD=11         # 공간의 천장은 바닥에서 적어도 이만큼
def split(r,box,M,st,out):
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; m=M[y0:y1,x0:x1]
    if m.mean()<.10: return
    # 방 모양에 맞게 줄인다
    xs=np.where(m.mean(0)>.12)[0]; ys=np.where(m.mean(1)>.12)[0]
    if len(xs)<12 or len(ys)<11: return
    x0,x1,y0,y1=x0+xs[0],x0+xs[-1]+1,y0+ys[0],y0+ys[-1]+1; w,h=x1-x0,y1-y0
    (bw,bh),(sw,sh)=st['big'],st['small']; cw,ch=w>=2*sw,h>=2*sh
    lim=r.choice([.5,.75,1.0],p=[.22,.28,.50])
    if not(cw or ch) or (w<=bw*lim and h<=bh*lim): out.append((x0,y0,x1,y1)); return
    v=cw and (not ch or w/h>1.5*r.uniform(.6,1.5)); f=r.choice([r.uniform(.2,.36),r.uniform(.64,.8),r.uniform(.42,.58)])
    if v: c=x0+int(np.clip(w*f,sw,w-sw)); split(r,(x0,y0,c,y1),M,st,out); split(r,(c,y0,x1,y1),M,st,out)
    else: c=y0+int(np.clip(h*f,sh,h-sh)); split(r,(x0,y0,x1,c),M,st,out); split(r,(x0,c,x1,y1),M,st,out)
class Ch:
    """공간 하나: 열마다 천장 첫 빈칸 ce 와 바닥 첫 막힌 칸 fl"""
    def __init__(s,x0,ce,fl,seg): s.x0=x0; s.ce=ce; s.fl=fl; s.seg=seg; s.x1=x0+len(fl); s.links=[]; s.door=0
    def at(s,x): return s.ce[x-s.x0],s.fl[x-s.x0]
def chamber(r,b,M,st):
    x0,y0,x1,y1=b; a=lambda: r.randint(st['wall'][0],st['wall'][1]+1)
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
        w=int(r.randint(7,17)) if n>16 else n
        if n-i-w<6: w=n-i
        seg.append([i,i+w]); i+=w
    k=len(seg); F=[]; C=[]; lift=0
    for (i,j) in seg:
        lift=int(np.clip(lift+r.choice([-1,1])*r.randint(1,st['step']+1),0,max(0,min(st['step']+3,(H-HEAD)//2)))) if k>1 else 0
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
                    f=a.fl[x-a.x0:x-a.x0+7]; c=b.ce[x-b.x0:x-b.x0+7]; g=c.max()-f.max()
                    if f.min()==f.max() and 0<=g<=20 and all(M[f.max():c.max()+1,x:x+7].all(1)): 
                        wall=min(x-b.x0,b.x1-7-x); best.append((g*.6+wall*.35+r.rand()*3,x,int(f.max()),int(c.max())))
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
        if k=='h': x0,x1,f=q; carve(s,x0-1,f-int(r.randint(7,11)),x1+1,f)
        else: x,y0,y1=q; carve(s,x,y0,x+7,y1)
    for i,j in tun:
        a,b=sorted((cs[i],cs[j]),key=lambda c:c.fl.max()); cs[i].links.append(j); cs[j].links.append(i)      # a 가 위
        ax=a.x1-1 if b.x0>a.x0 else a.x0; f=int(a.at(ax)[1]); tx=int(np.clip(ax+(5 if b.x0>a.x0 else -5),b.x0+5,b.x1-6)); y1=int(b.at(tx)[1])
        carve(s,min(ax,tx-3),f-7,max(ax,tx+3)+1,f); carve(s,tx-3,min(f,y1)-7,tx+4,max(f,y1))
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
                    carve(s,min(x,a),f-6,max(x,a)+1,f); z=range(min(x,a)+12,max(x,a)-10,17)
                    if abs(x-a)>30:       # 긴 굴은 천장을 높이고 바닥에 낮은 단을 둔다
                        for m in z: carve(s,m,f-10,m+9,f-6); s.fill(m+2,f-1,m+7,f,SOLID)
                    break
        else:
            q=1 if d=='U' else -1; cx=x+1
            for n in range(1,90):
                a=y+q*n
                if not 3<a<s.H-4: break
                if not s.lock[a,cx] and (s.g[a,cx-3:cx+3]==AIR).all(): carve(s,cx-3,min(y-3,a),cx+3,max(y+3,a)+1); break
    for c in cs: furnish(s,c,st,r)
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
    want=int(round(n*max(0,h-13)/300)) if n>=20 and h>=17 else 0; put_=[]
    for _ in range(60):
        if len(put_)>=min(want,6): break
        w=int(r.randint(7,14)); x=int(r.randint(c.x0+4,max(c.x0+5,c.x1-w-3))); f=int(c.fl[x-c.x0:x-c.x0+w].min()); y=f-int(r.randint(6,max(7,h-6)))
        if free(x-3,y-6,x+w+3,y+5) and all(abs(y-b)>=5 and abs(y-b)*1.6+abs(x-a)>=15 for a,b in put_): put(x,y,x+w,2,SOLID); put(x+2,y+2,x+w-2,1,SOLID); put_.append((x,y))
    if h>=16 and n>=16 and r.rand()<st['rail']:
        for _ in range(10):
            w=int(r.randint(6,10)); x=int(r.randint(c.x0+1,max(c.x0+2,c.x1-w-1))); f=int(c.fl[x-c.x0:x-c.x0+w].min()); y=f-int(r.choice([6,11] if h>=20 else [6]))
            if free(x-1,y-5,x+w+1,y+5): put(x,y,x+w,1,ONEWAY); break
    if n>=26 and r.rand()<.35:
        for _ in range(8):
            w=int(r.randint(3,6)); x=int(r.randint(c.x0+8,c.x1-w-7)); f=int(c.fl[x-c.x0:x-c.x0+w].min()); g=int(r.randint(2,5))
            if free(x-3,f-g-7,x+w+3,f) and c.fl[x-c.x0:x-c.x0+w].max()==f: put(x,f-g,x+w,g,SOLID); break
