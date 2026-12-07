import numpy as np, sys, wave
from scipy import signal
SR=44100; DUR=10.0; N=int(SR*DUR)
rng=np.random.default_rng(11)
def T(d): return np.arange(int(SR*d))/SR
def noise(d): return rng.normal(0,1,int(SR*d))
def lp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'low'); return signal.lfilter(b,a,x)
def hp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def bp(x,lo,hi,o=2): b,a=signal.butter(o,[lo/(SR/2),hi/(SR/2)],'band'); return signal.lfilter(b,a,x)
def env(d,a,r,p=2.0):
    t=T(d); e=np.minimum(t/max(a,1e-4),1)*np.exp(-(t/r)**1*p); return e
def place(mix,x,at,gain=1.0,pan=0.0):
    i=int(at*SR); x=x[:max(0,N-i)]
    if len(x)==0: return
    mix[0,i:i+len(x)]+=x*gain*(1-max(pan,0)); mix[1,i:i+len(x)]+=x*gain*(1+min(pan,0))
def step(f=950):
    d=0.14; t=T(d); th=np.sin(2*np.pi*(110-60*t/d)*t)*np.exp(-t*40); n=lp(noise(d),f)*np.exp(-t*55)
    return (th*0.9+n*0.6)
def creak(d=0.7):
    t=T(d); f=260+120*np.sin(2*np.pi*3.1*t)+80*t/d; ph=2*np.pi*np.cumsum(f)/SR
    x=(np.sign(np.sin(ph))*0.5+np.sin(ph)*0.5)*bp(noise(d),400,1200)*0+np.sin(ph)*0.5+0.3*np.sin(2*ph)
    x=bp(x+0.4*noise(d),250,1600)*(0.6+0.4*np.sin(2*np.pi*14*t))
    return x*np.sin(np.pi*t/d)**1.5*0.5
def whoosh(d=0.6,f0=300,f1=3500,gain=1.0):
    n=noise(d); out=np.zeros_like(n); k=12
    seg=len(n)//k
    for i in range(k):
        c=f0*(f1/f0)**(i/(k-1)); out[i*seg:(i+1)*seg]=bp(n,c*0.6,c*1.4)[i*seg:(i+1)*seg]
    t=T(d); return out*np.sin(np.pi*t/d)**2*gain
def hum(d,amp_curve):
    t=T(d); x=0
    for f,a in [(55,1.0),(110,0.8),(165,0.5),(220,0.45)]:
        x=x+a*np.sin(2*np.pi*f*t+0.4*np.sin(2*np.pi*0.3*t))
    x=x*(0.7+0.3*np.sin(2*np.pi*0.9*t))
    sh=0
    for i in range(6):
        f=900+rng.random()*1800; lfo=np.clip(np.sin(2*np.pi*(0.4+rng.random())*t+rng.random()*6),0,1)
        sh=sh+np.sin(2*np.pi*f*t)*lfo*0.08
    return (x*0.25+sh)*amp_curve
def splat():
    d=0.5; t=T(d); n=lp(noise(d),2500)*np.exp(-t*14); th=np.sin(2*np.pi*(150*np.exp(-t*9))*t)*np.exp(-t*10)
    return n*0.9+th*0.9
def suck(d=1.6):
    t=T(d); f=900*np.exp(-t*2.2)+50; ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*0.5+0.25*np.sin(2*ph)
    n=bp(noise(d),200,2500)*np.exp(-t*0.6)
    return (x*0.6+n*0.5)*np.sin(np.pi*np.clip(t/d,0,1))**0.6*np.exp(-t*0.4)
def boom(d=2.2):
    t=T(d); th=np.sin(2*np.pi*(48+80*np.exp(-t*6))*t)*np.exp(-t*2.2); n=lp(noise(d),700)*np.exp(-t*3.2)
    return th*1.0+n*0.5
def bell(f,d=2.2,g=1.0):
    t=T(d); x=0
    for r,a,dc in [(1,1,1.6),(2.76,0.5,2.4),(5.4,0.3,3.5),(8.93,0.15,5)]:
        x=x+a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dc)
    return x*g*np.minimum(t/0.003,1)
