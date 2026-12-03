import numpy as np, sys, math, os
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/wan')
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/walk')
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
B='/home/claude/paradox-reels/brand/style2/'
BG=Image.open(B+'backgrounds/BG1_sky_city_clocktower.jpg').convert('RGBA'); W,H=BG.size
OW,OH=1280,720
# --- graded keeper sprite (same grade as place.py) ---
def sprite(path,hpx):
    k=Image.open(path).convert('RGBA'); r=hpx/k.height
    k=k.resize((int(k.width*r),hpx),Image.LANCZOS)
    a=np.asarray(k).astype(float)/255; rgb=a[...,:3]; al=a[...,3]; h,w=al.shape
    lum=rgb.mean(axis=2,keepdims=True); rgb=lum+(rgb-lum)*0.92; rgb=rgb*np.array([0.95,0.90,1.03])
    xx=np.linspace(0,1,w)[None,:,None]; rgb=rgb*(1+(np.array([1.18,1.0,0.80])-1)*np.clip((xx-0.3)/0.7,0,1)*0.8)
    yy=np.linspace(0,1,h)[:,None,None]; rgb=rgb*(1-0.2*np.clip((yy-0.55)/0.45,0,1))
    fg=al>0.5; sh=ndi.shift(fg.astype(float),(0,-6),order=0); rim=ndi.gaussian_filter((fg&(sh<0.5)).astype(float),2.0)[...,None]
    rgb=np.clip(rgb+rim*np.array([1.0,0.62,0.25])*0.85,0,1)
    eye=(rgb[...,0]>0.92)&(rgb[...,1]>0.58)&(rgb[...,2]<0.45)&(al>0.8); eye[int(h*0.25):]=False
    g=ndi.gaussian_filter(eye.astype(float),5)*0.9+ndi.gaussian_filter(eye.astype(float),16)*1.1
    rgb=np.clip(rgb+g[...,None]*np.array([1.0,0.7,0.2])*0.8,0,1)
    return Image.fromarray((np.dstack([rgb,al])*255).astype('uint8'),'RGBA')
P='/home/claude/paradox-reels-keeper-refs/poses_greenscreen/'
F=430/725.0
def spr(n):
    from PIL import Image as I
    h=I.open(P+n).height; return sprite(P+n,int(h*F))
import walkrig_scene as ws
os.chdir('/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/wan'); import wanwalk as wk; os.chdir('/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/drop')
K=sprite(B+'keeper_v3/cutouts/pose_walk.png',430)
def tone(im):
    a=np.asarray(im).astype(float)/255; a[...,:3]=np.clip(a[...,:3]*np.array([0.80,0.68,0.66]),0,1)
    return Image.fromarray((a*255).astype('uint8'),'RGBA')
KJ=tone(spr('keeper_jumping_cutout.png')); KF=tone(spr('keeper_falling_cutout.png'))
# --- portal (HF Z-Image plate, spinning swirl) ---
PL=np.asarray(Image.open('portal_plate.webp').convert('RGB')).astype(float)/255
PH,PW=PL.shape[:2]; CX,CY,RX,RY=775,478,475,275
PC=(1250,985); SC=0.60
_cache={}
def portal(t,openf):
    if openf<=0.01: return None
    sc=SC*(0.08+0.92*openf)
    w,h=int(RX*2.5*sc),int(RY*2.5*sc)
    yy,xx=np.mgrid[0:h,0:w]
    # destination -> source ellipse coords
    u=(xx-w/2)/(RX*sc); v=(yy-h/2)/(RY*sc); r=np.sqrt(u*u+v*v); th=np.arctan2(v,u)
    inner=1-np.clip((r-0.74)/0.12,0,1)
    ang=t*2.2*(1.15-np.clip(r,0,1.15))*inner
    th2=th-ang
    su=r*np.cos(th2); sv=r*np.sin(th2)
    sx=CX+su*RX; sy=CY+sv*RY
    out=np.zeros((h,w,3))
    for c in range(3): out[...,c]=ndi.map_coordinates(PL[...,c],[sy,sx],order=1,mode='nearest')
    al=np.clip((1.12-r)/0.16,0,1)*(1 if openf>0.5 else openf*2)
    return Image.fromarray((np.dstack([out,al])*255).astype('uint8'),'RGBA'),(w,h)
def ease(a,b,t): 
    u=np.clip((t-a)/(b-a),0,1); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def wtone(im):
    a=np.asarray(im).astype(float)/255; rgb=a[...,:3]; lum=rgb.mean(axis=2,keepdims=True); rgb=lum+(rgb-lum)*1.55; rgb=np.clip(rgb*np.array([1.0,0.86,0.80]),0,1); a[...,:3]=rgb
    return Image.fromarray((a*255).astype('uint8'),'RGBA')
