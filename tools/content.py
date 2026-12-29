"""방에 놓을 것들: 저장 지점, 능력, 인물, 상점, 단서, 적, 비밀 방, 소품. 그리고 게임용 파일 내보내기."""
import json,zlib,base64,os,numpy as np,cv2
from scipy import ndimage as nd
from solver import *
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
RAW=json.load(open(f'{ROOT}/build/world_raw.json')); LAB=np.load(f'{ROOT}/build/world_raw.npz')['lab']; IDX={r['id']:i for i,r in enumerate(RAW['rooms'])}
PROPS=json.load(open(f'{ROOT}/game/data/props.json'))
MARK={r:(k,x,y) for k in('save','station') for r,x,y in RAW['marks'][k]}
ABIL=dict(L06='claw',F01='legs',R09='back',W21='lungs',F29='arm')
NPC=dict(V15=['deoksun'],L09=['isu'],R03=['sunim'],W16=['munhae'],O02=['jinho'])
SHOP=['L05','F10','R07','W11','O16','A01','V11']
NOTE=dict(L01='clue_calendar',V08='clue_diary',W09='clue_statement',R13='clue_table',F14='log1',F17='log2',F27='log3',
 V02='l_bell',V04='l_grain',V07='l_roof',V09='l_wall',V10='l_hall',L04='l_attic',L08='l_oil',L13='l_dye',L18='l_store',L22='l_doll',L26='l_mend',L28='l_fortune',
 F05='l_shadow',F13='l_belt',F21='l_canteen',F28='l_dorm',R02='l_ticket',R10='l_tunnel',R14='l_cargo',W04='l_water',W13='l_school',W18='l_reed',O07='l_archive',O09='l_calendar_room',O14='l_ladder',O17='l_locked',A03='l_pilgrim',A09='l_prayer',A13='l_grave')
# 바르게 얻는 강화: 체력(hp) 8, 공격(atk) 3. 관문: arm=막힌 벽, eye=숨은 벽, water=물속
SECRET=dict(V02=('arm','hp'),V05=('eye','coin'),V09=('arm','coin'),V13=('eye','hp'),L03=('arm','coin'),L10=('arm','hp'),L12=('eye','coin'),L16=('arm','atk'),L20=('eye','hp'),L24=('arm','coin'),L25=('eye','coin'),
 F02=('arm','coin'),F08=('eye','hp'),F12=('arm','coin'),F16=('arm','atk'),F19=('eye','coin'),F22=('arm','hp'),F26=('eye','coin'),R02=('arm','coin'),R05=('eye','coin'),R11=('arm','hp'),R17=('eye','coin'),R18=('arm','coin'),
 W06=('arm','coin'),W14=('eye','coin'),W20=('arm','coin'),O04=('arm','coin'),O08=('eye','atk'),O11=('arm','hp'),O13=('eye','coin'),O17=('arm','coin'),A04=('eye','coin'),A09=('arm','coin'),A13=('eye','coin'))
# 동전만 있던 방에 놓는 것: c_이름=부적, glass=유리 조각, knot=매듭 끈
REWARD=dict(V14='c_wick',L07='c_shell',L03='c_wrist',L29='c_sulfur',F25='c_lead',R18='c_shade',W20='c_quilt',
 V03='glass',L21='glass',F03='glass',F26='glass',R05='glass',W02='glass',W22='glass',O12='glass',A08='glass', L12='knot',F11='knot',R12='knot',A11='knot')
# 눈으로만, 허파로만 열리는 방
VAULT=dict(L24=('eye','glass'),F19=('eye','c_glasses'),R06=('eye','hp'),O04=('eye','glass'),A04=('eye','knot'),F24=('gas','hp'),L25=('gas','glass'),W12=('gas','atk'),A02=('gas','c_ash'),R15=('gas','knot'))
# 솜씨로만 건너는 굴: pogo=가시를 내려찍으며 건넌다, lift=움직이는 발판을 갈아탄다
TRIAL=dict(V08=('pogo','glass'),L13=('pogo','hp'),F06=('pogo','glass'),W09=('pogo','knot'),O10=('pogo','atk'),A10=('pogo','glass'),
 F14=('lift','glass'),F29=('lift','hp'),R13=('lift','knot'),R11=('lift','coin'),O05=('lift','coin'),A13=('lift','coin'))
