"""소품. 결과: game/art/props/<이름>.webp, game/data/props.json. 원점은 바닥 소품이면 아래 가운데, 매다는 것은 위 가운데, 벽 소품은 가운데"""
import sys
from art import *
PAD=26; SC=1.6; PR={}
RN=dict(v='village',l='lantern',f='factory',r='rail',w='water',o='observatory',a='altar',m='moon')
def prop(w,h,an='floor',regs='',big=0,pal_=None):
    def d(f): PR[f.__name__]=(f,w,h,an,[RN[c] for c in regs],big,pal_ or (RN[regs[0]] if regs else 'lantern')); return f
    return d
def P(z=.62,a=.95): p=dict(pal(z)); p['a']=a; p['l']=HI; p['f']=mix(p['f'],HAZE,.10); p['f2']=mix(AIR,HAZE,.55); return p
def solid(k,q,p,hi=1,w=2.6): 
    y=np.asarray(q)[:,1]; k.fill(q,'',1,sh=k.grad((0,y.min()),(0,y.max()),[(p['f2'],1),(p['f'],1),(mix(p['f'],K,.5),1)],[0,.55,1])); mottle(k,q,[HI,K],.12,8,(6,24)); k.outline(q,w,K)
def box(k,x0,y0,x1,y1,p): solid(k,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],p); k.line([(x0+1,y0+1),(x1-1,y0+1)],2.2,HI,.9,.7,.7); k.line([(x0+1.4,y0+1),(x0+1.4,y1)],1.4,HI,.5,1,.2)
# ---- 공용
def _lamp(k,on):
    p=P(); q=spline([(-22,0),(-20,-6),(-9,-10),(-6,-20),(-5,-70),(-8,-78),(8,-78),(5,-70),(6,-20),(9,-10),(20,-6),(22,0)],n=6); solid(k,q,p); k.line([(-3,-18),(-3,-72)],1.6,HI,.7)
    for y in np.arange(-66,-22,6): k.line(spline([(-5,y+2),(0,y),(5,y-2)]),1.3,HI,.45,.2,.2)
    for d in(-1,1): curl(k,d*18,-10,8,0 if d>0 else np.pi,d,2.4,HI,.8); curl(k,d*20,-84,9,0 if d>0 else np.pi,-d,3,K); curl(k,d*20,-84,9,0 if d>0 else np.pi,-d,1.4,HI,.8); leaf(k,d*5,-76,-np.pi/2+d*.9,16,K,HI)
    emblem(k,0,-44,8,p,AMB if on else HI); lantern(k,0,-106,1.7,1.1 if on else 0,0,p)
@prop(48,146)
def save_lamp(k): _lamp(k,1)
@prop(48,146)
def save_lamp_off(k): _lamp(k,0)
@prop(30,34)
def jar(k):
    p=P(); q=spline([(-7,-33),(-6,-27),(-14,-18),(-12,-4),(-7,0),(7,0),(12,-4),(14,-18),(6,-27),(7,-33)],n=6); solid(k,q,p); k.line(ell(0,-33,7,2.4,20),2,HI,.9,1,1); k.line(spline([(-12,-18),(-10,-6)]),1.6,HI,.7); k.line(spline([(-13,-17),(0,-13),(13,-17)]),1.5,AMB,.7,.4,.4); k.line(spline([(-12,-11),(0,-7),(12,-11)]),1.3,HI,.5,.4,.4); emblem(k,0,-20,3.6,p)
@prop(16,16,'wall')
def coin(k): k.glow(0,0,16,'ffd98a',.35); k.fill(ell(0,0,7,7),'d9a84e'); k.outline(ell(0,0,7,7),2,K); k.fill(ell(1.4,-1,4.4,4.4),'fbe6ac'); k.fill(ell(2.8,-1.6,3.6,3.6),'a87428'); k.line(ell(0,0,5.8,5.8,12,np.pi,1.6*np.pi),1.2,'fff6da',.9)
@prop(34,30)
def note(k):
    k.glow(0,-12,34,'fff0c8',.28); q=[(-14,-3),(-10,-25),(13,-21),(10,0)]; k.fill(q,'d9cba8'); k.outline(q,2.2,K); [k.line([(-9+i*.6,-20+i*5),(8-i*.4,-17+i*5)],1.4,'5a4c3a',.85,.8,.4) for i in range(4)]; k.fill([(13,-21),(6,-22),(8,-15)],'a89a78')
@prop(30,34)
def relic(k): k.glow(0,-16,40,'ffd98a',.4); emblem(k,0,-17,11,P(),'ffe0a0'); k.line(spline([(-9,-26),(-14,-36),(0,-42),(14,-36),(9,-26)]),1.6,'ffe0a0',.8,.6,.6)
@prop(30,36)
def shard(k): 
    k.glow(0,-17,44,'ff6a5a',.42); q=[(0,-36),(9,-22),(6,-4),(-4,0),(-10,-14),(-6,-28)]; k.fill(q,'8e1f2c'); k.fill([(0,-36),(9,-22),(1,-15)],'ff9a86',.85); k.fill([(0,-36),(1,-15),(-6,-28)],'d8483f',.9); k.fill([(9,-22),(6,-4),(1,-15)],'b0303a'); k.outline(q,2,K); k.line([(1,-15),(-4,0)],1.4,'ffc0ae',.7)
@prop(46,44)
def crate(k):
    p=P(); box(k,-22,-42,22,0,p); k.line([(-20,-40),(20,-2)],6,p['f2'],1,1,1); k.line([(-20,-40),(20,-2)],1.5,HI,.6,.8,.8)
    for y in(-40,-3): k.line([(-22,y),(22,y)],6,p['f2'],1,1,1); k.line([(-22,y-2.6),(22,y-2.6)],1.6,HI,.8,.7,.7)
    for x in(-18,18): k.line([(x,-42),(x,0)],5,p['f2'],1,1,1); [k.fill(ell(x,y,1.3,1.3,8),K) for y in(-39,-3)]
    for x in(-9,1,10): k.line([(x,-36),(x+1,-8)],1.2,HI,.3)
@prop(36,48,regs='vlfrw')
def barrel(k):
    p=P(); q=spline([(-12,-46),(-17,-34),(-17,-12),(-12,0),(12,0),(17,-12),(17,-34),(12,-46)],True,8); solid(k,q,p); [k.line(spline([(x*.7,-45),(x,-23),(x*.7,-1)]),1.3,HI,.4) for x in(-10,-4,3,9)]
    for y in(-36,-12): k.line(spline([(-16,y),(0,y+4),(16,y)]),4.4,K,1,1,1); k.line(spline([(-15,y-1),(0,y+3),(15,y-1)]),1.5,HI,.8,.4,.4)
    k.line(ell(0,-45,12,3.4,24),2,HI,.9,1,1)
