"""칸 단위 도달성 검사. 주인공 = 가로 2칸 x 세로 3칸(실제 충돌 상자보다 넉넉한 보수적 근사).
(x,y) = 왼쪽 칸, 발이 있는 칸. 실제 조작의 점프 높이·거리는 game/tests/test_moves.gd 에서 이 가정보다 큰지 확인한다.
opt=1 이면 거꾸로 넉넉하게 잡는다(관문이 능력 없이 뚫리지 않는지 볼 때)."""
import numpy as np, numba as nb
CLAW,LEGS,EYE,BACK,LUNGS,ARM=1,2,4,8,16,32
AIR,SOLID,ONEWAY,SPIKE,BREAK,DOOR,ILLU,HIDDEN,SLICK,CRUMBLE,MIRE,REED=range(12); WATER,GAS=0x10,0x20
RISE=6; DJ=4; DASH=10          # 칸: 한 번 뛰기, 두 번째 뛰기, 돌진. 다리 없이 하는 짧은 공중 대시(6칸)는 opt=1 에서만 센다
# 상태 phase: 0 땅, 1..6 상승 남은칸, 7..8 꼭대기, 9..16 낙하 줄수, 17 벽, 18 수면, 19 수중
@nb.njit(cache=True)
def tables(g,ab):
    H,W=g.shape; so=np.zeros((H,W),np.uint8); ow=np.zeros((H,W),np.uint8); cl=np.zeros((H,W),np.uint8); bad=np.zeros((H,W),np.uint8); wa=np.zeros((H,W),np.uint8)
    for y in range(H):
        for x in range(W):
            k=g[y,x]&15
            if k==1 or k==8 or k==5 or (k==4 and not ab&32) or (k==6 and not ab&4): so[y,x]=1
            if so[y,x] and k!=8: cl[y,x]=1
            if k==2 or k==9 or (k==7 and ab&4): ow[y,x]=1
            if k==3 or k==10 or k==11 or (g[y,x]&0x20 and not ab&16): bad[y,x]=1
            if g[y,x]&0x10: wa[y,x]=1
    return so,ow,cl,bad,wa
@nb.njit(cache=True)
def prep(g,ab):
    H,W=g.shape; so,ow,cl,bad,wa=tables(g,ab)
    fit=np.zeros((H,W),np.uint8); st=np.zeros((H,W),np.uint8)
    for y in range(3,H-1):
        for x in range(1,W-2):
            ok=1
            for i in range(2):
                for j in range(3):
                    if so[y-j,x+i] or bad[y-j,x+i]: ok=0
            fit[y,x]=ok
            if ok:
                for i in range(2):
                    if so[y+1,x+i] or ow[y+1,x+i]: st[y,x]=1
                if bad[y+1,x] and bad[y+1,x+1]: st[y,x]=0
    return cl,wa,fit,st
