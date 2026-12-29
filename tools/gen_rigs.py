"""관절 인물. 부위마다 따로 그려 한 장에 모으고, 회전축과 앞뒤 순서를 game/data/rigs.json 에 적는다. 좌표는 발밑이 (0,0), 오른쪽을 본다."""
import sys
from art import *
from style_ref import hand_claw,OL,eyes
G_=lambda *a:spline(a,True,8); L_=lambda *a:spline(a)
CLAW='e8ddd0'; RIG={}; SCL={}
def rig(name,sc=2.4):
    def d(f): RIG[name]=f; SCL[name]=sc; return f
    return d
def shade(k,q,c0,c1,y0,y1,w=2.6,rim=None,mid=None):
    k.fill(q,'',1,sh=k.grad((0,y0),(0,y1),[(c0,1),(mid or mix(c0,c1,.6),1),(c1,1)])); k.outline(q,w,OL)
def folds(k,q,c,n=20,a=.4,box=None):
    q=np.asarray(q); x0,y0=q.min(0); x1,y1=q.max(0); k.clip(q)
    for _ in range(n): u=k.r.uniform(x0+2,x1-2); v=k.r.uniform(y0+(y1-y0)*.2,y1-6); h=k.r.uniform(.08,.28)*(y1-y0); cx=(x0+x1)/2; k.line(spline([(cx+(u-cx)*.8,v),(cx+(u-cx)*.92,v+h*.5),(u,v+h)],n=5),1.1,c,a*k.r.uniform(.3,1),.2,0,0)
    k.rest()
def limb(k,pts,w,c,t=.8,hi=None,e=1):
    q=spline(pts); e and k.fill(ell(*q[0],(w+3.4)/2,(w+3.4)/2,16),OL); k.line(q,w+3.4,OL,1,1,t); c and e and k.fill(ell(*q[0],w/2,w/2,16),c); c and k.line(q,w,c,1,1,t); hi and k.line(q+np.array([w*.26,-w*.1]),1.3,hi,.85,.2,.1)
# ------------------------------------------------------------------ 사람
def tousled(k,hx,hy,base='1b1e30',hi='8f9ac0',grey=1,s=1.):
    """헝클어진 짧은 머리: 정수리에서 뻗는 머리 다발"""
    T=[(-15,8,-13,-4),(-19,2,-15,-9),(-20,-6,-15,-13),(-17,-14,-11,-17),(-11,-20,-5,-19),(-3,-23,2,-20),(6,-22,8,-18),(14,-18,11,-14)]
    cap=G_((hx-12*s,hy+5*s),(hx-14.5*s,hy-4*s),(hx-12*s,hy-13*s),(hx-3*s,hy-18*s),(hx+7*s,hy-16*s),(hx+10*s,hy-10.5*s),(hx+4*s,hy-10*s),(hx-2*s,hy-7*s),(hx-5.5*s,hy-1*s),(hx-8*s,hy+5*s))
    for x,y,mx,my in T: q=spline([(hx-3*s,hy-10*s),(hx+mx*s,hy+my*s),(hx+x*s,hy+y*s)],n=8); k.line(q,10*s,OL,1,1,0,0)
    k.fill(cap,base); k.outline(cap,2,OL)
    for x,y,mx,my in T: q=spline([(hx-3*s,hy-10*s),(hx+mx*s,hy+my*s),(hx+x*.95*s,hy+y*.95*s)],n=8); k.line(q,6.4*s,base,1,1,0,0); k.line(q[3:],1.2,hi,.55,.4,0,0)
    for x,y in((9,-6),(4,-4.5),(0,-3)): q=spline([(hx-2*s,hy-14*s),(hx+(x*.9)*s,hy-13*s),(hx+x*s,hy+y*s)],n=8); k.line(q,5.4*s,OL,1,.8,0,0); k.line(q,3.2*s,base,1,.8,0,0); k.line(q[4:],1.1,hi,.7,.4,0,0)   # 앞머리
    if grey: 
        for o in(0,2.4): k.line(spline([(hx-10*s,hy-(1+o)*s),(hx-9*s,hy-(8+o)*s),(hx-3*s,hy-(14+o*.7)*s)]),1.7,'d4d8e6',.95,.1,.1)
def face(k,hx,hy,sk,s=1.,old=0,eye=1,brow='2a2c3e',nose=1.,sh='7d7f9c'):
    f=G_((hx-8*s,hy-9*s),(hx+1*s,hy-13*s),(hx+8.6*s,hy-9*s),(hx+10*s,hy-3.4*s),(hx+(10+3.6*nose)*s,hy+2.4*s),(hx+10.4*s,hy+4.4*s),(hx+9.4*s,hy+10*s),(hx+3*s,hy+13*s),(hx-5*s,hy+9*s),(hx-8.6*s,hy)); k.fill(f,sk); k.clip(f); k.fill(G_((hx-14*s,hy-14*s),(hx-4*s,hy-9*s),(hx-4.6*s,hy+4*s),(hx+1*s,hy+18*s),(hx-16*s,hy+14*s)),sh,.55); k.rest(); k.outline(f,2.4,OL)
    if eye: eyes(k,hx+2.2*s,hy+.4*s,.72*s,gap=6.2*s,h=4.6)
    k.line(spline([(hx+3.4*s,hy+8.2*s),(hx+7*s,hy+9*s),(hx+10*s,hy+7.8*s)]),1.3,OL,.9,.2,.2); k.line(spline([(hx-.4*s,hy-4.8*s),(hx+2.6*s,hy-6.2*s),(hx+5*s,hy-5.2*s)]),2.2,brow,1,.4,.4); k.line(spline([(hx+7*s,hy-5.4*s),(hx+9.6*s,hy-5.2*s)]),2,brow,1,.4,.4)
    if old: [k.line(spline([(hx+a*s,hy+b*s),(hx+(a+2.4)*s,hy+(b+1.6)*s)]),1,OL,.6,.2,0) for a,b in((0,4),(-1,2.4),(8,3.6),(3,-9),(5,-8.4))]
    return f
def ear(k,x,y,sk): k.fill(ell(x,y,2.6,3.8),sk); k.outline(ell(x,y,2.6,3.8),1.6,OL)
@rig('father')
def _father():
    C,C2,LN='46568a','1d2546','a9bcf0'; P=[]; add=lambda *a:P.append(a)
    def wing(k):
        for a,b in(((-30,-86),(-34,-66)),((-34,-66),(-30,-50))): q=G_((-8,-56),a,(a[0]-10,(a[1]+b[1])/2+2),b); k.fill(q,'1e142c',.97); k.outline(q,1.6,OL); hatch(k,q[:24],14,5,'b06a8a',.35,1)
        for bx,by,mx,my,tx,ty in((-6,-60,-30,-86,-52,-66),(-7,-54,-34,-66,-55,-42),(-7,-48,-30,-50,-46,-22)): q=L_((bx,by),(mx,my),(tx,ty)); k.line(q,6.4,OL,1,1,0); k.line(q+np.array([-.6,-1.2]),1.4,'c67a9c',.9,.3,0); k.fill(ell(mx,my,3.6,3.6,14),OL); k.fill(ell(mx-.6,my-1,1.4,1.4,8),'c67a9c')
    add('wing','body',-7,-55,-6,wing)
    def flap(sh): 
        def f(k): q=G_((-2,-62),(-12,-58),(-18,-34),(-31,-15 if not sh else -21),(-24,-19 if not sh else -26),(-18,-12 if not sh else -16),(-8,-20 if not sh else -26),(0,-30)); shade(k,q,C2,'10162c',-60,-6); folds(k,q,LN,14,.35); k.line(L_((-12,-58),(-18,-34),(-29,-16 if not sh else -22)),1.5,LN,.8,.1,.1)
        return f
    add('flap','body',-6,-54,-3,flap(0)); add('flap_t','body',-6,-54,-3,flap(1))
    def leg(dx):   # 바지 자락과 목이 긴 신발. 앞다리가 밝고 뒷다리가 어둡다
        def f(k):
            fr=dx>0; q=G_((dx-5.2,-34),(dx+5,-34),(dx+4.2,-18),(dx+3.4,-9),(dx-3.6,-9),(dx-4.6,-20)); shade(k,q,'5a6694' if fr else '333c5e','39426a' if fr else '222942',-34,-9,2.2); k.line([(dx+3,-30),(dx+2.2,-12)],1.5,LN,.85 if fr else .4)
            b=G_((dx-4.4,-11),(dx+4.2,-11),(dx+3.8,-6),(dx+10,-3.6),(dx+10.6,0),(dx-4.6,0)); shade(k,b,'2a2f4a','10131f',-11,0,2.2); k.line(L_((dx-3.6,-10.4),(dx+3.4,-10.4)),1.7,LN,.9 if fr else .5); k.line([(dx+4,-4.8),(dx+9,-3)],1.4,LN,.95 if fr else .5)
        return f
    def legb(dx):
        def f(k):
            q=L_((dx,-33),(dx+6,-21),(dx-3,-10),(dx+1,-2)); k.line(q,8.6,OL,1,1,.65,0); k.line(q+np.array([1.4,0]),1.4,'a86c96',.8,.2,.1); hatch(k,q,4,5,'a86c96',.5,1)
            for t in(0,1,2): k.line(L_((dx,-3),(dx+5+t*3,-4),(dx+7+t*4,1)),3.8,OL,1,1,0,0); k.line([(dx+4+t*3.6,-2.6),(dx+7+t*4,.8)],1.3,CLAW,.9,.6,0,0)
        return f
    for n,dx,z in(('legB',-6,-2),('legF',6,-1)): add(n,'',dx,-32,z,leg(dx)); add(n+'_b','',dx,-32,z,legb(dx))
    def armb(cl):
        def f(k):
            limb(k,[(-8,-58),(-14,-44),(-13,-31)],5.6,C2 if not cl else '20263f',.8,LN)
            hand_claw(k,-13,-28,.9,1) if cl else (k.fill(ell(-13,-28,4,4.4),OL),k.fill(ell(-13,-28.4,2.4,2.8),'5a6696'))
        return f
    add('armB','body',-8,-58,-4,armb(0)); add('armB_c','body',-8,-58,-4,armb(1))
    def body(kind):
        def f(k):
            hem=[(-20,-19),(-14,-24),(-8,-17),(-1,-24),(5,-31),(10,-23),(14,-27),(17,-23)] if kind==0 else [(-19,-19),(-13,-24),(-7,-15),(0,-24),(6,-16),(11,-25),(15,-18),(20,-24)] if kind==1 else [(-13,-25),(-7,-21),(0,-25),(6,-21),(12,-26)]
            if kind<2: up=spline([(17.5,hem[-1][1]),(13.5,-38),(12.5,-52),(11,-64),(0,-69),(-11,-64),(-13,-50),(-17,-32),hem[0]],n=8); c,c2=C,C2
            else: up=spline([(12,-26),(12,-40),(12,-54),(10,-64),(0,-68),(-10,-64),(-12,-52),(-13,-38),hem[0]],n=8); c,c2='a09cae','4e4a62'
            q=np.concatenate([up,hem[1:-1]]); shade(k,q,c,c2,-70,-10,2.9); k.clip(q)
            for a,b,cx in((-4,-13,-8),(1,-3,-1),(6,7,6),(10,15,11)): k.line(L_((a,-52),(cx,-34),(b,-8)),2.6,OL,.5,0,1)
            k.fill(G_((-22,-60),(-9,-62),(-12,-36),(-20,-10),(-36,-4)),OL,.4)
            if kind<2: k.fill([(-14,-34),(-3,-36),(-1,-25),(-13,-22)],'9a94a6'); [k.line([(u,v),(u+1.6,v+3)],1.4,OL,.9,1,1,0) for u,v in((-13,-35),(-9,-36),(-5,-37),(-12,-24),(-7,-25),(-3,-27))]; [k.line([(u,hem[0][1]-1+(3 if u>-14 else 0)),(u+2.2,hem[0][1]-1.4+(3 if u>-14 else 0))],1.2,'d9c08a',.7,1,1,0) for u in range(-18,18,5)]
            else: [k.line([(u,v),(u+3,v+5)],2,OL,.8,.4,0) for u,v in((-9,-52),(6,-36),(-4,-34))]
            k.rest(); folds(k,q,LN if kind<2 else 'ffffff',26,.42); k.line(up[2:24],1.6,LN,.9,.1,.1); k.line([(3,-62),(4,-20 if kind<2 else -28)],1.4,OL,.8); [k.fill(ell(6.4,y,1.5,1.5,10),'d9c08a') for y in((-52,-43,-34) if kind<2 else (-54,-46,-38))]
        return f
    for i,n in enumerate(('body_0','body_1','body_2')): add(n,'body',0,-28,0,body(i))
    add('body','',0,-28,0,None)
    def gill(k): k.glow(5,-52,20,'5fd0c4',.35); [k.line(L_((0,-58+i*6.4),(6,-55.5+i*6.4),(11.5,-58+i*6.4)),4,OL,1,.2,.2,0) or k.line(L_((0,-58+i*6.4),(6,-55.5+i*6.4),(11.5,-58+i*6.4)),2,'8ff0e0',1,.1,.1,0) for i in range(3)]
    add('gill','body',5,-52,1,gill)
    def collar(k): q=G_((-13,-72),(-12.5,-60),(-2,-57),(5,-60),(12,-58),(15.5,-69),(8,-65),(-4,-65)); shade(k,q,'2c3862',C2,-72,-57,2.4); k.line(L_((-11,-70),(-4,-63.6),(8,-63.4),(14,-67.6)),1.5,LN,.95,.1,.1); t=[(3,-64),(9,-64),(7,-50),(4.6,-50)]; k.fill(t,'c2b494'); k.outline(t,1.4,OL)
    add('collar','body',0,-62,2,collar)
    def neck(k):
        k.line([(0,-60),(2,-72)],9,OL,1,1,1); k.line([(0,-60),(2,-72)],5.6,'8c8696',1,1,1)
        for d in(-1,1): [k.line(L_((d*6+1,-66+i*2.5),(d*(12+i)+1,-69+i*4),(d*(17-i*2)+1,-65+i*5)),3.2,OL,1,1,0,0) or k.line(L_((d*6+1,-66.6+i*2.5),(d*(12+i)+1,-69.8+i*4)),1.2,'8ff0e0',.9,.6,0,0) for i in range(3)]
    add('neck','body',0,-62,2,neck)
    def head(v):
        def f(k):
            hx,hy=4,-81; sk=('e6d8c8','cfc4c8','cfc4c8')[v]; face(k,hx,hy,sk,eye=v<2); fc=G_((hx-9,hy+5),(hx-2,hy+5.6),(hx+4,hy+7.0),(hx+10,hy+5.4),(hx+9.6,hy+9.6),(hx+3,hy+12.6),(hx-5,hy+9)); k.fill(fc,'565a74',.92); [k.line([(u,w),(u+.8,w+2.2)],1,OL,.6,1,0,0) for u,w in zip(np.linspace(hx-6,hx+8,9),[hy+8,hy+9,hy+9.6,hy+10,hy+10,hy+10,hy+9.6,hy+9,hy+7.6])]; k.line(L_((hx+3.4,hy+8.2),(hx+7,hy+9),(hx+9.6,hy+7.8)),1.4,OL,1,.2,.2)
            if v==2: k.fill(ell(hx+1.6,hy+.4,1.8,3.1),OL); k.glow(hx+7.6,hy,26,'ffb84a',.55); k.fill(ell(hx+7.6,hy,4.9,5.2),OL); k.fill(ell(hx+7.6,hy,3.7,4),'ffcf6c'); k.fill(ell(hx+7.6,hy,2.2,2.5),OL); [k.line(L_((hx+5-i*3,hy+5.4),(hx+3.6-i*3,hy+8.4),(hx+3-i*4,hy+12.6)),1.4,OL,.85,.6,0,0) for i in(0,1)]
            if v==1: [k.line(L_((hx-3+i*3,hy+3),(hx-4+i*3,hy+7),(hx-3.4+i*2.6,hy+11)),1.2,OL,.7,.6,0,0) for i in(0,1)]
            ear(k,hx-7,hy+1.6,sk); tousled(k,hx,hy)
        return f
    for i in range(3): add(f'head_{i}','head',3,-67,3,head(i))
    add('head','body',3,-67,3,None)
    def armf(cl):
        def f(k):
            limb(k,[(8,-59),(14,-47),(12,-32)],7.2,C,.86,LN)
            hand_claw(k,12,-28,.98) if cl else (k.fill(ell(12,-28.6,4.6,5),OL),k.fill(ell(12,-29,2.9,3.3),'6a78ac'))
        return f
    add('armF_h','armF',8,-59,6,armf(0)); add('armF_c','armF',8,-59,6,armf(1)); add('armF','body',8,-59,6,None)
    def bar(k): q=spline([(-10,-21),(12,-29),(40,-39),(47,-39.4),(49,-33.6)],n=10); k.line(q,6.6,OL,1,1,.8,0); k.line(q,3.6,'b9c3de',1,1,.7,0); k.line(q+np.array([0,-.9]),1.1,'ffffff',.9,.4,.4,0); k.line([(4,-26),(14,-29.6)],5,'6a4a3a',1,1,1); [k.line([(5+i*2.6,-29+i*-.9),(6+i*2.6,-24.6-i*.9)],1,OL,.8) for i in range(4)]
    add('bar','armF',12,-29,5,bar)
    def giant(k):
        A=G_((2,-68),(14,-75),(27,-71),(37,-57),(42,-40),(41,-22),(35,-12),(22,-13),(18,-22),(21,-36),(17,-46),(7,-50),(0,-58))
        for u,v,e,g in((14,-73,15,-88),(24,-71,31,-85),(33,-62,45,-73),(39,-49,53,-57),(41,-35,55,-38)): k.fill(spline([(u-5,v+4),(e,g),(u+5,v+7)],n=6),OL); k.line([(u-1,v+1),(e-.6,g+3)],1.4,'d07a9c',.9,.8,0)
        k.fill(A,'',1,sh=k.grad((0,-75),(0,-12),[('4a2c52',1),('180f22',1)])); mottle(k,A,['d07a9c',K],.14,16,(4,14)); k.clip(A)
        for p_ in([(6,-66),(18,-62),(29,-66)],[(14,-54),(24,-51),(36,-58)],[(18,-42),(28,-39),(42,-44)],[(18,-28),(29,-26),(43,-30)]): k.line(spline(p_),3.2,OL,.9,.1,.1); k.line(spline(p_)+np.array([0,2]),1.4,'b86a90',.9,.1,.1)
        for _ in range(30): u,v=k.r.uniform(4,40),k.r.uniform(-72,-16); k.line([(u,v),(u+2,v+5)],1,'d88aa8',k.r.uniform(.15,.5),.4,0,0)
        k.rest(); k.outline(A,3,OL); k.line(L_((16,-73),(28,-68),(38,-52),(41,-36)),1.7,'f0a4bc',.9,.1,.1)
        for i in range(4): c=L_((22+i*5,-15),(19+i*8,-7),(25+i*7.4,1)); k.line(c,7,OL,1,1,0,0); k.line(c[8:],2.4,CLAW,.95,.5,0,0)
    add('armF_g','armF',8,-62,6,giant)
    return P