@prop(120,110)
def boulder(k): rock(k,[(-58,0),(-54,-40),(-36,-84),(2,-106),(38,-92),(56,-46),(58,0)],P(),12); [vine(k,x,-88,40,K,HI,1,.5) for x in(-20,14)]
@prop(230,170,big=1)
def shop(k):   # 도만의 천막
    p=P(); 
    for x in(-96,96): k.line([(x,0),(x*.98,-126)],7,K,1,1,1); k.line([(x-2,0),(x*.98-2,-126)],1.6,HI,.7)
    for i in range(8): x=-112+i*28; q=spline([(x*.62,-164),(x,-118),(x+4,-104),(x+14,-98),(x+24,-104),(x+28,-118),((x+28)*.62,-164)],n=5); k.fill(q,'',1,sh=k.grad((0,-164),(0,-98),[(('7c4a3a','32406a')[i%2],1),(('4a2a26','1c2444')[i%2],1)])); k.outline(q,2.4,K); k.line(q[:12],1.4,HI,.6)
    k.line([(-72,-164),(72,-164)],6,K,1,1,1); emblem(k,0,-140,9,p,AMB); box(k,-86,-44,60,0,p); [k.line([(x,-40),(x+1,-3)],1.3,HI,.35) for x in range(-78,58,13)]; k.line([(-92,-46),(66,-46)],7,p['f2'],1,1,1); k.line([(-92,-49),(66,-49)],1.8,HI,.9)
    for x,h in((-76,20),(-62,13),(-46,24),(40,18),(52,12)): q=spline([(x-3,-50-h),(x-7,-50-h*.5),(x-5,-50),(x+5,-50),(x+7,-50-h*.5),(x+3,-50-h)],n=5); solid(k,q,p,w=1.8); k.line([(x-5,-52),(x-5,-50-h*.5)],1.1,HI,.7)
    for x,s in((-70,.8),(-30,1),(30,.9),(76,.75)): lantern(k,x,-82,s,1,14,p)
    k.line([(-92,-110),(92,-110)],2,K,1,1,1)
@prop(300,150,big=1,pal_='rail')
def station(k):
    p=P(); 
    for x in(-120,0,120): k.line([(x,0),(x,-118)],8,K,1,1,1); k.line([(x-2,0),(x-2,-118)],1.7,HI,.7); [curl(k,x+d*18,-106,12,0 if d>0 else np.pi,d,3,K) or curl(k,x+d*18,-106,12,0 if d>0 else np.pi,d,1.4,HI,.7) for d in(-1,1)]
    q=spline([(-150,-112),(-110,-126),(0,-146),(110,-126),(150,-112)]); q=np.concatenate([q,[(146,-104),(-146,-104)]]); solid(k,q,p); [k.line([(x,-105),(x+3,-96),(x+6,-105)],1.6,HI,.7,1,1) for x in range(-142,140,9)]
    box(k,-54,-94,54,-70,p); emblem(k,-38,-82,6,p,AMB); [k.line([(-22+i*13,-82),(-14+i*13,-82)],3,HI,.7) for i in range(5)]
    for x in(-60,60): lantern(k,x,-80,.95,1,14,p)
    box(k,-100,-22,-30,-16,p); [k.line([(x,-16),(x,0)],4,K,1,1,1) for x in(-94,-36)]
@prop(96,86,regs='')
def well(k):
    p=P(); 
    for d in(-1,1): k.line([(d*36,-30),(d*32,-78)],7,K,1,1,1); k.line([(d*36-2,-30),(d*32-2,-78)],1.6,HI,.7)
    q=spline([(-48,-66),(-26,-76),(0,-90),(26,-76),(48,-66)]); k.fill(np.concatenate([q,[(0,-68)]]),K); k.line(q,2.2,HI,.9); k.line([(0,-74),(0,-44)],1.6,HI,.7); box(k,-42,-34,42,0,p); bricks(k,0,-30,76,30,p,30); k.line([(-46,-35),(46,-35)],7,p['f2'],1,1,1); k.line([(-46,-38),(46,-38)],1.8,HI,.9)
@prop(48,144,pal_='altar')
def irondoor(k):
    p=P(); box(k,-24,-144,24,0,p); [k.line([(-24,y),(24,y)],6,K,1,1,1) or k.line([(-24,y-2),(24,y-2)],1.5,HI,.8) or [k.fill(ell(x,y,2,2,8),HI,.8) for x in(-18,-6,6,18)] for y in(-134,-72,-10)]; emblem(k,0,-104,11,p); [k.line([(x,-64),(x,-18)],1.6,HI,.5) for x in(-12,0,12)]; k.outline(ell(14,-86,4,5),2,HI)
@prop(48,144)
def crackwall(k): k.fill([(-24,-144),(24,-144),(24,0),(-24,0)],K,.01)
# ---- 고향 마을
@prop(204,262,regs='v',big=1)
def cottage(k): house(k,0,2,122,92,P(.5,.85),.75,.0)
@prop(120,46,regs='v')
def fence(k):
    p=P(); [k.line([(-58,y),(58,y+3)],5,K,1,1,1) or k.line([(-58,y-1.6),(58,y+1.4)],1.4,HI,.7) for y in(-32,-14)]
    for i,x in enumerate(range(-52,60,17)): d=k.r.uniform(-3,3); q=[(x-4,0),(x-4+d,-40),(x+d,-47),(x+4+d,-40),(x+4,0)]; solid(k,q,p,w=2); k.line([(x-2.6,-2),(x-2.6+d,-38)],1.4,HI,.7)
@prop(120,80,regs='v')
def haycart(k): 
    p=P(); q=spline([(-50,-34),(-44,-62),(-14,-78),(20,-74),(46,-56),(50,-34)],n=8); k.fill(q,'5c4a34'); k.outline(q,2.4,K); hatch(k,q,26,4,'e0c08a',.7,1); k.line([(-56,-34),(60,-30)],8,K,1,1,1); k.line([(-56,-37),(60,-33)],1.7,HI,.8); [gear_w(k,x,-17,17,p) for x in(-26,26)]