FOES=dict(village=['neighbor','roofbird'],lantern=['wick','moth','drunk'],factory=['stoker','gauge','moth'],rail=['conductor','runner'],water=['drowned','eel'],observatory=['watcher','clerk'],altar=['mourner','guard'],moon=['redone','redbat'])
# 1.0판에 더한 적. 원래 적의 자리 셋 중 하나를 바꿔 앉힌다(자리와 다른 물건은 그대로 둔다)
NEWFOE=dict(village='scare',lantern='parasol',factory='hopper',rail='sigman',water='bloat',observatory='starrer',altar='bellman',moon='split')
FLY={'roofbird','moth','watcher','redbat','bloat'}
# 중간 보스: 방 -> (이름, 바닥 왼쪽 칸, 오른쪽 칸, 발 높이)
MIDS=dict(R05=('station',34,62,30),O15=('astron',32,68,50),A11=('warden',124,162,105))
QUIET={'V01','V03','V10','V15','V16','L09','L06','R03','R01','O01','O02','W16','M02','M01','M04','L23','F23','W15','A12'}
ASCENT=['A12','A10','A06','A02','L27','L22','L21','L20','L15','L14','L09','V16','V15','V13','V14','O19','O13','O12','O05','O06','O02','O01']
def k15(s): return s.g&15
def spots(s,o,minw=3,head=4):
    """서 있을 수 있는 단단한 바닥: (가운데 x, 발 y, 폭)"""
    out=[]; g=k15(s)
    for y in range(6,s.H-3):
        ok=(g[y+1]==SOLID)&(o[y]&2>0)&(s.g[y]==0); 
        for h in range(head): ok&=(g[y-h]==AIR)
        d=np.diff(np.r_[0,ok.astype(int),0])
        for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            if b-a>=minw: out.append((a,b,y))
    return out
def holes(s,o,far,r):
    """비밀 방을 팔 수 있는 벽"""
    g=k15(s); c=[]
    for LN,k in((12,0),(9,0),(7,0),(12,1),(9,1),(7,1)):      # k: 몸이 두 칸이라 오른쪽 벽은 한 칸 더 옆에 있기도 하다
        for a,b,y in spots(s,o,2,4):
            for sd,x in((1,b+k),(-1,a-1)):
                x0,x1=(x,x+LN+3) if sd>0 else(x-LN-2,x+1)
                if x0<2 or x1>s.W-2 or y+4>s.H-2 or y<9: continue
                if (g[y-5:y+3,x0+(1 if sd>0 else 0):x1-(0 if sd>0 else 1)]==SOLID).all() and (g[y-3:y+1,x]==SOLID).all() and not s.lock[y-4:y+1,x0:x1].any() and far(x,y): c.append((r.rand(),sd,x,y,LN))
        if c: break
    return c
