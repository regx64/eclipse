"""음악 자르기(원본 폴더를 인자로 준다)와 효과음 합성 -> game/audio"""
import sys,os,subprocess,numpy as np
from multiprocessing.pool import ThreadPool
from scipy.signal import butter,lfilter
from scipy.io import wavfile
A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game','audio'); os.makedirs(A+'/mus',exist_ok=True); os.makedirs(A+'/sfx',exist_ok=True)
# 파일: (시작 초, 길이 초, 어디에 쓰는지, 작곡가, 곡)
M=dict(title=('brahms1_2',0,200,'첫 화면','Johannes Brahms (1833–1897)','Symphony No. 1, Op. 68 – II. Andante sostenuto'),
village=('steppes',0,300,'고향 마을','Alexander Borodin (1833–1887)','In the Steppes of Central Asia'),
lantern=('brahms3_3',0,200,'등불 거리','Johannes Brahms (1833–1897)','Symphony No. 3, Op. 90 – III. Poco allegretto'),
factory=('brahms1_1',0,190,'증기 공장','Johannes Brahms (1833–1897)','Symphony No. 1, Op. 68 – I. Un poco sostenuto – Allegro'),
rail=('scottish1',0,230,'끊긴 철로','Felix Mendelssohn (1809–1847)','Symphony No. 3 "Scottish", Op. 56 – I. Andante con moto'),
water=('hebrides',0,240,'물에 잠긴 구역','Felix Mendelssohn (1809–1847)','The Hebrides (Fingal\'s Cave), Op. 26'),
observatory=('suk',0,240,'천문대','Josef Suk (1874–1935)','Meditation on the Old Czech Chorale "St. Wenceslas", Op. 35a'),
altar=('tchai6_4',0,240,'제단','Pyotr Ilyich Tchaikovsky (1840–1893)','Symphony No. 6 "Pathétique", Op. 74 – IV. Finale: Adagio lamentoso'),
moon=('tchai6_1',0,150,'붉은 달로 가는 길','Pyotr Ilyich Tchaikovsky (1840–1893)','Symphony No. 6 "Pathétique", Op. 74 – I. Adagio – Allegro non troppo'),
b_lamp=('tragic',0,200,'보스: 등불을 켜던 사람','Johannes Brahms (1833–1897)','Tragic Overture, Op. 81'),
b_foreman=('coriolan',0,200,'보스: 공장장','Ludwig van Beethoven (1770–1827)','Coriolan Overture, Op. 62'),
b_ferry=('brahms4_1',590,164,'보스: 뱃사공','Johannes Brahms (1833–1897)','Symphony No. 4, Op. 98 – I. Allegro non troppo'),
b_mother=('eroica2',385,210,'보스: 정연','Ludwig van Beethoven (1770–1827)','Symphony No. 3 "Eroica", Op. 55 – II. Marcia funebre'),
b_moon=('egmont',310,224,'마지막 싸움','Ludwig van Beethoven (1770–1827)','Egmont Overture, Op. 84'),
chase=('king',0,148,'추격전','Edvard Grieg (1843–1907)','Peer Gynt Suite No. 1, Op. 46 – IV. In the Hall of the Mountain King'),
ascent=('brahms1_4',0,240,'올라가는 길','Johannes Brahms (1833–1897)','Symphony No. 1, Op. 68 – IV. Adagio – Allegro non troppo, ma con brio'),
truth=('aase',0,264,'은하를 구한 뒤, 관측실','Edvard Grieg (1843–1907)','Peer Gynt Suite No. 1, Op. 46 – II. The Death of Åse'),
ending=('morning',0,222,'몇 년 뒤','Edvard Grieg (1843–1907)','Peer Gynt Suite No. 1, Op. 46 – I. Morning Mood'))
def cut(k):
    f,s,l,*_=M[k]; subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-t',str(l),'-i',f'{SRC}/{f}.ogg','-af',f'loudnorm=I=-19:LRA=11:TP=-2,afade=t=in:d=1.5,afade=t=out:st={l-5}:d=5','-ar','44100','-ac','2','-c:a','libvorbis','-q:a','1',f'{A}/mus/{k}.ogg'],check=True)