def gear_w(k,x,y,r,p): 
    k.outline(ell(x,y,r,r),4.4,K); k.outline(ell(x,y,r,r),1.4,HI,.8); [k.line([(x,y),(x+r*np.cos(t),y+r*np.sin(t))],3,K,1,1,1) or k.line([(x,y),(x+r*np.cos(t),y+r*np.sin(t))],1.1,HI,.6) for t in np.linspace(0,6.28,8,endpoint=False)]; k.fill(ell(x,y,4,4),K); k.outline(ell(x,y,4,4),1.3,HI,.9)
@prop(110,70,regs='v')
def ritetable(k):
    p=P(); box(k,-48,-34,48,-27,p); [k.line([(x,-28),(x*1.05,0)],6,K,1,1,1) or k.line([(x-1.6,-28),(x*1.05-1.6,0)],1.4,HI,.6) for x in(-40,40)]; c=spline([(-30,-34),(-34,-18),(-24,-10),(-10,-16),(0,-8),(12,-16),(24,-10),(33,-18),(30,-34)],n=6); k.fill(c,'5a3040'); k.outline(c,2,K); emblem(k,0,-23,6,p,AMB)
    for x,h in((-36,16),(-24,10),(26,12),(38,18)): k.line([(x,-34),(x,-34-h)],5,'d8ccb0',1,1,1,.05); k.glow(x,-40-h,20,AMB,.5); k.fill(spline([(x,-35-h),(x-2.6,-39-h),(x,-46-h),(x+2.6,-39-h)],True),HOT)
    q=spline([(-12,-46),(-8,-36),(8,-36),(12,-46)],n=6); solid(k,q,p,w=2); k.line([(-12,-46),(12,-46)],1.8,HI,.9)
@prop(70,42,regs='vlo')
def pots(k): 
    k.c.save(); k.c.translate(-18,0); jar(k); k.c.restore(); k.c.save(); k.c.translate(16,0); k.c.scale(1.2,1.2); jar(k); k.c.restore(); fern(k,17,-36,22,1,K,HI,.7); fern(k,15,-36,18,-1,K,HI,.7)
@prop(170,80,'ceil','vl')
def laundry(k):
    t=np.linspace(0,1,30); xs=-84+168*t; ys=2+22*4*t*(1-t); k.line(np.stack([xs,ys],1),2.4,K,1,1,1); k.line(np.stack([xs,ys-1],1),1,HI,.6,1,1)
    for u,c in((.14,'6a5a78'),(.32,'8a7058'),(.52,'4e5c86'),(.70,'7a4a54'),(.87,'6a6a7a')):
        x,y=np.interp(u,t,xs),np.interp(u,t,ys); w,h=k.r.uniform(18,28),k.r.uniform(28,48); q=spline([(x-w/2,y),(x-w*.54,y+h*.5),(x-w*.44,y+h),(x,y+h-4),(x+w*.46,y+h+2),(x+w*.54,y+h*.5),(x+w/2,y)],n=5); k.fill(q,'',1,sh=k.grad((0,y),(0,y+h),[(c,1),(mix(c,K,.55),1)])); k.outline(q,2,K); hatch(k,[(x-w*.4,y+2),(x+w*.4,y+2)],h*.55,5,HI,.45,1)
@prop(36,90,'ceil','lv')
def hanglamp(k): lantern(k,0,56,1.15,1,36,P())
@prop(96,176,regs='l')
def streetlamp(k): lamppost(k,-26,0,168,1.05,P(),1,1)
@prop(170,130,regs='l',big=1)
def stall(k):
    p=P(); [k.line([(x,0),(x,-98)],6,K,1,1,1) or k.line([(x-2,0),(x-2,-98)],1.5,HI,.7) for x in(-68,68)]
    for i in range(6): x=-84+i*28; q=spline([(x*.8,-126),(x,-94),(x+6,-84),(x+14,-80),(x+22,-84),(x+28,-94),((x+28)*.8,-126)],n=5); k.fill(q,('39508c','1a2648')[i%2]); k.outline(q,2.2,K); k.line(q[:10],1.3,HI,.6)
    box(k,-74,-42,74,-8,p); [k.line([(x,-38),(x,-11)],1.2,HI,.35) for x in range(-66,70,12)]; k.line([(-80,-44),(80,-44)],6,p['f2'],1,1,1); k.line([(-80,-47),(80,-47)],1.7,HI,.9)
    for x in range(-60,64,14): k.fill(ell(x,-52,6,5.4,16),k.r.choice(['a4703a','6a7a4a','8a4a40'])); k.outline(ell(x,-52,6,5.4,16),1.6,K); k.line(ell(x,-52,4,3.6,8,np.pi,1.6*np.pi),1,HI,.8)
    lantern(k,0,-68,.85,1,10,p)
@prop(212,366,regs='l',big=1)
def tenement(k): house(k,0,2,126,182,P(.5,.85),.6,.0)
@prop(40,54,'wall','l')
def poster(k): q=[(-17,-24),(16,-26),(18,22),(5,20),(-1,26),(-16,23)]; k.fill(q,'8d86a0'); k.outline(q,2,K); emblem(k,0,-8,8,dict(f='8d86a0',a=1),'2a2440'); [k.line([(-11,8+i*5),(11-i*3,7+i*5)],1.8,'2a2440',.8,.8,.4) for i in range(3)]
# ---- 증기 공장
@prop(150,150,regs='f',big=1)
def boiler(k):
    p=P(); q=spline([(-58,-14),(-64,-60),(-50,-104),(0,-122),(50,-104),(64,-60),(58,-14)],n=8); solid(k,np.concatenate([q,[(58,-10),(-58,-10)]]),p); pipe(k,[(26,-112),(26,-140),(74,-140)],14,p,50)
    for y in(-94,-32): k.line(spline([(-58,y),(0,y+8),(58,y)]),5,K,1,1,1); k.line(spline([(-58,y-2),(0,y+6),(58,y-2)]),1.5,HI,.8); [k.fill(ell(x,y+7*(1-(x/58)**2),1.8,1.8,8),HI,.9) for x in range(-50,54,14)]
    k.glow(0,-46,70,AMB,.5); m=ell(0,-48,20,17); k.fill(m,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(0,-42),22,[C(HOT).toColor(),C('ff9a3e').toColor(),C('8a2f14').toColor()],[0,.45,1])); [k.line([(x,-64),(x,-32)],3.4,K,1,1,1) for x in(-10,0,10)]; k.outline(m,5,K); k.outline(m,1.5,HI,.8); gauge_(k,-26,-84,11,p,.8,True); [k.line([(x,-12),(x*1.1,0)],9,K,1,1,1) for x in(-44,44)]; k.line(spline([(-56,-20),(-61,-60),(-48,-100),(-20,-116)]),1.8,HI,.8,.1,.1)
