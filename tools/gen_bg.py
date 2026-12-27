"""지역마다 배경 5장: sky(화면 고정) + far, mid, arc, near(가로세로로 이어지는 층). 결과: game/art/bg/<지역>_<층>.webp"""
import sys
from art import *
W,H=2048,1152
def P(z,a=None): p=dict(pal(z)); p['a']=a or p['a']; return p
def fogs(k,rows,a,c=None,d=300):
    for y in rows: fog(k,y-d,y,a,c or mix(AIR,HAZE,.62)); k.c.drawRect(skia.Rect.MakeLTRB(0,y,k.w,y+110),k.paint('',1,0,None,k.grad((0,y),(0,y+110),[(c or mix(AIR,HAZE,.62),a),(c or mix(AIR,HAZE,.62),0)])))
def sky(k,extra=None):
    k.c.drawRect(skia.Rect.MakeWH(k.w,k.h),k.paint('',1,0,None,k.grad((0,0),(0,k.h),[(mix(AIR,K,.72),1),(AIR,1),(mix(AIR,HAZE,.42),1),(mix(AIR,K,.25),1)],[0,.32,.72,1])))
    k.glow(k.w*.5,k.h*.5,k.h*.76,HAZE,.62,sq=.92); extra and extra(k); k.glow(k.w*.5,k.h*.47,k.h*.36,mix(HAZE,GLOW,.5),.42,sq=1.2); k.glow(k.w*.5,k.h*.46,k.h*.16,GLOW,.34,sq=1.3)
    for _ in range(80): k.glow(k.r.uniform(0,k.w),k.r.uniform(40,k.h),k.r.uniform(30,150),[mix(HAZE,GLOW,.3),K][k.r.randint(2)],k.r.uniform(.03,.13),SO,k.r.uniform(.3,.9))
def stars(k,n=140,c='ffffff'):
    for _ in range(n): x,y,s=k.r.uniform(0,k.w),k.r.uniform(0,k.h*.8),k.r.uniform(.4,1.5); k.fill(ell(x,y,s,s,8),c,k.r.uniform(.2,.8)); s>1.2 and k.glow(x,y,8,c,.3)
def moon(k,x,y,r,a=.8):
    k.glow(x,y,r*3.2,'c02a30',.30*a); k.fill(ell(x,y,r,r),'8e2430',a); k.clip(ell(x,y,r,r)); mottle(k,ell(x,y,r,r),['d8564a','4a0c18'],.30,30,(r*.1,r*.5)); k.rest(); k.outline(ell(x,y,r,r),1.6,'ffa890',.5*a)
