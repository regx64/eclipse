"""지형 질감·발판·가시·소품. 결과: game/art/tex, game/art/props, game/data/props.json"""
import sys,os,json
from multiprocessing import Pool
from aqua import *
from gen_bg import house,lantern,pipe,gear,arch,rock,moon
G=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game'); C=curve
PAL=dict(village=('6b5a3c','8f7a50','c9a35a'),lantern=('4a2f28','74452f','ffb648'),factory=('4a2a22','7c4632','d9764a'),rail=('34444f','566a76','9fc4d6'),
 water=('23474a','3a6f6c','7fd0bd'),observatory=('3a3562','5b5290','c7a766'),altar=('3f3f46','63626a','d8cbb0'),moon=('4c1519','862c2a','ff8a66'))
# ------------------------------------------------------------ 지형 질감 (512, 이어붙임)
def tex(reg):
    base,hi,_=PAL[reg]; S=512; P=96; a=Art(S+P,S+P,ord(reg[0])*7+len(reg),base); r=np.random.RandomState(len(reg)*31+ord(reg[0]))
    a.wash(np.ones((a.H,a.W),np.float32),base,c2=hi,edge=0,var=.25,wob=0)
    if reg in('village','lantern','altar','observatory'):
        bh=dict(village=43,lantern=32,altar=64,observatory=51)[reg]; bw=bh*(2 if reg!='altar' else 1.6)
        for j,y in enumerate(np.arange(0,S+P,bh)):
            x=-(j%2)*bw/2
            while x<S+P:
                w=bw*r.uniform(.82,1.12)
                if r.rand()<.8: 
                    m=a.wash(a.rect(x+2,y+2,w-4,bh-4,3),mixc(base,hi,r.rand()*.9),edge=.3)
                    if r.rand()<.55: a.hatch(m,gap=7,al=.6)
                    a.ink(m,1.7,gap=.2)
                x+=w
    elif reg=='factory':
        for x in np.arange(0,S+P,128):
            for y in np.arange(0,S+P,128):
                m=a.wash(a.rect(x+3,y+3,122,122,2),mixc(base,hi,r.rand()*.8)); a.hatch(m,gap=9,al=.6); a.ink(m,2)
                for dx in(14,110):
                    for dy in(14,110): a.shape(a.ell(x+dx,y+dy,4.5,4.5),hi,ink=1.3,hatch=False)
    elif reg=='rail':
        for y in np.arange(0,S+P,64):
            for k in range(7): 
                m=a.poly(C([(k*100+r.randint(-20,20),y+r.randint(0,14)),(k*100+90,y+r.randint(-6,8)),(k*100+104,y+48),(k*100+40,y+60),(k*100-6,y+44)],5,True)); a.shape(m,mixc(base,hi,r.rand()*.9),ink=1.8,gap=8)
    else:
        for i in range(46): rock(a,r.randint(0,S+P),r.randint(0,S+P),r.randint(60,150),r.randint(44,100),mixc(base,hi,r.rand()*.8),ink=1.7,gap=8)
    im=a.out()[...,:3].astype(np.float32); t=np.linspace(0,1,P)
    o=im[:S,:S].copy(); o[:,:P]=o[:,:P]*t[None,:,None]+im[:S,S:S+P]*(1-t)[None,:,None]
    e=im[S:S+P,:S].copy(); e[:,:P]=e[:,:P]*t[None,:,None]+im[S:S+P,S:S+P]*(1-t)[None,:,None]
    o[:P]=o[:P]*t[:,None,None]+e*(1-t)[:,None,None]; save(f'{G}/art/tex/{reg}.webp',o.round().astype(np.uint8),86)
def noisetex(_):
    """이어붙는 잡음 3채널: 큰 얼룩, 잔결, 종이결"""
    S=256; r=np.random.RandomState(5); ch=[]
    for lo,hi in((2,7),(9,30),(50,120)):
        f=np.fft.fftfreq(S)*S; k=np.hypot(*np.meshgrid(f,f)); s=np.fft.fft2(r.randn(S,S))*((k>=lo)&(k<=hi)); n=np.real(np.fft.ifft2(s)); ch.append(np.clip(.5+n/n.std()*.2,0,1))
    save(f'{G}/art/tex/noise.png',(np.dstack(ch)*255).astype(np.uint8))