@prop(110,110,'wall','f')
def wallgear(k): p=P(.5,.8); gear(k,-10,8,42,p,sp=5); gear(k,34,-32,22,p,sp=4)
@prop(56,70,regs='f')
def valve(k): p=P(); pipe(k,[(0,0),(0,-40)],14,p,26); gear_w(k,0,-50,19,p); k.outline(ell(0,-50,19,19),2,AMB,.6)
@prop(60,120,'ceil','fr')
def pipedrop(k): p=P(); pipe(k,[(-12,-4),(-12,70),(14,70),(14,104)],14,p,40); k.fill([(4,102),(24,102),(26,112),(2,112)],K); k.line([(4,103),(24,103)],1.5,HI,.8)
@prop(110,44,regs='f')
def coalheap(k):
    for _ in range(40): x=k.r.normal(0,24); x=np.clip(x,-48,48); y=-k.r.uniform(0,1)*34*(1-(abs(x)/54)**1.4); s=k.r.uniform(5,10); q=[(x+s*np.cos(a),y-3+s*.8*np.sin(a)) for a in np.linspace(0,6.28,6,endpoint=False)+k.r.rand()]; k.fill(q,mix(K,AIR,.6)); k.outline(q,1.6,K); k.line(q[3:6],1.3,HI,.6); k.r.rand()<.12 and k.glow(x,y,14,AMB,.6)
# ---- 끊긴 철로
@prop(300,130,regs='r',big=1)
def traincar(k):
    p=P(); q=spline([(-140,-22),(-142,-96),(-130,-112),(130,-116),(144,-100),(140,-24)],n=5); solid(k,np.concatenate([q,[(140,-20),(-140,-20)]]),p); k.line([(-146,-112),(146,-117)],8,K,1,1,1); k.line([(-146,-115),(146,-120)],1.8,HI,.9)
    for i,x in enumerate(range(-112,120,45)): b=[(x-14,-54),(x-14,-88),(x+14,-89),(x+14,-54)]; on=i==3; k.fill(b,'c98a48' if on else K); on and k.glow(x,-70,50,AMB,.3); k.outline(b,1.8,HI,.8); k.line([(x,-54),(x,-88)],1.6,K if on else HI,.7,1,1); i==1 and [k.line([(x-10,-58),(x+u,-84)],1.3,HI,.7) for u in(0,8,-6)]
    k.line([(-140,-44),(140,-44)],1.6,HI,.6,1,1); [k.line([(x,-42),(x,-24)],1.2,HI,.35) for x in range(-132,136,11)]; [gear_w(k,x,-13,13,p) for x in(-104,-68,68,104)]
@prop(50,160,regs='r')
def signal(k): p=P(); k.line([(0,0),(0,-150)],8,K,1,1,1); k.line([(-2.4,0),(-2.4,-150)],1.6,HI,.8); [(k.fill(ell(12,y,11,11),K),k.outline(ell(12,y,11,11),1.6,HI,.9),k.fill(ell(12,y,7,7),c),g and k.glow(12,y,46,c,.55)) for y,c,g in((-140,'ff5a44',1),(-114,'2a3a3c',0))]; q=[(-4,-92),(-24,-104),(-22,-96),(-24,-84),(-4,-82)]; solid(k,q,p,w=2); k.fill(spline([(-12,0),(-8,-10),(8,-10),(12,0)],n=4),K)
@prop(96,30,regs='r')
def sleepers(k): 
    p=P(); [box(k,x,y-9,x+w,y,p) or [k.line([(x+4,y-6+i*2.4),(x+w-6,y-6+i*2.4)],1,HI,.35) for i in(0,1)] for x,y,w in((-44,0,84),(-36,-10,78),(-24,-20,56))]
@prop(110,64,regs='rf')
def handcart(k): p=P(); solid(k,[(-46,-46),(48,-46),(38,-14),(-36,-14)],p); k.line([(-48,-47),(50,-47)],5,K,1,1,1); k.line([(-48,-49),(50,-49)],1.7,HI,.9); [k.line([(x,-44),(x*.84,-16)],1.3,HI,.5) for x in(-30,-12,8,28)]; [gear_w(k,x,-11,11,p) for x in(-22,22)]; [k.fill(ell(x,-50,9,7,10),K) or k.line(ell(x,-50,8,6,8,np.pi*1.1,np.pi*1.7),1.2,HI,.7) for x in(-26,-8,10,28)]
@prop(70,54,'wall','r')
def railsign(k): p=P(); k.line([(0,-30),(0,40)],6,K,1,1,1); solid(k,[(-32,-24),(24,-24),(34,-10),(24,4),(-32,4)],p); k.outline([(-28,-20),(22,-20),(30,-10),(22,0),(-28,0)],1.4,HI,.9); [k.line([(-22+i*12,-10),(-15+i*12,-10)],3,HI,.8) for i in range(4)]
# ---- 물
@prop(230,110,regs='w',big=1)
def boat(k):
    p=P(); q=spline([(-108,-62),(-84,-20),(-40,-2),(40,-2),(84,-18),(112,-70)],n=8); solid(k,np.concatenate([q,spline([(112,-70),(60,-44),(0,-38),(-60,-42),(-108,-62)],n=6)]),p); [k.line(spline([(-98+i*7,-52+i*13),(0,-28+i*11),(100-i*9,-56+i*14)]),1.5,HI,.6,.2,.2) for i in range(3)]; k.line(spline([(112,-70),(60,-44),(0,-38),(-60,-42),(-108,-62)]),4,p['f2'],1,1,1); k.line(spline([(112,-72),(60,-46),(0,-40),(-60,-44),(-108,-64)]),1.8,HI,.95); k.line([(-20,-38),(-14,-104)],6,K,1,1,.6); k.line([(-22,-38),(-16,-104)],1.4,HI,.7); [k.line(spline([(-14,-100),(x,-70),(x*1.2,-46)]),1.2,HI,.5) for x in(-70,50)]; weed(k,60,-40,40,p,3)
