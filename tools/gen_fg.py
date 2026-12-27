"""앞쪽을 스쳐 가는 흐린 검은 그림자와 아이콘. 이미 그린 소품의 외곽을 키워 흐린다."""
import os,numpy as np
from PIL import Image,ImageFilter
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game','art'); os.makedirs(R+'/fg',exist_ok=True)
# 지역: (바닥에서 솟는 것 둘, 천장에서 내려오는 것 하나)
F=dict(village=['fence','haycart','laundry'],lantern=['streetlamp','stall','hanglamp'],factory=['handcart','valve','pipedrop'],rail=['signal','traincar','pipedrop'],water=['kelp','pierpost','stalactite'],observatory=['telescope','bookshelf','chain'],altar=['statue','brokenpillar','chain'],moon=['redroot','redcrystal','redvine'])
for g,L in F.items():
    for i,n in enumerate(L):
        im=Image.open(f'{R}/props/{n}.webp').convert('RGBA'); a=im.getchannel('A').point(lambda v:255 if v>190 else 0); k=(520 if i<2 else 460)/max(a.size); k=min(k,2.6); a=a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS)
        p=60; q=Image.new('L',(a.width+2*p,a.height+2*p)); q.paste(a,(p,p)); 
        # 화면 밖으로 이어지는 쪽은 끊기지 않게 늘린다
        z=np.array(q); 
        if i<2: b=np.nonzero(z.max(1)>90)[0][-1]; z[b:]=z[max(b-6,0)]
        else: b=np.nonzero(z.max(1)>90)[0][0]; z[:b]=z[min(b+6,z.shape[0]-1)]
        q=Image.fromarray(z).filter(ImageFilter.GaussianBlur(9)); o=Image.new('RGBA',q.size,(5,6,11,255)); o.putalpha(q.point(lambda v:int(v*.93))); o=o.resize((o.width//2,o.height//2),Image.LANCZOS); o.save(f'{R}/fg/{g}_{i}.webp',quality=80)
# 아이콘: 가려진 해와 그 앞에 선 사람
S=512; y,x=np.mgrid[0:S,0:S].astype(np.float32); d=np.hypot(x-S/2,y-S*.43); c=np.zeros((S,S,3),np.float32); c[:]=(6,8,16)
g=np.exp(-np.maximum(d-150,0)/46.)*(d>146); c+=g[...,None]*np.array([255,196,130]); c+=(np.exp(-((d-151)/4.)**2))[...,None]*np.array([255,240,215])*.9
m=np.clip((150-d)/2,0,1)[...,None]; c=c*(1-m)+m*np.array([9,10,18]); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).convert('RGBA')
import json; r=json.load(open(R+'/../data/rigs.json'))['father']; at=Image.open(R+'/rigs/father.webp').convert('RGBA'); sc=r['scale']; P={p['n']:p for p in r['parts']}; f=Image.new('RGBA',(700,700))
for n in sorted(['legB','legF','armB','flap','body_0','collar','head_0','armF_h'],key=lambda n:P[n]['z']):
    p=P[n]; b=p['r']; f.alpha_composite(at.crop((b[0],b[1],b[0]+b[2],b[1]+b[3])),(int(350+(p['x']+p['ox'])*sc),int(620+(p['y']+p['oy'])*sc)))
b=f.getbbox(); f=f.crop(b); k=210/f.height; f=f.resize((int(f.width*k),210),Image.LANCZOS); im.alpha_composite(f,((S-f.width)//2,S-60-210))
g=Image.new('RGBA',(S,64),(4,5,9,255)); im.paste(g,(0,S-62)); im.resize((256,256),Image.LANCZOS).save(R+'/icon.png'); im.convert('RGB').save('/tmp/claude-0/s/689968904292/scratchpad/icon.png')