def person(H=100,coat='46568a',c2=None,skin='f0e3d3',hem='coat',hair=None,extra=None,kid=0,sleeve=None,shoe=OL,rim=None,apron=None,hands=None,wide=1.,old=0,eye=1):
    """이웃들. kid=1 이면 작은 몸 비례"""
    c2=c2 or mix(coat,K,.62); rim=rim or mix(coat,'ffffff',.5); sl=sleeve or coat; P=[]; add=lambda *a:P.append(a)
    sy,hy,hx=(-47,-64,2) if kid else(-60,-81,3); by=-9 if hem!='pants' else -26; w=wide
    def leg(dx,z):
        def f(k): q=G_((dx-3.4,sy*.45),(dx+3.4,sy*.45),(dx+3,-5),(dx+8,-2.6),(dx+8.4,0),(dx-3.4,0)); shade(k,q,mix(c2,K,.2),'0c0c14',sy*.45,0,2); k.line([(dx+3.2,-3),(dx+7,-2)],1.1,rim,.6)
        return f
    for n,dx,z in(('legB',-5,-2),('legF',5,-1)): add(n,'',dx,sy*.45,z,leg(dx,z))
    hs=hands or skin
    def arm(x0,z,b):
        def f(k):
            q=[(x0,sy+1),(x0+(6 if not b else -5),sy*.76),(x0+(5 if not b else -4),sy*.52)]; limb(k,q,5.6 if kid else 6.6,mix(sl,K,.35) if b else sl,.84,rim); k.fill(ell(q[2][0],q[2][1]+3,3.6,4),OL); k.fill(ell(q[2][0],q[2][1]+2.8,2.2,2.6),mix(hs,'7d7f9c',.3))
        return f
    add('armB','body',-7*w,sy+1,-4,arm(-7*w,-4,1)); add('body','',0,sy*.5,0,None)
    def body(k):
        W=(20 if hem=='skirt' else 17 if hem=='coat' else 12)*w; up=spline([(W,by),(11*w,sy*.62),(10*w,sy*.92),(9*w,sy-3),(0,sy-7),(-9*w,sy-3),(-11*w,sy*.86),(-13*w,sy*.6),(-W-2,by+1)],n=8); n=7; bt=[(x,by+(4 if i%2 else -1)) for i,x in enumerate(np.linspace(-W+1,W-2,n))] if hem!='skirt' else [(x,by+1.5*np.sin(i*1.7)) for i,x in enumerate(np.linspace(-W+1,W-2,9))]
        q=np.concatenate([up,bt]); shade(k,q,coat,c2,sy-6,by,2.8); k.clip(q); [k.line(L_((a*w,sy*.86),((a+m)*.5*w,sy*.5),(m*w,by)),2.3,OL,.45,0,1) for a,m in((-5,-11),(0,-2),(5,8),(8,14))]; k.fill(G_((-W-6,sy-4),(-8*w,sy-4),(-11*w,sy*.5),(-W-8,by+4)),OL,.35)
        if apron: a=G_((-7*w,sy*.7),(8*w,sy*.7),(W*.72,by+3),(-W*.62,by+3)); k.fill(a,apron); k.outline(a,1.6,OL); hatch(k,a[:18],14,4,OL,.25,1)
        k.rest(); folds(k,q,rim,22,.4); k.line(up[2:24],1.5,rim,.9,.1,.1)
        if hem=='coat': k.line([(3*w,sy-2),(4*w,by)],1.3,OL,.8); [k.fill(ell(6*w,sy*v,1.4,1.4,10),'d9c08a') for v in(.86,.7,.54)]
        if extra: extra(k,'body',sy,hx,hy)
    add('body_','body',0,sy*.5,0,body)
    def head(k):
        s=1 if not kid else .92
        if extra: extra(k,'back',sy,hx,hy)
        face(k,hx,hy,skin,s,old,eye); ear(k,hx-7*s,hy+1.6,skin); hair and hair(k,hx,hy,s)
        if extra: extra(k,'head',sy,hx,hy)
    add('head','body',hx-1,hy+13,3,head); add('armF','body',7*w,sy+1,6,arm(7*w,6,0))
    if extra: 
        def hold(k): extra(k,'hand',sy,hx,hy)
        add('hold','armF',12*w,sy*.48,5,hold)
    return P
def eunha_hair(k,hx,hy,s):
    hr,hl='241a28','b9a6c8'; q=G_((hx-13.6,hy+8),(hx-15,hy-5),(hx-10,hy-15),(hx,hy-18.6),(hx+9,hy-14.6),(hx+12.4,hy-5),(hx+9,hy-5.6),(hx+7,hy-9),(hx+4,hy-4.8),(hx+1,hy-8.6),(hx-3,hy-4),(hx-6,hy+3),(hx-6.4,hy+10),(hx-10,hy+12)); k.fill(q,hr); k.outline(q,2.2,OL)
    for i in range(9): k.line(spline([(hx-12+i*2.1,hy+4-i*1.6),(hx-11+i*2.2,hy-7-i*.7),(hx-3+i*1.7,hy-16+i*.3)]),1.1,hl,.6,.1,.1,0)
    k.line(L_((hx-10,hy-4),(hx-5,hy-9)),4,OL,1,.8,.8,0); k.line(L_((hx-10,hy-4),(hx-5,hy-9)),2.6,'e0ac5e',1,.8,.8,0)
def _eun(scarf=1,long=0):
    def ex(k,w,sy,hx,hy):
        if w=='back': q=G_((hx-13,hy-7),(hx-3,hy-17),(hx+7,hy-15),(hx+9,hy),(hx+4,hy+9),(hx-6,hy+13),(hx-12,hy+10),(hx-18,hy+13),(hx-15.6,hy+3)) if not long else G_((hx-13,hy-7),(hx-3,hy-17),(hx+7,hy-15),(hx+9,hy),(hx-2,hy+14),(hx-6,hy+34),(hx-14,hy+42),(hx-17,hy+26),(hx-15.6,hy+3)); k.fill(q,'241a28'); k.outline(q,2.2,OL); [k.line(L_((hx-12+i*3,hy),(hx-14+i*2.6,hy+(8 if not long else 20)),(hx-13+i*1.6,hy+(12 if not long else 38))),1.1,'b9a6c8',.5,.1,0,0) for i in range(3)]
        if w=='body' and scarf: s_=G_((-11,sy-9),(0,sy-4),(11,sy-9),(12,sy-2),(0,sy+3),(-12,sy-1)); k.fill(s_,'d8c9a4'); k.outline(s_,2.2,OL); hatch(k,s_[24:46],5,3,'7a6a4a',.6,1); [k.line([(u,-16),(u+2,-16.4)],1.1,'e8d8b0',.7,1,1,0) for u in range(-12,14,5)]
    return ex
def scarf_part(P,sy=-47):
    def f(k): t=G_((-6,sy-1),(-20,sy+2),(-36,sy-1),(-35,sy+7),(-18,sy+9),(-5,sy+5)); k.fill(t,'b9a67e'); k.outline(t,2.2,OL); hatch(k,t[:18],6,3,'6a5a3e',.5,1); [k.line([(-34+i*.4,sy+1+i*1.6),(-39,sy+1.6+i*1.7)],1.3,'8a7a56',1,1,0,0) for i in range(4)]
    P.append(('tail','body',-6,sy+2,-3,f)); return P
rig('eunha')(lambda:scarf_part(person(coat='8c4858',kid=1,hem='skirt',hair=eunha_hair,extra=_eun())))
rig('eunha_kid')(lambda:person(coat='a06a5a',kid=1,hem='skirt',hair=eunha_hair,extra=_eun(0)))
rig('eunha_adult')(lambda:person(coat='3e4a78',hem='coat',hair=eunha_hair,extra=_eun(1,1)))
def _isu(k,w,sy,hx,hy):
    if w=='back': [k.line(spline(q),5.6,OL,1,1,0,0) for q in([(hx-7,hy-6),(hx-13,hy+3),(hx-10,hy+8)],[(hx-5,hy-6),(hx-8,hy+5),(hx-4,hy+10)])]
    if w=='head': q=G_((hx-14,hy-3),(hx-15,hy-12),(hx-4,hy-21),(hx+9,hy-18),(hx+13,hy-8),(hx+20,hy-5),(hx+18,hy-2),(hx+3,hy-5)); shade(k,q,'7a6060','3a2c30',hy-20,hy-2,2.4); k.line(L_((hx-12,hy-10),(hx-3,hy-18),(hx+7,hy-16)),1.5,'d8c0a8',.9,.1,.1); folds(k,q,'d8c0a8',10,.4)
    if w=='hand': x,y=12,sy*.48; k.line([(x,y+3),(x+9,y-6)],3,OL); lantern(k,x+10,y+9,.62,1)
rig('isu')(lambda:person(coat='9c6c3a',kid=1,extra=_isu)); rig('isu_adult')(lambda:person(coat='8a6238',extra=_isu))
def _deok(k,w,sy,hx,hy):
    if w=='head':
        q=G_((hx-13,hy+7),(hx-15,hy-6),(hx-8,hy-16),(hx+2,hy-17),(hx+9,hy-11),(hx+3,hy-9),(hx-4,hy-5),(hx-7,hy+4)); shade(k,q,'8a8796','55526a',hy-16,hy+6,2.2); folds(k,q,'ffffff',12,.6); b=ell(hx-13,hy-11,6.4,6); k.fill(b,'8a8796'); k.outline(b,2,OL); k.line([(hx-19,hy-17),(hx-7,hy-5)],1.8,'d8a45a',1,1,1); [k.line(ell(hx-13,hy-11,r,r*.9,12,1,4),1,'ffffff',.5) for r in(2.4,4.4)]
    if w=='body': q=G_((-13,sy-6),(0,sy-2),(12,sy-7),(16,sy+12),(0,sy+20),(-17,sy+14)); shade(k,q,'6a4a5e','3a2836',sy-6,sy+18,2.2); [k.line(L_((-14+i*5,sy+3),(-14+i*5.4,sy+17)),1.2,'c89ab0',.6) for i in range(6)]