@nb.njit(cache=True)
def bfs(cl,wa,fit,st,ab,sx,sy,opt,tgt,seen,q,out):
    """tgt: 1=어떤 상태로든 닿으면, 2=땅에 서면 멈춘다. seen 은 끝날 때 비워서 돌려준다"""
    H,W=fit.shape; qh=0; qt=0; found=False
    for i in range(len(sx)):
        s=((sy[i]*W+sx[i])*32+9)*4+3
        if not seen[s]: seen[s]=1; q[qt]=s; qt+=1
    nx=np.empty(96,np.int64); ny=np.empty(96,np.int64); np_=np.empty(96,np.int64); nf=np.empty(96,np.int64)
    claw=ab&1; legs=(ab&2)>0; back=(ab&8)>0; lungs=(ab&16)>0; full=(1 if back else 0)|(2 if legs or opt else 0); far=(13 if opt else 11) if legs else 8
    while qh<qt:
        s=q[qh]; qh+=1; f=s&3; p=(s>>2)&31; c=s>>7; y=c//W; x=c%W
        if not fit[y,x]: continue
        n=0; inw=wa[y,x] and wa[y,x+1]
        if inw and p!=19 and p!=18: p=19 if lungs else 18
        if p>=7 and p<=16 and st[y,x]: p=0
        out[y,x]|=1
        if p==0: out[y,x]|=2; f=full
        if tgt[y,x]&1 or (tgt[y,x]&2 and p==0): found=True; break
        if p==18:
            f=full; surf=not (wa[y-2,x])
            if not surf:
                if fit[y-1,x]: nx[n]=x;ny[n]=y-1;np_[n]=18;nf[n]=f;n+=1
            else:
                for d in(-1,1):
                    if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=18 if wa[y,x+d] or wa[y,x+d+1] else 9;nf[n]=f;n+=1
                if fit[y-1,x] and fit[y-2,x]: nx[n]=x;ny[n]=y-2;np_[n]=2;nf[n]=f;n+=1
                if st[y,x]: nx[n]=x;ny[n]=y;np_[n]=0;nf[n]=f;n+=1
        elif p==19:
            f=full
            for dy in(-1,0,1):
                for d in(-1,0,1):
                    if (d or dy) and fit[y+dy,x+d]:
                        nx[n]=x+d;ny[n]=y+dy;nf[n]=f;np_[n]=19 if wa[y+dy,x+d] else (3 if dy<0 else 9);n+=1
        if p==0:
            for d in(-1,1):
                if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=9;nf[n]=f;n+=1
                elif fit[y-1,x+d] and fit[y-1,x]: nx[n]=x+d;ny[n]=y-1;np_[n]=9;nf[n]=f;n+=1
            if fit[y-1,x]:
                nx[n]=x;ny[n]=y-1;np_[n]=6 if opt else 5;nf[n]=f;n+=1
                if opt:
                    for d in(-1,1):
                        if fit[y-1,x+d]: nx[n]=x+d;ny[n]=y-1;np_[n]=6;nf[n]=f;n+=1
            if fit[y+1,x]: nx[n]=x;ny[n]=y+1;np_[n]=10;nf[n]=f;n+=1
        elif p>=1 and p<=6:
            if fit[y-1,x]:
                np2=p-1 if p>1 else 7
                nx[n]=x;ny[n]=y-1;np_[n]=np2;nf[n]=f;n+=1
                if opt or p!=4:
                    for d in(-1,1):
                        if fit[y-1,x+d]: nx[n]=x+d;ny[n]=y-1;np_[n]=np2;nf[n]=f;n+=1
            nx[n]=x;ny[n]=y;np_[n]=9;nf[n]=f;n+=1
        elif p==7 or p==8:
            for d in(-1,1):
                if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=p+1;nf[n]=f;n+=1
            nx[n]=x;ny[n]=y;np_[n]=9;nf[n]=f;n+=1
        elif p>=9 and p<=16:
            hz=1 if opt or p in(9,10,11,13,15) else 0
            if fit[y+1,x] and not st[y,x]:
                np2=p+1 if p<16 else 15
                nx[n]=x;ny[n]=y+1;np_[n]=np2;nf[n]=f;n+=1
                if hz:
                    for d in(-1,1):
                        if fit[y,x+d] and fit[y+1,x+d]: nx[n]=x+d;ny[n]=y+1;np_[n]=np2;nf[n]=f;n+=1
            if hz:
                for d in(-1,1):
                    if fit[y,x+d] and st[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=0;nf[n]=f;n+=1
        if p<=17 and p!=0:
            if f&1: nx[n]=x;ny[n]=y;np_[n]=5 if opt else 4;nf[n]=f&2;n+=1
            if claw and not inw:
                for d,cx in((-1,x-1),(1,x+2)):
                    if cl[y,cx] and cl[y-1,cx]:
                        nx[n]=x;ny[n]=y;np_[n]=17;nf[n]=full;n+=1
        if p==17:
            for d,cx in((-1,x-1),(1,x+2)):
                if cl[y,cx] or cl[y-1,cx]:
                    if fit[y-1,x]:
                        nx[n]=x;ny[n]=y-1;nf[n]=full;np_[n]=17 if (cl[y-1,cx]) else 2;n+=1
                    if fit[y+1,x]: nx[n]=x;ny[n]=y+1;np_[n]=17 if cl[y+1,cx] else 9;nf[n]=full;n+=1
                    nx[n]=x;ny[n]=y;np_[n]=5;nf[n]=full;n+=1
        if (f&2) and p!=18 and p!=19:
            for d in(-1,1):
                for k in range(1,far):
                    if not fit[y,x+d*k]: break
                    nx[n]=x+d*k;ny[n]=y;np_[n]=9;nf[n]=f&1;n+=1
        for i in range(n):
            if ny[i]<3 or ny[i]>=H-1 or nx[i]<1 or nx[i]>=W-2: continue
            t=((ny[i]*W+nx[i])*32+np_[i])*4+nf[i]
            if not seen[t] and qt<len(q): seen[t]=1; q[qt]=t; qt+=1
    for i in range(qt): seen[q[i]]=0
    return found
@nb.njit(cache=True)
def solve_(g,ab,sx,sy,opt):
    H,W=g.shape; cl,wa,fit,st=prep(g,ab); out=np.zeros((H,W),np.uint8)
    bfs(cl,wa,fit,st,ab,sx,sy,opt,np.zeros((H,W),np.uint8),np.zeros(H*W*128,np.uint8),np.empty(H*W*64+10,np.int64),out); return out
def solve(g,ab,sx,sy,opt=0): return solve_(g,ab,np.asarray(sx).astype(np.int64),np.asarray(sy).astype(np.int64),opt)
def runs1(row):
    d=np.diff(np.r_[0,row.astype(int),0]); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
@nb.njit(cache=True)
def stuck_(g,ab,sx,sy,up):
    H,W=g.shape; cl,wa,fit,sta=prep(g,ab); seen=np.zeros(H*W*128,np.uint8); q=np.empty(H*W*64+10,np.int64); o=np.zeros((H,W),np.uint8); T=np.zeros((H,W),np.uint8); Z=np.zeros((H,W),np.uint8); junk=np.zeros((H,W),np.uint8)
    for i in range(len(sx)): bfs(cl,wa,fit,sta,ab,sx[i:i+1],sy[i:i+1],0,Z,seen,q,o)
    for i in range(len(sx)):
        for y in range(3 if up[i] else max(sy[i]-3,0),4 if up[i] else min(sy[i]+2,H)):
            for x in range(max(sx[i]-2,0),min(sx[i]+3,W)): T[y,x]|=1
    bad=[(0,0,0)]
    for y in range(H-1,-1,-1):
        x=0
        while x<W:
            if not o[y,x]&2: x+=1; continue
            a=x
            while x<W and o[y,x]&2: x+=1
            if bfs(cl,wa,fit,sta,ab,np.array([(a+x)//2]),np.array([y]),0,T,seen,q,junk):
                for i in range(a,x): T[y,i]|=2
            else: bad.append((a,x,y))
    return bad[1:]
def stuck(g,ab,spawns):
    # spawns: (x,y,위쪽 문인가). 위쪽 문은 머리가 방 꼭대기에 닿아야 넘어간다(main.gd 의 _exits)
    """어느 문으로 들어왔든 설 수 있게 되는 자리 가운데, 어떤 문으로도 못 나가는 자리 [(x0,x1,y)]"""
    P=np.array(spawns,np.int64); return stuck_(g,ab,P[:,0].copy(),P[:,1].copy(),P[:,2].copy())