def jingle(d=0.9):
    n=hp(noise(d),4500)*0; t=T(d); out=np.zeros(len(t))
    for k in range(14):
        s=0.05*k+rng.random()*0.03; i=int(s*SR); b=hp(noise(0.12),5000)*np.exp(-T(0.12)*30)
        out[i:i+len(b)]+=b[:len(out)-i]*(1-k/16)
    return out*0.5
THEME=sys.argv[1] if len(sys.argv)>1 else 'santa'
mix=np.zeros((2,N))
# bed: dark drone + pad that swells toward the portal and the title
t=T(DUR); swell=0.35+0.45*np.clip(t/5.5,0,1)**1.5
drone=(np.sin(2*np.pi*36.7*t)+0.5*np.sin(2*np.pi*73.4*t)+0.35*np.sin(2*np.pi*55*t))*0.22*swell
pad=0
for f in [146.8,174.6,220,293.7]: pad=pad+np.sin(2*np.pi*f*t+0.8*np.sin(2*np.pi*0.2*t))*0.05
pad=pad*swell*(0.5+0.5*np.sin(2*np.pi*0.12*t+1.0))
mix[0]+=drone+pad; mix[1]+=drone+pad*0.9
# wind / air
air=lp(noise(DUR),600)*0.06*(0.5+0.5*np.sin(2*np.pi*0.17*t)); mix[0]+=air; mix[1]+=air[::-1]*0
mix[1]+=lp(noise(DUR),600)*0.06*(0.5+0.5*np.sin(2*np.pi*0.13*t+2))
# footsteps (walk 0-1.2 s, slowing)
for s,g in [(0.22,0.9),(0.66,0.85),(1.08,0.7)]: place(mix,step(),s,g*0.8,pan=-0.1)
# cloth rustle on the stop
place(mix,bp(noise(0.5),800,3500)*np.sin(np.pi*T(0.5)/0.5)*0.07,1.15,1)
# crouch creak
place(mix,creak(0.8),1.35,0.9)
# portal opening 1.3 -> 5.8
d=4.6; tt=T(d); amp=np.clip(tt/1.5,0,1)**1.4*np.exp(-np.clip(tt-3.2,0,9)*0.8)
place(mix,hum(d,amp),1.3,1.0)
place(mix,whoosh(1.5,200,1800,0.18)*np.linspace(0.2,1,int(SR*1.5)),1.3,1)
# take-off whoosh and short grunt-free push
place(mix,whoosh(0.45,500,3800,0.55),2.2,1.0,pan=0.1)
place(mix,step(700),2.18,0.9)
# clip2 start air swish
place(mix,whoosh(0.7,300,2600,0.35),3.0,1.0,pan=0.2)
# ink splat and swallow
place(mix,splat(),3.98,1.0)
place(mix,suck(1.7),4.0,0.9)
place(mix,whoosh(1.2,2500,200,0.4),4.4,1.0)
# flash + boom
place(mix,boom(2.2),5.45,1.0)
place(mix,whoosh(0.55,200,5000,0.6),5.35,1.0)
# whip pan swoosh
place(mix,whoosh(0.5,600,6500,0.7),5.88,1.0)
# title sting by theme
notes={'santa':[784,988,1175,1568],'scifi':[220,330,440,660],'game':[523,659,784,1047],'medieval':[196,294,392,587],'horror':[185,196,277,370],'egypt':[220,262,330,392]}[THEME]
for i,f in enumerate(notes): place(mix,bell(f,2.6,0.28),6.05+i*0.09,1.0,pan=(i-1.5)*0.15)
if THEME=='santa': place(mix,jingle(),6.0,0.7)
place(mix,hum(3,np.exp(-T(3)*1.2)*0.6),6.0,0.6)
# gentle fade out of the bed in the last second
fo=np.clip((DUR-t)/0.9,0,1); mix*=fo
# reverb
ir=noise(1.1)*np.exp(-T(1.1)*4.5); ir[0]=1.0
wet=np.stack([signal.fftconvolve(mix[c],ir*0.07)[:N] for c in range(2)])
mix=mix*0.82+wet*0.55
pk=np.abs(mix).max(); mix=np.tanh(mix/pk*1.35)/np.tanh(1.35)*0.89
pcm=(mix.T*32767).astype('<i2')
with wave.open(f'intro_{THEME}.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok',pk)