rig('deoksun')(lambda:person(coat='5e6a58',hem='skirt',apron='a59c86',extra=_deok,wide=1.16,old=1))
def _dom(k,w,sy,hx,hy):
    if w=='head':
        q=G_((hx-16,hy-7),(hx-10,hy-20),(hx+3,hy-24),(hx+12,hy-15),(hx+20,hy-9),(hx+2,hy-9)); shade(k,q,'a4633a','5a2f22',hy-22,hy-8,2.4); k.line(L_((hx-12,hy-10),(hx,hy-13),(hx+14,hy-10)),4,'d8b070',1,1,1); k.line(spline([(hx+2,hy+6),(hx+6,hy+4.4),(hx+10,hy+6),(hx+13,hy+3)]),2.8,'3a2a24',1,.3,.2); k.line(spline([(hx-7,hy-7),(hx-10,hy+2),(hx-7,hy+7)]),4,'3a2a24',1,.8,0)
        k.line(L_((hx-4,hy-20),(hx-14,hy-32),(hx-24,hy-28)),3.4,'d8b070',1,1,0)
    if w=='body': q=G_((-12,sy-8),(0,sy-3),(12,sy-8),(13,sy+1),(0,sy+6),(-13,sy+1)); shade(k,q,'d0a054','7a5228',sy-8,sy+5,2.2); [k.line([(x,sy*.72),(x+1,sy*.62)],3.4,c,1,1,1) for x,c in((-8,'c8a060'),(-3,'88a0c0'),(2,'c87868'))]; k.line(L_((-12,sy*.5),(0,sy*.46),(13,sy*.5)),4.4,OL,1,1,1); k.fill(ell(9,sy*.42,5,6),'a8804a'); k.outline(ell(9,sy*.42,5,6),1.6,OL)
rig('doman')(lambda:person(coat='7c4638',extra=_dom,wide=1.12,skin='e8cdb0'))
def _sun(k,w,sy,hx,hy):
    if w=='head':
        q=G_((hx-13,hy+4),(hx-15,hy-6),(hx-8,hy-15),(hx+3,hy-16),(hx+9,hy-10),(hx+2,hy-8),(hx-6,hy-2),(hx-8,hy+5)); k.fill(q,'3a2620'); k.outline(q,2.2,OL); folds(k,q,'c89a78',10,.6); k.line(L_((hx-12,hy),(hx-22,hy+6),(hx-24,hy+18)),7,OL,1,1,0); k.line(L_((hx-12,hy),(hx-22,hy+6),(hx-24,hy+16)),4.4,'3a2620',1,1,0)
        for d in(2,9): k.fill(ell(hx+d,hy-11,4.4,4),'ffd890'); k.outline(ell(hx+d,hy-11,4.4,4),2,OL)
        k.line(L_((hx-14,hy-6),(hx-6,hy-11),(hx-2,hy-11.4)),2.6,OL)
    if w=='body': k.fill([(-9,sy*.92),(9,sy*.92),(10,sy*.44),(-10,sy*.44)],'3e5a62'); k.outline([(-9,sy*.92),(9,sy*.92),(10,sy*.44),(-10,sy*.44)],1.6,OL); [k.line([(x,sy*.92),(x*.8,sy-4)],3,'3e5a62',1,1,1) for x in(-7,7)]; k.line([(-13,sy*.44),(13,sy*.44)],4,OL,1,1,1); [k.line([(x,sy*.44),(x+1,sy*.30)],3,'c0c8cc',1,1,1) for x in(-9,-4)]
    if w=='hand': x,y=12,sy*.48; k.line([(x-2,y+10),(x+16,y-24)],6,OL,1,1,1); k.line([(x-2,y+10),(x+16,y-24)],3,'a8b8bc',1,1,1); k.outline(ell(x+18,y-28,5,5.4),4,'a8b8bc'); k.outline(ell(x+18,y-28,7,7.4),1.6,OL)
rig('sunim')(lambda:person(coat='b08a5a',sleeve='c0a070',hem='pants',extra=_sun))
def _mun(k,w,sy,hx,hy):
    if w=='back': q=G_((hx-12,hy-8),(hx,hy-16),(hx+8,hy-4),(hx+2,hy+12),(hx-3,hy+36),(hx-12,hy+44),(hx-18,hy+22)); k.fill(q,'16242c'); k.outline(q,2.2,OL); [k.line(L_((hx-12+i*3,hy-2),(hx-14+i*2.6,hy+18),(hx-12+i*1.4,hy+40)),1.2,'7fb0b0',.6,.1,0,0) for i in range(4)]
    if w=='head': q=G_((hx-13,hy+9),(hx-15,hy-5),(hx-8,hy-15),(hx+3,hy-16.6),(hx+11,hy-8),(hx+10,hy+4),(hx+7,hy-5),(hx+1,hy-10),(hx-5,hy-2),(hx-8,hy+9)); k.fill(q,'16242c'); k.outline(q,2.2,OL); folds(k,q,'7fb0b0',12,.6)
    if w=='body': q=G_((-13,sy-5),(0,sy-1),(12,sy-6),(18,sy+20),(4,sy+30),(-19,sy+24)); shade(k,q,'4a7476','20383c',sy-6,sy+28,2.2); [k.line(L_((-15+i*5,sy+6),(-16+i*5.6,sy+26)),1.2,'b0e0d8',.5) for i in range(6)]
rig('munhae')(lambda:person(coat='2f5058',hem='skirt',extra=_mun,skin='dfe0da'))
def _jin(k,w,sy,hx,hy):
    if w=='head':
        q=G_((hx-12,hy+4),(hx-14,hy-6),(hx-7,hy-16),(hx+4,hy-17),(hx+10,hy-11),(hx+3,hy-9),(hx-4,hy-6),(hx-7,hy+3)); k.fill(q,'4a4058'); k.outline(q,2.2,OL); folds(k,q,'c0b0d8',14,.6)
        for d in(2.6,8.8): k.outline(ell(hx+d,hy+.4,3.6,3.8),1.7,'d8b870',1,0)
        k.line([(hx-1,hy-.4),(hx-6,hy-.4)],1.3,'d8b870')
    if w=='body': k.line(L_((-6,sy-4),(1,sy*.72),(8,sy-4)),2,'e8e0f0',.9,1,1); k.line(L_((7,sy*.5),(11,sy*.44),(13,sy*.5)),1.4,'d8b870',1,1,1)
rig('jinho')(lambda:person(coat='54487a',extra=_jin))
# ------------------------------------------------------------------ 괴물이 된 사람들
def mon(coat,rim,hd,W=20,H=60,hunch=4,arm=1.,legs=1,claw=.8,extra=None,hold=None,neck=(6,0),c2=None,hem=14,fat=0,tat=1,armc=None):
    c2=c2 or mix(coat,K,.7); P=[]; add=lambda *a:P.append(a); lh=-H*.44
    def leg(dx):
        def f(k): e=3 if dx<0 else 6; limb(k,[(dx,lh),(dx+6,lh*.55),(dx+e-3,-3)],3.2,None,.6); k.line(L_((dx+e-4,-3),(dx+e+3,-4),(dx+e+8,0)),4.4,OL,1,1,0); k.line([(dx+4.4,lh*.6),(dx+1.6,-8)],1.2,rim,.6)
        return f
    if legs: add('legB','',-7,lh,-2,leg(-7)); add('legF','',6,lh,-1,leg(6))
    S=(W*.42,-H*.70); 
    def ar(x,b):
        def f(k):
            q=[(x,S[1]),(x+(12 if not b else -10)*arm,S[1]+H*.24*arm),(x+(16 if not b else -6)*arm,S[1]+H*.50*arm)]; limb(k,q,3.4 if not armc else 5,armc,.6,rim if armc else None); k.line(np.array(spline(q))+[1.4,-.6],1.2,rim,.7,.2,.1); hand_claw(k,q[2][0],q[2][1]+3,claw,1,3,15)
        return f
    add('armB','body',-W*.6,S[1],-4,ar(-W*.6,1)); add('body','',0,lh,0,None)
    def body(k):
        up=spline([(W*.86,-hem-6),(W*(.86+fat),-H*.55),(W*.70,-H*.86),(W*.1,-H),(-W*.6-hunch,-H*.9),(-W*(1+fat*.6)-hunch,-H*.55),(-W*1.16,-hem+1)],n=8); r=k.r; bt=[(x,-hem+(6 if i%2 else -5)*tat+r.uniform(-2,2)) for i,x in enumerate(np.linspace(-W*.95,W*.7,9))]; q=np.concatenate([up,bt]); shade(k,q,coat,c2,-H,-hem,2.8); k.clip(q); [k.line(L_((a*W,-H*.8),((a+m)*.5*W,-H*.5),(m*W,-hem)),2.4,OL,.55,0,1) for a,m in((-.5,-.8),(0,-.1),(.4,.5))]; k.fill(G_((-W*1.6,-H),(-W*.5,-H),(-W*.7,-H*.5),(-W*1.5,-4)),OL,.35); k.rest(); folds(k,q,rim,26,.42); k.line(up[3:30],1.5,rim,.85,.1,.1); extra and extra(k)
    add('body_','body',0,lh,0,body); nx,ny=neck[0],-H+neck[1]
    add('head','body',nx-2,ny+4,3,lambda k:(k.c.save(),k.c.translate(nx,ny),hd(k),k.c.restore())); add('armF','body',W*.42,S[1],2.6,ar(W*.42,0))
    if hold: hx,hy=W*.42+16*arm,S[1]+H*.50*arm; add('hold','armF',hx,hy,2.4,lambda k:(k.c.save(),k.c.translate(hx,hy),hold(k),k.c.restore()))
    return P
def hollow(k,x,y,s=1.,g=7,c='ffd9a0'):
    for d,w in((0,1),(g,.88)): k.fill(ell(x+d*s,y,3*w*s,4.8*w*s),OL); k.fill(ell(x+d*s+.4,y+.6,1*s,1.3*s,10),c)
def h_neighbor(k):
    f=G_((-11,-6),(-6,-19),(6,-21),(13,-12),(14,2),(9,12),(2,17),(-6,10)); k.fill(f,'b8aab0'); k.clip(f); k.fill(ell(-10,2,10,22),'5a4c66',.6); k.rest(); k.outline(f,2.6,OL); hollow(k,2,-5); m=G_((1,5),(6,3),(11,5),(9,13),(4,14)); k.fill(m,OL); [k.line([(x,4),(x,7)],1.4,CLAW,1,1,0) for x in(3.6,6.4,9)]; q=G_((-15,8),(-15,-12),(-4,-25),(9,-23),(15,-12),(6,-14),(-6,-8),(-9,6)); shade(k,q,'7a5060','3c2634',-24,6,2.4); folds(k,q,'e0b0c0',10,.5); k.line(L_((-13,6),(-22,14),(-27,10)),5,OL,1,1,0)
rig('neighbor')(lambda:mon('5c5a7c','c6c8e8',h_neighbor,19,60,5,1.15))
def h_wick(k): lantern(k,6,-6,1.15,1.1,0,pal(1),14); k.fill(ell(3.6,-3,2,3.4),OL); k.fill(ell(11,-1.4,1.8,3.2),OL)
rig('wick')(lambda:mon('5a4256','e0b4cc',h_wick,18,58,3))
def h_drunk(k): q=G_((-12,2),(-11,-12),(-2,-19),(9,-16),(14,-4),(16,2),(12,10),(2,13),(-8,10)); k.fill(q,'b89a92'); k.outline(q,2.6,OL); k.fill(ell(14,1,4.6,4),'b85a50'); k.outline(ell(14,1,4.6,4),1.8,OL); hollow(k,1,-4,.9,7); k.line(L_((0,8),(7,10),(12,7)),2.4,OL); h=G_((-15,-8),(-9,-25),(8,-26),(15,-12),(21,-9),(0,-10)); shade(k,h,'4a4a78','20203c',-26,-8,2.4)
def x_drunk(k): [k.line(L_((-22,y),(0,y+6),(22,y)),4.4,OL,1,1,1) or k.line(L_((-22,y-1.4),(0,y+4.6),(22,y-1.4)),1.4,'c8b088',.9) for y in(-46,-24)]
def w_bottle(k): q=G_((-4,-2),(-3,-14),(-2,-26),(2,-26),(3,-14),(5,-2),(4,10),(-4,10)); shade(k,q,'5a8a6a','1f3a30',-26,10,2.2); k.line([(-1,-22),(-2,6)],1.3,'d0ffe0',.8)
rig('drunk')(lambda:mon('7a5a42','e8c8a0',h_drunk,22,66,4,1.,1,.8,x_drunk,w_bottle,fat=.28,tat=.2,hem=18))
def h_stoker(k): q=G_((-13,4),(-13,-12),(-3,-21),(9,-18),(14,-6),(12,8),(2,12)); shade(k,q,'4a342c','1c1210',-20,10,2.6); k.fill(ell(4,-4,9,8),K); k.glow(5,-4,20,'ff8a3a',.6); hollow(k,1,-4,.8,7,'ff9a4a'); k.line(L_((-11,-12),(0,-20),(11,-14)),3,'c08a60',1,.3,.3); [k.line([(x,6),(x+.6,11)],2,'c08a60') for x in(-2,3,8)]
def x_stoker(k): k.glow(4,-40,34,'ff8a3a',.5); m=ell(5,-40,12,13); k.fill(m,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(5,-36),14,[C(HOT).toColor(),C('ff9a3e').toColor(),C('8a2f14').toColor()],[0,.45,1])); [k.line([(x,-53),(x,-27)],2.8,OL,1,1,1) for x in(-1,5,11)]; k.outline(m,4,OL); k.outline(m,1.4,'f2bd94',.8)
def w_shovel(k): k.line([(-14,26),(16,-30)],5,OL,1,1,1); k.line([(-14,26),(16,-30)],2.4,'8a6a4a',1,1,1); q=G_((12,-28),(8,-42),(18,-56),(30,-50),(28,-36),(20,-26)); shade(k,q,'8a7a72','3a2e2a',-54,-26,2.4); k.line(L_((12,-42),(19,-52),(27,-48)),1.4,'ffe0c0',.9)
rig('stoker')(lambda:mon('5a3a2c','f2bd94',h_stoker,22,68,5,1.05,1,.9,x_stoker,w_shovel,fat=.15,tat=.4))
def h_gauge(k): k.line([(-4,10),(2,-6)],8,OL,1,1,1); k.fill(ell(5,-12,18,18),OL); k.glow(5,-12,40,AMB,.35); gauge_(k,5,-12,16,dict(pal(1),l='f2bd94',a=1),.82,True); hollow(k,1,-15,.7,9,'ffffff')
rig('gauge')(lambda:mon('6a4a38','f2bd94',h_gauge,15,66,2,1.3,1,.8,neck=(4,-4)))
def h_cond(k): q=G_((-10,4),(-10,-10),(0,-16),(9,-13),(13,-2),(10,9),(1,13)); k.fill(q,'a8b4b4'); k.clip(q); k.fill(ell(-9,0,9,18),'44585c',.6); k.rest(); k.outline(q,2.5,OL); hollow(k,2,-3); k.line([(3,8),(10,7)],2,OL); h=np.array([(-14,-9),(-13,-26),(12,-27),(13,-12),(21,-8),(3,-9)]); shade(k,h,'2c4a50','10201f',-27,-8,2.4); k.line([(-13,-13),(13,-14)],3.4,'d8b870',1,1,1); emblem(k,2,-20,3.6,dict(f='2c4a50',a=1),'ffe0a0')
def w_punch(k): [k.line(spline(q),7,OL,1,1,.4) or k.line(spline(q),3,'a8b8bc',1,1,.3) for q in([(0,0),(14,-8),(26,-2)],[(0,2),(13,10),(25,6)])]
def x_cond(k): [k.fill(ell(8,-26-i*10,1.8,1.8,10),'ffd890') for i in range(4)]; k.line([(-14,-56),(14,-20)],3,'8a6a4a',1,1,1)
rig('conductor')(lambda:mon('3a5a62','c2dcdc',h_cond,16,74,2,1.1,1,.8,x_cond,w_punch))
def h_runner(k): q=G_((-14,0),(-8,-13),(8,-14),(20,-6),(24,3),(10,9),(-6,8)); shade(k,q,'5a6a6c','22302f',-14,8,2.6); k.glow(18,-3,40,AMB,.5); k.fill(ell(17,-3,6.4,6.4),OL); k.fill(ell(17,-3,4.8,4.8),'ffe6a0'); k.line(L_((2,7),(12,8),(22,4)),2,OL); [k.line([(x,5),(x+.4,8.4)],1.5,CLAW) for x in(8,12,16)]; hollow(k,3,-5,.7,6)
rig('runner')(lambda:mon('4e5e60','c2dcdc',h_runner,22,44,10,1.2,1,.9,neck=(18,8),hem=12))
def h_drowned(k):
    q=G_((-12,4),(-13,-10),(-3,-19),(9,-17),(15,-4),(13,9),(3,15),(-8,11)); k.fill(q,'8fb8ac'); k.clip(q); k.fill(ell(-11,0,11,22),'2c5a5a',.6); k.rest(); k.outline(q,2.6,OL); hollow(k,2,-4,1.1,8,'b8ffe8'); k.fill(ell(8,8,3.4,3.8),OL)
    for i in range(8): x=-13+i*3.4; q=L_((x*.6,-17),(x*1.05-2,-6),(x-4+k.r.uniform(-3,3),8+k.r.uniform(0,18)*(1 if i<4 else .1))); i<5 and (k.line(q,5.4,OL,1,1,0),k.line(q,2.6,'2f6a58',1,1,0),k.line(q,1,'a2ecd8',.5,.3,0))