def rights():
    src={k:v for k,v in (l.split(' ',1) for l in open(SRC+'/list.txt').read().strip().split('\n'))}
    o=['# 음악 권리 기록','','모든 녹음은 Musopen이 2012년 모금으로 녹음해 퍼블릭 도메인으로 공개한 것이다. 비영리 조건이 붙은 녹음은 없다.','','- 모음 주소: https://archive.org/details/MusopenCollectionAsFlac','- 이용 조건: Public Domain Mark 1.0 (http://creativecommons.org/publicdomain/mark/1.0/). 위 주소의 항목 정보(licenseurl)에서 확인','- 확인한 날짜: 2026-12-27','- 연주자: 모음 페이지는 곡마다 연주자를 따로 적지 않는다. 같은 녹음을 올린 위키미디어 공용의 일부 파일은 "Musopen Symphony Orchestra"로 적혀 있다. **스팀에 올리기 전에 musopen.org의 곡별 페이지에서 악단 이름을 한 번 더 확인할 것** (이 작업 환경에서는 musopen.org 접속이 막혀 확인하지 못했다).','- 고친 것: 필요한 길이로 자르고 음량을 맞춘 뒤 앞뒤를 서서히 줄였다.','','| 게임 파일 | 쓰는 곳 | 작곡가 | 곡 | 연주 | 쓴 구간 | 원본 |','| --- | --- | --- | --- | --- | --- | --- |']
    for k,(f,s,l,u,c,t) in M.items(): o.append(f'| mus/{k}.ogg | {u} | {c} | {t} | Musopen 녹음 (위 참고) | {s}–{s+l}초 | https://archive.org/download/MusopenCollectionAsFlac/{src[f]} |')
    o+=['','효과음과 배경 소리는 모두 `tools/gen_audio.py`와 `tools/gen_amb.py`로 합성했다. 외부 음원을 쓰지 않았다.']; open(A+'/MUSIC_RIGHTS.md','w').write('\n'.join(o)+'\n')
