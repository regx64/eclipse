"""관절 부품 그림. 부품마다 (관절 위치) 를 함께 저장한다 -> game/art/chars/<이름>.png + game/data/rigs.json
모든 사람 꼴은 같은 뼈대를 쓴다: hip>torso>head, armb/armf(위팔)>foreb/foref, legb/legf>shinb/shinf, coat"""
import sys,json,os
from multiprocessing import Pool
from aqua import *
from gen_bg import lantern,gear
G=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game'); C=curve
SK='c99a78'; CUR='4a3340'   # 살빛, 저주 빛
class Part:
    def __init__(s,w,h,px,py,seed): s.a=Art(w,h,seed); s.w,s.h,s.p=w,h,(px,py)
def limb(w0,w1,L,c,seed,tip=None,ink=2.,pad=8,hat=True):
    """위 관절에서 아래로 뻗은 팔다리"""
    W=int(max(w0,w1)*1+pad*2+60); p=Part(W,int(L+pad*2+60),W/2,pad+4,seed); a=p.a; x,y=p.p
    a.shape(a.poly(C([(x-w0/2,y-3),(x+w0/2,y-3),(x+w0*.52,y+L*.4),(x+w1/2,y+L),(x-w1/2,y+L),(x-w0*.5,y+L*.45)],5,True)),c,ink=ink,gap=5,hatch=hat)
    if tip: tip(a,x,y+L)
    return p
def shoe(c): return lambda a,x,y: a.shape(a.poly(C([(x-5,y-5),(x+5,y-5),(x+14,y+3),(x+14,y+8),(x-6,y+8)],4,True)),c,ink=1.9,hatch=False)
def hand(c,r=5): return lambda a,x,y: a.shape(a.ell(x,y+2,r,r+1),c,ink=1.7,hatch=False)
def claws(c,n=3,L=13,sz=6):
    def f(a,x,y):
        a.shape(a.ell(x,y+2,sz,sz+1),c,ink=1.9,hatch=False)
        for i in range(n): d=(i-(n-1)/2)*sz*.62; a.shape(a.poly([(x+d-2.4,y+4),(x+d+2.4,y+4),(x+d*1.7+1,y+4+L)]),'2a2028',ink=1.1,hatch=False)
    return f
def torso(w,h,c,seed,extra=None,c2=None):
    p=Part(int(w+90),int(h+100),(w+90)/2,h+44,seed); a=p.a; x,y=p.p
    a.shape(a.poly(C([(x-w*.42,y-h),(x+w*.42,y-h),(x+w*.54,y-h*.5),(x+w*.44,y+4),(x-w*.44,y+4),(x-w*.52,y-h*.5)],6,True)),c,ink=2.3,gap=6)
    if extra: extra(a,x,y,w,h)
    return p
def head(r,seed,f,w=None,h=None):
    W=int(max(w or 0,r*3.6+20)+60); H=int(max(h or 0,r*3.4+20)+70); p=Part(W,H,W/2,H-60,seed); f(p.a,p.p[0],p.p[1]-r*1.02,r); return p
def face(a,x,y,r,c=SK,eye='1c1418',brow=True):
    a.shape(a.poly(C([(x-r*.8,y-r*.8),(x+r*.55,y-r*.9),(x+r*.92,y-r*.2),(x+r*1.12,y+r*.12),(x+r*.85,y+r*.35),(x+r*.6,y+r*.95),(x-r*.3,y+r*.95),(x-r*.9,y+r*.2)],5,True)),c,ink=2,gap=5,depth=.35)
    a.wash(a.ell(x+r*.52,y-r*.08,r*.13,r*.17),eye,edge=0,wob=0)
    if brow: a.stroke([(x+r*.25,y-r*.36),(x+r*.82,y-r*.3)],2.4)
def hair(a,x,y,r,c,pts): a.shape(a.poly(C([(x+q*r,y+v*r) for q,v in pts],5,True)),c,ink=2,gap=4)
SHORT=[(-1.05,.1),(-1.1,-.6),(-.5,-1.2),(.4,-1.2),(.85,-.75),(.4,-.6),(-.35,-.5),(-.55,.2),(-.8,.5)]
RIG={}
def rig(n): 
    def d(f): RIG[n]=f; return f
    return d