rig('drowned')(lambda:mon('2f5f5c','a2ecd8',h_drowned,21,62,5,1.05,1,.9,lambda k:[weed(k,x,-16,34,dict(f='1f4a40',l='a2ecd8',a=.7),1) for x in(-10,6)],fat=.18))
def h_clerk(k):
    for i in range(6): q=[(-13+k.r.uniform(-3,3),-i*4.4+6),(14+k.r.uniform(-3,3),-i*4.4+4),(13,-i*4.4+.4),(-13,-i*4.4+1.6)]; k.fill(q,mix('e0d6c0','8a80a0',i%2*.4)); k.outline(q,1.6,OL)
    f=G_((-9,-16),(-6,-30),(6,-32),(12,-22),(9,-12),(0,-11)); k.fill(f,'d8cce0'); k.outline(f,2.3,OL); hollow(k,1,-22,.8,6.6); k.line([(2,-15),(9,-16)],1.6,OL)
def w_quill(k): k.line([(-6,18),(14,-34)],3,OL); q=G_((2,-6),(4,-26),(16,-46),(18,-30),(10,-10)); shade(k,q,'e0d6f0','6a5a9a',-44,-6,2); hatch(k,L_((3,-2),(9,-22),(16,-42)),8,3,OL,.5,1)
rig('clerk')(lambda:mon('5a4a86','d0c2f6',h_clerk,17,60,4,1.1,1,.7,None,w_quill))
def h_mourner(k):
    q=G_((-15,16),(-16,-8),(-6,-23),(6,-24),(15,-10),(16,14),(6,22),(-6,20)); shade(k,q,'8a8272','3c382e',-22,20,2.6); folds(k,q,'fff4da',18,.5); hollow(k,1,-4,1.,8,'ffd9a0')
    for x,h in((-7,10),(0,15),(7,9)): k.line([(x,-20),(x,-22-h)],5.4,OL,1,1,1); k.line([(x,-20),(x,-22-h)],3.2,'efe2c4',1,1,1); k.glow(x,-28-h,18,AMB,.6); k.fill(spline([(x,-22-h),(x-2.4,-26-h),(x,-33-h),(x+2.4,-26-h)],True),HOT)
rig('mourner')(lambda:mon('5c564a','ddd4c0',h_mourner,20,64,3,1.1,1,.8,hem=6))
def h_guard(k): q=G_((-11,8),(-12,-10),(0,-20),(12,-11),(12,8),(0,13)); shade(k,q,'8a8374','3a362c',-20,12,2.8); k.fill([(-2,-7),(11,-7),(10,-2),(-1,-2)],OL); k.glow(5,-4.4,14,AMB,.7); k.line([(0,-4.4),(9,-4.4)],1.8,'ffe0a0'); k.line([(4,-2),(4,10)],1.8,OL); [k.line([(15*np.cos(t),-6+15*np.sin(t)),(23*np.cos(t),-6+23*np.sin(t))],2.6,'c8bfa6') for t in np.linspace(np.pi*1.05,np.pi*1.95,9)]; k.line(ell(0,-6,15,15,30,np.pi,2*np.pi),2.2,'c8bfa6')
def w_spear(k): k.line([(-26,14),(46,-22)],5.4,OL,1,1,1); k.line([(-26,14),(46,-22)],2.6,'8a7a5a',1,1,1); q=[(42,-25),(66,-33),(48,-15),(50,-23)]; shade(k,q,'e0d8c4','7a7262',-33,-15,2.4)
rig('guard')(lambda:mon('6c6556','ddd4c0',h_guard,20,76,0,1.,1,.7,lambda k:(emblem(k,3,-52,8,dict(f='4a4538',a=1),'ddd4c0'),[k.line(L_((-18,y),(0,y+4),(17,y)),2,OL) for y in(-36,-28)]),w_spear,tat=.3,armc='6c6556'))
def h_red(k): q=G_((-10,8),(-13,-8),(-3,-20),(9,-17),(14,-4),(10,10),(1,15)); shade(k,q,'8a2430','2a060c',-20,12,2.6); k.glow(5,-4,24,'ff5a4a',.5); k.fill(ell(5,-4,7,8),OL); k.fill(ell(5,-4,5,6),'ff8a7a'); k.fill(ell(6,-4,2,4),OL); [root_(k,x,-14,26,a,5,_rr(),2) for x,a in((-8,-2.2),(0,-1.6),(7,-1.1))]
def _rr(): return dict(f='3a0a12',f2='6a1420',l='ff7a6a',a=.95)
rig('redone')(lambda:mon('6a1622','ff9c92',h_red,19,66,5,1.3,1,1.,lambda k:[root_(k,x,y,34,a,5,_rr(),2) for x,y,a in((-12,-50,3.6),(4,-46,1.2))]))
def flyer(W,wing,body,legs=None):
    P=[]; cy=-34; P.append(('body','',0,cy,0,None)); P.append(('wingB','body',-4,cy-6,-4,lambda k:wing(k,-4,cy-6,1))); P.append(('body_','body',0,cy,0,lambda k:(k.c.save(),k.c.translate(0,cy),body(k),k.c.restore()))); P.append(('wingF','body',2,cy-6,4,lambda k:wing(k,2,cy-6,0)))
    return P
def ragwing(c,c2,rim,L=46,n=4):
    def f(k,x,y,b):
        s=.92 if b else 1; tip=[(x-L*s*np.cos(a)*(1-.12*i),y-L*s*np.sin(a)*(1-.10*i)) for i,a in enumerate(np.linspace(1.05,-.45,n))]; q=[(x+4,y+2)]
        for i,t in enumerate(tip): q.append(t); i<n-1 and q.append(((t[0]+tip[i+1][0])/2*.72+x*.28,(t[1]+tip[i+1][1])/2*.72+y*.28))
        q.append((x+3,y+9)); k.fill(q,'',1,sh=k.grad((x,0),(x-L,0),[(mix(c,K,.4 if b else 0),1),(c2,1)])); k.outline(q,2.4,OL); [k.line(L_((x+2,y+3),((x+t[0])/2+2,(y+t[1])/2-4),t),2.6,OL,1,1,0) or k.line(L_((x+2,y+2),((x+t[0])/2+2,(y+t[1])/2-5),t),1.2,rim,.8,.4,0) for t in tip]; k.clip(q); [k.line(L_((x-u,y-v),(x-u-6,y-v+3)),1,rim,.35,.3,0) for u,v in zip(k.r.uniform(6,L,18),k.r.uniform(-L*.4,L*.8,18))]; k.rest()
    return f
def b_roofbird(k): q=G_((-24,4),(-12,-10),(4,-13),(14,-8),(16,2),(4,12),(-12,11)); shade(k,q,'5c5a7c','1c1c34',-13,12,2.6); folds(k,q,'c6c8e8',16,.45); bk=[(12,-9),(34,1),(13,5)]; k.fill(bk,'c8a878'); k.outline(bk,2.2,OL); k.line([(14,-1),(30,1)],1.4,OL); hollow(k,5,-5,.9,6); [k.line([(-24,2),(-40,a)],3,OL,1,1,0) for a in(-4,4,11)]; [k.line(L_((x,10),(x-3,19),(x+5,22)),2.4,OL,1,1,0) for x in(-6,2)]
rig('roofbird')(lambda:flyer(46,ragwing('54527a','22223c','c6c8e8',46),b_roofbird))
def b_moth(k): lantern(k,2,4,1.15,1,0,pal(1),0); k.fill(ell(-1,3,1.9,3.2),OL); k.fill(ell(6,3.4,1.7,3),OL); [k.line(L_((d*2+2,-20),(d*8+4,-32),(d*16+4,-32)),2.4,OL,1,1,.4) for d in(-1,1)]; [k.line(L_((x,24),(x-2,32),(x+3,38)),2,OL,1,1,0) for x in(-3,2,7)]
def mothwing(k,x,y,b):
    for (a,l,w) in((.75,44,22),(-.25,32,17)):
        c=np.array([x,y]); d=np.array([-np.cos(a),-np.sin(a)]); n=np.array([-d[1],d[0]]); q=spline([c,c+d*l*.5+n*w*.7,c+d*l*.95+n*w*.6,c+d*l+n*-w*.1,c+d*l*.7-n*w*.75,c+d*l*.3-n*w*.4],True,8); k.fill(q,'',1,sh=k.grad(tuple(c),tuple(c+d*l),[('8a6a6a',1),(mix('4a3a5a',K,.3 if b else 0),1)])); k.outline(q,2.3,OL); e=c+d*l*.68; k.fill(ell(*e,6.4,6.4),OL); k.fill(ell(*e,4.4,4.4),'ffc878'); k.fill(ell(*e,1.8,1.8),OL); hatch(k,q[:34],9,4,'e8c8b0',.5,1)
rig('moth')(lambda:flyer(44,mothwing,b_moth))
def b_watcher(k): q=G_((-26,-9),(-8,-14),(10,-16),(12,16),(-8,14),(-26,9)); shade(k,q,'6a5a9a','1e1838',-16,14,2.6); [k.line([(x,-13),(x,13)],2.4,'e8c878',1,1,1) for x in(-22,-6)]; k.fill(ell(12,0,14,17),OL); k.fill(ell(13,0,11,14),'f0ead8'); k.glow(16,0,30,GLOW if 'GLOW' in globals() else AMB,.4); k.fill(ell(17,0,6,8),'7a5ac8'); k.fill(ell(18,0,3,5),OL); k.fill(ell(15,-4,1.8,2.4),'ffffff'); [k.line(L_((x,13),(x-5,24),(x+2,34)),3,OL,1,1,0) or k.line(L_((x+.6,13),(x-4.4,24),(x+2,33)),1,'d0c2f6',.7,.4,0) for x in(-16,-8,0)]
rig('watcher')(lambda:flyer(40,ragwing('d8ccb0','6a5a9a','fff4d8',38,3),b_watcher))
def b_redbat(k): q=G_((-12,2),(-8,-13),(4,-15),(13,-6),(12,8),(0,14)); shade(k,q,'8a2430','2a060c',-15,12,2.6); k.glow(5,-2,24,'ff5a4a',.5); k.fill(ell(5,-2,7,7),OL); k.fill(ell(5,-2,5,5),'ff8a7a'); k.fill(ell(6,-2,1.8,3.6),OL); [k.fill([(x-3,-11),(x+d,-26),(x+4,-12)],OL) for x,d in((-4,-5),(6,4))]; [root_(k,x,11,22,1.6,4,_rr(),2) for x in(-4,4)]
rig('redbat')(lambda:flyer(50,ragwing('7a1c28','2a060c','ff9c92',52,4),b_redbat))
# ---- 1.0판에 더한 적: 지역마다 하나
def star_(k,x,y,r,c,a=1): k.fill([(x+(r if i%2==0 else r*.34)*np.cos(i*np.pi/4-np.pi/2),y+(r if i%2==0 else r*.34)*np.sin(i*np.pi/4-np.pi/2)) for i in range(8)],c,a)
def straw(k,x,y,n,L,a0=1.57,sp=.7):
    for _ in range(n): a=a0+k.r.uniform(-sp,sp); l=L*k.r.uniform(.6,1.1); q=L_((x,y),(x+np.cos(a)*l*.5+k.r.uniform(-1,1),y+np.sin(a)*l*.5),(x+np.cos(a)*l,y+np.sin(a)*l)); k.line(q,3,OL,1,1,.2,0); k.line(q,1.3,'d8b878',.95,.8,.2,0)