def lay(reg):
    use(reg); s={}
    if reg=='village':
        def far(k):
            for i,b in enumerate((430,1000)):
                y=hill(k,W,b,34,P(.02),3+i,460)
                for j in range(13): x=(j+.5)*W/13+k.r.uniform(-40,40); house(k,x,y(x)+10,k.r.uniform(44,70),k.r.uniform(46,84),P(.10),.35,0) if j%4!=3 else tree(k,x,y(x)+6,k.r.uniform(80,130),P(.1))
            fogs(k,(560,1130),.8)
        def mid(k):
            for i,b in enumerate((520,1096)):
                y=hill(k,W,b,46,P(.22),13+i,420)
                for j in range(8):
                    x=(j+.5)*W/8+k.r.uniform(-50,50)
                    if j%3==1: tree(k,x,y(x)+8,k.r.uniform(230,320),P(.34),w=22)
                    else: house(k,x,y(x)+14,k.r.uniform(118,160),k.r.uniform(110,170),P(.34),.45,k.r.uniform(-.04,.04)); [k.line([(x+q,y(x+q)+10),(x+q,y(x+q)-22)],4,P(.34)['f']) for q in range(100,180,16)]
            fogs(k,(690,1270),.55)
        def arc(k):
            p=P(.55)
            for i,b in enumerate((560,1136)):
                y=hill(k,W,b,26,p,23+i,380); x=420+i*980   # 종탑
                k.fill([(x-52,b+30),(x-44,b-250),(x+44,b-250),(x+52,b+30)],p['f']); bricks(k,x,b-120,90,250,p,60); [k.line([(x+d*52,b+30),(x+d*44,b-250)],2,p['l'],p['a']) for d in(-1,1)]
                for d in(-1,1): k.line([(x+d*38,b-250),(x+d*38,b-340)],11,p['f'],1,1,1); k.line([(x+d*38-2,b-250),(x+d*38-2,b-340)],1.6,p['l'],p['a'])
                bell_(k,x,b-330,1.05,p); rf=spline([(x-84,b-334),(x-40,b-364),(x-12,b-420),(x,b-470),(x+12,b-420),(x+40,b-364),(x+84,b-334)]); k.fill(rf,p['f']); k.line(rf,2.4,p['l'],p['a']); hatch(k,rf,14,8,p['l'],p['a']*.5,1); gothic(k,x,b-90,34,96,p,.6)
                for j,tx in enumerate((90,760,1240,1700,1960)): tx=(tx+i*330)%W; abs(tx-x)>150 and tree(k,tx,y(tx)+10,k.r.uniform(330,470),p,w=34)
                for tx in range(0,W,26):
                    if (tx//320)%2==i%2 and abs(tx-x)>90: yy=y(tx); k.line([(tx,yy+14),(tx+k.r.uniform(-3,3),yy-38)],5.5,p['f'],1,1,.7); k.line([(tx-1.4,yy+4),(tx-1.4,yy-34)],1.3,p['l'],p['a']*.6); k.line([(tx,yy-26),(tx+26,y(tx+26)-26)],3.4,p['f'],1,1,1)
                for tx in np.arange(0,W,9): yy=y(tx); k.line(spline([(tx,yy+3),(tx+k.r.uniform(-3,5),yy-8),(tx+k.r.uniform(-4,12),yy-k.r.uniform(8,24))],n=4),2,p['f'],1,1,0,0)
        def near(k):
            p=P(.70)
            for x,b,h in((200,1010,760),(1240,900,560),(1800,1100,640)): tree(k,x,b,h,p,w=54); k.line(spline([(x,b-6),(x+10,b+130),(x-8,b+400)]),58,p['f'],1,1,1.3); k.line(spline([(x-16,b-6),(x-7,b+130),(x-28,b+400)]),1.6,p['l'],p['a']*.7)
            for x0,y0,x1,y1 in((330,330,860,300),(1390,820,1960,860)):
                t=np.linspace(0,1,30); ys=y0+(y1-y0)*t+50*4*t*(1-t); xs=x0+(x1-x0)*t; k.line(np.stack([xs,ys],1),2.4,K)
                for u in np.arange(.08,.95,.105): x,y=np.interp(u,t,xs),np.interp(u,t,ys); w,h=k.r.uniform(26,44),k.r.uniform(44,84); c=spline([(x-w/2,y),(x-w*.52,y+h*.5),(x-w*.4,y+h),(x,y+h-6),(x+w*.45,y+h),(x+w*.52,y+h*.5),(x+w/2,y)],n=5); k.fill(c,mix(p['f'],HAZE,.12)); k.outline(c,1.7,p['l'],.5); hatch(k,[(x-w*.4,y+3),(x+w*.4,y+3)],h*.6,6,p['l'],.4,1)
        def ex(k): k.glow(k.w*.5,k.h*.62,k.h*.7,'a4688a',.34); moon(k,k.w*.70,k.h*.24,58,.9); stars(k,60,'e8dcff')
    if reg=='lantern':
        def far(k):
            for b in(330,700,1080):
                for i in range(17): house(k,(i+.5)*W/17+k.r.uniform(-24,24),b+90,k.r.uniform(64,104),k.r.uniform(190,330),P(.04),.14,k.r.uniform(-.03,.03))
                fogs(k,(b+70,),.5)
        def mid(k):
            for j,b in enumerate((590,1160)):
                for x in np.arange(80,W,170): (int(x/170)+j)%4!=2 and house(k,x+k.r.uniform(-20,20),b,k.r.uniform(122,170),k.r.uniform(300,430),P(.32),.32,k.r.uniform(-.045,.045),k.r.choice([-1,1]))
                fogs(k,(b,),.5)
        def arc(k):
            for y in(150,726):
                arcade(k,0,W,y,256,P(.55))
                for x,d in((330,1),(980,-1),(1560,1)): lamppost(k,x,y-1,150,.86,P(.62),d,.75)
        def near(k):
            p=P(.74)
            for x0,y0,x1,y1 in((-40,120,520,60),(520,60,1120,170),(1300,640,2090,720)): rope(k,x0,y0,x1,y1,60,p,5,.8)
            for x in(260,1700): column(k,x,-30,H+30,70,p); [lantern(k,x+d*62,y,1.25,.9,60,p) for d,y in((1,420),(-1,980))]
        ex=None
    if reg=='factory':
        def far(k):
            p=P(.04)
            for b in(520,1100):
                for i in range(15):
                    x=(i+.5)*W/15+k.r.uniform(-30,30); w=k.r.uniform(26,48); h=k.r.uniform(220,440); k.fill([(x-w*.62,b+70),(x-w*.4,b-h),(x-w*.55,b-h-8),(x-w*.55,b-h-20),(x+w*.55,b-h-20),(x+w*.55,b-h-8),(x+w*.4,b-h),(x+w*.62,b+70)],p['f']); [k.line([(x-w*.5,b-h*v),(x+w*.5,b-h*v)],1.6,p['l'],p['a']*.7) for v in(.3,.6,.85)]; k.line([(x-w*.4,b-h),(x-w*.62,b+70)],1.6,p['l'],p['a'])
                    for j in range(5): k.glow(x+j*22+k.r.uniform(-8,8),b-h-34-j*26,30+j*16,mix(HAZE,GLOW,.25),.13,SO,.7)
                    i%4==1 and gear(k,x+70,b-60,k.r.uniform(60,100),p,sp=5)
                fogs(k,(b+60,),.7)
        def mid(k):
            p=P(.3)
            for x,y,r in((260,300,190),(520,560,110),(1330,820,230),(1640,520,120),(1820,250,150),(860,1010,140)): gear(k,x,y,r,p)
            for y in(150,640,1010): pipe(k,[(0,y),(W,y)],30,p,150)
            for x in(690,1120,1960): pipe(k,[(x,0),(x,H)],38,p,120)
            for x,y in((690,400),(1120,880),(1960,700),(690,820)): gauge_(k,x,y,34,P(.36),k.r.rand(),k.r.rand()<.6)
            fogs(k,(576,1152),.35)
        def arc(k):
            p=P(.56)
            for y in(210,786): truss(k,0,W,y,56,p,32); [k.line(spline([(x,y),(x-3,y-14),(x,y-30)]),3,p['f']) for x in range(0,W,40)]; k.line([(0,y-32),(W,y-32)],5,p['f'],1,1,1); k.line([(0,y-34),(W,y-34)],1.7,p['l'],p['a'],1,1)
            for x in(180,900,1500): truss_v(k,x,0,H,64,p)
            for x,y,r in((540,470,120),(1230,1060,150),(1790,480,170)): gear(k,x,y,r,P(.62)); pipe(k,[(x,y-r-140),(x,y)],14,p,60)
            for x,y in((360,268),(1180,844),(1660,268)): chain_(k,x,y,y+k.r.uniform(120,260),p,1.3); lantern(k,x,y+k.r.uniform(270,280),1.1,.8,0,p)
        def near(k):
            p=P(.74)
            pipe(k,[(330,0),(330,420),(430,470),(430,H)],64,p,130); pipe(k,[(430,0),(430,60)],64,p,130); pipe(k,[(330,H-8),(330,H)],64,p,130)
            pipe(k,[(1500,0),(1500,H)],46,p,140); pipe(k,[(1560,0),(1560,H)],22,p,90)
            for x,y in((430,690),(1500,300),(1500,860)): gauge_(k,x,y,46,p,.8,True)
            gear(k,1040,1130,150,p); gear(k,1210,1010,64,p,sp=4)
        ex=lambda k:[k.glow(k.w*x,k.h*1.02,k.h*.4,'ff6a20',.24) for x in(.2,.5,.8)]
    if reg=='rail':
        def far(k):
            for i,b in enumerate((360,930)):
                p=P(.02); hill(k,W,b,60,p,31+i,330); hill(k,W,b+90,40,P(.08),41+i,330); y=b+30
                for x in np.arange(0,W,64): k.line([(x,y),(x,y+240)],9,P(.1)['f'],1,1,1); k.line(ell(x+32,y+30,26,26,16,np.pi,2*np.pi),1.8,p['l'],p['a'],.5,.5)
                k.line([(0,y),(W,y)],11,P(.1)['f'],1,1,1); k.line([(0,y-6),(W,y-6)],1.8,p['l'],p['a'],1,1); fogs(k,(b+250,),.85)
        def mid(k):
            p=P(.3)
            for y in(280,860):
                for x in np.arange(0,W,128):
                    for d in(-1,1): k.line([(x+d*10,y),(x+d*46,y+552)],12,p['f'],1,1,1); k.line([(x+d*10-2,y),(x+d*46-2,y+552)],1.5,p['l'],p['a']*.7)
                    for v in(90,200,320,440): w=14+36*v/460; k.line([(x-w,y+v),(x+w,y+v)],8,p['f'],1,1,1); k.line([(x-w,y+v-3),(x+w,y+v-3)],1.5,p['l'],p['a']*.7); v<440 and k.line([(x-w,y+v),(x+w+10,y+v+110)],5,p['f'],1,1,1)
                truss(k,0,W,y-34,34,p,48)
                for x in np.arange(6,W,22): k.line([(x,y-44),(x+13,y-44)],7,p['f'],1,1,1,0)
                k.line([(0,y-52),(W,y-52)],4,p['f'],1,1,1); k.line([(0,y-54),(W,y-54)],1.6,p['l'],p['a'],1,1)
            fogs(k,(700,1280),.6)
        def arc(k):
            p=P(.55)
            for y0 in(0,576):
                Q=skia.Path(); Q.addRect(skia.Rect.MakeLTRB(0,y0,W,y0+578))
                for x in(0,512,1024,1536): Q=skia.Op(Q,k.P(np.concatenate([[(x+34,y0+600)],ell(x+256,y0+400,222,330,40,np.pi,2*np.pi),[(x+478,y0+600)]])),skia.PathOp.kDifference_PathOp)
                k.c.drawPath(Q,k.paint(p['f'])); [k.line([(0,y0+v),(W,y0+v)],2,p['l'],p['a']*a_,1,1) for v,a_ in((4,1),(16,.5),(40,.6))]
                for x in(0,512,1024,1536):   # 굴 갈비뼈
                    for q,wd in((0,46),(70,16)):
                        a=ell(x+256,y0+400,222+q*.4,330+q*.4,50,np.pi,2*np.pi); k.line(a,2.4 if not q else 1.5,p['l'],p['a'] if not q else p['a']*.6,.7,.7)
                        if not q: [k.line([(x+256+225*np.cos(t),y0+400+333*np.sin(t)),(x+256+248*np.cos(t),y0+400+356*np.sin(t))],1.6,p['l'],p['a']*.7,1,1) for t in np.linspace(np.pi*1.02,np.pi*1.98,23)]; None
                    bricks(k,x,y0+400,52,170,p,34); bricks(k,x,y0+60,170,90,p,26); rosette(k,x,y0+96,20,p['l'],p['a']*.8)
            for x,y in((256,28),(1280,604)): emblem(k,x,y,15,p)
        def near(k):
            p=P(.72)
            for x,b in((260,H),(1420,H)):
                k.line([(x,-4),(x+4,b+4)],18,p['f'],1,1,1); k.line([(x-5,0),(x-1,b)],1.8,p['l'],p['a'],1,1); hatch(k,[(x+6,0),(x+8,b)],9,16,p['l'],.4,1)
                for yy in(140,200,716,776): k.line([(x-74,yy),(x+74,yy)],11,p['f'],1,1,1); k.line([(x-74,yy-4),(x+74,yy-4)],1.6,p['l'],p['a']); [(k.fill(spline([(x+d-5,yy-4),(x+d-7,yy-18),(x+d,yy-24),(x+d+7,yy-18),(x+d+5,yy-4)],True),p['f']),k.line(ell(x+d,yy-14,5,8,10,np.pi,1.6*np.pi),1.4,p['l'],p['a'])) for d in(-62,-30,30,62)]
            for i,(yy,s) in enumerate(((116,40),(176,60),(692,50),(752,34))):
                for a,b in((260,1420),(1420,260+W)): t=np.linspace(0,1,40); k.line(np.stack([a+62+(b-a-124)*t,yy+s*4*t*(1-t)],1),2.4,p['f'],1,1,1)
            for x,y in((820,560),(1800,1100)): k.line([(x,y),(x,H if y>600 else y+592)],14,p['f'],1,1,1); k.line([(x-4,y),(x-4,y+500)],1.6,p['l'],p['a']); [ (k.fill(ell(x+18,y+20+j*44,17,17),p['f']),k.outline(ell(x+18,y+20+j*44,17,17),2,p['l'],p['a']),k.fill(ell(x+18,y+20+j*44,10,10),(AMB if j==i%2 else mix(p['f'],K,.5)))) for j in(0,1)]; k.glow(x+18,y+20,80,AMB,.3)
        ex=None
    if reg=='water':
        def far(k):
            p=P(.03)
            for i in range(13): x=(i+.5)*W/13+k.r.uniform(-30,30); w=k.r.uniform(60,130); q=spline([(x-w*.8,-10),(x-w*.35,240),(x-w*.28,560),(x-w*.4,900),(x-w*.8,H+10),(x+w*.8,H+10),(x+w*.36,900),(x+w*.26,560),(x+w*.38,240),(x+w*.8,-10)],n=8); k.fill(q,p['f'],.75); k.line(q[:33],2,p['l'],p['a']); hatch(k,q[:33],w*.5,26,p['l'],p['a']*.5,-1)
            for _ in range(16): x=k.r.uniform(0,W); w=k.r.uniform(14,60); k.fill([(x,0),(x+w,0),(x+w-160,H),(x-w-200,H)],GLOW,k.r.uniform(.02,.06),blur=10,mode=KP)
        def mid(k):
            p=P(.3)
            for y0 in(0,576):
                t=np.linspace(0,1,80); u=y0+22+14*np.sin(t*2*np.pi*3)+9*np.sin(t*2*np.pi*7+1); v=y0-26+12*np.sin(t*2*np.pi*4+2)+8*np.sin(t*2*np.pi*9); q=np.stack([t*W,u],1); q2=np.stack([t*W,v],1); k.fill(np.concatenate([q,q2[::-1]]),p['f']); k.line(q,2,p['l'],p['a'],1,1); k.line(q2,2,p['l'],p['a']*.8,1,1)
                for i in range(18): x=(i+.5)*W/18+k.r.uniform(-30,30); stalac(k,x,y0+18,k.r.uniform(50,110),k.r.uniform(80,260),p)
                for i in range(12): x=(i+.5)*W/12+k.r.uniform(-40,40); stalac(k,x,y0+556,k.r.uniform(60,130),k.r.uniform(60,190),p,-1)
            for x,b,l in((330,560,-.12),(1300,1140,.10),(1760,570,.05)): house(k,x,b,150,150,P(.34),0,l)
            fogs(k,(576,1152),.5)
        def arc(k):
            p=P(.56)
            for x,y,w,h in((150,60,420,190),(820,660,520,200),(1500,120,460,230),(1850,740,380,210),(420,940,340,150)):
                rock(k,[(x-w*.5,y),(x-w*.3,y-h*.42),(x+w*.1,y-h*.5),(x+w*.45,y-h*.2),(x+w*.5,y+h*.16),(x+w*.2,y+h*.45),(x-w*.2,y+h*.5),(x-w*.46,y+h*.25)],p)
                for _ in range(9): u=k.r.uniform(-.4,.4); vine(k,x+u*w,y+h*.38*(1-abs(u)),k.r.uniform(50,190),p['f'],p['l'],1.3,p['a'],1.6)
                for _ in range(3): u=k.r.uniform(-.3,.3); stalac(k,x+u*w,y+h*.36,k.r.uniform(30,60),k.r.uniform(60,140),p)
            for x,b in((640,440),(1180,1010)):   # 배의 갈비뼈
                for i in range(7): d=(i-3)*36; k.line(spline([(x+d,b),(x+d*1.25-20,b-60),(x+d*1.3-6,b-130+abs(d)*.3)]),10,p['f'],1,1,.4); k.line(spline([(x+d-3,b),(x+d*1.25-23,b-60),(x+d*1.3-9,b-128+abs(d)*.3)]),1.6,p['l'],p['a'])
                k.line(spline([(x-190,b-40),(x-100,b+8),(x+100,b+8),(x+200,b-70)]),15,p['f'],1,1,.5); k.line(spline([(x-190,b-46),(x-100,b+1),(x+100,b+1),(x+200,b-77)]),1.8,p['l'],p['a'])
        def near(k):
            p=P(.74)
            for x,y,s in((160,H,1),(1150,H,1.2),(1700,620,1)): [weed(k,x+q*s,y-10,k.r.uniform(170,380)*s,p,1) for q in range(-100,110,26)]; rock(k,[(x-130*s,y+30),(x-90*s,y-22),(x+30*s,y-40*s),(x+120*s,y-10),(x+140*s,y+30)],p)
            for x in(520,600,1420,1500,1960): vine(k,x,0,k.r.uniform(260,560),p['f'],p['l'],2.2,p['a']*.8,2)
            for x in(760,930): k.line([(x,560),(x+6,1160)],26,p['f'],1,1,1,.05); k.line([(x-8,560),(x-2,1160)],1.8,p['l'],p['a']*.8); hatch(k,[(x+8,570),(x+12,1150)],14,20,p['l'],.4,1)
            k.line([(700,590),(1000,580)],22,p['f'],1,1,1); k.line([(700,581),(1000,571)],2,p['l'],p['a'])
        ex=lambda k:[k.fill([(k.w*.5+x,-20),(k.w*.5+x+60,-20),(k.w*.5+x*1.9+90,k.h),(k.w*.5+x*1.9-60,k.h)],GLOW,.07,blur=22,mode=KP) for x in(-300,-140,30,190)]
    if reg=='observatory':
        def far(k):
            p=P(.03)
            for y in(0,576):
                for x in np.arange(0,W,256): gothic(k,x+128,y+540,150,470,p,.12,mix(AIR,HAZE,.32)); column(k,x,y+10,y+570,40,p)
                k.line([(0,y+572),(W,y+572)],14,p['f'],1,1,1); k.line([(0,y+566),(W,y+566)],1.8,p['l'],p['a'],1,1)
            for _ in range(200): x,y=k.r.uniform(0,W),k.r.uniform(0,H); k.fill(ell(x,y,1.3,1.3,6),GLOW,k.r.uniform(.2,.8))
            for c in range(9):   # 별자리 선
                q=[(k.r.uniform(0,W),k.r.uniform(0,H))]; [q.append((q[-1][0]+k.r.uniform(-90,90),q[-1][1]+k.r.uniform(-60,60))) for _ in range(5)]; k.line(q,1.4,GLOW,.4,1,1,0); [k.glow(a,b,12,GLOW,.6) for a,b in q]
        def mid(k):
            p=P(.32)
            for y in(570,1146):
                for i,x in enumerate(np.arange(110,W,228)): (i+(y>600))%4!=1 and shelf(k,x,y,170,k.r.uniform(300,420),p,7)
                k.line([(0,y+4),(W,y+4)],16,p['f'],1,1,1); k.line([(0,y-4),(W,y-4)],2,p['l'],p['a'],1,1)
            armillary(k,340,420,130,P(.36),1); armillary(k,1250,1000,140,P(.36),1); fogs(k,(576,1152),.4)
        def arc(k):
            p=P(.56)
            for y in(0,576):
                for x in(0,512,1024,1536):
                    column(k,x,y+150,y+576,54,p); a=ell(x+256,y+170,229,150,40,np.pi,2*np.pi); k.fill(np.concatenate([[(x,y+178)],a,[(x+512,y+178),(x+512,y-2),(x,y-2)]]),p['f']); k.line(a,2.4,p['l'],p['a'],.6,.6); k.line((a-[x+256,y+170])*1.09+[x+256,y+170],1.6,p['l'],p['a']*.6,.3,.3); emblem(k,x+256,y+4,13,p); [scroll(k,x+256+d*30,y+14,1.7,d,p['l'],p['a']*.8,2) for d in(-1,1)]; rosette(k,x,y+80,26,p['l'],p['a'])
            for x,y,L in((256,24,250),(1280,600,280),(1792,24,170)): k.line([(x,y),(x,y+L)],2.6,p['f'],1,1,1); emblem(k,x,y+L+30,28,p); k.glow(x,y+L+30,70,GLOW,.18)
        def near(k):
            p=P(.74); armillary(k,340,1000,190,p,1); k.line([(340,1190),(340,H)],20,p['f'],1,1,1)
            for x,L in((1180,620),(1560,330),(1700,760)): k.line([(x,-4),(x,L)],5,p['f'],1,1,1); k.line([(x-2,0),(x-2,L)],1.2,p['l'],p['a']); k.fill(ell(x,L+40,44,44),p['f']); emblem(k,x,L+40,38,p,GLOW); k.glow(x,L+40,110,GLOW,.14)
            for x0,d in((820,1),(2040,-1)):   # 휘장
                for i in range(7): q=spline([(x0+d*i*20,-4),(x0+d*i*17,300),(x0+d*(i*9-20),560+i*22),(x0+d*(i*10-26),800+i*18)]); k.line(q,30,p['f'],1,1,.5); k.line(q+np.array([-8,0]),1.6,p['l'],p['a']*(.9-.09*i),.8,.2)
                k.line(spline([(x0-d*26,540),(x0+d*30,590),(x0+d*70,676)]),9,mix(p['f'],GLOW,.4),1,1,1)
        ex=lambda k:stars(k,160,'fff2d0')
    if reg=='altar':
        def far(k):
            p=P(.03)
            for y in(570,1146):
                for i,x in enumerate(np.arange(128,W,256)): statue_(k,x,y,1.75 if i%2 else 1.45,p,i)
                fogs(k,(y,),.75)
        def mid(k):
            p=P(.3)
            for i,x in enumerate(np.arange(80,W,256)): column(k,x+(30 if i%2 else 0),-20 if i%3 else 200,H+20,66,p)
            for i,(x,y) in enumerate(((200,150),(710,330),(1230,120),(1740,300),(460,760),(980,860),(1490,740),(1990,880))): chain_(k,x,y-150,y,p,1.4); bell_(k,x,y,1.3,p)
            fogs(k,(576,1152),.45)
        def arc(k):
            p=P(.56)
            for y in(0,576):
                k.fill([(0,y),(W,y),(W,y+120),(0,y+120)],p['f']); k.line([(0,y+118),(W,y+118)],2.6,p['l'],p['a'],1,1); k.line([(0,y+10),(W,y+10)],2,p['l'],p['a'],1,1); k.line([(0,y+100),(W,y+100)],1.4,p['l'],p['a']*.5,1,1)
                for x in np.arange(64,W,128): 
                    if int(x/128)%2: emblem(k,x,y+56,24,p)
                    else: [k.line(ell(x,y+56,r,r,30,k.r.uniform(0,3),k.r.uniform(4,6.2)),1.8,p['l'],p['a']*.8,.6,.6) for r in(12,20,28,36)]
                for x in np.arange(0,W,18): stalac(k,x,y+118,14,k.r.uniform(8,34),p)
                for x in(256,1024,1792) if y else(640,1408): 
                    c=p; k.fill([(x-46,y+118),(x+46,y+118),(x+38,y+580),(x-38,y+580)],c['f']); [k.line([(x+u*80,y+120),(x+u*68,y+576)],1.8,c['l'],c['a']*(.8 if abs(u)>.4 else .4)) for u in(-.56,-.25,.25,.56)]; statue_(k,x,y+420,1.1,P(.62),1)
        def near(k):
            p=P(.74)
            for x in(230,300,1380,1900): chain_(k,x,-6,H+6,p,2.2)
            for x,b in((760,H+20),(1640,H+20)): 
                q=spline([(x-90,b),(x-70,b-330),(x-40,b-470),(x+16,b-420),(x+60,b-500),(x+80,b-300),(x+96,b)]); k.fill(q,p['f']); k.line(q,2.4,p['l'],p['a']); hatch(k,q,34,14,p['l'],.45,1); emblem(k,x,b-250,34,p); k.line(spline([(x+20,b-420),(x+4,b-300),(x+30,b-180),(x+10,b-60)]),2.6,K)
        ex=None
    if reg=='moon':
        def far(k):
            p=P(.03)
            for _ in range(44): shard(k,k.r.uniform(0,W),k.r.uniform(0,H),k.r.uniform(14,70),p,k.r.rand()*3)
            for x,y,r in((420,330,150),(1430,800,190)): 
                for q in(1,.82,.62,.4): k.outline(ell(x,y,r*q,r*q*.86),2.2,p['l'],p['a'])
                [k.line([(x+r*.42*np.cos(t),y+r*.36*np.sin(t)),(x+r*.95*np.cos(t+.1),y+r*.82*np.sin(t+.1))],1.4,p['l'],p['a']*.7) for t in np.linspace(0,6.28,46)]
        def mid(k):
            p=P(.32)
            for i in range(9): x=(i+.5)*W/9+k.r.uniform(-40,40); d=k.r.choice([-1,1]); h=k.r.uniform(420,760); b=[640,1190][i%2]; q=spline([(x-60,b),(x-30+d*20,b-h*.5),(x+d*120,b-h)]); q2=spline([(x+d*120,b-h),(x+40+d*30,b-h*.45),(x+70,b)]); k.fill(np.concatenate([q,q2]),'',1,sh=k.grad((0,b-h),(0,b),[(p['f'],1),(p['f'],1),(p['f'],0)],[0,.55,1])); k.line(q[8:],2.2,p['l'],p['a'],0,.4); hatch(k,q[8:],40,15,p['l'],p['a']*.6,1); k.line(q2[:-8],1.6,p['l'],p['a']*.6,.4,0)
            for _ in range(14): shard(k,k.r.uniform(0,W),k.r.uniform(0,H),k.r.uniform(20,60),p,k.r.rand()*3)
            fogs(k,(600,1152),.4)
        def arc(k):
            p=P(.58)
            for x,y,a in((60,0,1.5),(520,0,1.2),(980,0,1.9),(1500,0,1.4),(1880,0,1.7),(300,H,-1.4),(1200,H,-1.8),(1720,H,-1.3)): root_(k,x,y,520,a,34,p)
        def near(k):
            p=P(.74)
            for x,y,a in((200,0,1.3),(1500,0,1.8),(900,H,-1.6)): root_(k,x,y,640,a,60,p)
            for _ in range(5): shard(k,k.r.uniform(0,W),k.r.uniform(0,H),k.r.uniform(40,90),p,k.r.rand()*3)
        def ex(k): moon(k,k.w*.5,k.h*.46,k.h*.40,.55); stars(k,60,'ffc0b0')
    return ex,dict(far=(far,1.,1.1),mid=(mid,1.,.25),arc=(arc,1.25,0),near=(near,1.25,0))
def truss_v(k,x,y0,y1,w,p):
    n=int((y1-y0)/w); s=(y1-y0)/n
    for i in range(n): a=y0+i*s; [k.line(q,w*.11,p['f'],1,1,1,0) or k.line(q,1.3,p['l'],p['a']*.5,1,1) for q in([(x-w/2,a),(x+w/2,a+s)],[(x+w/2,a),(x-w/2,a+s)])]; k.line([(x-w/2,a),(x+w/2,a)],w*.1,p['f'],1,1,1)
    for d in(-1,1): k.line([(x+d*w/2,y0),(x+d*w/2,y1)],w*.2,p['f'],1,1,1,0); k.line([(x+d*w/2-w*.07,y0),(x+d*w/2-w*.07,y1)],2,p['l'],p['a']*(1 if d<0 else .6),1,1); [k.fill(ell(x+d*w/2+2,v,1.7,1.7,8),p['l'],p['a']) for v in np.arange(y0+16,y1,32)]
def one(a):
    reg,l=a; ex,L=lay(reg); sd=[*PAL].index(reg)*10
    if l=='sky': k=Ink(1280,720,sd+1); sky(k,ex); put(k.img(),f'{G}/art/bg/{reg}_sky.webp',92)
    elif l=='roots':
        use('moon'); p=P(.8); im=tile(W,H,lambda k:[root_(k,x,y,560,a,30,p,0,'1c0308','ff5a50') for x,y,a in((150,0,1.4),(700,0,1.8),(1300,0,1.2),(1850,0,1.6),(420,H,-1.5),(1560,H,-1.7),(1000,560,.2))],77,1.); put(im,f'{G}/art/bg/roots.webp',86)
    else: fn,sc,bl=L[l]; put(tile(W,H,fn,sd+dict(far=2,mid=3,arc=4,near=5)[l],sc,bl),f'{G}/art/bg/{reg}_{l}.webp',86)
    return a
if __name__=='__main__':
    from multiprocessing import Pool
    regs=sys.argv[1].split(',') if len(sys.argv)>1 else [*PAL]
    J=[(r,l) for r in regs for l in('arc','mid','near','far','sky')]+([('village','roots')] if len(regs)>3 else [])
    with Pool(4) as p:
        for a in p.imap_unordered(one,J): print(*a,flush=True)