def plat(reg):
    base,hi,ac=PAL[reg]; a=Art(240,48,ord(reg[0])+3); wood=reg in('village','lantern','water')
    if reg=='factory':
        a.shape(a.rect(3,8,234,13,1),hi,ink=2.2,hatch=False)
        for x in range(12,234,15): a.stroke([(x,9),(x+7,20)],2)
        a.shape(a.rect(10,20,220,7,1),base,ink=1.8,hatch=False)
    elif reg in('moon','altar'): a.shape(a.poly([(4,8),(236,7),(229,24),(180,31),(120,27),(60,33),(14,25)]),mixc(hi,'c8b8a8',.25),ink=2.4,gap=7)
    else:
        a.shape(a.rect(3,8,234,15,1.5),mixc('8b6a45',hi,.35) if wood else mixc(hi,ac,.3),ink=2.3,gap=8)
        for x in (62,121,178): a.stroke([(x,9),(x+1,22)],2)
        for x in(24,204): a.shape(a.poly([(x,22),(x+14,22),(x+7,40)]),base,ink=1.8,hatch=False)
    a.save(f'{G}/art/tex/plat_{reg}.png')
    a=Art(240,48,9+ord(reg[0])); r=np.random.RandomState(4)
    for i in range(12):
        x=i*20+r.randint(0,6); h=r.randint(26,42); c=dict(village='5d5a35',factory='8a8078',rail='7b8288',altar='8d8a86',moon='a8322c').get(reg,mixc(hi,'303030',.2))
        a.shape(a.poly([(x-3,48),(x+8+r.randint(-4,4),48-h),(x+20,48)]),c,ink=2,gap=6)
    a.save(f'{G}/art/tex/spike_{reg}.png')
# ------------------------------------------------------------ 소품
PR={}
def prop(w,h,anchor='floor',regs=(),big=False,layer='back'):
    def d(f): PR[f.__name__]=(f,w,h,anchor,list(regs),big,layer); return f
    return d
V,LN,FC,RL,WT,OB,AL,MN='village','lantern','factory','rail','water','observatory','altar','moon'
@prop(96,190,regs=())
def save_lamp(a):
    a.glow(48,46,46,'ffd27a',.75); a.shape(a.rect(44,66,9,112),'3c3338',ink=2); a.shape(a.poly([(24,190),(34,174),(63,174),(73,190)]),'4a4046',ink=2.2)
    a.shape(a.poly([(30,28),(66,28),(60,68),(36,68)]),'ffd27a',ink=2.2,hatch=False); a.shape(a.poly([(24,29),(48,8),(72,29)]),'4a4046',ink=2.2); a.shape(a.ell(48,50,6,10),'fff2c4',ink=0,hatch=False)
@prop(96,190)
def save_lamp_off(a):
    a.shape(a.rect(44,66,9,112),'3c3338',ink=2); a.shape(a.poly([(24,190),(34,174),(63,174),(73,190)]),'4a4046',ink=2.2)
    a.shape(a.poly([(30,28),(66,28),(60,68),(36,68)]),'5a5560',ink=2.2); a.shape(a.poly([(24,29),(48,8),(72,29)]),'4a4046',ink=2.2)