def h_scare(k):
    straw(k,-2,8,11,17); q=G_((-13,2),(-12,-12),(-4,-20),(8,-19),(14,-7),(12,6),(2,12),(-8,10)); shade(k,q,'c0a880','6a5642',-20,10,2.6); k.clip(q); [k.line([(-16,y),(18,y+3)],.9,'5a4636',.35) for y in range(-20,14,3)]; k.rest()
    for x in(1,8): [k.line([(x-2.6,-6-2.6*d),(x+2.6,-6+2.6*d)],2.4,OL,1,1,1) for d in(-1,1)]
    k.line(L_((-2,4),(5,6),(11,3)),2,OL); [k.line([(x,2),(x+.4,7.4)],1.4,OL) for x in(0,3.4,6.8,10)]; h=G_((-24,-10),(-10,-14),(-6,-30),(6,-32),(10,-15),(23,-8),(0,-9)); shade(k,h,'8a6a42','3a2a1e',-32,-8,2.6); hatch(k,h[:30],8,3,'f0d8a0',.5,1); straw(k,-10,-10,5,10,2.4,.5)
rig('scare')(lambda:mon('6a5a48','e8d0a0',h_scare,20,64,2,1.2,1,.7,lambda k:([k.fill([(x,y),(x+9,y-1),(x+8,y+8),(x-1,y+7)],c) or k.outline([(x,y),(x+9,y-1),(x+8,y+8),(x-1,y+7)],1.3,OL) for x,y,c in((-12,-40,'8a4a3a'),(3,-32,'4a5a7a'))],straw(k,-20,-44,6,12,2.9,.5),straw(k,6,-14,8,12)),hem=16))
def h_para(k): q=G_((-11,2),(-12,-10),(-2,-19),(9,-16),(13,-4),(9,9),(1,13)); k.fill(q,'efe6da'); k.clip(q); k.fill(ell(-10,0,9,20),'7a6a7c',.6); k.rest(); k.outline(q,2.6,OL); [k.line(L_((x,-3),(x+3,-6),(x+6,-3)),2.2,OL,1,.3,.3) for x in(-1,6)]; k.fill(ell(4.6,5,2.6,1.9),'b4343c'); [k.fill(ell(x,1.6,2,2),'d8707a',.8) for x in(-2,11)]; h=G_((-14,4),(-15,-10),(-4,-23),(8,-20),(12,-12),(2,-14),(-6,-6),(-9,6)); shade(k,h,'2c2438','120e1a',-22,4,2.4); k.line([(-18,-22),(-2,-12)],2.4,'e0b060',1,1,1); k.fill(ell(-18,-22,3,3),'d8505a')
def w_para(k):
    k.line([(-10,18),(17,-31)],4.6,OL,1,1,1); k.line([(-10,18),(17,-31)],2.2,'a88858',1,1,1); k.c.save(); k.c.translate(17,-31); k.c.rotate(36)
    q=[(40*np.cos(t),-3-27*np.sin(t)) for t in np.linspace(np.pi,0,22)]+[(40-80*i/6,-3+(4 if i%2 else 0)) for i in range(7)]; k.fill(q,'',1,sh=k.grad((-40,0),(40,0),[('5a1e2c',1),('b8424a',1),('6a2030',1)])); [k.line(L_((0,-31),(x*.7,-22),(x,-3)),1.6,'2a0c14',.9) for x in(-27,-13,0,13,27)]; k.outline(q,2.8,OL); k.line([(38*np.cos(t),-5-24*np.sin(t)) for t in np.linspace(2.9,.3,18)],1.5,'ffc0b0',.8,.2,.2); k.line([(0,-30),(0,-38)],3,OL); k.c.restore()
rig('parasol')(lambda:mon('4a3a5e','e0c0dc',h_para,18,64,1,1.1,1,.7,lambda k:k.line(L_((-17,-36),(0,-32),(16,-36)),5,'b4844a',1,1,1),w_para,hem=8,tat=.6))
def h_hop(k): q=G_((-12,6),(-13,-10),(-4,-20),(8,-19),(14,-8),(12,6),(1,11)); shade(k,q,'9a6a44','3a2418',-20,10,2.8); k.line(L_((-13,-8),(0,-11),(14,-8)),3,OL); [k.fill(ell(x,-3,5,5),OL) or k.fill(ell(x,-3,3.6,3.6),'ffb45a') or k.fill(ell(x+1,-4,1.2,1.2),'fff4d8') for x in(1,10)]; k.line([(-2,-19),(-2,-27)],3.4,OL,1,1,1); k.fill(ell(-2,-28,3.4,3.4),'f2bd94'); [k.line([(x,6),(x,10)],1.8,OL) for x in(2,6,10)]
def coil(k,x,y0,y1,w,n=5): z=[(x+(w if i%2 else -w),y0+(y1-y0)*i/n) for i in range(n+1)]; k.line(spline(z,n=6),5,OL,1,1,1); k.line(spline(z,n=6),2.4,'c8a890',1,1,1); k.line(spline(z,n=6)+np.array([0,-.8]),.9,'fff0e0',.8)
def _hop():
    P=mon('6e4630','f2bd94',h_hop,22,58,4,1.15,0,.9,lambda k:([k.fill(ell(x,-36,2,2),'f2c9a0') for x in(-10,-2,6,14)],k.line(L_((-22,-30),(0,-26),(20,-30)),5,OL),k.line(L_((-22,-30),(0,-26),(20,-30)),2,'c08a60')),fat=.12,tat=.2,hem=20)
    for n,x,z in(('legB',-9,-2),('legF',9,-1)): P.insert(0,(n,'',x,-25,z,lambda k,x=x:(coil(k,x,-25,-5,5.5),k.line([(x-7,-2.6),(x+10,-2.6)],5.6,OL,1,1,1),k.line([(x-6,-3.4),(x+9,-3.4)],1.6,'f2bd94',.9,1,1))))
    return P
rig('hopper')(_hop)
def h_sig(k): lantern(k,3,-6,1.2,0,0,pal(1),0); k.glow(5,-6,30,'ff5a4a',.6); k.fill(ell(5,-6,7.6,7.6),OL); k.fill(ell(5,-6,5.8,5.8),'ff6a58'); k.fill(ell(3.4,-8,1.8,1.8),'ffe0d8'); h=np.array([(-12,-19),(-10,-31),(13,-32),(15,-20),(23,-16),(4,-17)]); shade(k,h,'2c4650','101e22',-32,-16,2.4); k.line([(-11,-21),(15,-22)],3,'d8b870',1,1,1)
def w_disc(k): k.line([(-4,14),(12,-20)],4.6,OL,1,1,1); k.line([(-4,14),(12,-20)],2,'b0c0c4',1,1,1); k.fill(ell(17,-31,15,15),OL); k.fill(ell(17,-31,12.6,12.6),'d8dcd8'); k.fill(ell(17,-31,9,9),'c8443c'); k.fill([(6,-33.4),(28,-33.4),(28,-28.6),(6,-28.6)],'f0ece0')
rig('sigman')(lambda:mon('34505a','c2dcdc',h_sig,18,70,2,1.1,1,.8,lambda k:([k.line(L_((-18,y),(0,y+4),(16,y)),4,'c8a040',.9,1,1) for y in(-44,-26)]),w_disc,hem=10,tat=.5))
def b_bloat(k):
    q=ell(0,2,27,25); k.glow(0,2,44,'7ae0c8',.35); k.fill(q,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(6,-6),32,[C('a8e8d4').toColor(),C('4a9a8c').toColor(),C('14403e').toColor()],[0,.5,1])); k.clip(q); [k.line(L_((x*.5,-26),(x*1.1,0),(x*.6,28)),1.5,'0e3432',.55,.2,.2) for x in(-26,-15,-4,8)]; [k.fill(ell(x,y,r,r),'d8fff0',.35) for x,y,r in((-12,-8,4),(-16,8,2.6),(-4,16,3.4),(16,14,2))]; k.rest(); k.outline(q,3,OL); hollow(k,7,-3,1.15,10,'c8fff0'); k.fill(ell(13,10,3.6,4.6),OL); k.line(ell(0,2,22,20,24,3.5,4.9),2.2,'e8fff8',.8,.2,.2); [k.line(L_((x,24),(x-4,34),(x+3,44+k.r.uniform(-4,4))),2.8,OL,1,1,0) or k.line(L_((x+.5,25),(x-3.4,34),(x+3,42)),1,'a2ecd8',.7,.4,0) for x in(-14,-5,4,12)]
rig('bloat')(lambda:flyer(22,ragwing('3a7a70','153a38','a2ecd8',26,3),b_bloat))
def h_star(k):
    f=G_((-10,6),(-12,-8),(-2,-17),(9,-14),(12,-2),(8,9),(0,12)); shade(k,f,'2e2650','120e24',-17,12,2.6); [star_(k,x,y,r,'fff0c0') for x,y,r in((3,-5,3.4),(9,-3,2.4),(-5,-10,1.6),(5,5,1.4))]
    for rx,ry,an in((21,8,-.5),(20,7,.55)): q=ell(1,-4,rx,ry); c,s=np.cos(an),np.sin(an); q=[(1+(x-1)*c-(y+4)*s,-4+(x-1)*s+(y+4)*c) for x,y in q]; k.line(q+[q[0]],4.2,OL,1,1,1); k.line(q+[q[0]],1.8,'e0c070',1,1,1)
    k.fill(ell(19,-13,3.6,3.6),OL); k.fill(ell(19,-13,2.2,2.2),'ffe8a0')
def x_star(k): p=[(-12,-50),(-4,-42),(6,-46),(10,-32),(0,-26),(-10,-30)]; k.line(p,1,'d0c2f6',.7,1,1); [star_(k,x,y,3,'fff0c0') for x,y in p]
rig('starrer')(lambda:mon('3a3068','d0c2f6',h_star,19,66,1,1.1,1,.7,x_star,hem=4,tat=.4))
def h_bell(k): q=np.concatenate([L_((-4,-26),(-11,-18),(-13,-2),(-19,12)),L_((-19,12),(2,16),(23,12)),L_((23,12),(17,-2),(15,-18),(8,-26))]); shade(k,q,'b89858','4a3a22',-26,14,3); k.line(L_((-15,4),(2,8),(19,4)),2,OL,.9); k.line(L_((-12,-10),(2,-7),(16,-10)),1.6,OL,.8); k.line(L_((9,-22),(13,-10),(17,6)),2,'fff0c0',.8,.2,.2); k.fill(ell(2,17,4.4,4.4),OL); k.fill(ell(3,16,1.6,1.6),'ffe0a0'); k.line(ell(2,-29,5,5),3,OL); hollow(k,2,-1,.8,8)
def w_ham(k): k.line([(-12,20),(12,-26)],5,OL,1,1,1); k.line([(-12,20),(12,-26)],2.4,'8a7a5a',1,1,1); q=[(0,-38),(18,-48),(30,-28),(12,-18)]; shade(k,q,'8a7452','3a2e20',-46,-18,2.6); [k.line([(a,b),(a+12,b+20)],2,'d8b870') for a,b in((4,-38),(12,-43))]
rig('bellman')(lambda:mon('544c40','ddd4c0',h_bell,22,64,6,1.1,1,.8,lambda k:k.line(L_((-20,-34),(0,-28),(20,-34)),6,'8a7a5a',1,1,1),w_ham,fat=.1,hem=8,tat=.7,neck=(4,-2)))
def h_split(k):
    for dx,s in((-12,-1),(7,1)): q=G_((dx-8,6),(dx-9,-9),(dx,-17),(dx+9,-9),(dx+7,6),(dx,13)); shade(k,q,'9a2a34','30080e',-17,12,2.6); k.glow(dx+1,-3,18,'ff5a4a',.45); [k.fill(ell(dx+a,-4,2.2,3.6),OL) or k.fill(ell(dx+a,-3.6,1.1,1.8),'ffb0a0') for a in(-3,3.6)]; k.fill(ell(dx+.6,5.4,2.4,3.6),OL)
    k.line(L_((-4,-15),(-1,-2),(-4,12)),3,OL); k.line(L_((-3,-13),(0,-2),(-3,10)),1,'ff9c92',.9)
rig('split')(lambda:mon('5a121e','ff9c92',h_split,21,66,4,1.25,1,1.,lambda k:(k.line(L_((-2,-62),(4,-40),(-3,-16)),4.4,OL),k.line(L_((-2,-60),(4,-40),(-3,-18)),1.6,'ff6a5a',.9),[root_(k,x,y,26,a,4,_rr(),2) for x,y,a in((-14,-46,3.4),(12,-44,-.2))]),hem=8))
# ---- 중간 보스 셋. 보통 적과 같은 틀을 크게 구워 쓴다
def h_station(k):
    k.fill(ell(3,-6,18,18),OL); k.fill(ell(3,-6,15.6,15.6),'c8a45a'); k.fill(ell(3,-6,13,13),'f2ead8'); k.glow(3,-6,30,AMB,.25)
    for i in range(12): a=i*np.pi/6; r=10.6 if i%3 else 9.2; k.line([(3+12*np.cos(a),-6+12*np.sin(a)),(3+r*np.cos(a),-6+r*np.sin(a))],1.3 if i%3 else 2,OL,1,1,1)
    k.line([(3,-6),(9,-10)],2.4,OL,1,1,1); k.line([(3,-6),(2,-16)],1.7,OL,1,1,1); k.fill(ell(3,-6,1.8,1.8),'b4343c'); [k.line(L_((3+d,1),(3+d*7,4),(3+d*12,0)),4,OL,1,.2,1) or k.line(L_((3+d,.6),(3+d*7,3.4),(3+d*11,0)),2,'c0c4cc',1,.2,1) for d in(-1,1)]
    h=np.array([(-15,-19),(-17,-31),(20,-33),(20,-20),(30,-15),(4,-17)]); shade(k,h,'2a4650','0e1a1e',-33,-15,2.8); k.line([(-15,-21),(20,-22)],4,'d8b870',1,1,1); emblem(k,3,-26,4,dict(f='2c4a50',a=1),'ffe0a0')