def frame1(t):
    base=BG.copy()
    # portal opens 2.2-3.4s, stays, flashes at ~7.0
    openf=ease(2.2,3.4,t)
    p=portal(t,openf)
    if p:
        im,(w,h)=p; base.alpha_composite(im,(int(PC[0]-w/2),int(PC[1]-h/2)))
    # keeper path (v3: Wan walk, blended takeoff, flutter, smooth arc)
    WE=2.55; SC3=430/434.0; SP=204.0
    def flutter(im,amp,tt,start=0.35):
        a=np.asarray(im); h,w=a.shape[:2]; out=np.zeros_like(a)
        for y in range(h):
            f=max(0,(y/h-start))/(1-start); dx=int(round(amp*f*math.sin(6.5*tt+y/h*3.2)))
            out[y]=np.roll(a[y],dx,axis=0)
        return Image.fromarray(out,'RGBA')
    def put(img,cx,bottom,alpha=1.0,rot=0,sc=1.0,anchor=1.0):
        k=img
        if sc!=1.0: k=k.resize((max(2,int(k.width*sc)),max(2,int(k.height*sc))),Image.LANCZOS)
        if rot: k=k.rotate(rot,expand=True,resample=Image.BICUBIC)
        if alpha<1:
            q=np.asarray(k).copy(); q[...,3]=(q[...,3]*alpha).astype('uint8'); k=Image.fromarray(q,'RGBA')
        x=int(cx-k.width/2); y=int(bottom-k.height*anchor)
        if x>-k.width and y>-k.height: base.alpha_composite(k,(x,y))
    if t<WE+0.18:
        xa=330+SP*min(t,WE); pw=wk.sprite_img((t*16.0)%wk.P); pw=ws.grade(pw); pw=wtone(pw); pw=pw.resize((int(pw.width*SC3),int(pw.height*SC3)),Image.LANCZOS)
        al=1.0 if t<WE else 1-ease(WE,WE+0.18,t)
        put(pw,xa,908+2,alpha=al)
    # takeoff/jump 2.45-3.5: smooth arc, fades in over the walk
    if WE-0.1<=t<3.5:
        u=(t-(WE-0.1))/(3.5-(WE-0.1)); xj=330+SP*WE+ 38*ease(0,1,u)
        yj=908-95*math.sin(math.pi*min(u,1.0))**0.9
        stretch=1+0.05*math.sin(math.pi*min(u*1.6,1))
        a_in=ease(WE-0.1,WE+0.2,t)
        kj=flutter(KJ,5,t)
        put(kj,xj,yj,alpha=a_in*(1-ease(3.25,3.5,t)),rot=-3*math.sin(math.pi*u),sc=1.0)
        if t>3.25: put(flutter(KF,8,t),xj,yj,alpha=ease(3.25,3.5,t),rot=-3,sc=1.0)
        xe,ye=xj,yj
    if t>=3.5:
        u=np.clip((t-3.5)/(7.2-3.5),0,1); e=u*u*(0.6+0.4*u)
        x0_=330+SP*WE+38; y0_=908-95*math.sin(math.pi)**0.9
        pos=(lerp(x0_,PC[0],e), lerp(848,PC[1]-20,e)+ -140*math.sin(u*math.pi)*(1-u)); sc=lerp(1.0,0.22,e**0.8)
        rot=lerp(-3,10,u)+7*math.sin(u*9)*(1-u); vis=1.0 if u<0.9 else max(0,1-(u-0.9)*10)
        put(flutter(KF,8+10*u,t),pos[0],pos[1],alpha=vis,rot=rot,sc=sc,anchor=0.5)
    if p and t>5.6:
        im,(w,h)=p; ph=np.asarray(im).copy(); m=np.clip((np.arange(h)-h*0.52)/(h*0.06),0,1)[:,None]
        ph[...,3]=(ph[...,3]*m).astype('uint8'); base.alpha_composite(Image.fromarray(ph,'RGBA'),(int(PC[0]-w/2),int(PC[1]-h/2)))
    # portal front lip + flash
    if t>6.5:
        f=ease(6.5,7.2,t)*(1-ease(7.2,7.9,t))
        fl=Image.new('RGBA',(W,H),(190,150,255,int(110*f))); base.alpha_composite(fl)
    # camera
    if t<3.0: z=lerp(1.0,1.08,ease(0,3,t)); c=(lerp(1024,820,ease(0,3,t)),576)
    else:
        u=ease(3.0,7.6,t); z=lerp(1.08,1.7,u); c=(lerp(820,PC[0],u),lerp(576,PC[1]-120,u))
    cw,ch=W/z,H/z; cx=min(max(c[0],cw/2),W-cw/2); cy=min(max(c[1],ch/2),H-ch/2)
    crop=base.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).convert('RGB').resize((OW,OH),Image.LANCZOS)
    a=np.asarray(crop).astype(float)/255
    yy,xx=np.mgrid[0:OH,0:OW]; v=1-0.35*(((xx/OW-0.5)**2+(yy/OH-0.5)**2)*2.2); a=a*v[...,None]
    a+=np.random.default_rng(int(t*30)).normal(0,0.008,(OH,OW,1))
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in [2.8,3.3,4.2,5.4,6.4]: frame(t).save(f'still_{t}.png')

def frame(t):
    if t<3.0: return frame1(t)
    a=sum(np.asarray(frame1(t+d)).astype(float) for d in (-1/90,0,1/90))/3
    return Image.fromarray(a.astype('uint8'))
