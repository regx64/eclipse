"""방 내부를 색으로 찍어 보는 확인용. python view_rooms.py V01,L03 out.png"""
import sys,pickle; from build_world import *
def draw(s,ab=None,k=4):
    col={0:(228,222,208),1:(60,52,50),2:(150,95,40),3:(200,30,30),4:(170,120,200),5:(240,180,40),6:(90,140,220),7:(120,200,240),8:(130,130,140),9:(230,140,90)}
    im=np.zeros((*s.g.shape,3),np.uint8)
    for t,c in col.items(): im[(s.g&15)==t]=c
    w=(s.g&WATER)>0; im[w]=(im[w]*.5+np.array([40,110,160])*.5)
    im[(s.g==1)&~s.M]=(30,26,26)
    es=[e for e in s.ex]; 
    if es:
        o=s.reach(es[0],s.ab if ab is None else ab); im[o&2>0]=(60,170,80); q=(o==1)&((s.g&15)==0); im[q]=(im[q]*.8+np.array([60,170,80])*.2)
    im=cv2.resize(im,None,fx=k,fy=k,interpolation=0)
    for e in s.ex: x,y=e['spawn']; cv2.circle(im,(x*k+k,y*k),k*2,(255,0,255),-1); cv2.putText(im,e['to'],(max(0,min(x*k-10,im.shape[1]-60)),max(20,min(y*k,im.shape[0]-6))),0,.6,(255,0,255),2)
    cv2.putText(im,s.id,(8,22),0,.8,(255,255,255),2); return im
if __name__=='__main__':
    ids=sys.argv[1].split(',')
    if len(sys.argv)>3: R={r.id:r for r in pickle.load(open(f'{ROOT}/build/rooms.pkl','rb'))}; rs=[R[i] for i in ids]
    else: rs=[make(i) for i in ids]
    ims=[draw(s) for s in rs]
    for s in rs: print(s.id,s.ok,s.notes,s.gates); W=2000; rows=[];cur=[];w=0
    for i in ims:
        if w+i.shape[1]>W and cur: rows.append(cur);cur=[];w=0
        cur.append(i); w+=i.shape[1]+8
    rows.append(cur); H=sum(max(i.shape[0] for i in r)+8 for r in rows); c=np.zeros((H,max(sum(i.shape[1]+8 for i in r) for r in rows),3),np.uint8); y=0
    for r in rows:
        x=0
        for i in r: c[y:y+i.shape[0],x:x+i.shape[1]]=i; x+=i.shape[1]+8
        y+=max(i.shape[0] for i in r)+8
    cv2.imwrite(sys.argv[2],c[:,:,::-1])
