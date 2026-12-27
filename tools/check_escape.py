"""막힘 검산: 능력이 없을 때 실제 게임과 같은 물리(중력, 빠르기, 충돌 상자)로 움직여 보고,
설 수 있는 모든 자리에서 어느 문으로든 나갈 수 있는지 본다. solver.py 의 칸 단위 근사와는 따로 만든 것이다.
숫자는 game/src/player.gd 와 같아야 한다. 쓰는 법: python check_escape.py [V01,V05,...]"""
import json,sys,zlib,base64,os,re
import numpy as np, numba as nb
from multiprocessing import Pool
from solver import runs1
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=24.0; HW=14.0; HT=66.0; DT=1/60
src=open(f'{ROOT}/game/src/player.gd').read(); K={k:float(re.search(rf'const {k}:=([\d.]+)',src)[1]) for k in('RUN','G0','FALL','JV','CAP')}
RUN,G0,FALL,JV,CAP=(K[k] for k in('RUN','G0','FALL','JV','CAP'))
@nb.njit(cache=True)
def solid(F,x,y0,y1):
    cx=int(np.floor(x/S))
    for cy in range(int(np.floor(y0/S)),int(np.floor(y1/S))+1):
        if cx<0 or cy<0 or cx>=F.shape[1] or cy>=F.shape[0] or F[cy,cx]&1: return True
    return False
@nb.njit(cache=True)
def row(F,x,y):
    cy=int(np.floor(y/S))
    for cx in range(int(np.floor((x-HW+1)/S)),int(np.floor((x+HW-1)/S))+1):
        if cx<0 or cy<0 or cx>=F.shape[1] or cy>=F.shape[0] or F[cy,cx]&1: return True
    return False
@nb.njit(cache=True)
def step(F,x,y,vx,vy,gr,ax,jump,cut,drop):
    vy=min(vy+G0*(FALL if vy>0 else 1.0)*DT,CAP); d=ax*RUN-vx; m=(3000.0 if gr else 2300.0)*DT; vx=vx+min(max(d,-m),m)
    if jump and gr: vy=-JV
    if cut and vy<-150: vy=-150.0
    dx=vx*DT; dy=vy*DT; n=max(1,int(np.ceil(max(abs(dx),abs(dy))/14))); dx/=n; dy/=n; was=gr; gr=False
    for i in range(n):
        if dx!=0:
            s=1.0 if dx>0 else -1.0; e=x+dx+s*HW
            if solid(F,e,y-HT+1,y-1):
                if (was or gr) and not solid(F,e,y-HT-S+1,y-S-1) and not row(F,x,y-S-HT+1): y-=S; x+=dx
                else: x=(np.floor(e/S)*S-HW-.01) if dx>0 else (np.floor(e/S)*S+S+HW+.01); vx=0.0; dx=0.0
            else: x+=dx
        if dy<0:
            if row(F,x,y+dy-HT): y=np.floor((y+dy-HT)/S)*S+S+HT+.01; vy=0.0; dy=0.0
            else: y+=dy
        else:
            ny=y+dy; cy=int(np.floor((ny+.5)/S)); hit=False
            for cx in range(int(np.floor((x-HW+1)/S)),int(np.floor((x+HW-1)/S))+1):
                if cy>=F.shape[0]: continue
                q=F[cy,cx]
                if q&1 or (q&2 and not drop and y<=cy*S+1): hit=True
            if hit: y=cy*S; vy=min(vy,0.0); dy=0.0; gr=True
            else: y=ny
    return x,y,vx,vy,gr
@nb.njit(cache=True)
def hazard(F,x,y):
    for cy in range(int(np.floor((y-HT+4)/S)),int(np.floor((y-3)/S))+1):
        for cx in range(int(np.floor((x-HW+4)/S)),int(np.floor((x+HW-4)/S))+1):
            if 0<=cy<F.shape[0] and 0<=cx<F.shape[1] and F[cy,cx]&8: return True
    return False