# ---------------------------------------------------------------- 유성현: 능력마다 부품이 바뀐다
@rig('father')
def father():
    P={}; coat='3f4d63'; coat2='56657c'; pants='3a3038'
    def lapel(a,x,y,w,h): a.shape(a.poly([(x+2,y-h+2),(x+w*.38,y-h+3),(x+w*.3,y-6),(x+8,y-6)]),'c9b892',ink=1.6,hatch=False); a.stroke([(x+4,y-h+4),(x+9,y-2)],2); a.stroke([(x-w*.3,y-h*.35),(x-w*.05,y-h*.3)],1.6)
    P['torso']=torso(27,33,coat,1,lapel)
    P['torso_shirt']=torso(27,33,'b9ab8c',2,lambda a,x,y,w,h:(a.stroke([(x+3,y-h+4),(x+7,y-2)],1.8),a.stroke([(x-w*.3,y-h),(x-w*.2,y)],3,'5d4a3c')))
    def spine(a,x,y,w,h): 
        for i in range(4): a.shape(a.poly([(x-w*.4,y-h+3+i*8),(x-w*.4-14+i*2,y-h-3+i*8),(x-w*.36,y-h+10+i*8)]),'2e2430',ink=1.7,hatch=False)
        a.stroke([(x-w*.42,y-h+2),(x-w*.2,y-h*.5),(x-w*.4,y-3)],3.4,'8a2f38')
    P['back']=torso(20,33,'56404a',3,spine)
    def gills(a,x,y,w,h): 
        for i in range(3): a.stroke([(x+1,y-h+8+i*7),(x+w*.38,y-h+6+i*7)],3.2,'b8413c')
    p=Part(67,67,33,51,4); gills(p.a,33,51,27,33); P['lungs']=p
    P['coat']=(lambda p:(p.a.shape(p.a.poly(C([(12,6),(36,6),(42,30),(47,50),(30,44),(20,52),(4,48),(8,28)],5,True)),coat,ink=2.2,gap=6),p)[1])(Part(54,60,24,10,5))
    def hd(a,x,y,r): face(a,x,y,r); hair(a,x,y,r,'2f2830',SHORT); a.stroke([(x-r*.5,y-r*.7),(x-r*.1,y-r*.95)],2,'8a8088'); a.stroke(C([(x+r*.2,y+r*.68),(x+r*.55,y+r*.62)],4),2.6,'3a3036')
    P['head']=head(12.5,6,hd)
    def he(a,x,y,r):
        a.glow(x+r*.5,y-r*.05,r*1.5,'ffca5a',.5); face(a,x,y,r,'a98a86',brow=False); hair(a,x,y,r,'2f2830',SHORT); a.shape(a.ell(x+r*.5,y-r*.08,r*.36,r*.3),'ffd76a',ink=1.8,hatch=False); a.wash(a.ell(x+r*.55,y-r*.08,r*.07,r*.26),'1c1418',edge=0,wob=0)
        [a.stroke(C([(x+r*.1,y+r*(.2+i*.2)),(x+r*.3,y+r*(.35+i*.2))],4),1.8,'7d2f38') for i in range(2)]; a.stroke([(x-r*.5,y-r*.7),(x-r*.1,y-r*.95)],2,'8a8088')
    P['head_eye']=head(12.5,7,he)
    for s,c in(('f',coat2),('b',coat)):
        P['arm'+s]=limb(11,10,17,c,10+ord(s)); P['fore'+s]=limb(10,8,15,c,12+ord(s),hand('5a4038')); P['fore'+s+'_claw']=limb(10,9,15,c,14+ord(s),claws(CUR))
        P['arm'+s+'_shirt']=limb(11,10,17,'b9ab8c',20+ord(s)); 
        P['leg'+s]=limb(12,10,17,pants,16+ord(s)); P['shin'+s]=limb(10,8,17,pants,18+ord(s),shoe('5b3a2a'))
        def beast(a,x,y): a.shape(a.poly(C([(x-6,y-6),(x+5,y-6),(x+16,y+3),(x+17,y+8),(x-6,y+8)],4,True)),CUR,ink=2,hatch=False); [a.shape(a.poly([(x+7+i*4,y+3),(x+10+i*4,y+3),(x+13+i*4,y+9)]),'2a2028',ink=1,hatch=False) for i in range(3)]
        P['shin'+s+'_beast']=limb(12,8,17,CUR,22+ord(s),beast)
    P['armf_big']=limb(17,20,20,'5a3a48',30); 
    P['foref_big']=limb(20,18,19,'5a3a48',31,claws('6a3f4a',3,19,11),pad=14)
    p=Part(74,20,14,10,33); a=p.a; a.shape(a.poly([(2,7),(58,7),(70,2),(72,6),(62,13),(2,13)]),'6f757c',ink=2,gap=6); a.shape(a.rect(2,6.5,16,7),'6d3f30',ink=1.6,hatch=False); P['weapon']=p
    return P,{}