@prop(50,96,regs='w')
def pierpost(k): p=P(); [k.line([(x,0),(x+2,-h)],15,K,1,1,1,.05) or k.line([(x-5,0),(x-3,-h)],1.6,HI,.8) or hatch(k,[(x+5,0),(x+6,-h)],8,10,HI,.4,1) or k.fill(ell(x+2,-h,7.4,3),p['f2']) or k.outline(ell(x+2,-h,7.4,3),1.4,HI,.9) for x,h in((-10,90),(12,58))]; k.line(spline([(-16,-60),(0,-54),(20,-58)]),4,'7a6a4a',1,1,1); k.line(spline([(-16,-56),(0,-50),(20,-54)]),4,'5a4c34',1,1,1)
@prop(70,110,regs='w')
def kelp(k): [weed(k,x,0,k.r.uniform(60,108),P(),1) for x in(-22,-10,3,14,25)]
@prop(80,110,'ceil','w')
def stalactite(k): [stalac(k,x,0,w,h,P()) for x,w,h in((-24,28,60),(20,34,80),(0,40,106))]
@prop(120,100,'wall','w')
def net(k):
    f=lambda u,v:(-56+112*u+6*np.sin(v*5),-46+(84*v+18*np.sin(u*np.pi)*(.4+v*.6)))
    for i in range(12): k.line([f(i/11,v) for v in np.linspace(0,1,14)],1.6,HI,.45,1,1); k.line([f(u,i/11) for u in np.linspace(0,1,14)],1.6,HI,.45,1,1)
    [k.fill(ell(*f(u,0),5,4,12),'8a6a44') or k.outline(ell(*f(u,0),5,4,12),1.5,K) for u in(0,.25,.5,.75,1)]
# ---- 천문대
@prop(210,190,regs='o',big=1)
def telescope(k):
    p=P(); [k.line([(6,-84),(x,0)],7,K,1,1,.6) or k.line([(4,-84),(x-2,0)],1.6,HI,.8) for x in(-40,0,52)]; k.fill(ell(6,-86,13,13),K); k.outline(ell(6,-86,13,13),1.8,AMB,.9); k.c.save(); k.c.translate(6,-90); k.c.rotate(-34)
    for x0,x1,w in((-84,-30,13),(-34,34,18),(30,92,25)): q=[(x0,-w),(x1,-w),(x1,w),(x0,w)]; k.fill(q,'',1,sh=k.grad((0,-w),(0,w),[(mix(HAZE,AMB,.45),1),(p['f'],1),(K,1)])); k.outline(q,2.4,K); k.line([(x0+2,-w*.6),(x1-2,-w*.6)],1.8,'fff0c8',.8); k.line([(x1-5,-w),(x1-5,w)],1.8,AMB,.9,1,1)
    k.fill(ell(92,0,6,25),mix(HAZE,GLOW,.6)); k.outline(ell(92,0,6,25),2,AMB); k.c.restore()
@prop(110,170,regs='o')
def bookshelf(k): shelf(k,0,0,104,150,P(),5,['7a5aa8','b08a5a','4a5a9a','8a4a6a'])
@prop(110,130,regs='o')
def orrery(k): p=P(); k.fill(spline([(-26,0),(-20,-8),(-6,-12),(-4,-34),(4,-34),(6,-12),(20,-8),(26,0)],n=5),K); k.line([(-3,-12),(-3,-34)],1.5,HI,.8); p['l']=AMB; armillary(k,0,-78,44,p,1)
@prop(130,84,regs='o')
def desk(k):
    p=P(); box(k,-58,-46,58,-38,p); [box(k,x-14,-38,x+14,-2,p) or [k.line([(x-10,y),(x+10,y)],1.4,HI,.6) or k.fill(ell(x,y+5,1.7,1.7,8),AMB) for y in(-32,-20)] for x in(-42,42)]; books(k,-54,-22,-47,24,p,['7a5aa8','b08a5a','4a5a9a']); q=[(-14,-47),(-8,-55),(24,-54),(28,-47)]; k.fill(q,'d9cba8'); k.outline(q,1.8,K); lantern(k,44,-66,.75,1,0,p); k.line([(12,-52),(22,-70)],1.6,HI,.9)
@prop(130,96,'wall','o')
def starchart(k):
    p=P(); q=[(-60,-42),(60,-44),(62,40),(-58,43)]; k.fill(q,'1b1640'); k.outline(q,4,K); k.outline(q,1.6,AMB,.9); [k.line(ell(0,0,r,r*.8,50),1.2,HI,.5,1,1) for r in(14,26,38)]
    for _ in range(26): x,y=k.r.uniform(-54,54),k.r.uniform(-36,36); k.fill(ell(x,y,1.4,1.4,6),'fff0c8')
    for _ in range(4): s=[(k.r.uniform(-50,20),k.r.uniform(-30,30))]; [s.append((s[-1][0]+k.r.uniform(4,18),s[-1][1]+k.r.uniform(-12,12))) for _ in range(3)]; k.line(s,1.2,AMB,.8,1,1,0); [k.fill(ell(*c,2,2,8),'fff0c8') for c in s]
@prop(70,130,'wall','ol')
def window(k): k.glow(0,0,80,GLOW,.16); gothic(k,0,60,56,118,P(),.8)
# ---- 제단
@prop(150,230,regs='a',big=1)
def statue(k): p=P(); box(k,-56,-22,56,0,p); statue_(k,0,-20,.76,p,1)
@prop(80,60,regs='av')
def candles(k):
    for x,h,w in((-28,26,8),(-15,42,9),(-2,20,8),(12,48,10),(26,30,8)): q=spline([(x-w*.6,0),(x-w*.5,-h),(x,-h-2),(x+w*.5,-h),(x+w*.62,-h*.5),(x+w*.7,0)],n=4); k.fill(q,'',1,sh=k.grad((0,-h),(0,0),[('efe2c4',1),('6a6150',1)])); k.outline(q,1.8,K); k.glow(x,-h-8,34,AMB,.42); k.fill(spline([(x,-h-1),(x-2.8,-h-6),(x,-h-15),(x+2.8,-h-6)],True),HOT)