@prop(52,58)
def jar(a): a.shape(a.poly(C([(14,14),(38,14),(48,32),(40,55),(12,55),(4,32)],6,True)),'a8794a',ink=2.3,gap=6); a.shape(a.rect(13,6,26,9,1),'6d4a34',ink=2,hatch=False); a.stroke([(12,32),(26,36),(40,32)],2,'e6c07a')
@prop(26,26)
def coin(a): a.shape(a.ell(13,13,10,10),'e6b85a',ink=2.2,hatch=False); a.shape(a.ell(15,11,6,6),'2a2230',ink=0,hatch=False); a.shape(a.ell(17.5,10,5,5),'e6b85a',ink=0,hatch=False)
@prop(48,40)
def note(a): a.shape(a.poly([(6,10),(38,4),(44,32),(11,37)]),'e8dcbc',ink=2,hatch=False); [a.stroke([(13,14+k*6),(36,10+k*6)],1.4,'5a4a44') for k in range(4)]
@prop(60,72)
def relic(a): a.glow(30,36,30,'ffe2a0',.5); a.shape(a.rect(12,30,36,32,2),'7a5238',ink=2.3,gap=6); a.shape(a.poly([(10,31),(16,16),(44,16),(50,31)]),'94653f',ink=2.3,gap=6); a.shape(a.rect(26,34,9,11),'e6b85a',ink=1.6,hatch=False)
@prop(70,90)
def shard(a): a.glow(35,45,35,'ff4a3a',.8); a.shape(a.poly([(34,8),(50,34),(44,78),(30,84),(18,50)]),'c22f2c',ink=2.6,gap=6); a.stroke([(34,10),(33,48),(30,82)],2.2,'ff9a80')
@prop(72,72)
def crate(a): a.shape(a.rect(5,6,62,62,1),'8a6440',ink=2.6,gap=8); a.stroke([(8,10),(64,64)],4,taper=False); a.ink(a.rect(12,13,48,48),2)
@prop(58,74,regs=(V,LN,FC,RL,WT))
def barrel(a): a.shape(a.poly(C([(10,6),(48,6),(54,38),(48,71),(10,71),(4,38)],5,True)),'7c5535',ink=2.4,gap=7); a.stroke([(5,24),(53,24)],4,'3a3036',False); a.stroke([(5,54),(53,54)],4,'3a3036',False)
@prop(96,96,'floor')
def boulder(a): rock(a,48,52,86,84,'6a6560',ink=2.6)
@prop(300,250,big=True)
def shop(a):
    a.shape(a.rect(46,120,210,112,2),'5b3d34',ink=2.4); a.shape(a.poly([(14,126),(66,38),(236,38),(288,126)]),'a34a35',ink=2.8,gap=9)
    for k in range(4): a.wash(a.poly([(40+k*62,122),(76+k*44,42),(92+k*44,42),(70+k*62,122)]),'e0c48e',alpha=.85)
    a.ink(a.poly([(14,126),(66,38),(236,38),(288,126)]),2.8); a.shape(a.rect(34,180,234,20,1),'8a6440',ink=2.6)
    for x,c in((62,'6d8a86'),(94,'c98a4a'),(126,'8a5a7a'),(170,'d2b26a'),(212,'6a7a50')): a.shape(a.ell(x,170,11,13),c,ink=2,hatch=False)
    for x in(66,232): a.shape(a.ell(x,226,22,22),'6d4a34',ink=2.6); a.shape(a.ell(x,226,6,6),'2c2226',ink=0,hatch=False)
    lantern(a,30,132,.9); lantern(a,272,132,.9)
@prop(420,240,big=True)
def station(a):
    a.shape(a.rect(8,206,404,30,1),'6b6460',ink=2.6)
    for x in(44,368): a.shape(a.rect(x,60,12,148,1),'5a4336',ink=2.4)
    a.shape(a.poly([(10,64),(60,20),(360,20),(412,64)]),'5d3a34',ink=2.8,gap=9); a.shape(a.rect(134,78,152,42,1),'e2d3ac',ink=2.6,hatch=False)
    a.shape(a.rect(96,176,110,10,1),'7c5535',ink=2.2); a.shape(a.rect(104,186,8,20),'5a4336',ink=1.8); a.shape(a.rect(190,186,8,20),'5a4336',ink=1.8); lantern(a,322,70,.9)
