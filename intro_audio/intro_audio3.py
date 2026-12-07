import numpy as np, sys, wave
from scipy import signal
SR=44100; DUR=10.0; N=int(SR*DUR)
rng=np.random.default_rng(5)
def T(d): return np.arange(int(SR*d))/SR
def noise(d): return rng.normal(0,1,int(SR*d))
def lp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'low'); return signal.lfilter(b,a,x)
def hp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def bp(x,lo,hi,o=2): b,a=signal.butter(o,[lo/(SR/2),min(hi,SR/2-100)/(SR/2)],'band'); return signal.lfilter(b,a,x)
def place(mix,x,at,gain=1.0,pan=0.0):
    i=int(at*SR)
    if i<0: x=x[-i:]; i=0
    if i>=N or len(x)==0: return
    x=x[:N-i]; mix[0,i:i+len(x)]+=x*gain*(1-max(pan,0)); mix[1,i:i+len(x)]+=x*gain*(1+min(pan,0))
def click(f=1800,d=0.05,g=1.0):
    t=T(d); n=bp(noise(d),f*0.6,f*2.2)*np.exp(-t*160); b=np.sin(2*np.pi*f*0.5*t)*np.exp(-t*110)
    return lp((n*0.7+b*0.7)*g,6500)
def tick(tock=False): return click(1500 if tock else 2100,0.06,0.9)
def ratchet(d,r0,r1,g=0.8,f=2200):
    out=np.zeros(int(SR*d)); t=0.0
    while t<d:
        r=r0+(r1-r0)*(t/d); c=click(f*(0.9+0.2*rng.random()),0.045,g*(0.7+0.3*rng.random())); i=int(t*SR); out[i:i+len(c)]+=c[:len(out)-i]; t+=1.0/r
    return out
def steam(d,g=1.0,a=0.03,decay=3.0):
    t=T(d); n=bp(noise(d),2500,10000)*(1+0.3*np.sin(2*np.pi*23*t)); return n*np.minimum(t/a,1)*np.exp(-t*decay)*g
def clang(f=420,d=1.6,g=1.0):
    t=T(d); x=0
    for r,a,dc in [(1,1,2.2),(2.32,0.6,3.1),(3.9,0.4,4.5),(5.7,0.25,6)]: x=x+a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dc)
    return x*g*np.minimum(t/0.002,1)
def boot(): 
    d=0.2; t=T(d); th=np.sin(2*np.pi*(95-45*t/d)*t)*np.exp(-t*38); ping=np.sin(2*np.pi*1700*t)*np.exp(-t*60)*0.25+np.sin(2*np.pi*2650*t)*np.exp(-t*80)*0.12
    return th*0.9+lp(noise(d),1200)*np.exp(-t*50)*0.4+ping
def whirr(d,f0,f1,g=1.0):
    t=T(d); f=f0*(f1/f0)**(t/d); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sign(np.sin(ph))*0.25+np.sin(ph)*0.5+0.2*np.sin(3*ph); x=lp(x+0.15*noise(d),3000)
    return x*np.sin(np.pi*np.clip(t/d,0,1))**0.7*g
def music_box(f,d=1.6,g=1.0):
    t=T(d); x=np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*f*2*t)*np.exp(-t*3)+0.2*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*5)
    return x*np.exp(-t*3.2)*np.minimum(t/0.002,1)*g
def organ(f,d,g=1.0):
    t=T(d); vib=1+0.004*np.sin(2*np.pi*5.2*t); ph=2*np.pi*np.cumsum(f*vib*np.ones_like(t))/SR
    x=sum(a*np.sin(k*ph) for k,a in [(1,1),(2,0.5),(3,0.38),(4,0.18),(6,0.1)])
    x=lp(x,2200)*(0.88+0.12*np.sin(2*np.pi*4.0*t)); b=lp(noise(d),900)*0.04
    e=np.minimum(t/0.7,1)*np.minimum((d-t)/0.9,1); return (x*0.12+b)*e*g
def whoosh_steam(d,g=1.0):
    t=T(d); n=bp(noise(d),500,7000)*np.sin(np.pi*t/d)**1.6; return n*g+steam(d,0.25,0.02,2.0)*0.5
THEME=sys.argv[1] if len(sys.argv)>1 else 'santa'
mix=np.zeros((2,N)); t=T(DUR)
# --- bed: bellows organ in D minor (Dm - Bb - C - A), swelling, plus clockwork tick-tock
chords=[(0.0,[73.4,146.8,174.6,220]),(2.5,[58.3,116.5,174.6,233]),(5.0,[65.4,130.8,196,261.6]),(7.5,[55,110,138.6,220])]
for s,fs in chords:
    for f in fs: place(mix,organ(f,3.0,0.9),s-0.2,1.0,pan=rng.uniform(-0.2,0.2))