def x_station(k): [k.fill(ell(x,y,1.9,1.9),'ffd890') for x in(2,11) for y in(-58,-48,-38,-28)]; k.line(L_((-17,-64),(-12,-61),(-6,-63)),5,'d8b870',1,.4,.4); k.line(L_((8,-46),(16,-38),(20,-44)),1.6,'e8d090'); k.line([(-20,-34),(20,-34)],4.6,OL,1,1,1); k.fill([(1,-37.4),(8,-37.4),(8,-30.6),(1,-30.6)],'d8b870'); k.outline([(1,-37.4),(8,-37.4),(8,-30.6),(1,-30.6)],1.4,OL)
def w_flag(k): k.line([(-10,26),(16,-52)],5,OL,1,1,1); k.line([(-10,26),(16,-52)],2.4,'c8a878',1,1,1); q=G_((16,-51),(30,-56),(44,-48),(60,-52),(55,-34),(58,-20),(40,-24),(26,-18),(8,-26)); shade(k,q,'c8443c','5a1620',-56,-18,2.6); folds(k,q,'ffc0b0',18,.5); k.fill(ell(17,-54,3,3),'d8b870')
rig('station',4.2)(lambda:mon('2e4a56','c2dcdc',h_station,19,78,1,1.05,1,.9,x_station,w_flag,hem=9,tat=.3,armc='2e4a56'))
def h_astron(k):
    q=G_((-10,8),(-12,-8),(-2,-18),(9,-15),(13,-4),(9,8),(1,13)); shade(k,q,'2a2348','100c20',-18,12,2.6); m=G_((8,-19),(-6,-15),(-12,-2),(-6,11),(8,14),(-1,6),(-4,-3),(-1,-12)); k.glow(-2,-2,30,'fff0c0',.5); k.fill(m,'fff0c8'); k.outline(m,1.8,OL); star_(k,6,-3,4.6,'ffe8a0'); [k.line(L_((-10,-14),(-20,-22-i*5),(-14-i*3,-34-i*4)),2.6,OL,1,1,0) or k.line(L_((-10,-14.6),(-19.6,-22-i*5),(-14-i*3,-33-i*4)),1,'d0c2f6',.8,.5,0) for i in range(3)]
    for r in(25,): q=[(1+r*np.cos(t),-6+r*.34*np.sin(t)-.35*r*np.cos(t)) for t in np.linspace(0,2*np.pi,40)]; k.line(q,4.6,OL,1,1,1); k.line(q,2,'e0c070',1,1,1); [k.fill(ell(*q[i],3.2,3.2),OL) or k.fill(ell(*q[i],2,2),'ffe8a0') for i in(3,17,29)]
def x_astron(k): x_star(k); [star_(k,k.r.uniform(-16,14),k.r.uniform(-62,-12),k.r.uniform(1,2.2),'fff0c0',.8) for _ in range(16)]; k.line(L_((-20,-64),(-2,-56),(14,-66)),4,'c8a45a',1,.2,.2)
def w_staff(k): k.line([(-14,34),(14,-48)],4.6,OL,1,1,1); k.line([(-14,34),(14,-48)],2.2,'b8a0d8',1,1,1); k.glow(17,-57,34,'fff0c0',.7); star_(k,17,-57,17,OL); star_(k,17,-57,13,'fff0c8'); k.line(ell(17,-57,14,14),2.6,OL); k.line(ell(17,-57,14,14),1.1,'e0c070')
rig('astron',4.2)(lambda:mon('342a62','d0c2f6',h_astron,20,80,2,1.1,1,.8,x_astron,w_staff,hem=3,tat=.6))
def h_warden(k):
    q=G_((-14,10),(-15,-14),(-8,-24),(12,-24),(18,-14),(17,10),(2,15)); shade(k,q,'8a8374','2c2820',-24,14,3); [k.line([(x,-22),(x,12)],2.2,OL,.9,1,1) for x in(-9,-3,6,13)]; k.line([(-15,-13),(18,-13)],3.6,OL,1,1,1); k.glow(8,-4,18,AMB,.8); [k.fill(ell(x,-4,1.8,2.6),'ffd890') for x in(2.6,9.6)]; [k.fill([(x-3,-23),(x,-34-h),(x+3,-23)],'c8bfa6') or k.outline([(x-3,-23),(x,-34-h),(x+3,-23)],1.8,OL) for x,h in((-8,0),(2,6),(12,0))]
def x_warden(k):
    k.fill(ell(3,-46,9,9),OL); k.glow(3,-44,22,AMB,.6); k.fill(ell(3,-47,4.6,4.6),'ffc868'); k.fill([(1,-46),(5,-46),(7,-34),(-1,-34)],OL); k.fill([(1.8,-46),(4.2,-46),(5.4,-36),(.6,-36)],'ffc868'); [k.line(L_((-22,y),(0,y+5),(20,y)),2.6,OL) for y in(-30,-21)]; [k.fill(ell(x,y,1.5,1.5),'e8dcc0') for x in(-16,14) for y in(-60,-26,-17)]; k.fill(G_((-26,-66),(-14,-72),(-6,-62),(-18,-54)),'8a8374'); k.outline(G_((-26,-66),(-14,-72),(-6,-62),(-18,-54)),2.4,OL)
def w_key(k):
    k.line([(-30,20),(54,-26)],8,OL,1,1,1); k.line([(-30,20),(54,-26)],4.4,'b89858',1,1,1); k.line([(-28,18),(52,-26)],1.2,'fff0c0',.8); [k.fill(q,'b89858') or k.outline(q,2.2,OL) for q in([(38,-19),(48,-24),(56,-9),(50,-6),(47,-11),(43,-9)],[(50,-26),(57,-29),(66,-13),(59,-10)])]; q=ell(-37,24,12,11); k.line(q,8,OL,1,1,1); k.line(q,4,'b89858',1,1,1)
rig('warden',4.2)(lambda:mon('6a6250','ddd4c0',h_warden,23,80,0,1.05,1,.9,x_warden,w_key,tat=.2,hem=12,armc='6a6250'))
@rig('eel')
def _eel():
    P=[]; n=7
    for i in range(n):
        x=30-i*17; w=17-i*1.7
        def f(k,i=i,x=x,w=w):
            q=G_((x+10,-20-w*.42),(x-10,-20-w*.46),(x-14,-20),(x-10,-20+w*.46),(x+10,-20+w*.42),(x+13,-20)); shade(k,q,'3f8a7c','0e2e2c',-20-w*.5,-20+w*.5,2.2); k.fill([(x+8,-20-w*.4),(x-2,-20-w*.95),(x-9,-20-w*.42)],'1f5a50'); k.line([(x+8,-20-w*.4),(x-2,-20-w*.95)],1.3,'a2ecd8',.9); k.fill(ell(x,-19,2.4,2.4,10),'c8fff0',.9); k.glow(x,-19,12,'86ecd0',.5); hatch(k,[(x+9,-20-w*.38),(x-9,-20-w*.42)],w*.5,4,'a2ecd8',.4,1)
        if i: P.append((f's{i}','head' if i==1 else f's{i-1}',x+8,-20,-i,f))
    def h(k): q=G_((20,-30),(38,-32),(56,-24),(62,-18),(50,-11),(34,-9),(20,-11)); shade(k,q,'4a9a8a','12383a',-31,-9,2.6); k.line(L_((36,-16),(50,-15),(61,-18)),2.4,OL); [k.line([(x,-16),(x+.6,-12)],1.6,CLAW) for x in(42,47,52,57)]; k.fill(ell(43,-24,4.4,4.8),OL); k.fill(ell(44,-24,2.6,3),'d8fff0'); k.line(L_((56,-22),(68,-34),(78,-28)),2.4,OL); k.glow(78,-28,22,'c8fff0',.7); k.fill(ell(78,-28,3.4,3.4),'e8fff8'); k.line(L_((24,-29),(38,-30),(54,-23)),1.5,'c8fff0',.9)
    P.append(('head','',24,-20,1,h)); return P[::-1]
# ------------------------------------------------------------------ 보스
@rig('lamplighter',1.9)
def _lampl():
    P=[]; add=lambda *a:P.append(a); co,c2,ln='54415e','150f1e','e6c6e0'
    for n,x,z in(('legB',-20,-2),('legF',16,-1)): add(n,'',x,-48,z,lambda k,x=x:(limb(k,[(x,-50),(x+12,-26),(x,-4)],9,None,.6),k.line(L_((x-3,-4),(x+10,-6),(x+18,0)),8,OL,1,1,0),k.line(L_((x+4,-46),(x+14,-26),(x+4,-8)),1.5,ln,.5)))
    add('armB','body',-28,-126,-4,lambda k:(limb(k,[(-28,-126),(-54,-96),(-46,-52)],13,'2a1e34',.7,ln),hand_claw(k,-46,-44,1.7,-1,4,19))); add('body','',0,-50,0,None)
    def body(k):
        b=np.concatenate([spline([(38,-34),(40,-74),(36,-112),(18,-142),(-14,-150),(-40,-134),(-48,-96),(-52,-58),(-60,-20)],n=10),[(-50,-32),(-42,-14),(-32,-32),(-22,-18),(-10,-34),(2,-20),(12,-35),(22,-22),(30,-38)]]); shade(k,b,co,c2,-150,-20,4); k.clip(b); [k.line(spline(q),4.6,OL,.6,0,1) for q in([(-24,-140),(-36,-90),(-46,-30)],[(-10,-140),(-20,-80),(-24,-26)],[(26,-130),(34,-80),(28,-34)])]; k.fill(G_((-60,-150),(-30,-140),(-38,-80),(-58,-10),(-80,-10)),OL,.42); k.rest(); folds(k,b,ln,70,.42); k.line(b[30:88],2,ln,.85,.1,.1); k.line(b[2:26],1.8,AMB,.7,.1,.1)
        k.glow(10,-80,90,AMB,.4); m=ell(10,-80,21,29); k.fill(m,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(10,-70),30,[C(HOT).toColor(),C('ffad4e').toColor(),C('8a3a1c').toColor()],[0,.4,1])); k.outline(m,5,OL); k.outline(ell(10,-80,24,32),1.6,ln,.7); [k.line(L_((10+q*.8,-109),(10+q*1.35,-80),(10+q*.8,-52)),3.2,OL,1,.8,.8,0) for q in(-12,-4,4,12)]; k.line(L_((-12,-80),(10,-76),(32,-80)),3.2,OL,1,1,1,0); k.fill(spline([(10,-58),(3,-68),(9,-84),(10,-96),(15,-82),(18,-68)],True),HOT,.95)
        for u,v,l,a in((-34,-60,.8,-6),(-20,-40,0,4),(28,-42,.8,7)): k.line([(u,v-22),(u,v-12)],2,OL); lantern(k,u,v,.85,l,0,pal(1),a)
    add('body_','body',0,-50,0,body)
    def head(k):
        hx,hy=30,-150; f=G_((hx-16,hy-12),(hx,hy-18),(hx+15,hy-12),(hx+18,hy-2),(hx+27,hy+6),(hx+19,hy+10),(hx+10,hy+20),(hx-10,hy+16),(hx-17,hy)); k.fill(f,'d8c6b8'); k.clip(f); k.fill(ell(hx-14,hy+4,12,26),'7a6a80',.5); k.rest(); k.outline(f,3.2,OL); hollow(k,hx+5,hy-1,.95,9.6); k.line(L_((hx+1,hy-7),(hx+7,hy-10),(hx+11,hy-7)),4.6,'c4c0d0',1,.3,.2); k.line(L_((hx+13,hy-8),(hx+18,hy-9)),4,'c4c0d0',1,.3,.2); [k.line(L_((hx+a,hy+b),(hx+a+4,hy+b+2)),1.2,OL,.6) for a,b in((-2,6),(-3,3),(3,-13))]
        be=np.concatenate([spline([(hx-15,hy-6),(hx-9,hy+6),(hx+2,hy+10),(hx+14,hy+8),(hx+23,hy+11),(hx+27,hy+20),(hx+20,hy+19),(hx+21,hy+34),(hx+15,hy+50)],n=8),spline([(hx+12,hy+38),(hx+7,hy+66),(hx+1,hy+44),(hx-7,hy+52),(hx-8,hy+34),(hx-17,hy+34),(hx-16,hy+14)],n=8)]); shade(k,be,'c4c0d2','7c7890',hy,hy+60,3); folds(k,be,'ffffff',30,.7); folds(k,be,OL,18,.6)
        ht=np.concatenate([L_((hx-27,hy-9),(hx,hy-15),(hx+30,hy-6)),L_((hx+30,hy-10),(hx+17,hy-17)),L_((hx+15,hy-40),(hx+22,hy-70),(hx+8,hy-74),(hx-12,hy-72),(hx-13,hy-44),(hx-17,hy-19))]); shade(k,ht,'2a2438','0d0b14',hy-74,hy-8,3); folds(k,ht,ln,26,.4); k.line(L_((hx-12,hy-22),(hx-9,hy-44),(hx-8,hy-68)),2,ln,.8,.1,.1); k.line(L_((hx-15,hy-22),(hx,hy-26),(hx+16,hy-20)),5,'a4582f',1,1,1); k.line(L_((hx-25,hy-10),(hx,hy-16),(hx+28,hy-8)),1.7,ln,.8,.1,.1)
    add('head','body',22,-138,3,head); add('armF','body',28,-126,6,lambda k:(limb(k,[(28,-126),(56,-114),(66,-86)],13,'3a2c46',.72,ln),hand_claw(k,67,-80,1.6,-1,4,15)))
    def pole(k): q=spline([(60,0),(66,-70),(72,-150),(80,-206),(102,-222),(116,-206)],n=12); k.line(q,7,OL,1,1,.6); k.line(q+np.array([-1.3,0]),1.8,ln,.8,.6,.3); curl(k,116,-206,9,0,1,4,OL); lantern(k,102,-178,1.8,1.2,0,pal(1),4); k.line([(102,-219),(102,-206)],2.6,OL)
    add('hold','armF',67,-82,5,pole); return P