@prop(50,64,regs='a')
def urn(k): p=P(); q=spline([(-9,-62),(-7,-54),(-20,-38),(-15,-14),(-7,-8),(-12,0),(12,0),(7,-8),(15,-14),(20,-38),(7,-54),(9,-62)],n=6); solid(k,q,p); k.line([(-10,-62),(10,-62)],3,HI,.9); emblem(k,0,-34,7.5,p); [curl(k,d*21,-48,6,0 if d>0 else np.pi,d,2,HI,.8) for d in(-1,1)]; k.line(spline([(-17,-38),(-13,-16)]),1.5,HI,.8)
@prop(26,150,'ceil','af')
def chain(k): p=P(); p['f']=mix(K,HAZE,.3); chain_(k,0,-4,128,p,1.3); k.outline(ell(0,140,8,9),4,K); k.outline(ell(0,140,8,9),1.6,HI,.9)
@prop(110,130,regs='a')
def brokenpillar(k): p=P(); column(k,-14,-96,0,44,p); k.fill([(-60,-96),(-34,-90),(-22,-112),(-6,-94),(8,-118),(30,-90),(40,-130),(-60,-130)],K,.0); [rock(k,[(x-s,0),(x-s*.8,-s*.8),(x,-s*1.1),(x+s*.9,-s*.6),(x+s,0)],p,3) for x,s in((34,18),(50,9))]
@prop(200,220,pal_='altar',big=1)
def cagedoor(k):
    p=P(); a=np.concatenate([[(-92,0)],ell(0,-120,92,96,40,np.pi,2*np.pi),[(92,0)]]); solid(k,a,p); b=np.concatenate([[(-62,0)],ell(0,-116,62,68,40,np.pi,2*np.pi),[(62,0)]]); k.fill(b,'0a0406'); k.glow(0,-60,90,'ff5a4a',.25); k.outline(b,2.4,HI,.9); [k.line([(x,0),(x,-116-66*np.sqrt(1-(x/62)**2))],7,K,1,1,1) or k.line([(x-2,0),(x-2,-114-64*np.sqrt(1-(x/62)**2))],1.6,HI,.8) for x in(-45,-27,-9,9,27,45)]; [k.line([(-62,y),(62,y)],7,K,1,1,1) or k.line([(-62,y-2),(62,y-2)],1.6,HI,.8) for y in(-120,-50)]; emblem(k,0,-200,11,p)
    for t in np.linspace(np.pi*1.05,np.pi*1.95,15): k.line([(66*np.cos(t),-116+72*np.sin(t)),(90*np.cos(t),-120+94*np.sin(t))],1.5,HI,.6)
# ---- 붉은 달
@prop(80,90,regs='m')
def redcrystal(k):
    for x,h,w,d in((-20,46,12,-10),(18,56,13,10),(0,86,16,2)): q=[(x-w,0),(x-w*.9+d*.5,-h*.7),(x+d,-h),(x+w*.8+d*.5,-h*.66),(x+w,0)]; k.fill(q,'5a0f1c'); k.fill([q[1],q[2],(x+d*.4,-h*.4)],'ff9a8a',.6); k.fill([q[2],q[3],(x+d*.4,-h*.4)],'c83a40',.8); k.outline(q,2.2,K); k.line([q[2],(x+d*.4,-h*.4),(x,0)],1.4,'ffc8ba',.8)
    k.glow(0,-40,60,'ff5a50',.35)
def _rp(): return dict(f='2a060c',f2='6a1420',l='ff7a6a',a=.95)
@prop(110,90,regs='m')
def redroot(k): [root_(k,x,4,90,a,15,_rp()) for x,a in((-24,-1.9),(4,-1.5),(26,-1.1))]
@prop(110,140,'ceil','m')
def redvine(k): [root_(k,x,-6,130,a,13,_rp()) for x,a in((-24,1.7),(16,1.4))]
@prop(230,260,pal_='observatory',big=1)
def moonengine(k):   # 달로 올라가는 장치
    p=P(); q=spline([(-104,0),(-92,-18),(92,-18),(104,0)],n=3); solid(k,q,p); p2=dict(p,l=AMB); [k.line([(d*92,-14),(d*84,-190)],10,K,1,1,1) or k.line([(d*92-3,-14),(d*84-3,-190)],1.8,AMB,.9) for d in(-1,1)]; ring(k,0,-196,92,p2,.22,0,5); gear(k,-92,-60,34,p2,sp=5); gear(k,92,-96,26,p2,sp=4); [chain_(k,d*60,-186,-70,p2,1.1) for d in(-1,1)]; solid(k,spline([(-66,-34),(-58,-22),(58,-22),(66,-34),(60,-40),(-60,-40)],True,5),p); k.line([(-62,-40),(62,-40)],2.4,AMB,.95); emblem(k,0,-226,18,p2,AMB); k.glow(0,-226,60,AMB,.35)
@prop(120,120,'wall','')
def dial(k):   # 천구 퍼즐의 원판
    p=dict(P(),l=AMB); use('observatory'); k.fill(ell(0,0,58,58),'1b1640'); k.outline(ell(0,0,58,58),5,K); k.outline(ell(0,0,57,57),2,AMB,.95); k.outline(ell(0,0,42,42),1.5,AMB,.7)
    for i in range(12): t=i*np.pi/6; k.line([(44*np.cos(t),44*np.sin(t)),(54*np.cos(t),54*np.sin(t))],2,AMB,.9,1,1,0)
    k.fill(ell(0,0,8,8),AMB); k.fill(ell(0,0,4,4),K)
@prop(120,180,'ceil','')
def bigbell(k): use('observatory'); k.line([(0,-4),(0,20)],8,K,1,1,1); bell_(k,0,24,1.9,dict(P(),l=AMB)); k.line([(0,130),(0,176)],3,'b89a6a',1,1,1)
@prop(150,96,pal_='village',big=1)
def bed(k): p=P(); box(k,-66,-30,66,-12,p); [k.line([(x,0),(x,-h)],8,K,1,1,1) or k.line([(x-2,0),(x-2,-h)],1.6,HI,.8) for x,h in((-68,74),(68,46))]; q=spline([(-60,-30),(-56,-44),(-10,-46),(30,-50),(64,-40),(64,-14),(-20,-16),(-60,-22)],True); k.fill(q,'5a3a52'); k.outline(q,2.4,K); hatch(k,q[:36],16,8,HI,.4,1); s=spline([(-62,-32),(-60,-50),(-36,-50),(-34,-34)],True); k.fill(s,'b8b4cc'); k.outline(s,2,K)
@prop(84,64,pal_='rail')
def toolbox(k): p=P(); box(k,-30,-26,30,0,p); k.line(spline([(-14,-26),(-12,-38),(12,-38),(14,-26)]),4,K,1,1,1); k.line([(-34,-26),(34,-26)],3,HI,.8); k.line([(20,-26),(32,-50)],4,HI,.9,1,1)
# ---- 부적과 조각
GD='ffe0a0'
def _cord(k,y=-38): k.line(spline([(-1,y),(-9,y-8),(0,y-15),(9,y-8),(1,y)]),1.7,'c9a878',.95,.5,.5)
def _ch(k): k.glow(0,-18,40,'ffd98a',.34); _cord(k)
@prop(36,58)
def glass(k):
    k.glow(0,-18,42,'ffc27a',.36); q=[(-11,-6),(-14,-26),(-2,-38),(12,-28),(8,-9),(-1,0)]; k.fill(q,'8fb4d8',.75); k.fill([(-14,-26),(-2,-38),(0,-20)],'e6f3ff',.9); k.fill([(8,-9),(-1,0),(0,-20)],'4c6e9c',.9); k.fill([(-11,-6),(-14,-26),(0,-20)],'ffc98a',.45); k.outline(q,2.2,K); k.line([(-11,-24),(-3,-34)],1.4,'ffffff',.9)