# ---------------------------------------------------------------- 사람들
def person(coat,pants,hairc,hairp,skin=SK,sc=1.,shoes='4a3328',extra=None,hx=None,skirt=None,hand_c=None):
    def f():
        P={}; P['torso']=torso(25*sc,31*sc,coat,41,extra); hc=hand_c or skin
        def hd(a,x,y,r): face(a,x,y,r,skin); hair(a,x,y,r,hairc,hairp); hx and hx(a,x,y,r)
        P['head']=head(12*(.6+.4*sc),42,hd)
        for s in 'fb':
            k=mixc(coat,'000000',0 if s=='f' else .18); P['arm'+s]=limb(10*sc,9*sc,15*sc,k,43+ord(s)); P['fore'+s]=limb(9*sc,7*sc,14*sc,k,45+ord(s),hand(hc,4.6*sc)); P['leg'+s]=limb(11*sc,9*sc,16*sc,pants,47+ord(s)); P['shin'+s]=limb(9*sc,7*sc,16*sc,pants,49+ord(s),shoe(shoes))
        if skirt: 
            p=Part(int(60*sc),int(46*sc),30*sc,8*sc,50); p.a.shape(p.a.poly([(18*sc,4*sc),(42*sc,4*sc),(52*sc,40*sc),(8*sc,40*sc)]),skirt,ink=2.2,gap=6); P['skirt']=p
        return P,{}
    return f
BUN=[(-1.05,.1),(-1.45,-.5),(-1.3,-1.1),(-.8,-1.15),(.3,-1.2),(.8,-.75),(.3,-.6),(-.4,-.45),(-.6,.3)]
LONG=[(-1.0,1.5),(-1.25,.4),(-1.1,-.7),(-.4,-1.22),(.45,-1.2),(.85,-.7),(.45,-.55),(-.3,-.4),(-.45,.4),(-.5,1.4)]
BOWL=[(-1.1,.4),(-1.15,-.6),(-.4,-1.25),(.6,-1.15),(1.0,-.4),(.5,-.35),(-.4,-.3),(-.6,.4)]
def hat(c,band=None): return lambda a,x,y,r:(a.shape(a.poly([(x-r*1.35,y-r*.55),(x+r*1.45,y-r*.55),(x+r*1.4,y-r*.35),(x-r*1.3,y-r*.35)]),c,ink=2,hatch=False),a.shape(a.poly([(x-r*.9,y-r*.55),(x-r*.8,y-r*1.6),(x+r*.75,y-r*1.6),(x+r*.9,y-r*.55)]),c,ink=2,gap=4),band and a.wash(a.rect(x-r*.88,y-r*.8,r*1.74,r*.24),band,edge=0))
def cap(c): return lambda a,x,y,r:(a.shape(a.poly(C([(x-r*1.05,y-r*.35),(x-r*.9,y-r*1.15),(x+r*.4,y-r*1.25),(x+r*.95,y-r*.5)],5,True)),c,ink=2,gap=4),a.shape(a.poly([(x+r*.4,y-r*.6),(x+r*1.6,y-r*.42),(x+r*1.5,y-r*.25),(x+r*.4,y-r*.36)]),c,ink=1.8,hatch=False))
def glasses(a,x,y,r): a.ink(a.ell(x+r*.5,y-r*.05,r*.3,r*.3),1.8); a.stroke([(x+r*.2,y-r*.1),(x-r*.6,y-r*.2)],1.8)
def scarf(c): return lambda a,x,y,w,h:(a.shape(a.poly(C([(x-w*.4,y-h-2),(x+w*.45,y-h-2),(x+w*.45,y-h+7),(x-w*.4,y-h+8)],4,True)),c,ink=1.8,hatch=False),a.shape(a.poly([(x-w*.35,y-h+6),(x-w*.6,y-h+26),(x-w*.35,y-h+28),(x-w*.15,y-h+7)]),c,ink=1.8,gap=5))
RIG['eunha']=person('9c4a44','4a3a44','3a2a2c',LONG,sc=.88,skirt='6d3a44',extra=scarf('dcc99a'))
RIG['eunha_child']=person('b8655a','5a4450','3a2a2c',BOWL,sc=.62,skirt='8a4a50')
RIG['eunha_adult']=person('3f4d63','3a3038','3a2a2c',BUN,sc=.96,skirt='333e52',extra=scarf('9c4a44'))
RIG['deoksun']=person('7d6a48','5b4a3c','a8a29a',BUN,sc=.98,skirt='6a5140',extra=lambda a,x,y,w,h:a.shape(a.poly([(x-2,y-h*.7),(x+w*.44,y-h*.7),(x+w*.46,y+3),(x-4,y+3)]),'d8cbb0',ink=1.8,gap=6))
RIG['isu']=person('c98a3c','5a4a3a','2f2624',BOWL,sc=.66)
RIG['isu_grown']=person('b8793a','4a3f3a','2f2624',SHORT,sc=.92)
RIG['doman']=person('5a7a6d','4a3a30','4a3328',SHORT,sc=1.04,hx=hat('6d3f30','d2a75a'),extra=scarf('c2542f'))
RIG['sunim']=person('5b6b78','3f4a52','2a2428',BUN,sc=1.0,hx=cap('8d5a30'),extra=lambda a,x,y,w,h:(a.stroke([(x-w*.4,y-h),(x+w*.2,y-2)],4,'6d4a34',False),a.shape(a.rect(x-6,y-9,16,8),'8a6440',ink=1.6,hatch=False)))
RIG['munhae']=person('4a7a78','35504f','1f2a2e',LONG,sc=.92,skirt='2f5a5c',skin='c4a088')
RIG['jinho']=person('6a5f8c','3a3550','5a5058',SHORT,sc=1.02,hx=glasses,extra=scarf('c9b892'))
# ---------------------------------------------------------------- 괴물이 된 사람들 (같은 뼈대, 다른 몸)
def foe(tw,th,tc,ac,lc,hd,tex=None,al=(18,18),aw=(11,10),lw=(11,8),ll=(15,15),tipf=None,tipb=None,hw=None,hh=None,r=12,foot=None,weapon=None,big=1.):
    def f():
        P={'torso':torso(tw,th,tc,61,tex),'head':head(r,62,hd,hw,hh)}
        for s,k in(('f',0),('b',.2)):
            P['arm'+s]=limb(aw[0],aw[1],al[0],mixc(ac,'000000',k),63+ord(s)); P['fore'+s]=limb(aw[1],aw[1]*.8,al[1],mixc(ac,'000000',k),65+ord(s),(tipf if s=='f' else tipb) or claws('3a2a30',3,9,5),pad=16)
            P['leg'+s]=limb(lw[0],lw[1],ll[0],mixc(lc,'000000',k),67+ord(s)); P['shin'+s]=limb(lw[1],lw[1]*.8,ll[1],mixc(lc,'000000',k),69+ord(s),foot or shoe('2a2226'))
        if weapon: P['weapon']=weapon()
        return P,{}
    return f