@nb.njit(cache=True)
def explore(F,T,x0,y0,seen,stand,stop):
    """T: 1 문, 2 이미 나갈 수 있다고 확인된 땅. stop 이면 닿는 순간 끝낸다"""
    H,W=F.shape; N=4000000; q=np.empty((N,4),np.float32); m=np.empty(N,np.int8); used=np.empty(N,np.int64); top=1; nu=0; q[0,0]=x0; q[0,1]=y0; q[0,2]=0; q[0,3]=0; m[0]=1; found=False
    while top>0:
        top-=1; x,y,vx,vy=q[top]; gr=m[top]&1; hold=(m[top]>>1)&1
        for a in range(9):
            ax=float(a%3-1); j=a//3      # 0 그대로, 1 뛰기, 2 내려가기 또는 키 떼기
            if j==1 and not gr: continue
            X,Y,VX,VY,GR=float(x),float(y),float(vx),float(vy),bool(gr); h=hold; dead=False
            if j==1: h=1
            for f in range(5):
                X,Y,VX,VY,GR=step(F,X,Y,VX,VY,GR,ax,j==1 and f==0,(j==2 and not gr and h) and f==0,j==2 and gr and f<9)
                if hazard(F,X,Y): dead=True; break
                cx=int(X/S); cy=int((Y-2)/S)
                if cy<0 or cy>=H or cx<0 or cx>=W: dead=True; break
                if T[cy,cx]&1: found=True
                if GR:
                    stand[cy,cx]=1
                    if T[cy,cx]&2: found=True
            if VY>=0 or j==2: h=0
            if found and stop: top=0; break
            if dead: continue
            k=(((int(Y/8)*W*3+int(X/8))*12+min(11,int((VY+800)/140)))*3+(0 if VX<-60 else 2 if VX>60 else 1))*4+h*2+(1 if GR else 0)
            if seen[k]: continue
            seen[k]=1; used[nu]=k; nu+=1
            if top<N-1 and nu<N-10: q[top,0]=X; q[top,1]=Y; q[top,2]=VX; q[top,3]=VY; m[top]=(1 if GR else 0)|h*2; top+=1
    for i in range(nu): seen[used[i]]=0
    return found
def job(r):
    w,h=r['w'],r['h']; g=np.frombuffer(zlib.decompress(base64.b64decode(r['g'])),np.uint8).reshape(h,w)&15
    # room.gd 와 같은 성질: 1 단단함, 2 위로만, 8 가시. 능력이 없으니 부서지는 벽과 환상 벽은 막혀 있다
    F=np.zeros((h,w),np.uint8); F[np.isin(g,(1,4,5,6,8))]=1; F[np.isin(g,(2,9))]=2; F[g==3]=8
    T=np.zeros((h,w),np.uint8); seen=np.zeros(h*3*w*3*12*3*4+10,np.uint8); st=np.zeros((h,w),np.uint8); Z=np.zeros((h,w),np.uint8); junk=np.zeros((h,w),np.uint8)
    for e in r['ex']: x,y,a,b=e['rect']; b+=e['dir']=='U'; T[max(y,0):y+b,max(x,0):x+a]=1
    for e in r['ex']: explore(F,Z,(e['spawn'][0]+1)*S,(e['spawn'][1]+1)*S,seen,st,False)
    bad=[]; n=0
    for y in range(h-1,-1,-1):
        for a,b in runs1(st[y]):
            n+=1; ok=False
            for c in((a+b)//2,a,b-1):
                if explore(F,T,(c+.5)*S,(y+1)*S,seen,junk,True): ok=True; break
            if ok: T[y,a:b]|=2
            else: bad.append((int(a),int(b),y))
    return r['id'],r['name'],n,bad
if __name__=='__main__':
    R=json.load(open(f'{ROOT}/game/data/world.json'))['rooms']; NOCLAW=[k for k in R if k[0] in'VL' and k not in('L07','L08','L10','L11','L18','L19','L29','L13','L23')]
    ids=sys.argv[1].split(',') if len(sys.argv)>1 else NOCLAW; job(R[ids[0]])
    with Pool(4) as p: o=p.map(job,[R[i] for i in ids],chunksize=1)
    for i,nm,n,b in o:
        if b: print('갇힘',i,nm,n,b[:6])
    print('방',len(o),'설 자리',sum(q[2] for q in o),'갇히는 자리',sum(len(q[3]) for q in o)); sys.exit(any(q[3] for q in o))