@prop(36,58)
def knot(k):
    k.glow(0,-18,40,'ffd98a',.3)
    for w,c in((6.4,K),(3.6,'b4543c'),(1.1,'ffb894')):
        k.line(spline([(-3,0),(-6,-10),(9,-18),(4,-31),(-7,-27),(-8,-15),(8,-9),(9,0)]),w,c,1,.8,.8); k.line(spline([(4,-31),(-2,-42),(2,-46)]),w,c,1,.8,.8)
@prop(36,58)
def c_wick(k):
    _ch(k); k.line([(0,-36),(0,-22)],5,K,1,1,1); k.line([(0,-36),(0,-22)],2.6,'d8c49a',1,1,1)
    for d in(-1,0,1): k.line(spline([(0,-22),(d*4,-12),(d*8,-2)]),5,K,1,.9,.6); k.line(spline([(0,-22),(d*4,-12),(d*8,-2)]),2.4,'e8d6ae',1,.9,.5)
    k.line([(-5,-23),(5,-23)],3.4,'b4543c',1,1,1); k.fill(ell(0,-1,3,4),'ffb060')
@prop(36,58)
def c_shell(k):
    _ch(k); q=spline([(0,-37),(-15,-22),(-13,-7),(0,-1),(13,-7),(15,-22)],True,6); k.fill(q,'cfd6ee'); k.fill(spline([(0,-37),(-15,-22),(-13,-7),(-4,-3)],True,6),'8e9ac4',.8); [k.line(spline([(0,-36),(x*.8,-20),(x,-5)]),1.3,'4a5480',.9) for x in(-9,-4.5,0,4.5,9)]; k.outline(q,2.4,K)
@prop(36,58)
def c_wrist(k):
    _ch(k)
    for w,c in((8,K),(5,'5a78b8'),(1.2,'cfe0ff')): k.line(ell(0,-18,12,15,40),w,c,1,1,1)
    for y in(-30,-6): k.line([(-3,y-3),(3,y+3)],2,GD,1,1,1); k.line([(3,y-3),(-3,y+3)],2,GD,1,1,1)
@prop(36,58)
def c_sulfur(k):
    _ch(k); q=spline([(-5,-34),(-13,-14),(-10,-1),(10,-1),(13,-14),(5,-34)],n=6); k.fill(q,'6a5136'); k.outline(q,2.4,K); k.line([(-7,-32),(7,-32)],4,'b4543c',1,1,1); k.fill(spline([(-9,-3),(-6,-12),(0,-15),(6,-12),(9,-3)],True,6),'f2d24a'); [k.fill(ell(x,y,1.5,1.5,8),'fff3a8') for x,y in((-3,-8),(2,-11),(4,-5),(-5,-19),(5,-21))]
@prop(36,58)
def c_lead(k):
    _ch(k); q=[(-4,-36),(4,-36),(6,-29),(12,-6),(9,0),(-9,0),(-12,-6),(-6,-29)]; k.fill(q,'5b6276'); k.fill([(-4,-36),(-6,-29),(-12,-6),(-9,0),(-3,0),(-2,-36)],'9aa4bf',.85); k.outline(q,2.4,K); k.line([(-9,-12),(10,-12)],1.6,K,.8); k.line([(-3,-22),(4,-22)],1.6,GD,.9)
@prop(36,58)
def c_shade(k):
    _ch(k)
    for w,c in((7,K),(3.6,'5b4a86'),(1,'cbb8ff')): k.line(spline([(0,-37),(-13,-26),(9,-19),(-9,-10),(12,-1)]),w,c,1,.5,.2)
    k.fill(ell(12,-2,2.4,2.4,10),GD)
@prop(36,58)
def c_quilt(k):
    _ch(k); C=['b4543c','d9b87a','4d6aa6','7a9a78']
    for i in range(2):
        for j in range(2): x,y=-13+i*13,-31+j*14; k.fill([(x,y),(x+13,y),(x+13,y+14),(x,y+14)],C[(i+2*j)%4])
    q=[(-13,-31),(13,-31),(13,-3),(-13,-3)]; k.outline(q,2.4,K); k.line([(0,-30),(0,-4)],1.2,'fff0d0',.9,1,1); k.line([(-12,-17),(12,-17)],1.2,'fff0d0',.9,1,1)
@prop(36,58)
def c_glasses(k):
    _ch(k)
    for x in(-8,8): k.fill(ell(x,-18,7,7.6),'a9c8e8',.6); k.outline(ell(x,-18,7,7.6),4,K); k.outline(ell(x,-18,7,7.6),1.8,GD)
    k.line([(-2,-20),(2,-20)],2.4,GD,1,1,1); k.line([(5,-24),(9,-18),(7,-14),(12,-12)],1.5,'ffffff',1); k.line([(9,-18),(14,-21)],1.2,'ffffff',.9)
@prop(36,58)
def c_ash(k):
    _ch(k); q=spline([(-14,-22),(-11,-6),(-5,0),(5,0),(11,-6),(14,-22)],n=6); k.fill(spline([(-13,-22),(-6,-31),(2,-34),(8,-28),(13,-22)],True,6),'8d8a96'); k.fill(ell(2,-28,3,2.4),'ff8a4a',.95); k.fill(ell(-5,-25,1.8,1.5),'ffb070',.9); k.fill(q,'3e3a4c'); k.outline(q,2.4,K); k.line([(-14,-22),(14,-22)],2.4,GD,.95,.8,.8)
