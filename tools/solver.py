"""칸 단위 도달성 검사. 주인공 = 가로 2칸 x 세로 3칸(실제 충돌 상자보다 넉넉한 보수적 근사).
(x,y) = 왼쪽 칸, 발이 있는 칸. 실제 조작의 점프 높이·거리는 game/tests/test_moves.gd 에서 이 가정보다 큰지 확인한다."""
import numpy as np, numba as nb
CLAW,LEGS,EYE,BACK,LUNGS,ARM=1,2,4,8,16,32
AIR,SOLID,ONEWAY,SPIKE,BREAK,DOOR,ILLU,HIDDEN,SLICK,CRUMBLE=range(10); WATER,GAS=0x10,0x20
# 상태 phase: 0 땅, 1..4 상승 남은칸, 5..12 낙하 줄수, 13 벽, 14 수면, 15 수중
@nb.njit(cache=True)
def tables(g,ab):
    H,W=g.shape; so=np.zeros((H,W),np.uint8); ow=np.zeros((H,W),np.uint8); cl=np.zeros((H,W),np.uint8); bad=np.zeros((H,W),np.uint8); wa=np.zeros((H,W),np.uint8)
    for y in range(H):
        for x in range(W):
            k=g[y,x]&15
            if k==1 or k==8 or k==5 or (k==4 and not ab&32) or (k==6 and not ab&4): so[y,x]=1
            if so[y,x] and k!=8: cl[y,x]=1
            if k==2 or k==9 or (k==7 and ab&4): ow[y,x]=1
            if k==3 or (g[y,x]&0x20 and not ab&16): bad[y,x]=1
            if g[y,x]&0x10: wa[y,x]=1
    return so,ow,cl,bad,wa
@nb.njit(cache=True)
def solve(g,ab,sx,sy):
    """시작 위치들에서 닿는 (x,y) 지도. 반환 1=지나감 2=설 수 있음"""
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
                    if so[y+1,x+i] or (ow[y+1,x+i] and not ow[y,x+i]) or (ow[y+1,x+i]): st[y,x]=1
                if bad[y+1,x] and bad[y+1,x+1]: st[y,x]=0
    N=16*4; seen=np.zeros((H*W*N),np.uint8); out=np.zeros((H,W),np.uint8)
    q=np.empty(H*W*N//2+10,np.int64); qh=0; qt=0
    for i in range(len(sx)):
        s=((sy[i]*W+sx[i])*16+5)*4+3
        if not seen[s]: seen[s]=1; q[qt]=s; qt+=1
    nx=np.empty(64,np.int64); ny=np.empty(64,np.int64); np_=np.empty(64,np.int64); nf=np.empty(64,np.int64)
    claw=ab&1; legs=(ab&2)>0; back=(ab&8)>0; lungs=(ab&16)>0; full=(1 if back else 0)|(2 if legs else 0)
    while qh<qt:
        s=q[qh]; qh+=1; f=s&3; p=(s>>2)&15; c=s>>6; y=c//W; x=c%W
        if not fit[y,x]: continue
        n=0; inw=wa[y,x] and wa[y,x+1]
        # 정규화: 물, 땅, 벽
        if inw and p!=15 and p!=14:
            if lungs: p=15
            else:
                p=14
        if p>=5 and p<=12 and st[y,x]: p=0
        out[y,x]|=1
        if p==0: out[y,x]|=2; f=full
        if p==14:
            f=full; surf=not (wa[y-2,x])
            if not surf:  # 가라앉아 있으면 떠오른다
                if fit[y-1,x]: nx[n]=x;ny[n]=y-1;np_[n]=14;nf[n]=f;n+=1
            else:
                for d in(-1,1):
                    if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=14 if wa[y,x+d] or wa[y,x+d+1] else 5;nf[n]=f;n+=1
                nx[n]=x;ny[n]=y;np_[n]=4;nf[n]=f;n+=1
                if st[y,x]: nx[n]=x;ny[n]=y;np_[n]=0;nf[n]=f;n+=1
        elif p==15:
            f=full
            for dy in(-1,0,1):
                for d in(-1,0,1):
                    if (d or dy) and fit[y+dy,x+d]:
                        nx[n]=x+d;ny[n]=y+dy;nf[n]=f;np_[n]=15 if wa[y+dy,x+d] else (3 if dy<0 else 5);n+=1
        if p==0:
            for d in(-1,1):
                if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=5;nf[n]=f;n+=1
                elif fit[y-1,x+d] and fit[y-1,x]: nx[n]=x+d;ny[n]=y-1;np_[n]=5;nf[n]=f;n+=1
            nx[n]=x;ny[n]=y;np_[n]=4;nf[n]=f;n+=1
            if fit[y+1,x]: nx[n]=x;ny[n]=y+1;np_[n]=6;nf[n]=f;n+=1
        elif p>=1 and p<=4:
            if fit[y-1,x]:
                for d in(-1,0,1):
                    if fit[y-1,x+d]: nx[n]=x+d;ny[n]=y-1;np_[n]=p-1 if p>1 else 5;nf[n]=f;n+=1
            else:
                for d in(-1,0,1):
                    if fit[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=p-1 if p>1 else 5;nf[n]=f;n+=1
        elif p>=5 and p<=12:
            hz=1 if p in(5,6,8,10,12) else 0
            if fit[y+1,x] and not st[y,x]:
                np2=p+1 if p<12 else 11
                nx[n]=x;ny[n]=y+1;np_[n]=np2;nf[n]=f;n+=1
                if hz:
                    for d in(-1,1):
                        if fit[y,x+d] and fit[y+1,x+d]: nx[n]=x+d;ny[n]=y+1;np_[n]=np2;nf[n]=f;n+=1
            if hz:
                for d in(-1,1):
                    if fit[y,x+d] and st[y,x+d]: nx[n]=x+d;ny[n]=y;np_[n]=0;nf[n]=f;n+=1
        if p<=13 and p!=0:
            if f&1: nx[n]=x;ny[n]=y;np_[n]=3;nf[n]=f&2;n+=1
            if claw and not inw:
                for d,cx in((-1,x-1),(1,x+2)):
                    if cl[y,cx] and cl[y-1,cx]:
                        nx[n]=x;ny[n]=y;np_[n]=13;nf[n]=full;n+=1
        if p==13:
            for d,cx in((-1,x-1),(1,x+2)):
                if cl[y,cx] or cl[y-1,cx]:
                    if fit[y-1,x]:
                        nx[n]=x;ny[n]=y-1;nf[n]=full;np_[n]=13 if (cl[y-1,cx]) else 2;n+=1
                    if fit[y+1,x]: nx[n]=x;ny[n]=y+1;np_[n]=13 if cl[y+1,cx] else 5;nf[n]=full;n+=1
                    nx[n]=x;ny[n]=y;np_[n]=4;nf[n]=full;n+=1
        if (f&2) and p!=14 and p!=15:
            for d in(-1,1):
                for k in range(1,8):
                    if not fit[y,x+d*k]: break
                    nx[n]=x+d*k;ny[n]=y;np_[n]=5;nf[n]=f&1;n+=1
        for i in range(n):
            if ny[i]<3 or ny[i]>=H-1 or nx[i]<1 or nx[i]>=W-2: continue
            t=((ny[i]*W+nx[i])*16+np_[i])*4+nf[i]
            if not seen[t] and qt<len(q): seen[t]=1; q[qt]=t; qt+=1
    return out