def mface(c,ec='ff5a3a',mouth=True,eyes=((.45,-.1,.2),)):
    def f(a,x,y,r):
        a.shape(a.poly(C([(x-r*.95,y-r*.6),(x+r*.3,y-r*1.05),(x+r*1.1,y-r*.2),(x+r*1.25,y+r*.5),(x+r*.5,y+r*1.0),(x-r*.7,y+r*.8)],5,True)),c,ink=2.2,gap=5)
        for ex,ey,er in eyes: a.glow(x+ex*r,y+ey*r,r*er*3,ec,.5); a.wash(a.ell(x+ex*r,y+ey*r,r*er,r*er*1.1),ec,edge=0,wob=0)
        if mouth: a.stroke(C([(x+r*.35,y+r*.5),(x+r*.8,y+r*.36),(x+r*1.15,y+r*.45)],4),3)
    return f
def comb(*fs): return lambda a,x,y,*k:[f(a,x,y,*k) for f in fs]
def tool(L,c,tipf): 
    def f(): p=Part(L+36,56,12,28,80); p.a.shape(p.a.rect(2,25,L,6,.6),c,ink=1.8,hatch=False); tipf(p.a,L,28); return p
    return f
rake=tool(70,'7a5a3a',lambda a,x,y:[a.stroke([(x,y-14+i*7),(x+13,y-14+i*7)],3) for i in range(5)]+[a.stroke([(x,y-16),(x,y+16)],4)])
shovel=tool(62,'6d4a34',lambda a,x,y:a.shape(a.poly(C([(x-2,y-11),(x+20,y-12),(x+31,y),(x+20,y+12),(x-2,y+11)],4,True)),'6f757c',ink=2.2,gap=5))
RIG['neighbor']=foe(29,31,'6f6a4c','6a5a50','4f4638',mface('7a6a5c'),scarf('8a4a3a'),weapon=rake)
def birdh(a,x,y,r): mface('5a4a4c')(a,x,y,r); a.shape(a.poly([(x+r*.8,y-r*.1),(x+r*2.3,y+r*.4),(x+r*.8,y+r*.6)]),'c9a35a',ink=2,hatch=False); hair(a,x,y,r,'3a2f38',[(-1,.3),(-1.7,-.6),(-1,-1.2),(0,-1.4),(.6,-.9),(-.3,-.5)])
def wing(c): 
    def f(a,x,y): a.shape(a.poly(C([(x-6,y-14),(x+8,y-10),(x+16,y+14),(x+6,y+8),(x+2,y+22),(x-4,y+10),(x-12,y+18)],4,True)),c,ink=2,gap=5)
    return f