@rig('foreman',1.7)
def _foreman():
    use('factory'); P=[]; add=lambda *a:P.append(a); co,c2,ln='6a4632','1a0e0a','f2bd94'; pm=dict(pal(.8),l=ln,a=.9)
    for n,x,z in(('legB',-28,-2),('legF',24,-1)): add(n,'',x,-52,z,lambda k,x=x:(limb(k,[(x,-56),(x+8,-30),(x+2,-8)],17,'2c1a14',.8,ln),k.fill(G_((x-12,0),(x-10,-13),(x+8,-14),(x+24,-6),(x+26,0)),OL),k.line(L_((x-8,-11),(x+8,-12),(x+22,-5)),1.6,ln,.7)))
    def hand(k,x,y,s): 
        for i in range(4): q=L_((x-12*s+i*8*s,y+4*s),(x-16*s+i*10.6*s,y+18*s),(x-9*s+i*9*s,y+31*s)); k.line(q,12*s,OL,1,1,.55); k.line(q,8.4*s,'8a6250',1,1,.5); k.line(q+np.array([-1.6,0]),1.3,ln,.7,.4,.1)
        k.fill(ell(x,y,19*s,16*s),OL); k.fill(ell(x,y,17*s,14*s),'8a6250'); hatch(k,ell(x,y,16*s,13*s),9,5,OL,.5,-1); k.line(ell(x,y,15*s,12*s,20,np.pi*1.1,np.pi*1.8),1.6,ln,.9)
    add('armB','body',-48,-138,-4,lambda k:(limb(k,[(-48,-138),(-82,-104),(-74,-58)],20,'3a2219',.9,ln),hand(k,-74,-48,1.05))); add('body','',0,-56,0,None)
    def body(k):
        for x,h,w in((-38,58,16),(-14,78,20),(-60,34,12)): pipe(k,[(x,-140),(x,-160-h)],w,pm,40); k.fill([(x-w*.7,-160-h),(x+w*.7,-160-h),(x+w*.8,-168-h),(x-w*.8,-168-h)],OL); k.glow(x,-172-h,30,'ffb070',.25)
        q=G_((48,-48),(64,-96),(52,-146),(10,-170),(-46,-164),(-74,-120),(-66,-66),(-40,-44),(0,-40)); shade(k,q,co,c2,-168,-44,4.4); folds(k,q,ln,40,.35)
        for y in(-142,-66): k.line(L_((-70,y),(0,y+14),(60,y)),7,OL,1,1,1); k.line(L_((-70,y-3),(0,y+11),(60,y-3)),1.8,ln,.9); [k.fill(ell(x,y+14*(1-(x/68)**2)-1,2.4,2.4,10),ln,.9) for x in range(-60,58,14)]
        k.glow(10,-100,110,'ff8a3a',.5); m=ell(10,-102,29,25); k.fill(m,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(10,-92),32,[C(HOT).toColor(),C('ff9a3e').toColor(),C('8a2f14').toColor()],[0,.45,1])); [k.line([(x,-128),(x,-76)],4.6,OL,1,1,1) for x in(-6,4,14,24)]; k.outline(m,7,OL); k.outline(ell(10,-102,32,28),1.8,ln,.9); gauge_(k,-38,-112,14,pm,.95,True); k.line(L_((-66,-80),(-68,-120),(-44,-158),(0,-166)),2.2,ln,.9,.1,.1)
    add('body_','body',0,-56,0,body)
    def head(k):
        hx,hy=40,-168; f=G_((hx-17,hy-8),(hx-4,hy-20),(hx+14,hy-14),(hx+20,hy),(hx+27,hy+6),(hx+18,hy+12),(hx+10,hy+22),(hx-12,hy+16)); k.fill(f,'c8a48c'); k.clip(f); k.fill(ell(hx-14,hy,14,28),'5a3a34',.6); k.rest(); k.outline(f,3.2,OL); hollow(k,hx+5,hy-2,1,10,'ff9a4a'); m=G_((hx-4,hy+8),(hx+10,hy+4),(hx+26,hy+8),(hx+22,hy+16),(hx+10,hy+12),(hx-4,hy+17)); k.fill(m,'4a3228'); k.outline(m,2.2,OL); folds(k,m,ln,14,.6)
        h=G_((hx-21,hy-6),(hx-16,hy-26),(hx+4,hy-32),(hx+18,hy-20),(hx+34,hy-12),(hx+8,hy-13)); shade(k,h,'8a5a34','2e1a10',hy-30,hy-8,3); k.line(L_((hx-18,hy-12),(hx+2,hy-17),(hx+22,hy-14)),4,'e0b060',1,1,1); emblem(k,hx+4,hy-22,4.6,dict(f='5a3a24',a=1),'ffe0a0')
    add('head','body',30,-150,3,head); add('armF','body',46,-138,6,lambda k:(limb(k,[(46,-138),(80,-108),(80,-62)],22,'5a3828',.9,ln),hand(k,80,-50,1.2)))
    def wheel(k): k.outline(ell(82,-34,40,40),11,OL); k.outline(ell(82,-34,40,40),5,'a8583a'); k.outline(ell(82,-34,41,41),1.5,ln,.9); [k.line([(82,-34),(82+38*np.cos(t),-34+38*np.sin(t))],8,OL,1,1,1) or k.line([(82,-34),(82+38*np.cos(t),-34+38*np.sin(t))],3.6,'a8583a',1,1,1) for t in np.linspace(0,6.28,5,endpoint=False)]; k.fill(ell(82,-34,9,9),OL); k.fill(ell(82,-34,5,5),ln)
    add('hold','armF',82,-34,5,wheel); return P
@rig('ferryman',1.8)
def _ferry():
    use('water'); P=[]; add=lambda *a:P.append(a); co,c2,ln='2f5f62','081a1c','a2ecd8'; pw=dict(f='123c36',f2='1f5a50',l=ln,a=.8)
    for n,x,z in(('legB',-14,-2),('legF',14,-1)): add(n,'',x,-40,z,lambda k,x=x:(limb(k,[(x,-44),(x+6,-22),(x,-4)],10,'12302e',.7,ln),k.line(L_((x-4,-3),(x+9,-5),(x+18,0)),8,OL,1,1,0)))
    add('armB','body',-26,-138,-4,lambda k:(limb(k,[(-26,-138),(-48,-104),(-36,-62)],11,'1c4042',.7,ln),hand_claw(k,-36,-55,1.4,1,4,17))); add('body','',0,-46,0,None)
    def body(k):
        up=spline([(38,-20),(32,-70),(32,-120),(20,-150),(-6,-158),(-32,-146),(-42,-104),(-44,-60),(-56,-10)],n=10); q=np.concatenate([up,[(-46,-20),(-38,-4),(-28,-20),(-18,-6),(-8,-22),(4,-8),(14,-24),(24,-10),(32,-26)]]); shade(k,q,co,c2,-156,-12,4); k.clip(q); [k.line(spline(a),4.4,OL,.55,0,1) for a in([(-16,-146),(-26,-90),(-38,-14)],[(0,-146),(-6,-80),(-8,-16)],[(16,-140),(20,-80),(24,-18)])]; k.fill(G_((-60,-150),(-28,-144),(-34,-80),(-54,-4),(-80,-4)),OL,.4); k.rest(); folds(k,q,ln,60,.42); k.line(up[8:88],1.8,ln,.85,.1,.1); [weed(k,x,-10-k.r.uniform(0,20),k.r.uniform(40,70),pw,1) for x in(-34,-14,10,26)]
        k.line(L_((-40,-76),(0,-66),(34,-78)),7,OL,1,1,1); k.line(L_((-40,-77),(0,-67),(34,-79)),3.4,'b8955a',1,1,1); lantern(k,20,-52,.95,1,8,pal(1)); [k.fill(ell(x,y,3.4,2.8,12),'8ab8ac') or k.outline(ell(x,y,3.4,2.8,12),1.4,OL) for x,y in((-26,-120),(-20,-114),(-30,-110),(24,-104))]
    add('body_','body',0,-46,0,body)
    def head(k):
        hx,hy=18,-168; f=G_((hx-14,hy-6),(hx-2,hy-16),(hx+13,hy-11),(hx+17,hy),(hx+24,hy+7),(hx+15,hy+11),(hx+8,hy+20),(hx-10,hy+14)); k.fill(f,'9cc4b8'); k.clip(f); k.fill(ell(hx-12,hy,12,26),'2c5a5a',.6); k.rest(); k.outline(f,3,OL); hollow(k,hx+4,hy-1,1,9,'c8fff0')
        for i in range(9): x=hx-10+i*3.4; q=L_((x,hy+9),(x-3+k.r.uniform(-3,3),hy+30),(x-2+k.r.uniform(-5,5),hy+44+k.r.uniform(0,26)*(1-abs(i-4)/5))); k.line(q,6.4,OL,1,1,0); k.line(q,3.2,'2f7a66',1,1,0); k.line(q,1,ln,.6,.3,0)
        h=np.concatenate([L_((hx-46,hy+2),(hx-18,hy-14),(hx,hy-34),(hx+18,hy-14),(hx+44,hy)),L_((hx+44,hy+4),(hx,hy-6),(hx-46,hy+6))]); shade(k,h,'b89a62','4a3a24',hy-34,hy+4,3.2); [k.line(L_((hx,hy-33),(hx+a*.45,hy-16),(hx+a,hy+1)),1.3,OL,.6,.3,1) for a in range(-42,44,7)]; [k.line(L_((hx-34*v,hy-34+34*v),(hx,hy-34+27*v),(hx+34*v,hy-34+34*v)),1.3,'f0dca8',.6) for v in(.4,.7,1)]
    add('head','body',10,-152,3,head); add('armF','body',24,-138,6,lambda k:(limb(k,[(24,-138),(50,-112),(56,-78)],12,'2a5658',.7,ln),hand_claw(k,56,-71,1.4,1,4,15)))
    def oar(k): k.line([(30,20),(80,-190)],8.4,OL,1,1,1); k.line([(30,20),(80,-190)],4.4,'8a6a44',1,1,1); k.line([(29,20),(79,-190)],1.3,'f0dca8',.8); q=G_((74,-184),(66,-214),(76,-256),(92,-262),(102,-250),(98,-212),(86,-182)); shade(k,q,'a4804e','3a2a18',-260,-182,3); [k.line(L_((80+i*3,-190),(78+i*5,-220),(84+i*4,-252)),1.2,OL,.6) for i in range(4)]; k.line(L_((70,-212),(78,-252),(92,-258)),1.7,'f0dca8',.9)
    add('hold','armF',56,-74,5,oar); return P
@rig('mother',1.6)
def _mother():
    use('altar'); P=[]; add=lambda *a:P.append(a); co,c2,ln='57505e','0e0c12','e6dccc'
    def limb4(x,z,b,big):
        def f(k):
            q=[(x,-92),(x+(26 if not b else -18),-54),(x+(10 if not b else -4),-10)]; limb(k,q,20*big,mix(co,K,.5 if b else .25),.62,ln); k.fill(ell(*q[1],12*big,11*big),mix(co,K,.45 if b else .2)); k.line(ell(*q[1],11*big,10*big,16,np.pi*1.1,np.pi*1.8),1.6,ln,.7)
            for i in range(4): c=L_((q[2][0]-6+i*5,-9),(q[2][0]-4+i*9,-8),(q[2][0]+2+i*10.5,1)); k.line(c,7.4,OL,1,1,0,0); k.line(c[8:],2.2,CLAW,.95,.6,0,0)
        return f
    add('legB','',-72,-86,-3,limb4(-72,-3,1,.95)); add('legF','',-56,-86,2,limb4(-56,2,0,1.05)); add('armB','',44,-92,-3,limb4(44,-3,1,.9)); add('body','',0,-86,0,None)
    def body(k):
        q=G_((66,-86),(70,-126),(36,-156),(-16,-164),(-66,-150),(-100,-116),(-98,-78),(-60,-62),(0,-60),(44,-66)); shade(k,q,co,c2,-162,-62,4.4); k.clip(q); [k.line(L_((-60+i*21,-150),(-50+i*21,-112),(-62+i*21,-74)),6,OL,.6,.1,.1) or k.line(L_((-57+i*21,-148),(-47+i*21,-112),(-59+i*21,-76)),1.8,ln,.55,.1,.1) for i in range(6)]; k.rest(); folds(k,q,ln,60,.3)
        for i in range(8): x=-84+i*18; y=-148-14*np.sin((i+.6)/7.4*np.pi); k.fill(spline([(x-7,y+10),(x-10,y-14-6*(i%2)),(x+7,y+8)],n=6),OL); k.line([(x-6,y+4),(x-9,y-12-6*(i%2))],1.4,ln,.8)
        # 드레스 자락의 흔적
        for i in range(9): x=-88+i*13; h=k.r.uniform(26,48); t=spline([(x-8,-72),(x-9,-72+h*.6),(x-3+k.r.uniform(-6,6),-70+h),(x+5,-72+h*.55),(x+8,-72)],n=5); k.fill(t,'',1,sh=k.grad((0,-72),(0,-26),[('6a5a6e',1),('1c1722',1)])); k.outline(t,2.2,OL); k.line(t[2:12],1.2,ln,.5)
    add('body_','body',0,-86,0,body)
    def cloth_(k): q=G_((44,-150),(58,-134),(76,-122),(86,-128),(80,-112),(62,-118),(44,-134)); k.fill(q,'b0586a'); k.outline(q,2.6,OL); t=G_((56,-126),(50,-104),(56,-84),(64,-92),(66,-112),(68,-122)); k.fill(t,'8c4456'); k.outline(t,2.4,OL); hatch(k,t[:20],9,4,'f0b0bc',.6,1); [k.line([(48+i*8,-141+i*5),(51+i*8,-138+i*5)],1.4,'f0dcc0',.9) for i in range(4)]
    def head(k):
        hx,hy=88,-146; f=G_((hx-20,hy-10),(hx-4,hy-28),(hx+14,hy-24),(hx+24,hy-4),(hx+22,hy+16),(hx+10,hy+34),(hx-4,hy+28),(hx-18,hy+12)); k.fill(f,'ded2ca'); k.clip(f); k.fill(ell(hx-16,hy,17,40),'6a5e74',.6); k.rest(); k.outline(f,3.2,OL)
        for d in(2,14): k.fill(ell(hx+d,hy-3,4,6.4),OL); k.fill(ell(hx+d+.6,hy-1,1.5,2),'ffe6c0'); k.line(L_((hx+d,hy+5),(hx+d-1,hy+13),(hx+d+1,hy+20)),1.6,'4a3e54',.9,.8,0)
        m=G_((hx+2,hy+17),(hx+9,hy+14),(hx+16,hy+17),(hx+13,hy+27),(hx+6,hy+28)); k.fill(m,OL); [k.line([(hx+a,hy+16),(hx+a+.3,hy+21)],1.7,CLAW) for a in(5,9,13)]
        for i in range(15):
            a=-2.9+i*.17; x=hx-2+20*np.cos(a); y=hy-14+16*np.sin(a); L=(90 if i<8 else 46)*k.r.uniform(.7,1.1); q=L_((hx-1,hy-22),(x,y),(x-14-(8-i)*2.6,y+L*.45),(x-22-(8-i)*3+k.r.uniform(-8,8),y+L)); i<11 and (k.line(q,11,OL,1,1,0),k.line(q,7,'1a1622',1,1,0),k.line(q+np.array([1.5,0]),1.2,'a89cb8',.75,.3,0))
        for a,b in((8,-6),(18,2),(24,16)): q=L_((hx-2,hy-24),(hx+a,hy-24),(hx+a+4,hy+b)); k.line(q,7,OL,1,1,0); k.line(q,1.2,'a89cb8',.8,.3,0)
        k.line(L_((hx-15,hy-12),(hx-10,hy-20)),4.6,'e0ac5e',1,.8,.8,0)   # 은하와 같은 머리핀
    add('head','body',66,-128,4,head); add('cloth','body',58,-130,5,cloth_); add('armF','',52,-92,3,limb4(52,3,0,1.1)); return P