@prop(120,150,regs=())
def well(a): 
    a.shape(a.rect(16,84,88,62,2),'7b7468',ink=2.6,gap=7); [a.stroke([(18,104+k*20),(102,104+k*20)],2) for k in range(2)]
    a.shape(a.rect(20,30,8,56),'6d4a34',ink=2.2); a.shape(a.rect(92,30,8,56),'6d4a34',ink=2.2); a.shape(a.poly([(4,34),(60,4),(116,34)]),'7b4638',ink=2.6,gap=8); a.stroke([(60,30),(60,70)],2,taper=False); a.shape(a.rect(52,66,16,14),'8a6440',ink=2,hatch=False)
@prop(72,150,regs=())
def irondoor(a):
    a.shape(a.rect(5,4,62,144,1),'4c4a52',ink=3,gap=8); [a.shape(a.ell(x,y,3.5,3.5),'8d8a90',ink=1.2,hatch=False) for x in(14,58) for y in(16,52,98,136)]; a.shape(a.ell(48,78,7,7),'c7a766',ink=2,hatch=False); a.stroke([(8,74),(64,74)],3,taper=False)
@prop(78,150,regs=())
def crackwall(a):
    for i,(x,y,w,h) in enumerate([(3,2,40,36),(42,2,33,44),(3,38,32,40),(35,46,40,34),(3,78,44,36),(47,80,28,38),(3,114,34,34),(37,116,38,32)]): a.shape(a.rect(x,y,w,h,3),['7d756b','8a8174','6f675f'][i%3],ink=2.6,gap=6)
    a.stroke([(40,4),(30,40),(46,70),(28,104),(42,146)],4.5); a.stroke([(30,40),(8,58)],3); a.stroke([(46,70),(72,88)],3)
# 마을
@prop(330,330,regs=(V,),big=True)
def cottage(a): house(a,40,328,240,200,'9b8157','7c3f31',3,.6); a.shape(a.rect(130,238,54,90,1),'5b3d2e',ink=2.6); a.shape(a.rect(236,60,30,70),'6f5a4a',ink=2.4)
@prop(170,86,regs=(V,))
def fence(a): [a.shape(a.poly([(x,86),(x,22),(x+7,10),(x+14,22),(x+14,86)]),'8a6d48',ink=2,gap=6) for x in range(6,160,30)]; a.shape(a.rect(2,36,164,9,1),'7a5e3e',ink=2,hatch=False)
@prop(170,110,regs=(V,))
def haycart(a): a.shape(a.poly(C([(20,64),(40,22),(84,8),(132,24),(150,64)],6)),'c9a35a',ink=2.4,gap=5); a.shape(a.rect(10,62,150,18,1),'7a5538',ink=2.4); a.shape(a.ell(48,86,21,21),'6d4a34',ink=2.6); a.shape(a.ell(48,86,5,5),'2c2226',ink=0,hatch=False)
@prop(190,120,regs=(V,))
def ritetable(a):
    a.shape(a.rect(10,62,170,14,1),'5b3a34',ink=2.4); [a.shape(a.rect(x,76,10,44),'4a302c',ink=2) for x in(20,160)]
    for x in(40,95,150): a.shape(a.ell(x,56,15,7),'c9b892',ink=1.8,hatch=False); a.shape(a.rect(x-3,26,6,26),'e4dcc4',ink=1.5,hatch=False)
    a.shape(a.ell(95,28,24,24),'1c1820',ink=2.4,hatch=False); a.ink(a.ell(95,28,20,20),2,c=col('ffd27a'))
@prop(76,60,regs=(V,LN,OB))
def pots(a): [ (a.shape(a.poly([(x,34),(x+24,34),(x+20,58),(x+4,58)]),'a65f3f',ink=2,gap=5),[a.stroke([(x+12,34),(x+12+d,34-q)],3,'4f6b3c') for d,q in((-9,18),(0,26),(9,16))]) for x in(6,42)]
@prop(230,110,'ceil',regs=(V,LN))
def laundry(a):
    p=C([(2,6),(110,30),(228,6)],14); a.stroke(p,2,taper=False)
    for k,c in zip((4,9,14,19,24),('c9b892','a86a52','7d8a8a','cdb27a','8d7a94')): a.shape(a.rect(p[k][0]-14,p[k][1],28,40+k%7*4,3),c,ink=1.9,gap=6)