R=32000; rs=np.random.RandomState(1)
def T(d): return np.arange(int(R*d))/R
def nz(d): return rs.randn(int(R*d))
def bp(x,lo,hi): b,a=butter(2,[lo/(R/2),min(hi/(R/2),.98)],'band'); return lfilter(b,a,x)
def lp(x,f): b,a=butter(2,f/(R/2)); return lfilter(b,a,x)
def ev(d,a,k): t=T(d); return np.minimum(t/a,1)*np.exp(-t*k)
def sn(d,f0,f1=None): t=T(d); f=np.linspace(f0,f1 or f0,len(t)); return np.sin(2*np.pi*np.cumsum(f)/R)
def bell(d,f,ks=((1,1,1),(2.0,.6,1.4),(2.76,.5,2),(5.4,.25,3.5),(.5,.5,.6)),k=1.1): t=T(d); return sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*k*q) for h,a,q in ks)
def add(*xs): n=max(map(len,xs)); o=np.zeros(n); [o.__setitem__(slice(0,len(x)),o[:len(x)]+x) for x in xs]; return o
def at(x,s): return np.concatenate([np.zeros(int(R*s)),x])
def S():
    t=T
    yield 'swing',bp(nz(.2),500,3200)*np.sin(np.pi*np.linspace(0,1,int(R*.2)))**2*.9
    yield 'thrust',bp(nz(.16),900,5200)*ev(.16,.02,20)
    yield 'hit',add(bp(nz(.18),200,2600)*ev(.18,.001,28),sn(.18,170,70)*ev(.18,.001,22)*.9)
    yield 'clank',add(bell(.4,820,k=9)*.35,bp(nz(.08),1500,7000)*ev(.08,.001,50)*.6)
    yield 'hurt',add(sn(.35,150,55)*ev(.35,.002,10),bp(nz(.3),150,900)*ev(.3,.004,12)*.8)
    yield 'jump',bp(nz(.13),250,1300)*ev(.13,.02,24)*.6
    yield 'djump',add(bp(nz(.35),200,1500)*np.sin(np.pi*np.linspace(0,1,int(R*.35)))**2*.8,sn(.3,160,300)*ev(.3,.05,12)*.3)
    yield 'land',add(lp(nz(.14),500)*ev(.14,.002,30)*1.4,sn(.12,95,50)*ev(.12,.002,26))
    yield 'step',bp(nz(.06),250,1500)*ev(.06,.002,70)*.5
    yield 'dash',bp(nz(.28),300,4000)*np.linspace(1,.1,int(R*.28))**2*.9
    yield 'climb',bp(nz(.09),900,4200)*ev(.09,.004,45)*.5
    yield 'coin',add(sn(.25,1450)*ev(.25,.001,18)*.4,at(sn(.3,2180)*ev(.3,.001,14)*.4,.05))
    yield 'jar',add(*[at(bell(.25,f,k=16)*.25,s) for f,s in((1300,0),(1900,.03),(2500,.05),(900,.02))],bp(nz(.2),800,6000)*ev(.2,.001,24)*.7)
    yield 'break',add(lp(nz(.9),700)*ev(.9,.003,5)*2,*[at(bp(nz(.15),300,2400)*ev(.15,.002,25),s) for s in(.05,.16,.27,.42,.6)])
    yield 'save',add(bp(nz(.9),300,2500)*ev(.9,.12,5)*.35,at(bell(1.8,440,k=1.6)*.22,.12),at(bell(1.8,660,k=1.8)*.15,.3))
    yield 'menu',sn(.06,620,500)*ev(.06,.004,40)*.5
    yield 'ok',add(sn(.12,520)*ev(.12,.004,25)*.4,at(sn(.16,780)*ev(.16,.004,20)*.4,.05))
    yield 'type',bp(nz(.03),900,3000)*ev(.03,.001,110)*.35
    yield 'page',bp(nz(.3),1500,8000)*np.abs(np.sin(np.linspace(0,9,int(R*.3))))*ev(.3,.03,7)*.5
    yield 'bell',bell(7,146,k=.55)*.7
    yield 'roar',lp(np.sign(sn(1.3,78,44))*.5+nz(1.3)*.6,620)*ev(1.3,.12,2.4)*1.3*(1+.4*sn(1.3,23))
    yield 'cry',lp(sn(1.6,320,170)*(1+.5*sn(1.6,7))+.4*nz(1.6),1100)*ev(1.6,.2,2.2)
    yield 'steam',bp(nz(1.0),1800,9000)*ev(1.0,.04,3.2)*.7
    yield 'fire',lp(nz(.6),1400)*ev(.6,.05,6)*1.2
    yield 'shot',add(sn(.25,700,180)*ev(.25,.002,14)*.6,bp(nz(.12),700,4000)*ev(.12,.001,30)*.4)
    yield 'splash',bp(nz(.6),350,3600)*ev(.6,.01,8)
    yield 'slam',add(sn(.7,80,30)*ev(.7,.002,6)*1.4,lp(nz(.6),500)*ev(.6,.002,8)*1.6)
    yield 'morph',add(lp(np.sign(sn(2.6,46,70))*.4+nz(2.6)*.35,480)*np.sin(np.pi*np.linspace(0,1,int(R*2.6)))*1.3,*[at(bp(nz(.09),300,1800)*ev(.09,.001,50)*1.3,s) for s in(.5,.9,1.15,1.6,1.75,2.05)])
    yield 'door',add(lp(nz(1.4),420)*np.sin(np.pi*np.linspace(0,1,int(R*1.4)))*1.6,at(sn(.4,90,40)*ev(.4,.002,9)*1.3,1.2))
    yield 'whistle',(sn(1.7,620)+sn(1.7,780)*.8+sn(1.7,930)*.6+.25*bp(nz(1.7),500,3000))*np.minimum(1,np.minimum(t(1.7)/.12,(1.7-t(1.7))/.4))*.3
    yield 'train',(lp(nz(1.2),380)*1.1)*(.45+.55*np.maximum(0,np.sin(2*np.pi*t(1.2)*5/1.2*1))**2)
    yield 'crash',add(lp(nz(2.4),900)*ev(2.4,.002,2)*2,*[at(bell(1.2,f,k=4)*.3,s) for f,s in((210,0),(340,.1),(480,.3),(260,.5))])
    yield 'crack',add(*[at(bp(nz(.14),600,6000)*ev(.14,.001,35),s) for s in(0,.05,.13,.2)],sn(.5,60,35)*ev(.5,.002,8))
    yield 'dial',add(bell(.3,360,k=14)*.35,bp(nz(.1),400,2400)*ev(.1,.002,40)*.6)
    yield 'die',add(sn(1.6,180,40)*ev(1.6,.01,2.6)*.8,lp(nz(1.6),420)*ev(1.6,.05,3))
    # 0.8판부터 더한 것. 앞의 소리가 달라지지 않게 늘 끝에 붙인다
    yield 'focus',add(sn(.95,150,420)*np.minimum(1,t(.95)/.5)*np.minimum(1,(.95-t(.95))/.12)*.35,lp(nz(.95),1500)*np.linspace(.1,1,int(R*.95))**2*.8)
    yield 'bolt',add(lp(nz(.55),2200)*ev(.55,.006,8)*1.4,sn(.4,340,90)*ev(.4,.003,11)*.7,at(bp(nz(.3),900,5000)*ev(.3,.03,12)*.5,.02))