@rig('moon',1.25)
def _moon():
    use('moon'); P=[]; add=lambda *a:P.append(a); R=170; Y=-R
    add('body','',0,Y,0,None)
    def disc(k):
        k.glow(0,Y,R*1.55,'ff3a34',.45); q=ell(0,Y,R,R,120); k.fill(q,'',1,sh=skia.GradientShader.MakeRadial(skia.Point(-40,Y-50),R*1.4,[C('d8483f').toColor(),C('8e1f2c').toColor(),C('2c060d').toColor()],[0,.5,1])); mottle(k,q,['ff8a70','3a0810'],.35,60,(8,46)); k.clip(q)
        for _ in range(16): x,y,s=k.r.uniform(-R,R),Y+k.r.uniform(-R,R),k.r.uniform(6,24); np.hypot(x,y-Y)>105 and (k.fill(ell(x,y,s,s*.8),'4a0c16',.6),k.line(ell(x,y,s,s*.8,20,np.pi*.1,np.pi*.9),1.6,'ffb0a0',.7),k.line(ell(x,y,s,s*.8,20,np.pi*1.1,np.pi*1.9),2,K,.7))
        k.rest(); k.outline(q,5,K); k.outline(ell(0,Y,R-4,R-4,120),2,'ffc0b0',.6); hatch(k,ell(0,Y,R-3,R-3,120),24,9,K,.6,-1)
    add('disc','body',0,Y,0,disc)
    add('eye','body',0,Y,1,lambda k:(k.fill(ell(0,Y,98,62),K),k.fill(ell(0,Y,92,56),'',1,sh=skia.GradientShader.MakeRadial(skia.Point(0,Y),95,[C('ffe8d8').toColor(),C('ffb8a0').toColor(),C('a83038').toColor()],[0,.55,1])),[k.line(L_((d*88,Y+v),(d*66,Y+v*.7+k.r.uniform(-5,5)),(d*46,Y+v*.4)),1.6,'a82030',.8,1,0) for d in(-1,1) for v in(-26,-12,2,14,28)]))
    def iris(k): k.fill(ell(0,Y,44,50),K); k.fill(ell(0,Y,40,46),'',1,sh=skia.GradientShader.MakeRadial(skia.Point(0,Y),46,[C('ffb040').toColor(),C('d83a28').toColor(),C('5a0a14').toColor()],[.2,.6,1])); [k.line([(18*np.cos(t),Y+22*np.sin(t)),(38*np.cos(t),Y+44*np.sin(t))],1.4,'ffe0a0',.55,1,0) for t in np.linspace(0,6.28,40)]; k.fill(ell(0,Y,13,30),K); k.fill(ell(-14,Y-18,6,8),'ffffff',.9)
    add('iris','body',0,Y,2,iris)
    def lid(s):
        def f(k): q=np.concatenate([ell(0,Y,100,64,40,np.pi,2*np.pi) if s<0 else ell(0,Y,100,64,40,0,np.pi),[(100,Y),(0,Y+s*-2),(-100,Y)][::1 if s>0 else 1]]); q=ell(0,Y,101,65,40,np.pi if s<0 else 0,2*np.pi if s<0 else np.pi); k.fill(q,'5a121e'); k.outline(q,4,K); folds(k,q,'ff9c92',30,.5); k.line([(-98,Y+s*2),(98,Y+s*2)],3,'ff9c92',.8,.3,.3); [k.line(L_((x,Y),(x*1.05,Y-s*6),(x*1.1,Y-s*12)),3,K,1,1,0) for x in range(-84,90,14)]
        return f
    add('lidT','body',0,Y-64,3,lid(-1)); add('lidB','body',0,Y+64,3,lid(1))
    for j,(a,) in enumerate(((-2.5,),(-1.3,),(-.2,),(1.1,),(2.3,))):
        def cr(k,a=a): root_(k,150*np.cos(a),Y+150*np.sin(a),150,a+np.pi,12,dict(f='fff0c0',l='ffffff',a=1),1,'ffe9b0','ffffff'); k.glow(110*np.cos(a),Y+110*np.sin(a),60,'ffd890',.4)
        add(f'crack{j}','body',0,Y,4,cr)
    for j,(a,L) in enumerate(((2.7,190),(2.2,230),(1.75,210),(1.35,210),(.95,230),(.45,190))):
        x,y=R*.9*np.cos(a),Y+R*.9*np.sin(a); add(f'root{j}','body',x,y,-3,lambda k,x=x,y=y,a=a,L=L:root_(k,x-14*np.cos(a),y-14*np.sin(a),L,a*.6+.63,34,_rr()))
    return P
@rig('train',1.6)
def _train():
    use('rail'); P=[]; add=lambda *a:P.append(a); p=dict(pal(.8),l='c2dcdc',a=.95); p['f']='16282c'; p['f2']='34545a'; ln='c2dcdc'
    add('body','',0,-60,0,None)
    def b(k):   # 앞이 왼쪽: 게임에서 뒤집지 않고 그대로 왼쪽으로 달린다
        q=[(-20,-190),(230,-190),(230,-70),(-20,-70)]; k.fill(q,'',1,sh=k.grad((0,-190),(0,-70),[('4a6a70',1),('1a2e32',1),(K,1)])); k.outline(q,4,OL); [k.line([(x,-190),(x,-70)],7,OL,1,1,1) or k.line([(x-3,-190),(x-3,-70)],1.8,ln,.8) for x in(30,90,150,210)]; k.line([(-20,-184),(230,-184)],2.4,ln,.9,1,1)
        cab=[(210,-262),(356,-262),(356,-58),(210,-58)]; k.fill(cab,'',1,sh=k.grad((0,-262),(0,-58),[('34545a',1),('0e1c1e',1)])); k.outline(cab,4,OL); k.fill([(196,-262),(372,-262),(360,-280),(208,-280)],OL); k.line([(200,-279),(366,-279)],2.2,ln,.9); w=[(240,-236),(322,-236),(322,-176),(240,-176)]; k.glow(280,-206,90,'ff6a4a',.4); k.fill(w,'e0643a'); k.outline(w,5,OL); k.fill(G_((262,-176),(258,-208),(274,-226),(292,-222),(300,-200),(304,-176)),OL); hollow(k,268,-206,1.1,12,'ffe0a0')
        k.fill([(20,-190),(8,-262),(-4,-276),(76,-276),(64,-262),(54,-190)],OL); k.line([(12,-262),(24,-192)],2.2,ln,.8); k.line([(-2,-274),(74,-274)],2.6,ln,.9); d=np.concatenate([ell(120,-190,24,30,20,np.pi,2*np.pi)]); k.fill(d,'2a4448'); k.outline(d,3,OL); k.line([(-60,-64),(360,-64)],20,OL,1,1,1); k.line([(-60,-72),(360,-72)],2.2,ln,.8)
        # 얼굴이 된 앞면
        k.fill(ell(-24,-130,46,66),OL); k.fill(ell(-26,-130,42,62),'',1,sh=skia.GradientShader.MakeRadial(skia.Point(-34,-146),70,[C('6a8a8e').toColor(),C('1c3236').toColor()],[0,1])); [k.fill(ell(-26+36*np.cos(t),-130+55*np.sin(t),2.6,2.6,10),ln,.9) for t in np.linspace(0,6.28,18)]
        k.glow(-52,-150,120,'ffe08a',.6); [k.fill(ell(x,-150,11,14),OL) or k.fill(ell(x,-150,8,11),'ffe9a8') or k.fill(ell(x-2,-150,3,6),OL) for x in(-48,-18)]; m=G_((-66,-112),(-40,-120),(-4,-114),(0,-96),(-20,-78),(-52,-80)); k.fill(m,'',1,sh=k.grad((0,-118),(0,-78),[('ff7a3a',1),('6a1a10',1)])); k.outline(m,4,OL); [k.fill([(x,-118+abs(x+34)*.12),(x+9,-117+abs(x+34)*.12),(x+4,-102)],CLAW) or k.fill([(x+2,-80-abs(x+34)*.2),(x+11,-81-abs(x+34)*.2),(x+6,-94)],CLAW) for x in range(-60,-8,11)]
        g=[(-60,-60),(-128,-6),(-20,-6),(-20,-60)]; k.fill(g,OL); [k.line([(-58+i*8,-58),(-122+i*20,-8)],3.4,'7a9a9e',1,1,1) for i in range(5)]
    add('body_','body',0,-60,0,b)
    for i,(x,r) in enumerate(((30,24),(96,34),(172,34),(248,34),(322,24))): add(f'w{i}','',x,-r,2,lambda k,x=x,r=r:(k.outline(ell(x,-r,r-3,r-3),9,OL),k.outline(ell(x,-r,r-3,r-3),3,ln,.9),[k.line([(x,-r),(x+(r-4)*np.cos(t),-r+(r-4)*np.sin(t))],5,OL,1,1,1) or k.line([(x,-r),(x+(r-4)*np.cos(t),-r+(r-4)*np.sin(t))],1.6,ln,.8) for t in np.linspace(0,6.28,8,endpoint=False)],k.fill(ell(x,-r,6,6),OL),k.fill(ell(x,-r,3,3),ln)))
    def rod(k): k.line([(96,-34),(248,-34)],10,OL,1,1,1); k.line([(96,-35),(248,-35)],4,'a8c0c4',1,1,1)
    add('rod','body',172,-34,4,rod); return P
def bake(n):
    RG=dict(roofbird='village',neighbor='village',stoker='factory',gauge='factory',conductor='rail',runner='rail',drowned='water',eel='water',watcher='observatory',clerk='observatory',scare='village',hopper='factory',sigman='rail',station='rail',bloat='water',starrer='observatory',astron='observatory',bellman='altar',warden='altar',split='moon',mourner='altar',guard='altar',redone='moon',redbat='moon'); use(RG.get(n,'lantern')); sc=SCL[n]; P=RIG[n](); big=n in('moon','train','mother','ferryman','foreman','lamplighter'); CW,CH,ox,oy=(1100,1000,480,640) if n=='moon' else (420,300,190,220) if n in('station','astron','warden') else (1000,760,430,640) if big else(420,360,190,280); im=[]
    for nm,pa,px,py,z,fn in P:
        if fn is None: im.append(None); continue
        k=Ink(CW,CH,sum(map(ord,nm+n)),sc); g0=k.glow; k.glow=lambda x,y,r,*a,g0=g0,**kw:g0(x,y,min(r,300 if n=="moon" else 120 if big else 44),*a,**kw); k.c.translate(ox,oy); fn(k); a=k.arr(); ys,xs=np.where(a[:,:,3]>3)
        if not len(xs): im.append(None); continue
        x0,y0,x1,y1=max(xs.min()-2,0),max(ys.min()-2,0),min(xs.max()+3,a.shape[1]),min(ys.max()+3,a.shape[0]); im.append((k.img().makeSubset(skia.IRect.MakeLTRB(int(x0),int(y0),int(x1),int(y1))),x0/sc-ox,y0/sc-oy))
    W=2048 if big else 1024; x=y=rh=0; pos={}
    for i in sorted([i for i in range(len(P)) if im[i]],key=lambda i:-im[i][0].height()):
        w,h=im[i][0].width(),im[i][0].height()
        if x+w>W: x=0; y+=rh+2; rh=0
        pos[i]=(x,y); x+=w+2; rh=max(rh,h)
    sf=skia.Surface.MakeRasterN32Premul(W,y+rh); [sf.getCanvas().drawImage(im[i][0],*pos[i]) for i in pos]; put(sf.makeImageSnapshot(),f'{G}/art/rigs/{n}.webp',92)
    return n,dict(scale=sc,parts=[dict(n=p[0],p=p[1],x=p[2],y=p[3],z=p[4],**(dict(r=[*pos[i],im[i][0].width(),im[i][0].height()],ox=round(float(im[i][1]-p[2]),2),oy=round(float(im[i][2]-p[3]),2)) if im[i] else {})) for i,p in enumerate(P)])
if __name__=='__main__':
    from multiprocessing import Pool
    o=json.load(open(f'{G}/data/rigs.json')) if len(sys.argv)>2 and os.path.exists(f'{G}/data/rigs.json') else {}
    with Pool(4) as p: o.update(dict(p.map(bake,sys.argv[2].split(',') if len(sys.argv)>2 else [*RIG],chunksize=1)))
    json.dump(o,open(f'{G}/data/rigs.json','w'),separators=(',',':'))
    # 확인용 그림: 쉬는 자세
    from PIL import Image; S=1.7; c=Image.new('RGB',(2560,2300),'#3a4a70'); x=y=20; rh=0; HID=lambda n,q:n=='father' and q not in('flap','legB','legF','armB','body_0','collar','head_0','armF_h','bar')
    for n,r in o.items():
        at=Image.open(f'{G}/art/rigs/{n}.webp').convert('RGBA'); big=r['scale']<2; s=S*(.55 if big else 1); f=s/r['scale']; X0=min(p['x']+p['ox'] for p in r['parts'] if 'r' in p); X1=max(p['x']+p['ox']+p['r'][2]/r['scale'] for p in r['parts'] if 'r' in p); Y0=min(p['y']+p['oy'] for p in r['parts'] if 'r' in p); w=int((X1-X0)*s)+14; h=int(-Y0*s)+26
        if x+w>2560: x=20; y+=rh; rh=0
        t=Image.new('RGBA',(w,h))
        for p in sorted([p for p in r['parts'] if 'r' in p and not HID(n,p['n'])],key=lambda p:p['z']): a,b,cw,ch=p['r']; q=at.crop((a,b,a+cw,b+ch)).resize((max(1,int(cw*f)),max(1,int(ch*f)))); d=Image.new('RGBA',(w,h)); d.paste(q,(int((p['x']+p['ox']-X0)*s),int((p['y']+p['oy']-Y0)*s))); t.alpha_composite(d)
        c.paste(t,(x,y),t); x+=w; rh=max(rh,h)
    c.save(sys.argv[1])
