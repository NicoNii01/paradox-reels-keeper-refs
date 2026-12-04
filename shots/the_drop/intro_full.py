import sys, math, numpy as np, cv2
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/title')
import drop12 as drop10, title
BRAND='PARADOX REELS'; SUBJECT='WHAT IF SANTA WAS REAL'; THEME='santa'
BG=Image.open('/home/claude/paradox-reels/brand/style2/backgrounds/BG1_sky_city_clocktower.jpg')
WH0,WH1,TT0=5.95,6.45,6.0
def ease(a,b,t):
    u=min(max((t-a)/(b-a),0),1); return u*u*(3-2*u)
def frame(t):
    if t<WH0: return drop10.frame(t)
    B=title.title_frame(max(0,t-TT0),BRAND,SUBJECT,THEME,BG)
    if t>=WH1: return B
    p=ease(WH0,WH1,t); A=drop10.frame(min(t,6.0))
    k=int(1+120*math.sin(math.pi*p)) if False else int(1+140*np.sin(np.pi*p))
    out=np.zeros((720,1280,3),'uint8'); xa=int(-p*1280); xb=int((1-p)*1280)
    def put(img,x):
        a=cv2.blur(np.asarray(img),(k,1)) if k>1 else np.asarray(img)
        if x<=0: out[:,0:1280+x]=a[:,-x:] if x<0 else a
        else: out[:,x:1280]=a[:,0:1280-x]
    put(A,xa); put(B,xb)
    return Image.fromarray(out)