# 등불 거리
@prop(60,120,'ceil',regs=(LN,V))
def hanglamp(a): lantern(a,30,58,1.35,'ffb648',58,.0); a.glow(30,82,30,'ffb648',.45)
@prop(96,220,regs=(LN,))
def streetlamp(a): a.shape(a.rect(43,52,10,164),'3a2c30',ink=2.4); a.stroke(C([(48,54),(48,20),(80,18)],8),6,'3a2c30',False); lantern(a,78,22,1.2,'ffb648',0,.0); a.glow(76,40,20,'ffb648',.4)
@prop(260,190,regs=(LN,),big=True)
def stall(a): 
    a.shape(a.rect(20,118,220,66,2),'6d4531',ink=2.6); [a.shape(a.rect(x,40,9,80),'4d3030',ink=2) for x in(26,226)]
    a.shape(a.poly([(6,54),(26,14),(234,14),(254,54)]),'b8793a',ink=2.6,gap=8); [a.shape(a.ell(48+k*28,110,12,10),c,ink=2,hatch=False) for k,c in enumerate(('c2542f','d99a3c','7a8a45','c2542f','b88a5a','8a4a3a','d99a3c'))]
@prop(320,360,regs=(LN,),big=True)
def tenement(a): house(a,20,358,270,320,'6d4531','3a2028',3,.7,'flat'); a.shape(a.rect(120,268,60,90),'3a2028',ink=2.6); [a.shape(a.rect(30,y,250,8,1),'4d3030',ink=2,hatch=False) for y in(140,240)]
@prop(70,86,'wall',regs=(LN,))
def poster(a): a.shape(a.rect(5,5,58,74,3),'d9c08e',ink=2,hatch=False); a.shape(a.ell(34,30,14,14),'b03a2e',ink=1.8,hatch=False); [a.stroke([(14,54+k*8),(54,54+k*8)],2) for k in range(3)]
# 공장
@prop(300,330,regs=(FC,),big=True)
def boiler(a):
    a.shape(a.rect(40,60,220,262,3),'7c4632',ink=3,gap=10); a.shape(a.ell(150,62,110,48,0,180,360),'8f5a3e',ink=3); a.shape(a.ell(150,240,48,48),'2a1512',ink=3,hatch=False); a.glow(150,244,60,'ff7a35',.8)
    [a.stroke([(x,196),(x,286)],4,'3a2420',False) for x in(126,150,174)]; a.shape(a.ell(150,120,28,28),'d8c39a',ink=2.6,hatch=False); a.stroke([(150,120),(166,106)],3,'a02c22'); pipe(a,[(230,60),(230,10),(300,10)],22,'8a5236')
@prop(150,150,'wall',regs=(FC,))
def wallgear(a): gear(a,75,75,70,'8a5236',14,2.8)
@prop(90,170,regs=(FC,))
def valve(a): pipe(a,[(45,170),(45,60)],22,'6d4136'); a.ink(a.ell(45,42,30,30),7,c=col('a63a2c')); [a.stroke([(45,42),(45+28*np.cos(t),42+28*np.sin(t))],5,'a63a2c',False) for t in(0,1.57,3.14,4.71)]; a.shape(a.ell(45,42,7,7),'d8c39a',ink=2,hatch=False)
@prop(120,170,'ceil',regs=(FC,RL))
def pipedrop(a): pipe(a,[(30,-5),(30,90),(92,90),(92,150)],24,'7d4a38',2.4)
@prop(130,120,regs=(FC,))
def coalheap(a): a.shape(a.poly(C([(2,118),(30,64),(66,30),(100,66),(128,118)],6)),'2f2a2e',ink=2.6,gap=6)
# 철로
@prop(430,210,regs=(RL,),big=True)
def traincar(a):
    a.shape(a.rect(12,34,406,130,2),'7a3f38',ink=3,gap=10); a.shape(a.rect(2,20,426,18,2),'4a3a3e',ink=2.8); 
    [a.shape(a.rect(36+k*76,62,50,46,1),'e8c67c' if k in(1,3) else '27323a',ink=2.4,hatch=False) for k in range(5)]; a.shape(a.rect(12,132,406,9),'d2a75a',ink=1.6,hatch=False)
    [ (a.shape(a.ell(x,182,25,25),'3c444c',ink=3),a.shape(a.ell(x,182,6,6),'9aa4aa',ink=1.6,hatch=False)) for x in(74,134,296,356)]