sw=(0.45+0.55*np.clip(t/5.5,0,1)**1.4); mix*=sw
tk=0.0; k=0
while tk<6.4:
    a=0.45*(1-np.clip((tk-4.6)/1.8,0,1)); place(mix,tick(k%2==1),tk,a,pan=0.15 if k%2==0 else -0.15); tk+=0.625; k+=1
# soft music box motif (Dm arpeggio) 0.4-5.0
mel=[293.7,349.2,440,587.3,440,349.2,392,466.2]; 
for i,f in enumerate(mel): place(mix,music_box(f,1.4,0.16*(0.6+0.4*np.clip(i/4,0,1))),0.5+i*0.625,1.0,pan=0.3)
# distant steam leaks
for s in (0.8,3.1): place(mix,steam(1.4,0.05,0.2,1.6),s,1.0,pan=-0.5)
# --- walk: iron-shod boots on grating
for s,g in [(0.22,0.8),(0.66,0.75),(1.08,0.6)]: place(mix,boot(),s,g,pan=-0.1)
# --- ledge stop: gear lock + steam puff, then crouch ratchet
place(mix,click(900,0.08,0.9),1.0,0.9); place(mix,steam(0.5,0.22,0.02,5),1.02,1.0)
place(mix,ratchet(0.95,20,9,0.38,1300),1.12,1.0)
place(mix,whirr(0.9,140,620,0.22),1.3,1.0)
# --- portal opens 1.3-2.8: gears spin up + brass resonance
place(mix,whirr(3.4,60,420,0.26),1.3,1.0)
place(mix,ratchet(2.6,6,38,0.24,2000),1.4,1.0,pan=0.25)
place(mix,clang(330,2.2,0.12),1.9,1.0); place(mix,clang(495,2.0,0.08),2.3,1.0)
# --- take-off: steam burst + spring clank
place(mix,whoosh_steam(0.55,0.5),2.17,1.0); place(mix,boot(),2.18,0.9)
place(mix,clang(780,0.5,0.15),2.2,1.0)
# --- clip 2 air
place(mix,whoosh_steam(0.8,0.3),3.0,1.0,pan=0.2)
# --- ink splat + swallow
d=0.5;tt=T(d); sp=lp(noise(d),2500)*np.exp(-tt*14)+np.sin(2*np.pi*(150*np.exp(-tt*9))*tt)*np.exp(-tt*10)
place(mix,sp,3.98,1.0); place(mix,clang(210,1.5,0.35),3.98,1.0)
place(mix,whirr(1.7,900,70,0.45),4.0,1.0); place(mix,ratchet(1.5,30,6,0.4,1900),4.05,1.0)
place(mix,whoosh_steam(1.2,0.35),4.4,1.0)
# --- flash: brass boom + steam geyser
d=2.2;tb=T(d); bm=np.sin(2*np.pi*(46+85*np.exp(-tb*6))*tb)*np.exp(-tb*2.2)+lp(noise(d),700)*np.exp(-tb*3.2)*0.5
place(mix,bm,5.45,1.0); place(mix,clang(150,2.6,0.55),5.45,1.0); place(mix,steam(2.0,0.6,0.02,1.4),5.45,1.0)
# --- whip-pan
place(mix,whoosh_steam(0.5,0.8),5.88,1.0)
# --- title sting (pocket-watch chimes / music box + brass bell), per theme
notes={'santa':[784,988,1175,1568],'scifi':[220,330,440,660],'game':[523,659,784,1047],'medieval':[196,294,392,587],'horror':[185,196,277,370],'egypt':[220,262,330,392],'anime':[392,523,659,784]}[THEME]
for i,f in enumerate(notes): place(mix,music_box(f*2 if f<400 else f,2.4,0.3),6.05+i*0.11,1.0,pan=(i-1.5)*0.2)
place(mix,clang(notes[0]*1.0 if notes[0]>300 else notes[0]*2,2.6,0.2),6.05,1.0)
place(mix,organ(notes[0]/2 if notes[0]>300 else notes[0],3.2,1.3),6.0,1.0)
if THEME=='santa':
    out=np.zeros(int(SR*0.9))
    for k in range(14):
        s=0.05*k+rng.random()*0.03; i=int(s*SR); b=hp(noise(0.12),5000)*np.exp(-T(0.12)*30); out[i:i+len(b)]+=b[:len(out)-i]*(1-k/16)
    place(mix,out*0.4,6.0,1.0)
mix*=np.clip((DUR-t)/0.9,0,1)
ir=noise(1.6)*np.exp(-T(1.6)*3.4); ir[0]=1.0
wet=np.stack([signal.fftconvolve(mix[c],ir*0.06)[:N] for c in range(2)])
mix=mix*0.82+wet*0.6
pk=np.abs(mix).max(); mix=np.tanh(mix/pk*1.3)/np.tanh(1.3)*0.89
with wave.open(f'intro3_{THEME}.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T*32767).astype('<i2').tobytes())
print('ok')