RIG['roofbird']=foe(24,26,'574a52','574a52','6d5a40',birdh,aw=(13,15),al=(18,20),tipf=wing('4a3f48'),tipb=wing('3f3540'),lw=(6,4),ll=(9,10),foot=claws('8a6a3a',3,7,3),hw=70)
def lampf(col): 
    def f(a,x,y,r): a.glow(x,y,r*2.3,'ffb648',.6); a.shape(a.poly([(x-r*.9,y-r*.9),(x+r*.9,y-r*.9),(x+r*1.15,y+r*.9),(x-r*1.15,y+r*.9)]),col,ink=2.4,hatch=False); a.shape(a.poly([(x-r*1.2,y-r*.85),(x,y-r*1.7),(x+r*1.2,y-r*.85)]),'3a2a28',ink=2.2,hatch=False); a.wash(a.ell(x+r*.2,y,r*.35,r*.6),'fff2c4',edge=0); [a.stroke([(x+d*r,y-r*.9),(x+d*r*1.15,y+r*.9)],2.2,taper=False) for d in(-.35,.45)]
    return f
RIG['wick']=foe(25,32,'5b3a34','5b3a34','3f2c30',lampf('f0a040'),scarf('c2542f'),hw=70,hh=64)
RIG['moth']=foe(18,26,'7a5a44','a8845a','4a3a34',comb(mface('8a7058','ffd27a',False,((.4,-.1,.3),(-.2,-.15,.2))),lambda a,x,y,r:[a.stroke(C([(x+d,y-r),(x+d*3,y-r*1.9),(x+d*5,y-r*2.0)],5),2.4) for d in(-3,3)]),aw=(16,20),al=(16,18),tipf=wing('b8935a'),tipb=wing('8a6a44'),lw=(5,3),ll=(8,8),hh=66,r=10)
RIG['drunk']=foe(38,33,'6d4531','8a6250','4a3a40',mface('9a6a58','ffb648'),lambda a,x,y,w,h:a.shape(a.ell(x+4,y-10,w*.42,12),'c9b08a',ink=1.8,gap=5),aw=(14,13))
def bottle(a,x,y): a.shape(a.ell(x,y+2,6,6),'9a6a58',ink=1.8,hatch=False)
def goggles(a,x,y,r): a.shape(a.ell(x+r*.55,y-r*.1,r*.42,r*.42),'ff8a3a',ink=2.4,hatch=False); a.stroke([(x-r*.9,y-r*.2),(x+r*.2,y-r*.15)],4,'2a2226',False)
RIG['stoker']=foe(36,34,'4a3a38','7a4a3a','332a2c',comb(mface('5f463f',mouth=True),goggles),aw=(15,14),weapon=shovel)
def dial(a,x,y,r): a.shape(a.ell(x,y,r*1.15,r*1.15),'d8c39a',ink=2.8,hatch=False); a.stroke([(x,y),(x+r*.6,y-r*.6)],3.4,'c2301f'); [a.stroke([(x+r*.85*np.cos(t),y+r*.85*np.sin(t)),(x+r*1.05*np.cos(t),y+r*1.05*np.sin(t))],2) for t in np.linspace(2.4,7,7)]
def nozzle(a,x,y): a.shape(a.poly([(x-7,y-4),(x+7,y-4),(x+11,y+15),(x-11,y+15)]),'8a5236',ink=2.2,hatch=False)
RIG['gauge']=foe(34,36,'7c4632','8f5a3e','5a3a30',dial,lambda a,x,y,w,h:[a.shape(a.ell(x-10+i*10,y-h+8,2.6,2.6),'d8c39a',ink=1.1,hatch=False) for i in range(3)],aw=(13,13),tipf=nozzle,lw=(13,12),ll=(11,11))
RIG['conductor']=foe(27,34,'2f3f4c','2f3f4c','27323a',comb(mface('7a8288','ffd27a'),cap('26323c')),lambda a,x,y,w,h:[a.wash(a.ell(x+4,y-h+8+i*8,2.2,2.2),'e2b05a',edge=0) for i in range(3)])
RIG['runner']=foe(22,29,'5a6b74','6a7a80','3f4a52',mface('8a9498','ff5a3a'),al=(20,20),lw=(10,7),ll=(20,20),foot=claws('3a444c',3,9,5))
RIG['drowned']=foe(33,33,'2f5a58','4a7a70','2a4a4a',comb(mface('5f8a7a','c8ffd8'),lambda a,x,y,r:[a.stroke(C([(x-r*.6+i*5,y-r),(x-r*.8+i*5,y),(x-r*.7+i*6,y+r*1.1)],5),4,'24453f') for i in range(4)]),aw=(13,12),al=(20,20))
def fin(a,x,y): a.shape(a.poly(C([(x-4,y-6),(x+5,y-6),(x+16,y+14),(x+2,y+9),(x-13,y+14)],4,True)),'3f7a70',ink=2,gap=5)
RIG['eel']=foe(22,34,'2f6a66','3f7a70','2f6a66',mface('4f8f80','ffe27a'),aw=(9,7),al=(12,10),tipf=fin,tipb=fin,lw=(16,12),ll=(20,20),foot=fin)
def scope(a,x,y,r): a.shape(a.poly([(x-r*.9,y-r*.7),(x+r*1.6,y-r*1.0),(x+r*1.6,y+r*1.0),(x-r*.9,y+r*.7)]),'b8975a',ink=2.4,gap=5); a.glow(x+r*1.6,y,r*1.4,'ffe27a',.5); a.shape(a.ell(x+r*1.6,y,r*.35,r*.95),'ffe9a0',ink=2,hatch=False)
RIG['watcher']=foe(24,34,'4a4272','5b5290','3a3562',scope,scarf('c7a766'),hw=84,lw=(9,5),ll=(14,16))
def pagef(a,x,y): [a.shape(a.poly([(x-7+i*4,y-2),(x+4+i*4,y-5),(x+7+i*4,y+10),(x-4+i*4,y+13)]),'e8dcbc',ink=1.5,hatch=False) for i in range(3)]
RIG['clerk']=foe(25,32,'5a4a5c','6a5f8c','3a3550',comb(mface('b8a890','9a7aff'),glasses),tipf=pagef,lw=(9,7),ll=(18,18))
def hood(c): return lambda a,x,y,r:(a.shape(a.poly(C([(x-r*1.3,y+r*1.1),(x-r*1.3,y-r*.5),(x-r*.2,y-r*1.6),(x+r*.9,y-r*.8),(x+r*.75,y-r*.45),(x+r*.1,y-r*.5),(x-r*.1,y+r*1.0)],5,True)),c,ink=2.3,gap=5))
RIG['mourner']=foe(28,35,'4a4850','56545c','33323a',comb(mface('8a8480','ff8a5a'),hood('3f3d46')),tipf=lambda a,x,y:(a.shape(a.rect(x-3,y-2,7,20),'d8cbb0',ink=1.6,hatch=False),a.glow(x,y+22,14,'ffb95c',.7),a.wash(a.ell(x,y+22,3,6),'ffd27a',edge=0)))
def shield(): p=Part(50,86,25,43,81); a=p.a; a.shape(a.poly(C([(8,6),(42,6),(47,46),(25,82),(3,46)],4,True)),'62616a',ink=2.8,gap=7); a.shape(a.ell(25,36,12,12),'26181d',ink=2.2,hatch=False); a.ink(a.ell(25,36,9,9),2,c=col('c9a35a')); return p
RIG['guard']=foe(40,38,'56555c','62616a','3f3f46',lambda a,x,y,r:(a.shape(a.poly(C([(x-r,y+r),(x-r*1.1,y-r*.6),(x,y-r*1.5),(x+r*1.1,y-r*.6),(x+r,y+r)],4,True)),'77757a',ink=2.6,gap=5),a.stroke([(x-r*.1,y-r*.05),(x+r*.95,y-r*.05)],5,'1c1418'),a.wash(a.ell(x+r*.5,y-r*.05,3,2.4),'ff6a4a',edge=0)),aw=(17,16),lw=(15,13),weapon=shield)
RIG['redone']=foe(29,34,'7d1f24','9a2c2a','4c1519',comb(mface('a83a34','ffd27a',True,((.5,-.1,.2),(.0,-.2,.14))),lambda a,x,y,r:[a.shape(a.poly([(x-r*.8+i*8,y-r*.6),(x-r*1.0+i*7,y-r*1.8),(x-r*.4+i*8,y-r*.7)]),'3a1016',ink=1.6,hatch=False) for i in range(3)]),al=(21,20),hh=66)
RIG['redbat']=foe(20,24,'7d1f24','a52c28','4c1519',mface('a83a34','ffd27a'),aw=(14,18),al=(18,20),tipf=wing('9a2c2a'),tipb=wing('6b1f20'),lw=(5,4),ll=(8,9),r=10)
# ---------------------------------------------------------------- 보스
def cane(): p=Part(190,160,14,60,82); a=p.a; a.shape(a.rect(2,57,86,7,.6),'4a3a3a',ink=2.4,hatch=False); a.stroke([(86,60),(98,60),(98,72)],4); lantern(a,98,74,1.05,'ffb648',0,.45); return p
RIG['lamplighter']=foe(54,62,'4d3030','5b3a34','33242a',comb(mface('8a6a58','ffb648'),hat('2c2024','c2542f'),lambda a,x,y,r:hair(a,x,y,r,'b8b0a4',[(.1,.5),(1.1,.6),(.9,1.6),(.3,2.0),(-.2,1.2)])),lambda a,x,y,w,h:([lantern(a,x-w*.4+i*w*.4,y-8,.62,('ffb648','ff8e3c','ffd27a')[i],0,.25) for i in range(3)],a.stroke([(x-w*.5,y-14),(x+w*.5,y-14)],4,'3a2a28',False)),al=(36,36),aw=(18,16),lw=(18,14),ll=(28,28),r=20,hw=110,hh=120,weapon=cane)
def hammerhand(a,x,y): a.shape(a.rect(x-24,y-6,48,34,2),'7c4632',ink=3,gap=6); [a.shape(a.ell(x+d,y+11,3.6,3.6),'d8c39a',ink=1.4,hatch=False) for d in(-16,16)]
RIG['foreman']=foe(98,84,'6b3a2c','8f5a3e','3f2c2a',comb(mface('7a5648','ff8a3a',True,((.4,-.1,.18),(.85,-.05,.14))),cap('3a2c2a')),lambda a,x,y,w,h:(a.shape(a.ell(x+8,y-h*.45,24,24),'2a1512',ink=3,hatch=False),a.glow(x+8,y-h*.42,30,'ff7a35',.9),[a.stroke([(x-4+i*12,y-h*.45-20),(x-4+i*12,y-h*.45+20)],4,'3a2420',False) for i in range(3)],a.shape(a.rect(x-w*.42,y-h-14,14,26),'5a4038',ink=2.4),a.shape(a.rect(x-w*.24,y-h-9,12,20),'5a4038',ink=2.4)),al=(44,40),aw=(30,28),lw=(30,26),ll=(26,26),r=22,tipf=hammerhand,tipb=hammerhand,hw=120,hh=96)
def oar(): p=Part(190,46,60,23,83); a=p.a; a.shape(a.rect(2,19,140,8,.6),'8a6a48',ink=2.4,gap=6); a.shape(a.poly(C([(136,14),(178,8),(187,23),(178,38),(136,32)],4,True)),'9a7a54',ink=2.6,gap=6); return p
RIG['ferryman']=foe(60,72,'2f5a58','4a7a70','24453f',comb(mface('5f8a7a','c8ffd8'),hat('3f4a44'),lambda a,x,y,r:hair(a,x,y,r,'6a8a80',[(-.1,.6),(1.0,.7),(.8,1.9),(.2,2.4),(-.3,1.4)])),lambda a,x,y,w,h:(a.stroke([(x-w*.45,y-h*.8),(x+w*.4,y-h*.1)],7,'b8a98a',False),a.stroke([(x-w*.45,y-h*.2),(x+w*.45,y-h*.3)],5,'b8a98a',False)),al=(40,38),aw=(22,19),lw=(20,17),ll=(30,28),r=21,hw=120,hh=120,weapon=oar)
def mhead(a,x,y,r):
    hair(a,x,y,r,'2a2028',[(-.7,2.6),(-1.6,1.0),(-1.4,-.6),(-.5,-1.35),(.5,-1.3),(1.0,-.7),(.5,-.5),(-.3,-.3),(-.4,.9),(-.3,2.3)]); a.shape(a.poly(C([(x-r*.55,y-r*.6),(x+r*.55,y-r*.75),(x+r*1.0,y),(x+r*.6,y+r*.95),(x-r*.2,y+r*.9)],5,True)),'b8a49a',ink=2.4,gap=6); a.stroke(C([(x+r*.25,y-r*.02),(x+r*.55,y+r*.08),(x+r*.8,y-r*.02)],4),3); a.stroke([(x+r*.45,y+r*.12),(x+r*.42,y+r*.7)],2.6,'8a2f38'); hair(a,x,y,r,'2a2028',[(-1.0,.4),(-1.0,-.9),(.2,-1.35),(.95,-.7),(.3,-.55),(-.4,-.1)])
