"""수채 물감 + 거친 판화 윤곽선 그림 도구. 모든 그림이 이 파일의 기준(윤곽선 굵기, 번짐, 종이결)을 함께 쓴다."""
import cv2, numpy as np
SS=2                      # 내부 2배 해상도로 그린 뒤 줄인다
INK=np.array([26,20,24],float)/255
def hexc(s): return np.array([int(s[i:i+2],16) for i in (0,2,4)],float)/255
def col(c): return hexc(c) if isinstance(c,str) else np.asarray(c,float)
def mixc(a,b,t): return col(a)*(1-t)+col(b)*t
_nc={}
def noise(h,w,cell,seed,octs=3):
    """부드러운 잡음 0~1"""
    key=(h,w,round(cell,2),seed,octs)
    if key in _nc: return _nc[key]
    r=np.random.RandomState(seed); out=np.zeros((h,w),np.float32); a=1.;t=0
    for o in range(octs):
        c=max(cell/2**o,1.01); gh,gw=int(h/c)+4,int(w/c)+4
        g=r.rand(gh,gw).astype(np.float32); big=cv2.resize(g,(int(gw*c),int(gh*c)),interpolation=cv2.INTER_CUBIC)
        oy,ox=int(c),int(c); out+=a*big[oy:oy+h,ox:ox+w]; t+=a; a*=.5
    out/=t; m,s=out.mean(),out.std()+1e-6; out=np.clip(.5+(out-m)/s*.22,0,1)
    if len(_nc)>60: _nc.clear()
    _nc[key]=out; return out
