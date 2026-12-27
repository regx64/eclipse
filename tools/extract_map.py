"""기획서 맵 그림(design/map.png)에서 방 151개의 윤곽·연결·관문을 뽑아 build/world_raw.npz, world_raw.json 으로 저장한다.
그림 1px = 게임 1칸(24px)."""
import cv2, json, os, sys
import numpy as np
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.path.join(ROOT,'build'); os.makedirs(OUT,exist_ok=True)
im=cv2.imread(os.path.join(ROOT,'design/map.png'))[:,:,::-1].astype(int)
hx=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)])
R={'village':('382e15','655326'),'lantern':('3f2711','70451e'),'factory':('2f1810','542b1d'),'rail':('1b2934','304a5c'),
   'water':('122f2b','20544d'),'observatory':('27243f','454070'),'altar':('323236','5a5a60'),'moon':('3c1311',None)}
WANT={'village':16,'lantern':29,'factory':29,'rail':18,'water':22,'observatory':20,'altar':13,'moon':4}
near=lambda h,t=7:np.abs(im-hx(h)).max(2)<=t
K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
fill={k:near(v[0]) for k,v in R.items()}; fill['water']|=near('226b7d'); fill['moon']|=near('2b0e0c')
mix={k:near(v[1]) for k,v in R.items() if v[1]}
F=np.zeros(im.shape[:2],bool)
for m in list(fill.values())+list(mix.values()): F|=m
F=cv2.morphologyEx(F.astype(np.uint8),cv2.MORPH_CLOSE,K(3)).astype(bool)
l,n=nd.label(~F); sz=np.bincount(l.ravel()); idx=range(n+1)
wh=nd.sum((im.min(2)>200)|near('ff6a5e',25),l,idx); dk=nd.sum(im.max(2)<=2,l,idx)
hole=(sz<6000)&((wh>25)|(dk<sz*.3)); hole[0]=False; F|=hole[l]
d=lambda *a:[int(round(v*2720/2041)) for v in a]          # 화면 좌표 -> 원본 좌표
def rect(x0,y0,x1,y1,v):
    x0,y0,x1,y1=d(x0,y0,x1,y1); F[y0:y1,x0:x1]=v
rect(815,965,930,1020,1); rect(1796,985,1840,1058,1); rect(428,1500,500,1555,1); rect(1738,1580,1820,1645,1)
rect(942,784,1010,803,1)                                  # 아이콘·글자에 가린 방
rect(40,30,400,340,0)                                     # 범례
sv=F.copy(); rect(95,742,175,752,0)                       # 고향 마을 1열의 두 방을 나눈다
F[989:999,325:415]=0                                    # 2열의 두 방을 나눈다
cut=sv&~F
op=cv2.morphologyEx(F.astype(np.uint8),cv2.MORPH_OPEN,K(19)).astype(bool)
l,n=nd.label(op); sz=np.bincount(l.ravel())
rooms=[]; lab=np.zeros(F.shape,np.int16)
order=list(R)
tmp=[]
for i in range(1,n+1):
    if sz[i]<900: continue
    m=l==i; reg=max(fill,key=lambda r:(fill[r]&m).sum())
    if (fill[reg]&m).sum()<200: continue
    cy,cx=nd.center_of_mass(m); tmp.append((order.index(reg),round(cy/45),cx,cy,i,reg))
tmp.sort(); cnt={}
P={'village':'V','lantern':'L','factory':'F','rail':'R','water':'W','observatory':'O','altar':'A','moon':'M'}
for _,_,cx,cy,i,reg in tmp:
    cnt[reg]=cnt.get(reg,0)+1; rid=f"{P[reg]}{cnt[reg]:02d}"; lab[l==i]=len(rooms)+1
    m=l==i; ys,xs=np.where(m); mx=None
    for r2,mm in mix.items():
        if r2==reg: continue
        a=mm&m
        if a.sum()>120:
            yy,xx=np.where(a); mx=dict(region=r2,rect=[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1])
    rooms.append(dict(id=rid,region=reg,cx=int(cx),cy=int(cy),box=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1],area=int(m.sum()),mix=mx))