def vault(s,o,kind,item,far,r):
    """숨은 벽 너머 보이지 않는 발판 길(eye), 독한 공기가 찬 긴 굴(gas), 가시를 내려찍어 건너는 길(pogo), 움직이는 발판 길(lift)"""
    g=k15(s); c=[]; dn=dict(eye=6,pogo=3,lift=6).get(kind,0)
    for LN in dict(pogo=(38,34,30,27),lift=(44,40,36,32)).get(kind,(30,26,22,18)):
        for a,b,y in spots(s,o,3,4):
            for sd in(1,-1):
                for k in(0,1):
                    x=b+k if sd>0 else a-1; x0,x1=(x,x+LN+3) if sd>0 else(x-LN-2,x+1)
                    if x0<3 or x1>s.W-3 or y+dn+4>s.H-2 or y<14: continue
                    if (g[y-9:y+dn+3,x0+(1 if sd>0 else 0):x1-(0 if sd>0 else 1)]==SOLID).all() and (g[y-3:y+1,x]==SOLID).all() and not s.lock[y-8:y+dn+2,x0:x1].any() and far(x,y): c.append((r.rand(),sd,x,y,LN))
        if c: break
    if not c: return None
    _,sd,x,y,LN=min(c); X=lambda i:x+i*sd
    def box(i0,i1,y0,y1,v):
        a,b=sorted((X(i0),X(i1))); s.g[y0:y1+1,a:b+1]=v; s.M[y0:y1+1,a:b+1]=True
    box(3,LN,y-7,y,AIR)
    if kind=='eye':
        box(0,2,y-3,y,ILLU); box(7,LN-6,y+1,y+dn,AIR); box(7,LN-6,y+dn,y+dn,SPIKE); n=max(1,round((LN-13)/6.5)); w=(LN-12)/n
        for i in range(n): m=int(round(7+w*(i+.5))); box(m-1,m+1,y-(i%2)*2,y-(i%2)*2,HIDDEN)
    elif kind in('pogo','lift'):
        box(0,2,y-3,y,AIR); box(7,LN-6,y+1,y+dn,AIR); box(7,LN-6,y+dn,y+dn,SPIKE)
        if kind=='lift':
            h=(7+LN-6)/2; mv=lambda p,q:dict(t='mover',x=int(X(round(p)))-1,y=int(y),x2=int(X(round(q)))-1,y2=int(y))
            s.more=[mv(9.5,h-1.5),mv(LN-8.5,h+2.5)]
    else:
        box(0,2,y-3,y,AIR); a,b=sorted((X(4),X(LN))); s.g[y-7:y+1,a:b+1]=GAS
        for j,i in enumerate(range(9,LN-5,7)): h=2+j%2; box(i,i+1,y-h,y,SOLID)
    return dict(t='secret',k=item,x=int(X(LN-3)),y=int(y),gate=kind)
def lifts(s,o,r,n):
    """원래도 오르내릴 수 있는 턱 옆에 오르내리는 발판을 단다. 새로 닿는 자리가 하나라도 생기면 달지 않는다"""
    g=k15(s); c=[]; O=None; out=[]
    for a,b,y in spots(s,o,5,4):
        for sd in(1,-1):
            x=b+1 if sd>0 else a-3      # 발판 네 칸 가운데 왼쪽에서 둘째 칸
            if x<4 or x+5>s.W-3 or y<8: continue
            col=slice(x-1,x+3); q=y
            if not (g[y-5:y+1,col]==AIR).all(): continue
            while q<s.H-3 and (g[q+1,col]==AIR).all(): q+=1
            if not 8<=q-y<=26 or not (g[q+1,col]==SOLID).all() or (s.g[y-5:q+1,col]&(WATER|GAS)).any() or s.lock[y-4:q+2,col].any(): continue
            if any(abs(e['x']-x)<7 and y-6<e['y']<q+3 for e in s.ents if e['t']!='foe'): continue
            c.append((-(q-y)+r.rand()*6,x,y,q,sd))
    for _,x,y,q,sd in sorted(c):
        if len(out)>=n: break
        if any(abs(m['x']-x)<16 and abs(m['y']-y)<16 for m in out): continue
        if O is None: O=[s.reach(e,ab) for ab in(s.ab,s.ab|1) for e in s.ex]
        sv=s.g; s.g=s.g.copy(); s.g[y+1:q+1:2,x-1:x+3]=ONEWAY; N=[s.reach(e,ab) for ab in(s.ab,s.ab|1) for e in s.ex]; s.g=sv
        w=np.ones(s.g.shape,bool); w[y-9:q+2,x-3:x+5]=False
        if all(not((n_&2)&~(o_&2)&w).any() for n_,o_ in zip(N,O)): out.append(dict(t='mover',x=int(x),y=int(q),x2=int(x),y2=int(y)))
    return out
def roomy(s):
    """비밀 방이 있어야 하는 방에 팔 자리가 있는가"""
    if s.id not in SECRET: return True
    o=np.zeros_like(s.g)
    for e in s.ex: o=o|s.reach(e,s.ab)
    ek=[tuple(e[k][:2]) for e in s.ex for k in('spawn','in')]
    return len(holes(s,o,lambda x,y:all(abs(x-a)+abs(y-b)>=5 for a,b in ek),np.random.RandomState(0)))>2