def mt(a,x,y,w,h): a.shape(a.poly(C([(x-w*.4,y-h-4),(x+w*.42,y-h-6),(x+w*.46,y-h+12),(x-w*.4,y-h+14)],4,True)),'9c4a44',ink=2.2,gap=5); [a.stroke(C([(x-w*.4+i*w*.2,y-h*.6),(x-w*.35+i*w*.2,y-h*.2),(x-w*.45+i*w*.22,y)],5),3.4,'8a2f38') for i in range(5)]
RIG['mother']=foe(62,88,'4a4048','6a5058','3a3238',mhead,mt,al=(56,54),aw=(18,15),lw=(22,16),ll=(34,34),r=23,tipf=claws('7a5a60',4,34,13),tipb=claws('5f464c',4,34,13),hw=150,hh=150)
def moonboss():
    P={}; p=Part(430,430,215,215,91); a=p.a; r=np.random.RandomState(2); a.glow(215,215,214,'ff3a2a',.55); m=a.wash(a.ell(215,215,160,160),'b8322a',c2='6e1a1e',var=.3,bloom=.8)
    for i in range(16): th,q=r.rand()*6.28,r.rand()**.5*140; a.shape(a.ell(215+q*np.cos(th),215+q*np.sin(th),r.uniform(8,26),r.uniform(6,21)),'7a1f20',ink=1.8,gap=6)
    a.hatch(m,gap=10,al=.7); a.ink(m,4); P['moon']=p
    p=Part(150,90,75,45,92); a=p.a; a.glow(75,45,74,'ffce70',.5); a.shape(a.poly(C([(8,45),(40,16),(110,16),(142,45),(110,74),(40,74)],5,True)),'f0d8a0',ink=3.4,hatch=False); a.shape(a.ell(75,45,25,27),'8a1a1c',ink=2.6,hatch=False); a.wash(a.ell(75,45,9,20),'14080c',edge=0); P['eye']=p
    for i in range(4):
        p=Part(430,430,215,215,95+i); a=p.a
        for k in range(i*2+2): th=k*2.39+i; pts=[(215+q*np.cos(th+np.sin(q*.06+k)*.22),215+q*np.sin(th+np.sin(q*.06+k)*.22)) for q in np.linspace(26,160,9)]; a.stroke(pts,7,'14080c'); a.stroke(pts,3,'ffce70')
        P[f'crack{i}']=p
    p=Part(70,190,35,176,99); a=p.a; a.shape(a.poly([(10,186),(20,70),(33,6),(46,74),(60,186)]),'a52c28',ink=3,gap=7); P['spike']=p
    p=Part(56,56,28,28,100); p.a.glow(28,28,28,'ff5a3a',.8); p.a.shape(p.a.ell(28,28,13,13),'ffb070',ink=2.4,hatch=False); P['orb']=p
    return P,{}