# ---- 적마다 다른 맞는 소리(h_이름)와 쓰러지는 소리(d_이름): 몸을 이루는 것 + 목소리
FOE=dict(neighbor=('cloth',150),roofbird=('feather',620),scare=('straw',0),wick=('glass',240),moth=('glass',430),drunk=('bottle',105),parasol=('paper',300),stoker=('coal',85),gauge=('metal',0),hopper=('spring',130),
 conductor=('cloth',120),runner=('metal',95),sigman=('metal',170),drowned=('water',110),eel=('water',280),bloat=('water',190),watcher=('wet',340),clerk=('paper',210),starrer=('chime',260),mourner=('wax',140),guard=('stone',80),bellman=('bell',0),
 redone=('flesh',100),redbat=('flesh',420),split=('flesh',135),station=('metal',90),astron=('chime',200),warden=('stone',62))
def voice(d,f,bend=.55,rough=.3):
    x=T(d); ph=2*np.pi*np.cumsum(f*(1+(bend-1)*x/d)*(1+.03*np.sin(2*np.pi*7*x)))/R; s=sum(np.sin(ph*h)/h for h in range(1,14)); s=s*(1-rough+rough*np.sin(ph*.5)); return (bp(s,420,980)+.55*bp(s,1100,2300)+.35*lp(s,320))*np.minimum(x/.02,1)*np.exp(-x*3.2/d)
def body(m,d,p,big):
    n=lambda lo,hi,k,a=.001:bp(nz(d),lo,hi)*ev(d,a,k); g=lambda c,sp,lo,hi,k:add(*[at(bp(nz(.05),lo,hi)*ev(.05,.001,k)*rs.uniform(.4,1),rs.uniform(0,sp)) for _ in range(c)]); k=.45 if big else 1
    return dict(cloth=lambda:n(150,1100,24*k)*1.2,feather=lambda:add(n(900,4200,20*k,.01),g(4 if big else 2,d*.6,1500,6000,60)),straw=lambda:g(26 if big else 11,d*.7,1200,7000,90),
     glass=lambda:add(bell(d,1900*p,k=9*k)*.45,g(12 if big else 4,d*.6,3000,11000,70)),bottle=lambda:add(bell(d,900*p,k=16*k)*.5,n(120,700,26*k)),paper=lambda:add(n(1400,8000,26*k,.006),g(6 if big else 2,d*.6,2000,9000,60)),coal=lambda:add(n(90,700,16*k)*1.3,g(9 if big else 3,d*.6,300,2400,70)),
     metal=lambda:add(bell(d,520*p,((1,1,1),(1.48,.8,1.3),(2.37,.6,2),(3.9,.4,3)),k=8*k)*.6,n(800,5000,50)*.7),spring=lambda:add(np.sin(2*np.pi*np.cumsum(260+120*np.sin(2*np.pi*19*T(d))*np.exp(-T(d)*5))/R)*ev(d,.002,7*k)*.6,n(700,3600,50)*.6),
     water=lambda:add(n(260,1500,13*k,.012)*1.1,sn(d,180,520)*ev(d,.01,18*k)*.5),wet=lambda:add(n(300,1700,20*k,.004),sn(d,640,150)*ev(d,.002,20*k)*.5),chime=lambda:add(bell(d,1250*p,k=5*k)*.45,at(bell(max(.05,d-.05),1870*p,k=6*k)*.3,.045)),
     wax=lambda:n(100,520,18*k)*1.5,stone=lambda:add(n(120,1300,22*k)*1.2,g(8 if big else 3,d*.5,500,3000,60),sn(d,120,60)*ev(d,.001,16*k)*.6),bell=lambda:bell(d,330*p,k=3.2*k)*.7,flesh=lambda:add(n(140,900,20*k)*1.1,n(1500,4200,40)*.35,sn(d,150,55)*ev(d,.001,18*k)*.6))[m]()
def F():
    for i,(k,(m,f)) in enumerate(FOE.items()):
        p=.86+.07*(i%5); yield 'h_'+k,add(body(m,.34 if m in('bell','chime','metal') else .24,p,0),sn(.14,170*p,65)*ev(.14,.001,26)*.5)
        yield 'd_'+k,add(body(m,1.2 if m=='bell' else .85,p*.84,1),*([voice(.62 if f>250 else .8,f)*.8] if f else []))
if __name__=='__main__':
    from itertools import chain
    for k,x in chain(S(),F()): x=x/np.abs(x).max()*.8; x[-200:]*=np.linspace(1,0,200); wavfile.write(f'{A}/sfx/{k}.wav',R,(x*32767).astype(np.int16))
    if len(sys.argv)>1: SRC=sys.argv[1]; ThreadPool(4).map(cut,M); rights()