def warp(m,amt,cell,seed):
    h,w=m.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    return cv2.remap(m,xx+(noise(h,w,cell,seed)-.5)*2*amt,yy+(noise(h,w,cell,seed+7)-.5)*2*amt,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
class Art:
    """premultiplied 아닌 RGBA 캔버스. 좌표는 최종 픽셀 기준."""
    def __init__(s,w,h,seed=0,bg=None):
        s.w,s.h=w,h; s.W,s.H=w*SS,h*SS; s.seed=seed; s.n=0
        s.rgb=np.zeros((s.H,s.W,3),np.float32); s.a=np.zeros((s.H,s.W),np.float32)
        if bg is not None: s.rgb[:]=col(bg); s.a[:]=1
    def _s(s): s.n+=1; return (s.seed*131+s.n*17)%100003
    def over(s,rgb,al,roi=None):
        if roi is None: roi=(slice(0,s.H),slice(0,s.W))
        al=al.astype(np.float32); A=s.a[roi]; C=s.rgb[roi]; out=al+A*(1-al); e=np.maximum(out,1e-5)[...,None]
        s.rgb[roi]=np.where(out[...,None]>1e-5,(rgb*al[...,None]+C*(A*(1-al))[...,None])/e,C); s.a[roi]=out
    def roi(s,m,pad=0):
        r=np.where(m.any(1))[0]; c=np.where(m.any(0))[0]
        if len(r)==0: return None
        return (slice(max(r[0]-pad,0),min(r[-1]+1+pad,s.H)),slice(max(c[0]-pad,0),min(c[-1]+1+pad,s.W)))
    def poly(s,pts): 
        m=np.zeros((s.H,s.W),np.uint8); p=(np.array(pts,float)*SS*16).round().astype(np.int32)
        cv2.fillPoly(m,[p],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
    def ell(s,cx,cy,rx,ry,ang=0,a0=0,a1=360):
        t=np.radians(np.linspace(a0,a1,72)); c,q=np.cos(np.radians(ang)),np.sin(np.radians(ang))
        x,y=rx*np.cos(t),ry*np.sin(t); return s.poly(np.stack([cx+x*c-y*q,cy+x*q+y*c],1))
    def line(s,pts,w):
        m=np.zeros((s.H,s.W),np.uint8); p=(np.array(pts,float)*SS*16).round().astype(np.int32)
        cv2.polylines(m,[p],False,255,max(1,int(round(w*SS))),cv2.LINE_AA,4); return m.astype(np.float32)/255
    def wash(s,m,c,var=.16,edge=.35,gran=.10,bloom=.25,grad=None,alpha=1.,wob=1.6,c2=None):
        """물감 한 겹: 농담 얼룩, 가장자리에 고인 물감, 알갱이, 번진 자국"""
        sd=s._s(); R=s.roi(m,int(wob*SS)+3)
        if R is None: return m
        mm=m[R]
        if wob:
            mm=warp(mm,wob*SS,26*SS,sd); m=np.zeros_like(m); m[R]=mm
        h,w=mm.shape
        n1=noise(h,w,70*SS,sd+1); n2=noise(h,w,14*SS,sd+2); n3=noise(h,w,1.6*SS,sd+3,2)
        d=cv2.distanceTransform((np.pad(mm,1)>.5).astype(np.uint8),cv2.DIST_L2,3)[1:-1,1:-1]/SS
        base=np.broadcast_to(col(c),(h,w,3)).copy()
        if c2 is not None: base=base*(1-n1[...,None])+col(c2)*n1[...,None]
        v=1+(n1-.5)*2*var+(n2-.5)*var*.9+(n3-.5)*2*gran
        v-=edge*np.exp(-d/2.2)*(.6+.8*n2)
        b=np.abs(n1-.55); v+=bloom*.35*np.exp(-(b/.035)**2)*(n2-.3)
        if grad is not None:
            g0,g1=grad; v*=np.linspace(g0,g1,h)[:,None]
        rgb=np.clip(base*v[...,None],0,1)
        s.over(rgb,mm*alpha,R); return m
    def ink(s,m,w=2.2,rough=.75,c=INK,gap=.12,sd=None):
        """판화처럼 굵기가 들쭉날쭉하고 군데군데 끊긴 윤곽선"""
        sd=sd or s._s(); R=s.roi(m,int(w*SS*2)+4)
        if R is None: return
        b=(m[R]>.5).astype(np.uint8); h_,w_=b.shape
        d=cv2.distanceTransform(b,cv2.DIST_L2,3)+cv2.distanceTransform(1-b,cv2.DIST_L2,3)
        n=noise(h_,w_,16*SS,sd+1,2); f=noise(h_,w_,2.2*SS,sd+2,2)
        th=w*SS*.5*(1+rough*(n-.5)*2.6)+(f-.5)*1.5*SS*rough
        al=np.clip(th-d+.8,0,1)*np.clip((n-gap*.9)/.05,0,1)
        s.over(col(c).astype(np.float32)[None,None],al,R)
    def stroke(s,pts,w=2.,c=INK,taper=True,al=1.,rough=.8):
        """끝이 가늘어지는 조각칼 자국"""
        p=np.array(pts,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        if L[-1]<.5: return
        n=max(int(L[-1]/2),3); t=np.linspace(0,L[-1],n); x,y=np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])
        r=np.random.RandomState(s._s()); u=t/L[-1]
        ww=w*(np.sin(np.pi*np.clip(u*.94+.05,0,1))**.55 if taper else np.ones(n)); ww=ww*(1+rough*(r.rand(n)-.5)*.7)
        dx,dy=np.gradient(x),np.gradient(y); q=np.hypot(dx,dy)+1e-6; nx,ny=-dy/q,dx/q
        P=np.r_[np.c_[x+nx*ww/2,y+ny*ww/2],np.c_[x-nx*ww/2,y-ny*ww/2][::-1]]
        m=s.poly(P); R=s.roi(m)
        if R: s.over(col(c).astype(np.float32)[None,None],m[R]*al,R)
    def hatch(s,m,ang=55,gap=7,w=1.5,al=.8,side=(.8,.6),depth=.5,c=INK):
        """그늘진 쪽에만 넣는 빗금"""
        R=s.roi(m>.5)
        if R is None: return
        mm=m[R]; h,w0=mm.shape
        yy,xx=np.mgrid[0:h,0:w0].astype(np.float32)
        sh=side[0]*(xx/w0-.5)+side[1]*(yy/h-.5)
        sd=s._s(); n=noise(h,w0,24*SS,sd,2); a=np.radians(ang)
        t=(xx*np.cos(a)+yy*np.sin(a)+(n-.5)*10*SS)/(gap*SS); fr=np.abs(t-np.round(t))*gap*SS
        k=np.clip((sh-(.5-depth)+(n-.5)*.5)/.35,0,1); f=noise(h,w0,2.4*SS,sd+3,2)
        th=w*SS*.62*k+(f-.5)*1.1*SS
        s.over(col(c).astype(np.float32)[None,None],np.clip(th-fr+.5,0,1)*(mm>.5)*al*(k>.02),R)
    def shape(s,m,c,ink=2.2,hatch=True,**k):
        hk={a:k.pop(a) for a in ('ang','gap','depth','side','hal') if a in k}
        if 'hal' in hk: hk['al']=hk.pop('hal')
        m2=s.wash(m,c,**k)
        if hatch: s.hatch(m2,**hk)
        if ink: s.ink(m2,ink)
        return m2
    def glow(s,cx,cy,r,c,al=.6):
        yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32); d=np.hypot(xx/SS-cx,yy/SS-cy)/r
        s.over(col(c).astype(np.float32)[None,None],np.clip(1-d,0,1)**2*al)
    def rect(s,x,y,w,h,j=0):
        r=np.random.RandomState(s._s()); q=np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],float)
        return s.poly(q+(r.rand(4,2)-.5)*2*j)
    def out(s,paper=.05):
        rgb=s.rgb
        if paper: 
            n=noise(s.H,s.W,2.*SS,991,2); rgb=np.clip(rgb*(1+(n-.5)[...,None]*2*paper),0,1)
        pm=np.dstack([rgb*s.a[...,None],s.a]); pm=cv2.resize(pm,(s.w,s.h),interpolation=cv2.INTER_AREA)
        a=pm[...,3:]; rgb=np.where(a>1e-4,pm[...,:3]/np.maximum(a,1e-4),0)
        return (np.dstack([rgb,a]).clip(0,1)*255).round().astype(np.uint8)
    def save(s,p,q=None,**k): save(p,s.out(**k),q)
def save(p,im,q=None):
    import os; from PIL import Image
    os.makedirs(os.path.dirname(os.path.abspath(p)),exist_ok=True); i=Image.fromarray(im)
    if im.ndim==3 and im.shape[2]==4 and im[...,3].min()==255: i=i.convert('RGB')
    if p.endswith('.webp'): i.save(p,lossless=q is None,quality=q or 80,method=4)
    else: i.save(p,optimize=True)
def curve(pts,n=12,closed=False):
    """점을 부드러운 곡선으로 (Catmull-Rom)"""
    p=np.array(pts,float); N=len(p); out=[]
    rng=range(N) if closed else range(N-1)
    for i in rng:
        a,b,c,d=(p[(i-1)%N],p[i],p[(i+1)%N],p[(i+2)%N]) if closed else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,N-1)])
        for t in np.linspace(0,1,n,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: out.append(p[-1])
    return np.array(out)