@prop(70,230,regs=(RL,))
def signal(a): a.shape(a.rect(30,52,10,176),'3f4a52',ink=2.4); a.shape(a.rect(14,6,42,74,2),'2c343a',ink=2.8); a.shape(a.ell(35,26,12,12),'c2402f',ink=2,hatch=False); a.shape(a.ell(35,58,12,12),'4a4438',ink=2,hatch=False)
@prop(190,60,regs=(RL,))
def sleepers(a): [a.shape(a.rect(8+k*8,40-k*14,160,15,2),'6d5240',ink=2.3,gap=8) for k in range(3)]
@prop(130,90,regs=(RL,FC))
def handcart(a): a.shape(a.poly([(10,20),(120,20),(106,64),(24,64)]),'56616a',ink=2.8); [a.shape(a.ell(x,74,14,14),'2f363c',ink=2.4) for x in(36,94)]
@prop(100,84,'wall',regs=(RL,))
def railsign(a): a.shape(a.rect(6,14,88,46,1),'dcd3b4',ink=2.6,hatch=False); a.shape(a.poly([(22,30),(58,30),(58,22),(80,37),(58,52),(58,44),(22,44)]),'2c343a',ink=0,hatch=False)
# 물
@prop(300,120,regs=(WT,),big=True)
def boat(a): a.shape(a.poly(C([(6,40),(40,96),(150,112),(262,96),(294,30),(270,52),(150,62),(34,52)],5)),'7a5a3e',ink=3,gap=8); a.shape(a.rect(120,46,60,10),'5b4330',ink=2.2); a.stroke([(196,8),(250,74)],6,'8a6a48',False)
@prop(80,200,regs=(WT,))
def pierpost(a): a.shape(a.rect(28,14,24,186,2),'5b4a3a',ink=2.8); a.stroke([(24,50),(56,58)],6,'c4b48a',False); a.stroke([(24,60),(56,68)],6,'c4b48a',False); a.shape(a.ell(40,14,16,7),'7b6650',ink=2.2,hatch=False)
@prop(120,150,regs=(WT,))
def kelp(a): [a.shape(a.poly(C([(20+k*22,150),(10+k*22,100),(30+k*22,60),(16+k*24,14+k*8),(36+k*22,62),(24+k*22,104),(34+k*22,150)],5)),('2f6b58','3f8268','275a4e')[k%3],ink=2,gap=7) for k in range(4)]
@prop(110,170,'ceil',regs=(WT,))
def stalactite(a): a.shape(a.poly(C([(4,-4),(30,60),(50,166),(66,70),(106,-4)],6)),'2f595a',ink=2.8,gap=7)
@prop(150,96,'wall',regs=(WT,))
def net(a): [a.stroke(C([(6+k*22,4),(20+k*18,50),(14+k*22,92)],8),1.8,'b8a98a',False) for k in range(7)]; [a.stroke(C([(6,10+k*20),(74,26+k*18),(146,8+k*20)],8),1.8,'b8a98a',False) for k in range(4)]
# 천문대
@prop(330,300,regs=(OB,),big=True)
def telescope(a):
    a.shape(a.poly([(120,298),(160,160),(180,160),(226,298),(206,298),(170,190),(140,298)]),'4a3f3a',ink=2.8); a.shape(a.poly([(60,214),(44,180),(250,42),(280,92)]),'c7a766',ink=3,gap=9); a.shape(a.poly([(246,44),(264,30),(300,88),(280,98)]),'9a7c46',ink=2.8); a.shape(a.poly([(40,206),(28,186),(48,174),(62,204)]),'5a4f7c',ink=2.4); a.shape(a.ell(170,160,16,16),'e4b65c',ink=2.4,hatch=False)