def fill(s):
    r=np.random.RandomState(IDX[s.id]*7+3); s.ents=[]; s.props=[]; s.asc=[]; used=[]; r2=np.random.RandomState(IDX[s.id]*13+5)
    ex=s.ex[0]; o=s.reach(ex,s.ab)
    for e in s.ex[1:]: o=o|s.reach(e,s.ab)
    ek=[(e['spawn'][0],e['spawn'][1]) for e in s.ex]+[(e['in'][0],e['in'][1]) for e in s.ex]
    def far(x,y,d,only=None): return all(abs(x-a)+abs(y-b)>=d for a,b in (only or used))
    def put(t,near=None,w=4,head=5,d=8,ent=True,ex_d=6,**k):
        c=[(a,b,y) for a,b,y in spots(s,o,w,head)]; best=None
        for a,b,y in c:
            for x in range(a+w//2,b-w//2+1,2):
                if not far(x,y,d) or not far(x,y,ex_d,ek): continue
                q=abs(x-near[0])+abs(y-near[1])*1.3 if near else r.rand()*100-(b-a)*.2
                if best is None or q<best[0]: best=(q,x,y)
        if best is None: 
            if w>2: return put(t,near,2,4,3,ent,2,**k)
            c=[(a,b,y) for a,b,y in spots(s,np.full_like(s.g,2),4,5) if far((a+b)//2,y,4) and far((a+b)//2,y,4,ek)]
            for a,b,y in sorted(c,key=lambda q:abs((q[0]+q[1])/2-(near[0] if near else s.W/2))+abs(q[2]-(near[1] if near else s.H/2))):
                if s.link(((a+b)//2-1,y),s.ab): used.append(((a+b)//2,y)); en=dict(t=t,x=int((a+b)//2),y=int(y),**k); s.ents.append(en); return en
            print('자리없음',s.id,t); return None
        _,x,y=best; used.append((x,y)); en=dict(t=t,x=int(x),y=int(y),**k); s.ents.append(en); return en
    cx,cy=s.W//2,s.H//2
    if s.id in MARK:
        k,x,y=MARK[s.id]; x,y=(s.ox+62,s.oy+57) if s.id=='V01' else (x,y); put('save' if k=='save' else 'station',(x-s.ox,y-s.oy),6 if k=='save' else 12)
    if s.id=='M03': e=[e for e in s.ex if e['to']=='M01'][0]; put('save',(e['in'][0],e['in'][1]),6)      # 마지막 싸움 바로 앞
    if s.id in ABIL:
        m=RAW['marks'][ABIL[s.id]][0]; put('ability',(m[1]-s.ox,m[2]-s.oy),6,k=ABIL[s.id])
    if s.id=='V01': put('home',(74,57),6); put('ritetable',(84,57),6)
    if s.id=='V12': put('wellprop',(cx,s.H),6)
    if s.id=='O01':
        s.ents+= [dict(t='puzzle',x=int(s.c),y=int(s.dome_floor-24 if False else top(s,int(s.c)))),dict(t='engine',x=s.engine[0],y=s.engine[1]),dict(t='obsroom',x=int(s.obs[0]+30),y=int(s.obs[1]-1)),dict(t='door',id='obs',x=int(s.obs[0]),y=int(s.obs[1]-1),w=2,h=6)]
        used+= [(s.c,s.dome_floor-24)]
    for n in NPC.get(s.id,[]):
        e=[e for e in s.ex if e['gate']=='fallplug' or (s.id=='L09' and e['dir']=='U') or (s.id=='O02' and e['to']=='O01') or (s.id=='V15' and e['to']=='V16') or (s.id=='W16' and e['to']=='W15') or (s.id=='R03' and e['to']=='R01')]; e=e[0]
        put('npc',(e['in'][0]+(10 if e['dir']!='R' else -10),e['in'][1]+(200 if s.id=='L09' else 0)),4,k=n)
    if s.id in SHOP: put('shop',None,12,9)
    if s.id=='A12': a,b=s.ar; s.ents.append(dict(t='cage',x=a+5,y=s.floor-1))
    if hasattr(s,'ar') and hasattr(s,'floor'): s.ents.append(dict(t='boss',k=dict(L23='lamplighter',F23='foreman',W15='ferryman',A12='mother',M01='moon')[s.id],x=(s.ar[0]+s.ar[1])//2,y=int(s.floor-1),a=s.ar[0],b=s.ar[1]))
    if s.id in MIDS:
        k,a,b,y=MIDS[s.id]; s.ents.append(dict(t='boss',k=k,x=(a+b)//2,y=y,a=a,b=b)); used+=[(x,y) for x in range(a,b,4)]
    if s.id=='R01': s.ents.append(dict(t='chase',x=s.W-20,y=s.floor-1,f=int(s.floor)))
    if s.id=='A07': 
        e=[e for e in s.ex if e['to']=='F20'][0]; xs=np.where((k15(s)==DOOR).any(0))[0]; ys=np.where((k15(s)==DOOR).any(1))[0]
        s.ents.append(dict(t='door',id='inside',x=int(xs[0]),y=int(ys[-1]),w=int(xs[-1]-xs[0]+1),h=int(ys[-1]-ys[0]+1))); s.ents.append(dict(t='lever',id='inside',x=int(xs[0]-4),y=int(ys[-1])))
    if s.id=='V16': ys,xs=np.where(k15(s)==DOOR); s.ents.append(dict(t='fallfloor',x=int(xs.min()),y=int(ys.min()),w=int(xs.max()-xs.min()+1),h=int(ys.max()-ys.min()+1)))
    if s.id=='F24': e=[e for e in s.ex if e['to']=='F29'][0]; s.ents.append(dict(t='steamgate',x=e['hx']-3,y=e['cy'],w=6))
    if s.id in NOTE: put('note',None,3,k=NOTE[s.id],ex_d=14)
    # 비밀 방
    if s.id in SECRET:
        gate,item=SECRET[s.id]; ty=BREAK if gate=='arm' else ILLU; c=holes(s,o,lambda x,y:far(x,y,5,ek),r)
        if c:
            _,sd,x,y,LN=min(c); xs=sorted((x+3*sd,x+LN*sd)); s.g[y-4:y+1,xs[0]:xs[1]+1]=AIR; ds=sorted((x,x+2*sd)); s.g[y-3:y+1,ds[0]:ds[1]+1]=ty; s.M[y-4:y+1,min(xs[0],ds[0]):max(xs[1],ds[1])+1]=True
            s.ents.append(dict(t='secret',k=item,x=int(x+(LN-3)*sd),y=int(y),gate=gate)); used.append((x+8*sd,y))
        else: print('비밀 방 자리없음',s.id)
    g=k15(s); wat=(s.g&WATER)>0
    if s.reg=='water' and wat.any() and s.id not in('W15',):
        ys,xs=np.where(wat&(np.roll(g,-1,0)==SOLID)&(np.roll(wat,2,0))&~s.lock); 
        if len(xs) and IDX[s.id]%2==0: i=r.randint(len(xs)); s.ents.append(dict(t='secret',k=['coin','hp','coin','atk','coin'][(IDX[s.id]//2)%5],x=int(xs[i]),y=int(ys[i]),gate='water'))
    # 적과 항아리
    if s.id not in QUIET:
        n=int(np.clip(s.R['area']/1500,1,7)); n=max(1,n//2) if s.reg=='village' else n
        for i in range(n):
            k=FOES[s.reg][r.randint(len(FOES[s.reg]))]
            if k=='eel':
                ys,xs=np.where(wat&np.roll(wat,3,0)&np.roll(wat,-3,0)); 
                if len(xs): j=r.randint(len(xs)); s.ents.append(dict(t='foe',k='eel',x=int(xs[j]),y=int(ys[j])))
                continue
            if r2.rand()<.36: k=NEWFOE[s.reg]
            c=[(a,b,y) for a,b,y in spots(s,o,8,6)]; r.shuffle(c)
            for a,b,y in c:
                x=int(r.randint(a+3,b-3)); 
                if far(x,y,12) and far(x,y,14,ek): s.ents.append(dict(t='foe',k=k,x=x,y=int(y-(7 if k in FLY and g[y-10:y,x].max()==0 else 4 if k in FLY else 0)))); used.append((x,y)); break
    if s.id not in BOSSROOM:
        for i in range(int(np.clip(s.R['area']/1100,2,9))):
            c=spots(s,o,3,4)
            if not c: break
            a,b,y=c[r.randint(len(c))]; x=int(r.randint(a+1,max(a+2,b-1)))
            if far(x,y,5) and far(x,y,8,ek): s.ents.append(dict(t='jar',x=x,y=int(y))); used.append((x,y))
    if s.id in MIDS: a,b,y=MIDS[s.id][1:]; s.ents=[e for e in s.ents if e['t']!='foe' or not(a-14<e['x']<b+14 and abs(e['y']-y)<14)]
    # 막다른 공간에는 반드시 볼 것이 있다: 가까이에 아무것도 없으면 동전 항아리
    for x,y in getattr(s,'dead',[]):
        if s.id in MIDS and MIDS[s.id][1]<=x<=MIDS[s.id][2] and abs(y-MIDS[s.id][3])<6: continue
        if all(abs(q['x']-x)+abs(q['y']-y)>22 for q in s.ents if q['t'] not in('foe','jar')): put('secret',(x,y),4,5,4,True,10,k='coin',gate='')
    # 등반 때 달라지는 것: 붉은 뿌리와 다른 적
    if s.id in ASCENT and s.id not in('A12','O01','V01'):
        for a,b,y in spots(s,o,14,6):
            if r.rand()<.4 and len(s.asc)<9:
                w=r.randint(3,6); x=r.randint(a+4,b-w-3)
                if far(x,y,7) and far(x,y,12,ek):
                    sv=s.g[y,x:x+w].copy(); s.g[y,x:x+w]=SPIKE; ok=all(s.hit(s.reach(e,s.ab|C3),t) for e in s.ex for t in s.ex if t is not e and not e['gate'] and not t['gate']); s.g[y,x:x+w]=sv
                    if ok: s.asc.append(dict(t='roots',x=int(x),y=int(y),w=int(w)))
        for i in range(int(np.clip(s.R['area']/2300,1,4))):
            c=spots(s,o,8,6)
            if c: a,b,y=c[r.randint(len(c))]; s.asc.append(dict(t='foe',k=['redone','redbat','split'][r.randint(2) if r2.rand()>.25 else (r.randint(2),2)[1]],x=int((a+b)//2),y=int(y)))
    # 소품
    big=[n for n,v in PROPS.items() if v['big'] and s.reg in v['regs']]; sm={a:[n for n,v in PROPS.items() if not v['big'] and s.reg in v['regs'] and v['anchor']==a] for a in('floor','ceil','wall')}
    sm['floor']+=['crate']; S=spots(s,np.full_like(s.g,2),3,5); nb=0; r.shuffle(S); occ=[]
    def clear(x0,y0,x1,y1): return x0>1 and y0>1 and x1<s.W-1 and (g[y0:y1,x0:x1]!=SOLID).mean()>.93
    def free(x0,x1,y): return all(x1<a or x0>b or abs(y-q)>8 for a,b,q in occ)
    keep=[(e['x'],e['y']) for e in s.ents if e['t'] not in('foe','jar')]
    for a,b,y in S:
        for n in list(r.permutation(big))[:2]:
            w,h=PROPS[n]['w']/24,PROPS[n]['h']/24
            if nb<4 and b-a>=w*.9:
                x=r.uniform(a+w/2-1,b-w/2+1.01)
                if clear(int(x-w/2),int(y+1-h),int(x+w/2),y+1) and free(x-w/2,x+w/2,y) and all(abs(x-p)>w/2+3 or abs(y-q)>8 for p,q in keep if (s.id in SHOP or 1)): s.props.append([n,round(float(x),2),int(y+1),int(r.randint(2)),1]); occ.append((x-w/2,x+w/2,y)); nb+=1
    for a,b,y in S:
        x=a+r.randint(1,7)
        while x<b-1:
            if r.rand()<.62 and sm['floor']:
                n=sm['floor'][r.randint(len(sm['floor']))]; w,h=PROPS[n]['w']/24,PROPS[n]['h']/24
                if x+w/2<b+.6 and x-w/2>a-.6 and clear(int(x-w/2),int(y+1-h),int(x+w/2)+1,y+1) and free(x-w/2,x+w/2,y) and all(abs(x-p)>w/2+1.5 or abs(y-q)>5 for p,q in keep): s.props.append([n,round(float(x),2),int(y+1),int(r.randint(2)),0]); occ.append((x-w/2,x+w/2,y))
            x+=r.randint(14,32)
    for y in range(3,s.H-8):
        ok=(g[y-1]==SOLID)&(g[y:y+7]==AIR).all(0)&s.M[y]; d=np.diff(np.r_[0,ok.astype(int),0])
        for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            x=a+r.randint(1,9)
            while x<b-1 and sm['ceil']:
                n=sm['ceil'][r.randint(len(sm['ceil']))]; w,h=PROPS[n]['w']/24,PROPS[n]['h']/24
                if x-w/2>=a-1 and x+w/2<=b+1 and clear(int(x-w/2),y,int(x+w/2)+1,int(y+h)): s.props.append([n,round(float(x),2),int(y),int(r.randint(2)),2])
                x+=r.randint(28,64)
    if sm['wall']:
        ys,xs=np.where(s.M&(g==AIR))
        for _ in range(s.R['area']//1500):
            i=r.randint(len(xs)); n=sm['wall'][r.randint(len(sm['wall']))]; w,h=PROPS[n]['w']/48,PROPS[n]['h']/48; x,y=xs[i],ys[i]
            if clear(int(x-w-1),int(y-h-1),int(x+w+1),int(y+h+1)) and free(x-w,x+w,y): s.props.append([n,float(x),float(y),0,3])
    s.props=[p for p in s.props if r.rand()<{0:.56,1:.8,2:.5,3:.7}[p[4]]]      # 덜어 낸다: 화면마다 몇 개만
    if s.id in VAULT:
        kind,item=VAULT[s.id]; keep=[(e['x'],e['y']) for e in s.ents]; v=vault(s,o,kind,item,lambda x,y:far(x,y,6,ek) and all(abs(x-a)+abs(y-b)>=5 for a,b in keep if 1),np.random.RandomState(IDX[s.id]))
        if v: s.ents.append(v)
        else: print('굴 자리없음',s.id,kind)
    if s.id in REWARD:      # 문에서 가장 먼 동전 항아리를 바꿔 놓는다
        c=[e for e in s.ents if e['t']=='secret' and e['k']=='coin']
        if c: max(c,key=lambda e:(e['gate']!='',min(abs(e['x']-a)+abs(e['y']-b) for a,b in ek)))['k']=REWARD[s.id]
        else: print('바꿀 것 없음',s.id)
    if s.id in TRIAL:
        kind,item=TRIAL[s.id]; keep=[(e['x'],e['y']) for e in s.ents]; s.more=[]
        v=vault(s,o,kind,item,lambda x,y:far(x,y,6,ek) and all(abs(x-a)+abs(y-b)>=5 for a,b in keep),np.random.RandomState(IDX[s.id]))
        if v: s.ents+=[v]+s.more
        else: print('굴 자리없음',s.id,kind)
    if s.reg in('factory','rail','observatory','altar') and s.id not in QUIET and IDX[s.id]%5<2: s.ents+=lifts(s,o,np.random.RandomState(IDX[s.id]),1)
    s.reachmap=o; return s
C3=CLAW|LEGS|EYE; BOSSROOM={'L23','F23','W15','A12','M01','O01','R01'}
def top(s,x): 
    y=s.dome_floor-1
    while (s.g[y,x]&15)==SOLID or not s.M[y,x]: y-=1
    return int(y)
def sdf(s):
    k=4; so=np.isin(k15(s),(SOLID,SLICK,ILLU)).astype(np.float32); big=cv2.resize(so,None,fx=k,fy=k,interpolation=0)
    sg=dict(water=1.7,moon=1.7).get(s.reg,1.0); big=cv2.GaussianBlur(big,(0,0),sg); b=(big>.5).astype(np.uint8)
    d=cv2.distanceTransform(b,cv2.DIST_L2,5)-cv2.distanceTransform(1-b,cv2.DIST_L2,5); R=np.clip(128+d/k*28,0,255).astype(np.uint8)   # ±4.5칸
    G=np.zeros_like(R); G[cv2.resize((k15(s)==SLICK).astype(np.uint8),None,fx=k,fy=k,interpolation=0)>0]=128; G[cv2.resize((k15(s)==ILLU).astype(np.uint8),None,fx=k,fy=k,interpolation=0)>0]=255
    B=np.zeros(s.g.shape,np.float32); m=s.R['mix']
    if m: x0,y0,x1,y1=m['rect']; X=np.arange(s.W)+s.ox; Y=np.arange(s.H)+s.oy; ax=(X>=x0-(14 if x0<=s.R['box'][0]+2 else 0))&(X<x1+(14 if x1>=s.R['box'][2]-2 else 0)); ay=(Y>=y0-(14 if y0<=s.R['box'][1]+2 else 0))&(Y<y1+(14 if y1>=s.R['box'][3]-2 else 0)); B[np.ix_(ay,ax)]=1; B=cv2.GaussianBlur(B,(0,0),5)
    B=(cv2.resize(B,(R.shape[1],R.shape[0]))*255).astype(np.uint8); return np.dstack([R,G,B])
def one(s):
    from PIL import Image
    fill(s)
    for ab in s.abs_all():
        q=s.stuck(ab)
        if q: print('갇히는 곳',s.id,ab,q[:4])
    Image.fromarray(sdf(s)).save(f'{ROOT}/game/art/sdf/{s.id}.sdf','PNG',optimize=True)
    m=(LAB==IDX[s.id]+1); x0,y0,x1,y1=s.R['box']; c,_=cv2.findContours(np.pad(m[y0:y1,x0:x1],2).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(c,key=cv2.contourArea); c=cv2.approxPolyDP(c,1.6,True)[:,0]+np.array([x0-2,y0-2])
    ex=[dict(to=e['to'],dir=e['dir'],rect=[int(v) for v in e['rect']],spawn=[int(v) for v in e['spawn']],gate=e['gate'] or '') for e in s.ex]
    from build_world import NAMES
    # 집: 지붕이 거의 온전하게 남은 것만 벽과 창을 그린다. 그 안에는 배경 집을 겹쳐 세우지 않는다
    hs=[]
    for e in s.ent:
        if e['t']!='house': continue
        x,y,w,h=e['x'],e['y'],e['w'],e['h']; sl=(s.g[max(0,y-h-w//4-1):y-h+2,x:x+w]&15)==1
        if sl.any(0).mean()>.85: hs.append([int(x),int(y),int(w),int(h)])
    s.props=[p for p in s.props if not(p[0] in('cottage','tenement') and any(x-5<p[1]<x+w+5 and y-h-8<p[2]<y+3 for x,y,w,h in hs))]
    d=dict(house=hs,id=s.id,name=NAMES[s.id],region=s.reg,ab=int(s.ab),ox=int(s.ox),oy=int(s.oy),w=int(s.W),h=int(s.H),g=base64.b64encode(zlib.compress(s.g.tobytes(),9)).decode(),wl=int(getattr(s,'wl',None) or 0),ex=ex,ents=s.ents,asc=s.asc,props=s.props,mix=(s.R['mix'] or {}).get('region',''),poly=[int(v) for v in c.ravel()])
    return d
def export(rs):
    from multiprocessing import Pool
    os.makedirs(f'{ROOT}/game/art/sdf',exist_ok=True)
    with Pool(4) as p: rooms=p.map(one,rs,chunksize=3)
    links=[[e['a'],e['b'],*[int(v) for v in e['pa']],*[int(v) for v in e['pb']],e.get('gate','')] for e in RAW['links']+RAW['gates']]
    json.dump(dict(rooms={r['id']:r for r in rooms},links=links),open(f'{ROOT}/game/data/world.json','w'),ensure_ascii=False,separators=(',',':'),default=int)
    import collections; c=collections.Counter(e['t']+(':'+e['k'] if e['t'] in('ability','boss') else '') for r in rooms for e in r['ents']); print(dict(c)); print('소품',sum(len(r['props']) for r in rooms))