@prop(36,58)
def c_pole(k):
    _ch(k); k.line([(-11,-1),(11,-36)],8,K,1,1,1); k.line([(-11,-1),(11,-36)],4.6,'8a6242',1,1,1); k.line([(-11,-3),(9,-36)],1.2,'e8c090',.9)
    for u in(.2,.5,.8): x,y=-11+22*u,-1-35*u; k.line([(x-4,y-3),(x+4,y+3)],2.6,GD,1,1,1)
@prop(36,58)
def c_spring(k):
    _ch(k); z=[(0,-37)]+[((-11 if i%2 else 11),-33+i*4.6) for i in range(7)]+[(0,-1)]
    for w,c in((5.6,K),(2.8,'aeb9d4'),(1,'ffffff')): k.line(spline(z,n=6),w,c,1,1,1)
@prop(36,58)
def c_purse(k):
    _ch(k); q=spline([(-6,-32),(-15,-14),(-11,-1),(11,-1),(15,-14),(6,-32)],n=6); k.fill(q,'6a3a52'); k.outline(q,2.4,K); k.line(spline([(-9,-30),(0,-27),(9,-30)]),3.6,GD,1,.7,.7); k.fill(ell(0,-14,5,5),GD); k.fill(ell(1.4,-15,3.4,3.4),'6a3a52')
@prop(36,58)
def c_whistle(k):
    _ch(k); q=spline([(-13,-30),(3,-31),(13,-26),(14,-12),(5,-5),(-5,-9),(-6,-20),(-14,-22)],True,6); k.fill(q,'d8b870'); k.fill(spline([(3,-31),(13,-26),(14,-12),(5,-5),(8,-18)],True,6),'8a6a3a',.8); k.outline(q,2.4,K); k.fill(ell(4,-17,4.6,4.6),K); k.fill(ell(5,-16,2,2),'fff0c0'); k.line([(-10,-28),(1,-29)],1.4,'fff6d8',.9)
@prop(36,58)
def c_star(k):
    _ch(k); k.glow(0,-18,30,'fff0c0',.6); S=lambda r:[((r if i%2==0 else r*.36)*np.cos(i*np.pi/4-np.pi/2),-18+(r if i%2==0 else r*.36)*np.sin(i*np.pi/4-np.pi/2)) for i in range(8)]; k.fill(S(19),K); k.fill(S(15.4),'fff0c8'); k.fill([(0,-33),(0,-18),(5,-23)],'c8a45a',.7); k.fill(ell(11,-5,2,2),'fff0c8'); k.fill(ell(-11,-30,1.6,1.6),'fff0c8')
@prop(36,58)
def c_bar(k):
    _ch(k); q=[(-13,-32),(13,-32),(13,-4),(-13,-4)]; k.fill(q,'6a6250'); k.fill([(-13,-32),(-2,-32),(-5,-4),(-13,-4)],'a0967c',.8); k.outline(q,2.6,K); k.fill(ell(0,-21,4.6,4.6),K); k.fill([(-2,-20),(2,-20),(4,-9),(-4,-9)],K); k.fill(ell(0,-21,2.2,2.2),'ffc868'); [k.fill(ell(x,y,1.5,1.5),GD) for x in(-9.6,9.6) for y in(-28.6,-7.4)]
@prop(100,30,'wall')
def mover(k):
    p=P(); q=[(-48,-9),(48,-9),(45,-1),(-45,-1)]; k.fill(q,p['f2']); k.outline(q,2.4,K); k.line([(-46,-8),(46,-8)],2.4,HI,.9,.9,.9); [k.line([(x,-6),(x-2,-2)],1.3,HI,.35) for x in range(-36,40,12)]
    u=spline([(-34,-1),(-20,8),(0,11),(20,8),(34,-1)],n=8); k.fill(u,p['f']); k.outline(u,2.2,K); k.line(spline([(-29,1),(-16,6),(-9,7)]),1.3,HI,.6,.4,.4); k.line(spline([(29,1),(16,6),(9,7)]),1.3,HI,.6,.4,.4)
    k.fill(ell(0,2,6.4,6.4),K); k.line(ell(0,2,4.8,4.8,16),1.4,AMB,.9,1,1); k.fill(ell(0,2,1.8,1.8),AMB); [k.fill(ell(x,-4.6,1.6,1.6),AMB,.9) for x in(-42,42)]
def one(n):
    f,w,h,an,regs,big,pl=PR[n]; use(pl); W,H=w+2*PAD,h+2*PAD; k=Ink(W,H,sum(map(ord,n)),SC); ty=H-PAD if an=='floor' else PAD if an=='ceil' else H/2; k.c.translate(W/2,ty); g0=k.glow; k.glow=lambda x,y,r,*a,**kw:g0(x,y,max(6,min(r,W/2-abs(x),y+ty,H-y-ty)),*a,**kw); f(k); put(k.img(),f'{G}/art/props/{n}.webp',90)
if __name__=='__main__' and len(sys.argv)>2:      # 이름을 주면 그것만 다시 그린다
    d=json.load(open(f'{G}/data/props.json'))
    for n in sys.argv[2:]: one(n); v=PR[n]; d[n]=dict(w=v[1],h=v[2],anchor=v[3],regs=v[4],big=bool(v[5]))
    json.dump(d,open(f'{G}/data/props.json','w'))
elif __name__=='__main__':
    from multiprocessing import Pool
    os.makedirs(G+'/art/props',exist_ok=True); [os.remove(f'{G}/art/props/{f}') for f in os.listdir(G+'/art/props')]
    json.dump({n:dict(w=v[1],h=v[2],anchor=v[3],regs=v[4],big=bool(v[5])) for n,v in PR.items()},open(f'{G}/data/props.json','w'))
    with Pool(4) as p: p.map(one,[*PR],chunksize=2)
    from PIL import Image; o=Image.new('RGB',(2400,1900)); x=y=rh=0; BG=dict(village='565c8a',lantern='4562a6',factory='8c5236',rail='587c84',water='2b7a74',observatory='5c4a98',altar='70695b',moon='982032')
    for n,v in PR.items():
        im=Image.open(f'{G}/art/props/{n}.webp').convert('RGBA'); im=im.resize((int(im.width*.72),int(im.height*.72)))
        if x+im.width>2400: x=0; y+=rh; rh=0
        b=Image.new('RGBA',im.size,'#'+BG[v[6]]); b.alpha_composite(im); o.paste(b.convert('RGB'),(x,y)); x+=im.width; rh=max(rh,im.height)
    o.save(sys.argv[1])