RIG['moon']=moonboss
def train():
    P={}; p=Part(620,330,560,300,101); a=p.a
    a.shape(a.rect(30,90,170,190,2),'33404a',ink=4,gap=10); a.shape(a.rect(14,70,206,26,2),'26303a',ink=3.4); a.shape(a.rect(60,118,86,66,1),'ff9a4a',ink=3,hatch=False); a.shape(a.rect(196,130,290,120,3),'3f4c56',ink=4,gap=10); a.shape(a.ell(486,190,44,62),'2a333b',ink=4)
    a.shape(a.poly([(400,134),(392,40),(452,40),(444,134)]),'2a333b',ink=3.6); a.shape(a.rect(384,28,76,18,2),'56616a',ink=3); a.shape(a.ell(290,130,30,24,0,180,360),'56616a',ink=3)
    a.glow(530,176,70,'ffce70',.7); a.shape(a.ell(524,176,22,28),'ffe2a0',ink=3,hatch=False); [a.stroke(C([(470+i*8,206),(500+i*8,222),(530+i*4,210)],4),4,'ff5a3a') for i in range(3)]
    a.shape(a.poly([(486,244),(604,304),(500,304)]),'8d3b30',ink=3.6,gap=7); a.shape(a.rect(30,250,480,24,1),'26303a',ink=3.2); P['body']=p
    p=Part(110,110,55,55,102); gear_=p.a; gear_.shape(gear_.ell(55,55,46,46),'2a333b',ink=4,hatch=False); gear_.ink(gear_.ell(55,55,34,34),4,c=col('7a868e')); [gear_.stroke([(55-40*np.cos(t),55-40*np.sin(t)),(55+40*np.cos(t),55+40*np.sin(t))],5,'7a868e',False) for t in(0,1.05,2.1)]; P['wheel']=p
    return P,{}
