"""지역별 원경(far)·중경(mid) 그림. python gen_bg.py [지역...]"""
import sys,os
from multiprocessing import Pool
from aqua import *
from aqua import save as _sv
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game/art/bg')
W,H,MH=1700,1000,1200
def R(a): return np.random.RandomState(a._s())
def sky(a,c,c2,g=(.75,1.25),clouds=None):
    a.wash(np.ones((a.H,a.W),np.float32),c,c2=c2,grad=g,var=.2,edge=0,bloom=.5,wob=0)
    if clouds:
        r=R(a)
        for i in range(7):
            y=r.randint(40,int(a.h*.55)); x=r.randint(-100,a.w); w=r.randint(260,620); h=r.randint(24,70)
            p=[(x+w*t,y+h*(np.sin(t*9+i)*.35-(np.sin(np.pi*t))*.6)) for t in np.linspace(0,1,14)]+[(x+w*t,y+h*.35*np.sin(np.pi*t)) for t in np.linspace(1,0,8)]
            a.wash(a.poly(curve(p,4,True)),clouds,alpha=.42,edge=.15,var=.2)
def hills(a,y,amp,c,seed,ink=1.6,hatch=True,**k):
    r=np.random.RandomState(seed); x=np.linspace(-20,a.w+20,26); yy=y+np.cumsum(r.randn(26))*amp*.35; yy+=(y-yy.mean())
    return a.shape(a.poly(list(curve(np.c_[x,yy],6))+[(a.w+20,a.h+20),(-20,a.h+20)]),c,ink=ink,hatch=hatch,**k)
