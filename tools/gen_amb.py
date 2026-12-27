"""지역마다 깔리는 배경 소리(18초 고리), 바닥에 따라 다른 발소리, 음악 크기 맞춤표 -> game/audio, game/data/gain.json
모두 합성이다. 외부 음원을 쓰지 않는다."""
import os,re,json,subprocess,tempfile,numpy as np
from multiprocessing.pool import ThreadPool
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
R=32000; A=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'game'); L=18; F=3
def mk(seed):
    r=np.random.RandomState(seed); n=R*(L+F); t=np.arange(n)/R
    def nz(): return r.randn(n)
    def f(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),x)
    def slow(k,lo=.3): return lo+(1-lo)*np.interp(t,np.linspace(0,L+F,k),r.rand(k))          # 느리게 출렁이는 세기
    def put(x,s,v=1.): o=np.zeros(n); i=int(s*R); m=min(len(x),n-i); o[i:i+m]=x[:m]*v; return o
    def ping(fr,k,d=1.5): u=np.arange(int(d*R))/R; return np.sin(2*np.pi*fr*u)*np.exp(-u*k)*np.minimum(1,u/.004)
    def echo(x,d=.33,g=.45,k=4): return sum(np.concatenate([np.zeros(int(d*R*i)),x])[:n]*g**i for i in range(k))
    return r,t,nz,f,slow,put,ping,echo
def wind(q,lo,hi,k=9): r,t,nz,f,slow,put,ping,echo=q; return f(nz(),lo,hi)*slow(k)**1.6
def village(q):
    r,t,nz,f,slow,put,ping,echo=q; x=wind(q,120,620)*1.0
    for s in np.arange(.7,20,2.6): 
        for j in range(4): u=np.arange(int(.045*R))/R; x+=put(np.sin(2*np.pi*4100*u)*np.sin(np.pi*u/.045),s+r.rand()*.05+j*.075,.05)
    return x
def lantern(q):
    r,t,nz,f,slow,put,ping,echo=q; x=wind(q,90,380)*.8+f(nz(),500,1500)*.05
    for s in r.rand(70)*20: x+=put(f(nz(),900,5000)[:int(.012*R)]*np.linspace(1,0,int(.012*R)),s,.10*r.rand())
    return x+np.sin(2*np.pi*55*t)*.05*slow(6)
def factory(q):
    r,t,nz,f,slow,put,ping,echo=q; x=f(nz(),50,240)*.8*(.6+.4*np.maximum(0,np.sin(2*np.pi*t/1.5))**3)
    for i in range(14): x+=put(f(nz(),180,900)[:int(.2*R)]*np.exp(-np.arange(int(.2*R))/R*22),i*1.5+.1,.55)+put(ping(310,16,.4),i*1.5+.85,.05)
    for s in(4.2,12.9): u=np.arange(int(1.8*R))/R; x+=put(f(nz(),1800,8000)[:len(u)]*np.minimum(1,u/.2)*np.exp(-u*2),s,.16)
    return x
def rail(q):
    r,t,nz,f,slow,put,ping,echo=q; x=wind(q,150,900,14)*1.2+wind(q,900,1600,14)*.15
    for s in(3.3,9.8,15.1): u=np.arange(int(1.4*R))/R; x+=put(np.sin(2*np.pi*(170+18*np.sin(u*9))*u)*np.sin(np.pi*u/1.4)**2,s,.05)
    return x
def water(q):
    r,t,nz,f,slow,put,ping,echo=q; x=f(nz(),60,300)*.8*slow(12); d=np.zeros(len(t))
    for s in r.rand(16)*20: u=np.arange(int(.12*R))/R; fr=700+900*r.rand(); d+=put(np.sin(2*np.pi*(fr*u+fr*2.2*u*u))*np.exp(-u*34),s,.10+.12*r.rand())
    return x+echo(d)
def observatory(q):
    r,t,nz,f,slow,put,ping,echo=q; x=wind(q,300,1000,8)*.7
    for i in range(21): x+=put(ping(1900 if i%2 else 1500,90,.1),i*1.0+.05,.05)
    return x+(np.sin(2*np.pi*220*t)+np.sin(2*np.pi*220.7*t))*.012*slow(5)
def altar(q):
    r,t,nz,f,slow,put,ping,echo=q; x=f(nz(),40,160)*.9*slow(7)+(np.sin(2*np.pi*49*t)+np.sin(2*np.pi*49.6*t)+.5*np.sin(2*np.pi*73.4*t))*.10
    d=sum(put(ping(900+300*r.rand(),18,.4),s,.09) for s in(2.1,7.7,8.3,14.0)); return x+echo(d,.5,.5,5)
def moon(q):
    r,t,nz,f,slow,put,ping,echo=q; return f(nz(),30,140)*1.0*slow(9)+(np.sin(2*np.pi*41*t)+np.sin(2*np.pi*43.4*t))*.12+wind(q,1200,2600,16)*.05
def loop(x): 
    n=R*L; k=R*F; w=np.linspace(0,1,k); o=x[:n].copy(); o[:k]=x[:k]*np.sqrt(w)+x[n:n+k]*np.sqrt(1-w); return o      # 끝과 처음을 겹쳐 이음매를 없앤다
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
def amb(k):
    x=loop(globals()[k](mk(sum(map(ord,k))))); x=x/np.abs(x).max()*.7; w=tempfile.mktemp('.wav'); wavfile.write(w,R,(x*32767).astype(np.int16))
    p=f'{A}/audio/amb/{k}.ogg'; subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-c:a','libvorbis','-q:a','2',p],check=True); os.remove(w); return k,lufs(p)
if __name__=='__main__':
    os.makedirs(A+'/audio/amb',exist_ok=True); mus=sorted(x[:-4] for x in os.listdir(A+'/audio/mus') if x.endswith('.ogg'))
    with ThreadPool(4) as P: a=dict(P.map(amb,['village','lantern','factory','rail','water','observatory','altar','moon'])); m=dict(zip(mus,P.map(lambda k:lufs(f'{A}/audio/mus/{k}.ogg'),mus)))
    # 음악은 -19, 배경 소리는 -33 에 맞춘다 (dB)
    json.dump(dict(mus={k:round(-19-v,1) for k,v in m.items()},amb={k:round(-33-v,1) for k,v in a.items()}),open(A+'/data/gain.json','w'),indent=0)
    r=np.random.RandomState(4); u=np.arange(int(.14*R))/R; n=lambda lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),r.randn(len(u)))
    for k,x in dict(step_m=n(400,2600)*np.exp(-u*60)+.5*np.sin(2*np.pi*540*u)*np.exp(-u*38)+.3*np.sin(2*np.pi*1230*u)*np.exp(-u*55),step_w=n(300,2600)*np.exp(-u*26)*np.minimum(1,u/.012)*(1+.6*np.sin(2*np.pi*38*u)),step_g=n(700,4200)*np.exp(-u*34)*np.minimum(1,u/.008)).items():
        x=x/np.abs(x).max()*.8; x[-200:]*=np.linspace(1,0,200); wavfile.write(f'{A}/audio/sfx/{k}.wav',R,(x*32767).astype(np.int16))
