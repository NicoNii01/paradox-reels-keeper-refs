import numpy as np, sys, math, os
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/wan')
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/walk')
from PIL import Image, ImageFilter, ImageDraw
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
KJ=tone(spr('keeper_side_jump_cutout.png')); KF=tone(spr('keeper_side_leap_cutout.png'))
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
    openf=ease(1.3,2.8,t)
    p=portal(t,openf)
    if p:
        im,(w,h)=p; base.alpha_composite(im,(int(PC[0]-w/2),int(PC[1]-h/2)))
    # keeper path v4: walk -> stop at ledge -> beat -> crouch -> leap into portal
    sh_=None
    EDGE=880; STAND=19; PEND=28+STAND; X0=EDGE-12.75*PEND; T1=2.8
    def flutter(im,amp,tt,start=0.35):
        a=np.asarray(im); h,w=a.shape[:2]; out=np.zeros_like(a)
        for y in range(h):
            f=max(0,(y/h-start))/(1-start); dx=int(round(amp*f*math.sin(6.5*tt+y/h*3.2)))
            out[y]=np.roll(a[y],dx,axis=0)
        return Image.fromarray(out,'RGBA')
    def tint(im,k):
        if k<=0: return im
        q=np.asarray(im).astype(float)/255; q[...,:3]=np.clip(q[...,:3]*(1-0.35*k)+np.array([0.55,0.25,0.9])*0.35*k*q[...,:3].mean(axis=2,keepdims=True)*1.6,0,1)
        return Image.fromarray((q*255).astype('uint8'),'RGBA')
    def put(img,cx,bottom,alpha=1.0,rot=0,sx=1.0,sy=1.0,anchor=1.0):
        k=img
        if sx!=1.0 or sy!=1.0: k=k.resize((max(2,int(k.width*sx)),max(2,int(k.height*sy))),Image.LANCZOS)
        if rot: k=k.rotate(rot,expand=True,resample=Image.BICUBIC)
        if alpha<1:
            q=np.asarray(k).copy(); q[...,3]=(q[...,3]*alpha).astype('uint8'); k=Image.fromarray(q,'RGBA')
        x=int(cx-k.width/2); y=int(bottom-k.height*anchor)
        if x>-k.width and y>-k.height: base.alpha_composite(k,(x,y))
    def walkspr(pp):
        pw=wtone(ws.grade(wk.sprite_img(pp%wk.P if False else pp))); return pw.resize((int(pw.width*SC3),int(pw.height*SC3)),Image.LANCZOS)
    SC3=430/434.0
    tt=np.linspace(0,T1,600); rate=1-0.6*np.clip((tt-1.5)/(T1-1.5),0,1)**1.3; I=np.cumsum(rate); I=I/I[-1]
    def wp(t): return PEND*float(np.interp(min(t,T1),tt,I))
    CR0,CR1,LA0,LA1=3.5,3.78,3.78,5.2
    if t<CR0:
        p_=wp(t); xa=X0+12.75*p_
        if t<T1: pw=walkspr(p_)
        else: pw=walkspr(STAND)
        br=1+0.006*math.sin(2*math.pi*0.7*t) if t>T1 else 1.0
        lean=-2.5*ease(2.95,3.4,t)
        put(pw,xa,908+2,rot=lean,sy=br)
    elif t<LA0+0.14:
        # crouch anticipation (squash, lean back), then stretch as the leap starts
        u=ease(CR0,CR1,t); sq=1-0.13*u; wd=1+0.06*u
        if t>=CR1: sq=lerp(0.87,1.07,ease(CR1,LA0+0.14,t)); wd=lerp(1.06,0.96,ease(CR1,LA0+0.14,t))
        lean=lerp(-2.5,-6,u) if t<CR1 else lerp(-6,3,ease(CR1,LA0+0.14,t))
        fade=1.0 if t<LA0 else 1-ease(LA0,LA0+0.14,t)
        put(walkspr(STAND),EDGE,908+2,alpha=fade,rot=lean,sx=wd,sy=sq)
    if LA0<=t<=LA1+0.02:
        u=min((t-LA0)/(LA1-LA0),1.0)
        ux=ease(0,1,u)*0.5+u*0.5
        x=lerp(EDGE,PC[0],ux); y=lerp(908,PC[1]-5,u**1.6)-175*math.sin(math.pi*u)*(1-0.25*u)
        sc=lerp(1.0,0.30,ease(0.30,1.0,u)); rot=lerp(-3,12,u)+3*math.sin(u*8)*(1-u)
        anc=1.0-0.5*ease(0.45,1.0,u); tn=ease(0.4,1.0,u)
        fa=ease(0.38,0.58,u); a_in=ease(0,0.1,u) if t<LA0+0.14 else 1.0
        if fa<1: put(tint(flutter(KJ,5,t),tn),x,y,alpha=a_in*(1-fa),rot=rot,sx=sc,sy=sc,anchor=anc)
        if fa>0: put(tint(flutter(KF,6+9*u,t),tn),x,y,alpha=a_in*fa,rot=rot,sx=sc,sy=sc,anchor=anc)
    if t>LA1:
        u2=min((t-LA1)/0.95,1.0); sc2=lerp(0.30,0.20,ease(0,1,u2)); kk=tint(flutter(KF,8*(1-u2),t),1)
        kk=kk.resize((max(2,int(kk.width*sc2)),max(2,int(kk.height*sc2))),Image.LANCZOS); kk=kk.rotate(lerp(6,0,u2)+2*math.sin(t*9)*(1-u2),expand=True,resample=Image.BICUBIC)
        # feet-first sink: body slides down through the portal surface, hidden below the surface line
        cx_=PC[0]+8*math.sin(u2*3); top=PC[1]-5-kk.height*0.5+ kk.height*1.05*ease(0.05,1.0,u2)
        line=PC[1]+10; hh=int(line-top)
        if hh>2:
            kc=kk.crop((0,0,kk.width,min(kk.height,hh)));
            base.alpha_composite(kc,(int(cx_-kk.width/2),int(top)))
    # ripples + glow when he enters the portal
    if p and LA1-0.05<=t<LA1+1.1:
        kr=(t-(LA1-0.05))/1.15
        rg=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(rg)
        for j in range(3):
            q=kr-0.18*j
            if 0<q<1:
                ex=RX*SC*(0.18+0.80*q); ey=RY*SC*(0.18+0.80*q); al_=int(210*(1-q)**1.4)
                dr.ellipse((PC[0]-ex,PC[1]-ey,PC[0]+ex,PC[1]+ey),outline=(235,200,255,al_),width=7)
        rg=rg.filter(ImageFilter.GaussianBlur(3))
        gl=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(gl); gr=RX*SC*0.7*(0.5+kr)
        dg.ellipse((PC[0]-gr,PC[1]-gr*0.58,PC[0]+gr,PC[1]+gr*0.58),fill=(210,150,255,int(120*math.sin(math.pi*min(kr,1)))))
        gl=gl.filter(ImageFilter.GaussianBlur(40))
        base.alpha_composite(gl); base.alpha_composite(rg)
    if p and t>4.95:
        im,(w,h)=p; ph=np.asarray(im).copy(); m=np.clip((np.arange(h)-h*0.52)/(h*0.06),0,1)[:,None]
        ph[...,3]=(ph[...,3]*m).astype('uint8'); base.alpha_composite(Image.fromarray(ph,'RGBA'),(int(PC[0]-w/2),int(PC[1]-h/2)))
    # portal front lip + flash
    if t>5.9:
        f=ease(5.9,6.6,t)*(1-ease(6.6,7.3,t))
        fl=Image.new('RGBA',(W,H),(190,150,255,int(110*f))); base.alpha_composite(fl)
    # camera
    if t<3.5: z=lerp(1.0,1.1,ease(0,3.5,t)); c=(lerp(1024,900,ease(0,3.5,t)),lerp(576,640,ease(2.6,3.5,t)))
    else:
        u=ease(3.5,7.6,t); z=lerp(1.1,1.75,u); c=(lerp(900,PC[0],u),lerp(640,PC[1]-120,u))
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
    if t<3.5: return frame1(t)
    a=sum(np.asarray(frame1(t+d)).astype(float) for d in (-1/90,0,1/90))/3
    return Image.fromarray(a.astype('uint8'))
