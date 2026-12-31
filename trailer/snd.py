import numpy as np,wave,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;A,B,C,D=5.5,15.6,4.9,4.8;T=A+B+C+D;N=int(T*SR);t=np.arange(N)/SR;rg=np.random.default_rng(5);mix=np.zeros((N,2))
def wav(n):
    w=wave.open(f'../mod/Sound/FX/HatMan/hm_{n}.wav');x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.;return x/np.abs(x).max()
def put(x,at,g=1.,pan=0.):
    i=int(at*SR);x=x[max(0,-i):];i=max(i,0);x=x[:max(0,N-i)];mix[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def fl(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
    return x
def env(x,a,b,fi=.02,fo=.05):
    n=len(x);k=np.arange(n)/SR;return x*np.clip(k/fi,0,1)*np.clip((n/SR-k)/fo,0,1)
def boom(f=46,l=2.2,d=1.6):
    k=np.arange(int(l*SR))/SR;p=2*np.pi*np.cumsum(f*(1+2.2*np.exp(-k*22)))/SR;x=np.tanh(2.2*np.sin(p)*np.exp(-k*d))+.35*fl(rg.normal(size=len(k)),None,900)*np.exp(-k*14);return env(x,0,0,.001,.3)
def clink():
    k=np.arange(int(.5*SR))/SR;return sum(np.sin(2*np.pi*f*k)*np.exp(-k*d)*g for f,d,g in((2310,16,1),(3740,22,.6),(5210,30,.4),(6890,40,.25)))+.4*fl(rg.normal(size=len(k)),1500)*np.exp(-k*90)
def gulp():
    k=np.arange(int(.22*SR))/SR;return np.sin(2*np.pi*np.cumsum(170+260*(k/.22)**2)/SR)*np.sin(np.pi*k/.22)**2
def heart():
    x=np.zeros(int(.6*SR));
    for a,g in((0,1),(.2,.7)):
        k=np.arange(int(.25*SR))/SR;y=np.sin(2*np.pi*np.cumsum(48+60*np.exp(-k*40))/SR)*np.exp(-k*18)*g;i=int(a*SR);x[i:i+len(y)]+=y
    return x
def rise(l):
    k=np.arange(int(l*SR))/SR;q=k/l;x=fl(rg.normal(size=len(k)),300,5000)*q**3+.5*np.sin(2*np.pi*np.cumsum(90*2**(q*2.4))/SR)*q**2;return env(x,0,0,.05,.01)
H=wav('haunt_lp');H=np.concatenate([H,H]);ST=wav('step');AR=wav('arrive');CA=wav('catch');W1=wav('whisper01');W2=wav('whisper02')
HU=wav('hum')
def buzz(l):
    k=np.arange(int(l*SR))/SR;x=sum(np.sin(2*np.pi*120*m*k+m)/m for m in range(1,14))+.25*fl(rg.normal(size=len(k)),3000);return env(fl(x,200),0,0,.004,.02)*(.7+.3*np.sign(np.sin(2*np.pi*27*k)))
def clunk():
    k=np.arange(int(.3*SR))/SR;return (np.sin(2*np.pi*190*k)*np.exp(-k*38)+.8*fl(rg.normal(size=len(k)),900,5000)*np.exp(-k*70)+.5*np.sin(2*np.pi*1730*k)*np.exp(-k*30))
# 1 the night desk: tubes buzzing, dark, closer
put(env(H[:int(4.25*SR)],0,0,.3,.004),0,.20);k_=np.arange(int(4.25*SR))/SR;put(sum(np.sin(2*np.pi*120*m*k_)/m for m in(1,2,3,5)),0,.022)
put(env(HU[:int(4.2*SR)],0,0,.3,.05),0.05,.30,.3)
for i,d in enumerate((1.5,2.35,3.05,3.6)):
    put(buzz(.3),d-.42,.05);put(clunk(),d-.13,.40);put(clunk(),d,.30);put(buzz(.14),d,.09);put(ST,d,.45+.12*i,(.5,.35,.2,0)[i]);put(boom(44+4*i,1.2,3.5),d,.28+.10*i)
put(rise(1.1),3.15,.24);put(clunk(),4.25,.6);put(boom(38,1.7,2.4),4.25,.8);put(W1[:int(1.2*SR)],4.35,.5,-.6)
for x in(4.45,5.05):put(heart(),x,.75)
# 2 the flight: wind that follows the camera's speed, a pulse, his loop
import runpy,re
src=open('reel.py').read();m=re.search(r"np\.interp\(_tt,(\[.*?\]),(\[.*?\])\)",src);TT=eval(m[1],{'T2':B});VV=eval(m[2]);tt=np.arange(int(B*SR))/SR;v=np.interp(tt,TT,VV)/340
no=rg.normal(size=(len(tt),2));lo=np.stack([fl(no[:,i],90,420) for i in(0,1)],1);hi=np.stack([fl(no[:,i],700,3200) for i in(0,1)],1);w=(lo*v[:,None]*1.1+hi*(v[:,None]**3)*.5);w*=np.clip(tt/.1,0,1)[:,None]*np.clip((B-tt)/.6,0,1)[:,None];i=int(A*SR);mix[i:i+len(w)]+=w*.24
put(boom(40,3,1.2),A,.95);put(env(np.concatenate([H,H])[:int(B*SR)],0,0,.3,.3),A,.42)
dr=sum(np.sin(2*np.pi*f*tt+j)*g*(1+.3*np.sin(2*np.pi*.13*tt+j)) for j,(f,g) in enumerate(((41.2,1),(61.8,.5),(82.6,.35),(87.4,.22),(123.9,.12))));put(env(dr,0,0,1,.4),A,.13)
x=A+1.2;gap=1.0
while x<A+B-.8:put(heart(),x,.50);x+=gap;gap=max(.62,gap*.965)
put(env(HU[:int(9.5*SR)],0,0,.8,1.5),A+1.0,.34,-.35);put(env(HU[int(9*SR):int(12.6*SR)],0,0,.4,.8),A+11.9,.30,.2)
put(ST,A+4.9,.4,.6);put(W2[:int(2.6*SR)],A+5.0,.42,.7);put(boom(42,1.6,2.4),A+4.75,.4);put(ST,A+9.0,.45,-.6);put(boom(46,1.4,2.6),A+8.95,.4)
G=11.64
put(boom(40,1.8,2),A+10.85,.45);put(buzz(.3),A+G-.42,.08);put(clunk(),A+G-.13,.6);put(clunk(),A+G,.45);put(buzz(.14),A+G,.12);put(ST,A+G,.6)
put(AR,A+B-3.3,.40);put(rise(1.4),A+B-1.5,.08)
# 3 the shout
S=A+B;put(env(H[:int(1.5*SR)],0,0,.05,.01),S,.35);put(W1[:int(1.4*SR)],S+.1,.5,.5);put(rise(1.4),S+.08,.34)
for i,d in enumerate((1.5,2.25,3.0)):
    put(boom((58,50,36)[i],2.6 if i==2 else 1.0,(3,2.6,1.1)[i]),S+d,(.95,1.0,1.15)[i]);put(CA[:int((.74 if i<2 else 1.75)*SR)],S+d,(.5,.6,.95)[i],(-.3,.3,0)[i]);put(fl(rg.normal(size=int(.35*SR)),800)*np.exp(-np.arange(int(.35*SR))/SR*14),S+d,.22)
j=int((S+C-.05)*SR);mix[j:int((S+C)*SR)]*=np.linspace(1,0,int((S+C)*SR)-j)[:,None];mix[int((S+C)*SR):]=0
# 4 the card; its last moment runs into the first
E=S+C;put(env(H[:int(D*SR)],0,0,.5,.25),E+.05,.25);put(boom(40,3,1.4),E+.02,.5);put(W2,E+1.6,.42,-.5)
put(env(HU[:int(4.4*SR)],0,0,.5,.6),E+.3,.42);put(clink(),E+.3,.12,.3)
ir=rg.normal(size=(int(1.4*SR),2))*np.exp(-np.arange(int(1.4*SR))/SR*4.2)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fl(fftconvolve(mix[:,i],ir[:,i])[:N],180,4200) for i in(0,1)],1)
dry=mix+wet*.16;dry=np.tanh(dry*1.15)*.9;dry[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
w=wave.open('snd.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(dry,-1,1)*32767).astype('<i2').tobytes());print(T,np.abs(dry).max())