def house(a,x,y,w,h,c,rc,ink=2,lit=.4,roof='gable',win=True):
    r=R(a); a.shape(a.rect(x,y-h,w,h+4,2),c,ink=ink,gap=8)
    rh=h*r.uniform(.28,.5)
    if roof=='gable': a.shape(a.poly([(x-w*.1,y-h+4),(x+w*r.uniform(.35,.65),y-h-rh),(x+w*1.1,y-h+4)]),rc,ink=ink,ang=20)
    elif roof=='spire': a.shape(a.poly([(x-w*.08,y-h+4),(x+w*.3,y-h-rh*.5),(x+w*.5,y-h-rh*2.2),(x+w*.7,y-h-rh*.5),(x+w*1.08,y-h+4)]),rc,ink=ink,ang=20)
    else: a.shape(a.rect(x-w*.05,y-h-8,w*1.1,14,1),rc,ink=ink)
    if win:
        n=max(1,int(w//44)); m=max(1,int(h//62))
        for i in range(n):
            for j in range(m):
                if r.rand()<.25: continue
                wx=x+w*(i+.5)/n-9; wy=y-h+18+j*58
                on=r.rand()<lit; a.shape(a.rect(wx,wy,18,27,1),'f2b84e' if on else '2c2835',ink=1.3,hatch=False)
                if on: a.glow(wx+9,wy+13,42,'ffb44a',.28)
                a.stroke([(wx+9,wy),(wx+9,wy+27)],1.3)
def lantern(a,x,y,s=1.,c='ffb648',rope=0,glow=.5):
    if rope: a.stroke([(x,y-rope),(x,y)],1.6*s,taper=False)
    if glow: a.glow(x,y+16*s,95*s,c,glow)
    a.shape(a.poly(curve([(x-9*s,y+2*s),(x+9*s,y+2*s),(x+14*s,y+16*s),(x+8*s,y+31*s),(x-8*s,y+31*s),(x-14*s,y+16*s)],5,True)),c,ink=1.7,hatch=False,edge=.25)
    a.wash(a.rect(x-8*s,y-2*s,16*s,5*s),'3a2a28',edge=0); a.wash(a.rect(x-7*s,y+30*s,14*s,5*s),'3a2a28',edge=0)
def pipe(a,pts,w,c,ink=2):
    m=a.line(pts,w); a.shape(m,c,ink=ink,gap=6,ang=80,depth=.4)
    for (x0,y0),(x1,y1) in zip(pts[:-1],pts[1:]):
        L=np.hypot(x1-x0,y1-y0); k=int(L//130)
        for i in range(1,k+1):
            t=i/(k+1); x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
            if abs(x1-x0)>abs(y1-y0): a.shape(a.rect(x-6,y-w*.65,12,w*1.3,1),mixc(c,'000000',.2),ink=1.5,hatch=False)
            else: a.shape(a.rect(x-w*.65,y-6,w*1.3,12,1),mixc(c,'000000',.2),ink=1.5,hatch=False)
def gear(a,x,y,r,c,teeth=12,ink=2.2,rot=0):
    t=np.linspace(0,2*np.pi,teeth*4,endpoint=False)+rot; rr=np.where((np.arange(teeth*4)%4)<2,r,r*.84)
    m=a.poly(np.c_[x+rr*np.cos(t),y+rr*np.sin(t)])
    for i in range(5):
        th=rot+i*2*np.pi/5; m=m*(1-a.ell(x+r*.5*np.cos(th),y+r*.5*np.sin(th),r*.17,r*.17))
    a.shape(m*(1-a.ell(x,y,r*.12,r*.12)),c,ink=ink,gap=9)
def arch(a,x,y,w,h,c,thick=26,ink=2,hole=True):
    t=np.linspace(np.pi,0,24); o=[(x,y)]+[(x+w/2+w/2*np.cos(q),y-h+w/2-w/2*np.sin(q)) for q in t]+[(x+w,y)]
    k=w/2-thick; i=[(x+thick,y)]+[(x+w/2+k*np.cos(q),y-h+w/2-k*np.sin(q)) for q in t]+[(x+w-thick,y)]
    a.shape(a.poly(o)*(1-a.poly(i)),c,ink=ink,gap=7)
def smoke(a,x,y,s,c,al=.4):
    r=R(a)
    for i in range(6): a.wash(a.ell(x+i*22*s+r.randint(-8,8),y-i*34*s,(18+i*11)*s,(14+i*8)*s,r.randint(-20,20)),c,alpha=al*(1-i*.12),edge=.12,wob=6)
def moon(a,x,y,r,c='c23a2e'):
    a.glow(x,y,r*2.6,c,.45); m=a.wash(a.ell(x,y,r,r),c,c2='7d1f22',var=.25,bloom=.6)
    rr=R(a)
    for i in range(6): 
        th,q=rr.rand()*6.28,rr.rand()*.65*r; a.wash(a.ell(x+q*np.cos(th),y+q*np.sin(th),r*rr.uniform(.06,.17),r*rr.uniform(.05,.14)),'6e1b1f',alpha=.5)
    a.hatch(m,gap=9,al=.55); a.ink(m,2.4)
def rock(a,x,y,w,h,c,**k):
    r=R(a); t=np.linspace(0,2*np.pi,11,endpoint=False); q=r.uniform(.78,1.1,11)
    return a.shape(a.poly(np.c_[x+w/2*q*np.cos(t),y+h/2*q*np.sin(t)]),c,**k)
def fade(a,y0,c):
    """아래쪽을 어둡게 가라앉혀 방 지형과 잇는다"""
    al=np.clip((np.arange(a.H)/SS-y0)/(a.h-y0),0,1)[:,None]*np.ones((1,a.W)); a.over(col(c).astype(np.float32)[None,None],al*.85)
# ---------------------------------------------------------------- 지역
def village(a,L):
    if L=='far':
        sky(a,'8d86a8','e0a873',(.8,1.25),'e8c9a0'); moon(a,1210,210,62)
        hills(a,560,60,'8b7f8f',1,1.4,gap=12); hills(a,680,50,'77705f',2,1.6,gap=11)
        r=R(a)
        for i in range(16): house(a,60+i*102+r.randint(-20,20),760+r.randint(-60,30),r.randint(50,80),r.randint(50,110),mixc('a88d6a','7a6a68',r.rand()),'7b4638',1.6,.35)
        hills(a,820,30,'5d5846',3,1.8); fade(a,760,'332d28')
    else:
        r=R(a)
        for i,x in enumerate([40,300,620,900,1260,1500]):
            house(a,x,1000+r.randint(-30,40),r.randint(150,210),r.randint(230,430),['8f744c','9b8157','7f6a4d'][i%3],['7c3f31','6b3a35','84503a'][i%3],2.4,.3,['gable','spire'][i%2])
        for x in (250,560,1180): 
            a.stroke(curve([(x-120,640),(x,680),(x+130,630)],10),2,taper=False)
            for k in range(5): a.shape(a.rect(x-85+k*40,664+[0,8,10,4,-8][k],26,34+r.randint(0,16),3),['c9b892','a86a52','7d8a8a','cdb27a','8d7a94'][k],ink=1.5,gap=6)
        hills(a,1030,20,'4d4735',5,2.2)
def lanterns(a,L):
    if L=='far':
        sky(a,'3a2a3c','8f5230',(.7,1.3)); r=R(a)
        for k,(y,c) in enumerate([(700,'6a4540'),(860,'55342f')]):
            x=-20
            while x<a.w:
                w=r.randint(70,130); house(a,x,y+140,w,r.randint(280,620)-k*60,mixc(c,'8a5a3c',r.rand()*.5),'3b2430',1.6,.55,['flat','gable'][r.randint(2)]); x+=w+r.randint(-6,14)
        for i in range(30): lantern(a,r.randint(0,a.w),r.randint(80,760),r.uniform(.35,.6),['ffb648','ff8e3c','ffd27a'][r.randint(3)],0,.35)
        fade(a,820,'2a1a1c')
    else:
        r=R(a)
        for i,x in enumerate([-30,230,560,860,1230,1480]): house(a,x,1240,r.randint(180,250),r.randint(640,1050),['5b3a2e','6d4531','4d3030'][i%3],'3a2028',2.4,.5,'flat')
        for y in (300,520,740):
            for x0 in (150,760,1200):
                p=curve([(x0,y),(x0+170,y+56),(x0+350,y+r.randint(-20,30))],12); a.stroke(p,2,taper=False)
                for k in (5,12,19): lantern(a,p[k][0],p[k][1]+4,.95,['ffb648','ff9340','ffcf70'][r.randint(3)],0,.45)
def factory(a,L):
    if L=='far':
        sky(a,'5b3630','a5583a',(.65,1.2),'c98a62'); r=R(a)
        for i in range(9):
            x=i*200+r.randint(-30,30); w=r.randint(36,60); h=r.randint(380,720); a.shape(a.poly([(x,980),(x+w*.16,980-h),(x+w*.84,980-h),(x+w,980)]),mixc('6b4038','8a5240',r.rand()),ink=1.7,gap=9); a.shape(a.rect(x+w*.06,980-h-8,w*.88,16),'4c2c2a',ink=1.6,hatch=False); smoke(a,x+w/2,960-h,.8,'c49a80',.3)
        for i in range(6): gear(a,150+i*300,820+r.randint(-60,60),r.randint(70,130),mixc('6e443a','8b5a40',r.rand()),14,1.8,r.rand())
        fade(a,780,'24130f')
    else:
        r=R(a)
        for x in (90,430,900,1330,1600): pipe(a,[(x,-20),(x,r.randint(500,1000)),(x+r.choice([-1,1])*r.randint(90,170),1010),(x+40,1240)],r.randint(28,52),['7d4a38','8f5a3e','5f3a34'][r.randint(3)],2.4)
        for y in (330,800): pipe(a,[(-20,y),(560,y),(640,y+70),(1100,y+70),(1180,y-20),(1720,y-20)],36,'6d4136',2.3)
        for x,y,q in ((260,560,120),(720,980,170),(1120,430,105),(1500,760,150)): gear(a,x,y,q,'8a5236',16,2.6,r.rand())
        for x,y in ((560,330),(1240,310),(300,800)): 
            a.shape(a.ell(x,y,34,34),'cdb48a',ink=2.2,hatch=False); a.stroke([(x,y),(x+18,y-15)],3,'8c2f22')
def rail(a,L):
    if L=='far':
        sky(a,'5c7486','a9b4ae',(.75,1.2),'c9d0c8'); hills(a,540,70,'60788a',11,1.4,gap=12); hills(a,690,60,'465c6b',12,1.7,gap=10)
        for x in range(-40,a.w,190): arch(a,x,960,196,300,'56616a',26,1.9)
        a.shape(a.rect(-20,640,a.w+40,28,1),'4a545d',ink=2); 
        for x in range(0,a.w,46): a.stroke([(x,632),(x,642)],4,taper=False)
        hills(a,905,30,'33424d',14,2); fade(a,800,'17222b')
    else:
        r=R(a)
        for x in (60,470,880,1290): arch(a,x,1240,360,r.randint(760,980),'4b5b66',54,2.6)
        for x in (250,1080): 
            a.shape(a.rect(x,420,14,820,1),'5d4a3c',ink=2.2); a.shape(a.rect(x-60,440,134,12,1),'5d4a3c',ink=2)
            a.stroke(curve([(x-400,430),(x-200,490),(x,440)],12),2,taper=False); a.stroke(curve([(x+14,440),(x+240,495),(x+520,425)],12),2,taper=False)
        for x in (660,1480): a.shape(a.rect(x,760,10,480),'3f4a52',ink=2); a.shape(a.ell(x+5,740,30,30),'8d3b30',ink=2.4); a.shape(a.ell(x+5,740,14,14),'e2b05a',ink=1.6,hatch=False)
def water(a,L):
    if L=='far':
        sky(a,'2f5f62','6fa79a',(.95,.7)); r=R(a)
        for i in range(10): 
            x=i*180+r.randint(-60,60); h=r.randint(180,460); w=r.randint(70,160); a.shape(a.poly(curve([(x-w,-20),(x-w*.35,h*.5),(x,h),(x+w*.4,h*.45),(x+w,-20)],6)),mixc('2b5558','3d6e6a',r.rand()),ink=1.6,gap=11)
        for i in range(5): house(a,120+i*330,930,r.randint(90,130),r.randint(140,260),'3e6664','2a4a50',1.6,.12)
        for i in range(5): 
            x=r.randint(0,a.w); a.over(col('bfe8d0').astype(np.float32)[None,None],a.poly([(x,-10),(x+70,-10),(x-120,1000),(x-300,1000)])*.10)
        fade(a,700,'0f3038')
    else:
        r=R(a)
        for i in range(7): x=i*270+r.randint(-40,40); h=r.randint(300,760); w=r.randint(60,120); a.shape(a.poly(curve([(x-w,1230),(x-w*.45,1230-h*.5),(x-10,1230-h),(x+w*.35,1230-h*.45),(x+w,1230)],6)),'24494b',ink=2.4,gap=10)
        for x in (380,1130): 
            for k in range(4): a.shape(a.rect(x+k*88,820,15,420,2),'5b4a3a',ink=2.2)
            a.shape(a.rect(x-24,806,330,20,2),'6b573f',ink=2.4)
        a.shape(a.poly(curve([(700,900),(760,960),(900,968),(990,890),(960,905),(740,912)],6)),'6a4f3a',ink=2.4)
def observatory(a,L):
    if L=='far':
        sky(a,'2a2750','6e5c92',(.7,1.25)); r=R(a)
        for i in range(170): 
            x,y=r.randint(0,a.w),r.randint(0,740); s=r.uniform(.8,2.3); a.wash(a.ell(x,y,s,s),'f1e6c4',edge=0,wob=0)
        for cx,cy in ((420,300),(1180,240)):
            for q in (90,150,210): a.ink(a.ell(cx,cy,q,q*.94),1.3,c=col('a79ad0'))
        moon(a,860,210,70); hills(a,700,80,'463f6d',21,1.6,gap=11); hills(a,840,50,'332f52',22,1.8); fade(a,820,'1c1930')
    else:
        r=R(a)
        for x in (40,520,1010,1450):
            w=r.randint(170,230); h=r.randint(620,900); a.shape(a.rect(x,1240-h,w,h,2),'46407a' if x%3 else '3b3566',ink=2.5,gap=9)
            a.shape(a.ell(x+w/2,1240-h,w*.56,w*.52,0,180,360),'6a5f9c',ink=2.5); a.shape(a.poly([(x+w*.46,1240-h),(x+w*.62,1240-h-w*.62),(x+w*.74,1240-h-w*.56),(x+w*.62,1240-h)]),'c7a766',ink=2)
            for k in range(3): a.shape(a.rect(x+w*.3,1240-h+60+k*150,w*.4,70,2),'e9c46f' if r.rand()<.5 else '221f3c',ink=1.8,hatch=False)
        for x,y,q in ((400,620,96),(1330,520,120)): 
            for k in (1,.68,.36): a.ink(a.ell(x,y,q*k,q*k*.9),2.4,c=col('b8975a'))
            a.shape(a.ell(x,y,13,13),'e4b65c',ink=1.8,hatch=False)
def altar(a,L):
    if L=='far':
        sky(a,'2b2b33','5c5a64',(.6,1.1)); r=R(a)
        for i in range(8): x=i*225+r.randint(-30,30); w=r.randint(54,90); a.shape(a.rect(x,-10,w,1030,3),mixc('4a4a52','5e5c60',r.rand()),ink=1.8,gap=10); a.shape(a.rect(x-12,150+r.randint(-40,40),w+24,26,2),'6d6a6c',ink=1.7,hatch=False)
        a.glow(860,560,380,'a33a30',.35); a.shape(a.ell(860,560,120,120),'5a2a2b',ink=2,hatch=True); a.shape(a.ell(860,560,78,78),'26181d',ink=2,hatch=False)
        fade(a,650,'121217')
    else:
        r=R(a)
        for x in (120,640,1150,1540):
            h=r.randint(500,1000); w=r.randint(90,130); a.shape(a.rect(x,1240-h,w,h,3),'56555c',ink=2.6,gap=9); a.shape(a.rect(x-18,1240-h-30,w+36,36,3),'6b696d',ink=2.4)
            a.ink(a.ell(x+w/2,1240-h+110,w*.3,w*.3),2.2)
        for i in range(12): 
            x,y=r.randint(0,a.w),r.randint(720,1180); a.shape(a.rect(x,y,9,26,1),'d8cbb0',ink=1.5,hatch=False); a.glow(x+4,y-6,46,'e8843c',.5); a.wash(a.ell(x+4,y-8,4,8),'ffc56b',edge=0)
def moonreg(a,L):
    if L=='far':
        sky(a,'2a0c14','8a2a26',(.6,1.2)); r=R(a)
        for i in range(120): a.wash(a.ell(r.randint(0,a.w),r.randint(0,600),1.5,1.5),'f0c8a8',edge=0,wob=0)
        a.glow(1200,300,300,'ffd9a0',.35); a.shape(a.ell(1200,300,92,92),'140a10',ink=2,hatch=False); a.ink(a.ell(1200,300,97,97),4,c=col('ffd9a0'))
        hills(a,740,80,'6b1f20',31,2,gap=10); hills(a,860,50,'471318',32,2.2); fade(a,820,'20070c')
    else:
        r=R(a)
        for i in range(9): x=i*200+r.randint(-50,50); h=r.randint(260,820); w=r.randint(50,120); a.shape(a.poly([(x-w,1230),(x-w*.5,1230-h*.6),(x+r.randint(-30,30),1230-h),(x+w*.4,1230-h*.5),(x+w,1230)]),mixc('5c1a1c','7d2a26',r.rand()),ink=2.5,gap=9)
FN=dict(village=village,lantern=lanterns,factory=factory,rail=rail,water=water,observatory=observatory,altar=altar,moon=moonreg)
def one(t):
    n,L=t; a=Art(W,H if L=='far' else MH,sum(map(ord,n))+(5 if L=='mid' else 0)); FN[n](a,L); a.save(f'{OUT}/{n}_{L}.webp',84); return n+L
if __name__=='__main__':
    ns=sys.argv[1:] or list(FN)
    with Pool(4) as p:
        for x in p.imap_unordered(one,[(n,L) for n in ns for L in ('far','mid')]): print(x,flush=True)
