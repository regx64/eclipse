"""새 그림 도구: 검은 실루엣 + 가는 잉크 선 + 안개 빛. 지역마다 한 색조만 쓴다. (skia)"""
import skia, numpy as np, math
def C(h,a=1.):
    h=h.lstrip('#'); return skia.Color4f(int(h[0:2],16)/255,int(h[2:4],16)/255,int(h[4:6],16)/255,a)
def mix(a,b,t):
    a,b=a.lstrip('#'),b.lstrip('#'); return ''.join('%02x'%int(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t)) for i in(0,2,4))
def spline(p,closed=False,n=10):
    p=[np.array(q,float) for q in p]; N=len(p); o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(p[(i+k)%N] if closed else p[min(max(i+k,0),N-1)] for k in(-1,0,1,2))
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return np.array(o)
def spiral(x,y,r,turns=1.4,a0=0.,d=1,n=40,k=.12):
    """바깥에서 안으로 감기는 덩굴 끝"""
    t=np.linspace(0,1,n); rr=r*(1-t*(1-k)); a=a0+d*t*turns*2*np.pi; cx,cy=x-r*np.cos(a0),y-r*np.sin(a0); return np.stack([cx+rr*np.cos(a),cy+rr*np.sin(a)],1)
class Ink:
    def __init__(s,w,h,seed=0,scale=1.):
        s.w,s.h=w,h; s.sf=skia.Surface.MakeRasterN32Premul(int(w*scale),int(h*scale)); s.c=s.sf.getCanvas(); s.c.scale(scale,scale); s.r=np.random.RandomState(seed)
    def P(s,pts,closed=True):
        p=skia.Path(); p.addPoly([skia.Point(float(x),float(y)) for x,y in pts],closed); return p
    def paint(s,c,a=1.,blur=0,mode=None,sh=None):
        q=skia.Paint(AntiAlias=True)
        if sh is not None: q.setShader(sh); q.setAlphaf(a)
        else: q.setColor4f(C(c,a))
        if blur: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
        if mode: q.setBlendMode(mode)
        return q
    def grad(s,p0,p1,cols,pos=None): return skia.GradientShader.MakeLinear([skia.Point(*p0),skia.Point(*p1)],[C(c,a).toColor() for c,a in cols],pos)
    def fill(s,pts,c,a=1.,blur=0,sh=None,mode=None): s.c.drawPath(pts if isinstance(pts,skia.Path) else s.P(pts),s.paint(c,a,blur,mode,sh))
    def line(s,pts,w,c,a=1.,t0=.0,t1=.0,wob=.12,blur=0,mode=None):
        """굵기가 변하는 붓펜 선. t0,t1 = 양 끝 굵기 비율"""
        p=np.asarray(pts,float); 
        if len(p)<2: return
        d=np.gradient(p,axis=0); L=np.hypot(*d.T)+1e-6; n=np.stack([-d[:,1]/L,d[:,0]/L],1); q=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]); q/=q[-1]+1e-9
        f=np.sin(np.pi*np.clip(q,0,1))**.6; th=np.where(q<.5,t0+(1-t0)*f,t1+(1-t1)*f); ph=s.r.rand()*6; th=th*(1+wob*np.sin(q*9+ph)+wob*.5*np.sin(q*23+ph*2)); o=n*(w/2*th)[:,None]
        s.c.drawPath(s.P(np.concatenate([p+o,(p-o)[::-1]])),s.paint(c,a,blur,mode))
        if a>=1 and w>5:   # 굵은 선은 끝을 둥글게
            for i in(0,-1):
                if th[i]*w>3: s.c.drawCircle(float(p[i][0]),float(p[i][1]),float(th[i]*w/2),s.paint(c,a,blur,mode))
    def outline(s,pts,w,c,a=1.,wob=.22):
        p=np.asarray(pts,float); p=np.concatenate([p,p[:1]]); s.line(p,w,c,a,1,1,wob)
    def glow(s,x,y,r,c,a=.6,mode=skia.BlendMode.kPlus,sq=1.):
        q=skia.Paint(AntiAlias=True); q.setBlendMode(mode); q.setShader(skia.GradientShader.MakeRadial(skia.Point(0,0),r,[C(c,a).toColor(),C(c,a*.42).toColor(),C(c,a*.12).toColor(),C(c,0).toColor()],[0,.25,.6,1])); s.c.save(); s.c.translate(x,y); s.c.scale(1,sq); s.c.drawCircle(0,0,r,q); s.c.restore()
    def clip(s,pts): s.c.save(); s.c.clipPath(s.P(pts),skia.ClipOp.kIntersect,True)
    def rest(s): s.c.restore()
    def arr(s): return s.sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    def img(s): return s.sf.makeImageSnapshot()
    def save(s,f): s.img().save(f,skia.kPNG)
def ell(x,y,a,b,n=48,a0=0,a1=2*np.pi): t=np.linspace(a0,a1,n,endpoint=abs(a1-a0)<6.28); return np.stack([x+a*np.cos(t),y+b*np.sin(t)],1)