print(cnt,len(rooms)); assert cnt==WANT,(cnt)
# 되찾은 가장자리(뾰족한 지붕 등): 통로가 아닌 나머지 조각을 가장 가까운 방에 붙인다
rest=(F|cut)&(lab==0); rl,rn=nd.label(rest,np.ones((3,3)))
links=[]
for i,sl in enumerate(nd.find_objects(rl),1):
    y0,y1,x0,x1=max(sl[0].start-3,0),sl[0].stop+3,max(sl[1].start-3,0),sl[1].stop+3
    m=rl[y0:y1,x0:x1]==i
    if m.sum()<4: continue
    ring=nd.binary_dilation(m,iterations=2)&~m; t=lab[y0:y1,x0:x1]
    ids,c=np.unique(t[ring],return_counts=True); ids=[int(a) for a,b in zip(ids,c) if a>0 and b>=4]
    if len(ids)>=2:
        pts={}
        for a in ids:
            yy,xx=np.where(ring&(t==a)); pts[a]=(float(xx.mean()+x0),float(yy.mean()+y0))
        for a in range(len(ids)):
            for b in range(a+1,len(ids)): links.append([ids[a],ids[b],pts[ids[a]],pts[ids[b]],int(m.sum())])
    elif len(ids)==1 and m.sum()<3000: lab[y0:y1,x0:x1][m]=ids[0]
rid=lambda k:rooms[k-1]['id']
G=[ # 지역 사이의 길: (한쪽 화면좌표),(다른쪽),방향,관문
 ((599,905),(599,975),'v','fall'),((1405,1095),(1470,1095),'h','claw'),((1277,920),(1277,975),'v','legs'),((500,1175),(550,1175),'h','legs'),
 ((1731,935),(1731,985),'v','legs'),((625,795),(670,795),'h','claw+legs'),((1250,797),(1300,797),'h','back'),((874,850),(874,798),'v','eye'),
 ((260,835),(260,895),'v','arm'),((1029,1225),(1029,1275),'v','arm+eye'),((640,1530),(710,1530),'h','lungs+eye'),((1235,1447),(1300,1447),'h','inside'),
 ((962,415),(962,380),'v','rescued+back')]
gates=[]
def pick(p):
    x,y=d(*p); w=lab[y-22:y+22,x-22:x+22]; u,c=np.unique(w[w>0],return_counts=True); return int(u[np.argmax(c)])
for p,q,o,g in G:
    a,b=pick(p),pick(q); gates.append(dict(a=rid(a),b=rid(b),pa=d(*p),pb=d(*q),o=o,gate=g))
L=[dict(a=rid(a),b=rid(b),pa=[round(v) for v in p],pb=[round(v) for v in q],n=n) for a,b,p,q,n in links]
print(len(L),'links'); 
for g in gates: print(g['a'],g['b'],g['gate'])
marks={}
for name,h in (('save','ffe9a8'),('station','bfe3ff'),('boss','ff6a5e')):
    q,m=nd.label(nd.binary_dilation(near(h,3),iterations=3)); s=nd.sum(near(h,3),q,range(m+1)); marks[name]=[]
    for i in range(1,m+1):
        cy,cx=nd.center_of_mass(q==i)
        if s[i]>60 and not(cx<560 and cy<460):
            w=lab[int(cy)-6:int(cy)+7,int(cx)-6:int(cx)+7]; w=w[w>0]
            if len(w): marks[name].append((rid(int(np.bincount(w).argmax())),int(cx),int(cy)))
    print(name,len(marks[name]),[a[0] for a in marks[name]])
for name,p in dict(claw=(870,985),legs=(1815,1018),eye=(961,503),back=(1897,788),lungs=(462,1520),arm=(1777,1600)).items():
    marks[name]=[(rid(pick(p)),*d(*p))]; print(name,marks[name][0][0])
np.savez_compressed(os.path.join(OUT,'world_raw.npz'),lab=lab)
json.dump(dict(rooms=rooms,links=L,gates=gates,marks=marks,size=[im.shape[1],im.shape[0]]),open(os.path.join(OUT,'world_raw.json'),'w'),ensure_ascii=False)
# 연결 확인
import collections
adj=collections.defaultdict(set)
for e in L: adj[e['a']].add(e['b']); adj[e['b']].add(e['a'])
for reg,p in P.items():
    ids=[r['id'] for r in rooms if r['region']==reg]; seen={ids[0]}; st=[ids[0]]
    while st:
        for y in adj[st.pop()]:
            if y not in seen: seen.add(y); st.append(y)
    print(reg,'미연결:',[i for i in ids if i not in seen])
    print('   ',' '.join(f"{i}({','.join(sorted(adj[i]))})" for i in ids))
vis=np.zeros((*lab.shape,3),np.uint8); rng=np.random.RandomState(3)
for i in range(1,len(rooms)+1): vis[lab==i]=rng.randint(60,220,3)
vis[(lab==0)&F]=(60,60,90)
for e in L: cv2.line(vis,tuple(e['pa']),tuple(e['pb']),(255,255,255),3)
for r in rooms: cv2.putText(vis,r['id'],(r['cx']-24,r['cy']+8),0,.8,(0,0,0),4); cv2.putText(vis,r['id'],(r['cx']-24,r['cy']+8),0,.8,(255,255,255),2)
cv2.imwrite(os.path.join(OUT,'rooms_debug.png'),vis[:,:,::-1])