@prop(190,240,regs=(OB,))
def bookshelf(a):
    a.shape(a.rect(5,5,180,232,1),'4e3a3a',ink=3); r=np.random.RandomState(a.seed)
    for j in range(4):
        a.wash(a.rect(14,14+j*56,162,48),'251f2e',edge=0); x=16
        while x<164:
            w=r.randint(9,18); h=r.randint(32,46)
            if r.rand()<.85: a.shape(a.rect(x,62+j*56-h,w,h),('7a4a4a','4f6480','b8975a','5d7a5c','83608a')[r.randint(5)],ink=1.5,gap=6)
            x+=w+1
@prop(130,170,regs=(OB,))
def orrery(a): a.shape(a.rect(60,90,9,74),'9a7c46',ink=2.2); a.shape(a.poly([(34,170),(48,156),(82,156),(96,170)]),'6d5a3a',ink=2.4); [a.ink(a.ell(65,62,q,q*.62,18),2.6,c=col('c7a766')) for q in(58,40,22)]; a.shape(a.ell(65,62,9,9),'ffcf70',ink=2,hatch=False); a.shape(a.ell(111,44,7,7),'d9d2c0',ink=1.8,hatch=False); a.shape(a.ell(38,46,5,5),'b03a2e',ink=1.6,hatch=False)
@prop(190,110,regs=(OB,))
def desk(a): a.shape(a.rect(6,44,178,14,1),'6d4a3a',ink=2.6); [a.shape(a.rect(x,58,12,52),'553a30',ink=2.2) for x in(16,162)]; a.shape(a.poly([(50,40),(110,34),(116,44),(54,46)]),'e8dcbc',ink=1.8,hatch=False); a.shape(a.rect(140,22,8,22),'e4dcc4',ink=1.6,hatch=False); a.shape(a.ell(144,17,4,7),'ffc56b',ink=0,hatch=False)
@prop(150,120,'wall',regs=(OB,))
def starchart(a):
    a.shape(a.rect(6,6,138,106,2),'2c2850',ink=2.6,hatch=False); r=np.random.RandomState(3); p=r.randint(20,100,(9,2))*np.array([1.25,.9]); a.stroke(p[:5],1.4,'c7a766',False); a.stroke(p[5:],1.4,'c7a766',False); [a.wash(a.ell(x,y,3,3),'fff0c0',edge=0) for x,y in p]
@prop(110,170,'wall',regs=(OB,LN))
def window(a): arch(a,4,166,102,160,'5a4f7c',12,2.4); a.shape(a.poly([(17,164),(17,58),(30,28),(55,18),(80,28),(93,58),(93,164)]),'e9c46f',ink=2,hatch=False); a.stroke([(55,18),(55,164)],4,'3a3562',False); a.stroke([(17,90),(93,90)],4,'3a3562',False)
# 제단
@prop(150,290,regs=(AL,),big=True)
def statue(a):
    a.shape(a.rect(20,240,110,48,2),'56555c',ink=2.8); a.shape(a.poly(C([(40,242),(34,150),(52,90),(98,90),(116,150),(110,242)],6)),'6d6b70',ink=2.8,gap=8); a.shape(a.ell(75,62,28,32),'77757a',ink=2.8); a.stroke([(56,60),(94,60)],8,'4a4a52',False); a.shape(a.ell(75,170,20,20),'2a2a33',ink=2.4,hatch=False); a.ink(a.ell(75,170,15,15),2,c=col('c9a35a'))