RIG['train']=train
def one(n):
    P,_=RIG[n](); ims={k:p.a.out() for k,p in P.items()}
    for k,p in P.items():   # 여백 잘라 내기
        ys,xs=np.where(ims[k][...,3]>5); x0,x1,y0,y1=max(xs.min()-1,0),xs.max()+2,max(ys.min()-1,0),ys.max()+2
        ims[k]=ims[k][y0:y1,x0:x1]; p.h,p.w=ims[k].shape[:2]; p.p=(p.p[0]-x0,p.p[1]-y0)
    # 한 장으로 모으기
    ks=sorted(P,key=lambda k:-P[k].h); W=max(512 if len(P)>8 else 256,max(p.w for p in P.values())+4); x=y=2; rh=0; pos={}
    for k in ks:
        p=P[k]
        if x+p.w+2>W: x=2; y+=rh+2; rh=0
        pos[k]=(x,y); x+=p.w+2; rh=max(rh,p.h)
    sh=np.zeros((y+rh+2,W,4),np.uint8)
    for k in ks: a,b=pos[k]; i=ims[k]; sh[b:b+i.shape[0],a:a+i.shape[1]]=i
    save(f'{G}/art/chars/{n}.png',sh); return n,{k:[*pos[k],P[k].w,P[k].h,round(float(P[k].p[0]),1),round(float(P[k].p[1]),1)] for k in ks}
if __name__=='__main__':
    with Pool(4) as p: r=dict(p.map(one,list(RIG),chunksize=1))
    json.dump(r,open(f'{G}/data/rigs.json','w'))