@prop(130,80,regs=(AL,V))
def candles(a): [ (a.shape(a.rect(x,78-h,13,h),'d8cbb0',ink=2,gap=5),a.wash(a.ell(x+6,72-h,4,8),'ffb95c',edge=0)) for x,h in((8,32),(30,52),(54,40),(78,58),(102,28))]; a.glow(66,30,60,'ff9a4a',.35)
@prop(84,110,regs=(AL,))
def urn(a): a.shape(a.poly(C([(26,14),(58,14),(76,48),(60,104),(24,104),(8,48)],6,True)),'5f5d66',ink=2.6,gap=7); a.stroke([(10,48),(42,56),(74,48)],3.5,'c9a35a')
@prop(70,220,'ceil',regs=(AL,FC))
def chain(a): [a.ink(a.ell(35+(k%2)*2,12+k*22,(9,5)[k%2],14),4,c=col('77757a')) for k in range(9)]
@prop(170,200,regs=(AL,))
def brokenpillar(a): a.shape(a.poly([(44,198),(44,60),(70,36),(92,64),(124,44),(124,198)]),'62616a',ink=3,gap=9); a.shape(a.rect(30,176,108,22,2),'56555c',ink=2.6)
@prop(190,300,big=True)
def cagedoor(a): a.shape(a.rect(6,4,178,294,2),'2a2a32',ink=3.2,hatch=False); [a.shape(a.rect(x,10,11,286),'6a6870',ink=2.4,gap=6) for x in range(20,176,28)]; [a.shape(a.rect(8,y,174,13),'5a585f',ink=2.4) for y in(76,206)]; a.shape(a.rect(80,126,32,40,1),'c9a35a',ink=2.8,gap=6)
# 붉은 달 / 등반
@prop(120,170,regs=(MN,))
def redcrystal(a): a.glow(60,110,60,'ff4a3a',.35); [a.shape(a.poly([(x-w,168),(x-w*.5,168-h*.75),(x+d,168-h),(x+w*.7,168-h*.6),(x+w,168)]),c,ink=2.6,gap=6) for x,w,h,d,c in((34,18,90,-8,'8a2424'),(86,20,112,14,'a52c28'),(60,22,156,2,'c23a30'))]
@prop(200,110,regs=(MN,))
def redroot(a): [a.shape(a.line(C(p,8),w),'7d1f22',ink=2.4,gap=6) for p,w in(([(4,108),(50,60),(110,84),(196,40)],15),([(30,108),(80,36),(140,20),(186,70)],10),([(90,108),(120,60),(160,104)],9))]
@prop(230,150,'ceil',regs=(MN,))
def redvine(a): [a.shape(a.line(C([(x,-6),(x+d,50),(x-d,h)],8),9),'7d1f22',ink=2.2,gap=6) for x,d,h in((30,12,130),(80,-14,90),(130,16,144),(190,-10,104))]
@prop(340,240,big=True)
def moonengine(a): 
    a.shape(a.rect(30,200,280,38,1),'5d4a3c',ink=3); gear(a,84,170,56,'a07c48',14,2.8); gear(a,252,176,46,'8a6a48',12,2.8); a.shape(a.rect(120,40,96,162,2),'6a5f9c',ink=3,gap=9); a.shape(a.poly([(112,44),(168,4),(224,44)]),'c7a766',ink=3); a.shape(a.rect(144,110,48,90),'221f3c',ink=2.6,hatch=False)
def one(n):
    if n.startswith('tex:'): tex(n[4:])
    elif n=='noise': noisetex(0)
    elif n.startswith('plat:'): plat(n[5:])
    else:
        f,w,h,*_=PR[n]; a=Art(w,h,sum(map(ord,n))); f(a); a.save(f'{G}/art/props/{n}.png')
    return n
if __name__=='__main__':
    sel=sys.argv[1:]; jobs=['tex:'+r for r in PAL]+['noise']+['plat:'+r for r in PAL]+list(PR); jobs=[j for j in jobs if not sel or j in sel]
    with Pool(4) as p: list(p.imap_unordered(one,jobs))
    json.dump({n:dict(w=v[1],h=v[2],anchor=v[3],regs=v[4],big=v[5]) for n,v in PR.items()},open(f'{G}/data/props.json','w'))
