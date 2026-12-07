import numpy as np, sys, math, os

import os
THEME_NAME=os.environ.get('INTRO_THEME','santa')
BGD='/home/claude/paradox-reels/brand/style2/backgrounds/'
WORLDS={
 'BG1':dict(file='BG1_sky_city_clocktower.jpg',layers=True,EDGE=880,GROUND=910,PC=(1250,985),rays=0.55,fogscale=1.0),
 'BG2':dict(file='BG2_ruined_city_sunset.jpg',layers=False,EDGE=560,GROUND=935,PC=(960,1015),rays=0.5,fogscale=1.0),
 'BG3':dict(file='BG3_neon_control_room.jpg',layers=False,EDGE=760,GROUND=965,PC=(1180,1050),rays=0.0,fogscale=0.6),
 'BG4':dict(file='BG4_orbital_deck.jpg',layers=False,EDGE=760,GROUND=985,PC=(1180,1055),rays=0.0,fogscale=0.6),
}
THEMECFG={
 'santa':   dict(world='BG1',hue=0,   fog=(1,1,1),     grade=(1.00,1.00,1.03),particles='snow'),
 'anime':   dict(world='BG1',hue=-40, fog=(1.1,0.9,1.0),grade=(1.05,0.97,1.02),particles='petals'),
 'medieval':dict(world='BG2',hue=-70, fog=(1.05,0.95,0.85),grade=(1.06,0.98,0.90),particles='embers'),
 'horror':  dict(world='BG2',hue=70,  fog=(0.7,1.0,0.75),grade=(0.86,1.0,0.88),particles='dust'),
 'scifi':   dict(world='BG4',hue=150, fog=(0.8,1.0,1.1),grade=(0.94,1.0,1.08),particles='data'),
 'game':    dict(world='BG3',hue=110, fog=(0.9,1.1,1.0),grade=(0.96,1.04,1.04),particles='pixels'),
}
TC=THEMECFG[THEME_NAME]; CFG=WORLDS[TC['world']]
def hue_rot(arr,deg):
    if deg==0: return arr
    th=math.radians(deg); c,sn=math.cos(th),math.sin(th)
    M=np.array([[0.299,0.587,0.114],[0.596,-0.274,-0.322],[0.211,-0.523,0.312]]); Mi=np.linalg.inv(M)
    R=np.array([[1,0,0],[0,c,-sn],[0,sn,c]]); T_=Mi@R@M
    return np.clip(arr@T_.T,0,1)
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/wan')
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/walk')
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi
B='/home/claude/paradox-reels/brand/style2/'
BG=Image.open(BGD+CFG['file']).convert('RGBA'); W,H=BG.size

import cv2
LY='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/layers/'
FX='/home/claude/paradox-reels-keeper-refs/effects/'
if CFG['layers']:
    _fg=Image.open(LY+'BG1_layer4_fg.png'); _nl=Image.open(LY+'BG1_layer2_nearL.png')
    FRONT=Image.alpha_composite(_fg,_nl)           # cliff + left building (front plane, RGBA)
    FGA=np.asarray(_fg)[...,3].astype(float)/255
    _hole=(np.maximum(np.asarray(_fg)[...,3],np.asarray(_nl)[...,3])>5).astype('uint8')*255
    _hole=cv2.dilate(_hole,np.ones((15,15),'uint8'))
    _rgb=np.asarray(BG.convert('RGB')); _sm=cv2.resize(_rgb,(W//4,H//4)); _hs=cv2.resize(_hole,(W//4,H//4),interpolation=cv2.INTER_NEAREST)
    _inp=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(_sm,cv2.COLOR_RGB2BGR),_hs,11,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
    _inp=cv2.GaussianBlur(cv2.resize(_inp,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),4)
    BACK=Image.fromarray(np.where(_hole[...,None]>0,_inp,_rgb).astype('uint8')).convert('RGBA')
else:
    FRONT=BG.copy(); FGA=np.zeros((H,W)); BACK=BG.copy()
def _fx(n,size=(1280,720)): return Image.open(FX+n).convert('RGBA').resize(size,Image.LANCZOS)
FOGM=_fx('fog_purple_low.png'); FOGF=_fx('fog_warm_low.png'); RAYS=_fx('light_rays_warm_topright.png'); SPK=_fx('sparks_dust.png'); VIG=_fx('vignette_dark.png')
def _tintfx(im,m,k=1.0):
    a=np.asarray(im).astype(float); a[...,:3]=np.clip(a[...,:3]*np.array(m),0,255); a[...,3]*=k; return Image.fromarray(a.astype('uint8'),'RGBA')
FOGM=_tintfx(FOGM,TC['fog'],CFG['fogscale']); FOGF=_tintfx(FOGF,TC['fog'],CFG['fogscale'])
def _scale_alpha(im,k):
    a=np.asarray(im).copy(); a[...,3]=(a[...,3]*k).astype('uint8'); return Image.fromarray(a,'RGBA')
def _roll(im,dx,dy):
    return Image.fromarray(np.roll(np.roll(np.asarray(im),int(dx),axis=1),int(dy),axis=0),'RGBA')
_yy,_xx=np.mgrid[0:H,0:W]
_rad=np.sqrt(((_xx-CFG['PC'][0])/760.)**2+((_yy-CFG['PC'][1])/520.)**2); GLOW=np.clip(1-_rad,0,1)**2.0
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
PC=CFG['PC']; SC=0.60
PL=hue_rot(PL,TC['hue'])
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
    core=np.exp(-(r/0.30)**2)
    arms=0.5+0.5*np.sin(4*(th-t*1.3)+10*r-3*t)
    shade=1-0.55*np.clip((r-0.35)/0.5,0,1)**1.3
    out=out*(0.60+0.40*shade)[...,None]*(0.86+0.28*arms*(r<0.82))[...,None]+core[...,None]*np.array([1.0,0.82,1.0])*0.8
    out=np.clip(out,0,1)
    al=np.clip((1.12-r)/0.16,0,1)*(1 if openf>0.5 else openf*2)
    return Image.fromarray((np.dstack([out,al])*255).astype('uint8'),'RGBA'),(w,h)
def ease(a,b,t): 
    u=np.clip((t-a)/(b-a),0,1); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def wtone(im):
    a=np.asarray(im).astype(float)/255; rgb=a[...,:3]; lum=rgb.mean(axis=2,keepdims=True); rgb=lum+(rgb-lum)*1.55; rgb=np.clip(rgb*np.array([1.0,0.86,0.80]),0,1); a[...,:3]=rgb
    return Image.fromarray((a*255).astype('uint8'),'RGBA')

import glob
HF='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/hf2/'
SH=0.96; FPS=16.0
def _load(k):
    out=[]
    for f in sorted(glob.glob(HF+k+'/k_*.png')):
        im=sprite(f,int(480*SH)); im=tone(im)
        r_,g_,b_,a_=im.split(); rgb=Image.merge('RGB',(r_,g_,b_)).filter(ImageFilter.UnsharpMask(radius=1.6,percent=80,threshold=2)); im=Image.merge('RGBA',(*rgb.split(),a_)); out.append(im)
    return out
C1=_load('key1'); C2=_load('key2')
def _bbox(im):
    a=np.asarray(im)[...,3]>128; ys,xs=np.where(a); return xs.min(),xs.max(),ys.min(),ys.max()
_b0=_bbox(C1[0]); FX0=(_b0[0]+_b0[1])/2; FY0=_b0[3]
_b1=_bbox(C1[-1]); C1END=((_b1[0]+_b1[1])/2,(_b1[2]+_b1[3])/2)
_l=np.asarray(C2[-1]).astype(float); _dk=(_l[...,3]>128)&(_l[...,:3].mean(axis=2)<60); _y,_x=np.where(_dk)
SPL=(float(np.median(_x)),float(np.median(_y)))
_b2=_bbox(C2[0]); C2START=((_b2[0]+_b2[1])/2,(_b2[2]+_b2[3])/2)
EDGE0=CFG['EDGE']; WALKX0=EDGE0-230; LF=34; T2=2.95
# world origin of clip 2 so the ink splat lands on the portal centre
O2=(PC[0]-SPL[0],PC[1]-SPL[1]+20)
P2=(O2[0]+C2START[0],O2[1]+C2START[1])
def _ox1(t):
    f=t*FPS
    wk=EDGE0-230*(1-ease(0,1.15,t))**1.0 if t<1.15 else EDGE0
    wk=WALKX0+230*(1-(1-min(t/1.2,1))**2)
    x=wk-FX0; y=CFG['GROUND']-FY0
    if f>LF:
        w=min((f-LF)/(48-LF),1.0); w=w*w*(3-2*w)
        nat=(x+C1END[0],y+C1END[1])
        x+=(P2[0]-nat[0])*w; y+=(P2[1]-nat[1])*w - 60*math.sin(math.pi*w)
    return x,y
CAM1=(min(max(CFG['EDGE']+20,640),W-640),CFG['GROUND']-270)
def hf_keeper(t):
    res=[]
    f1=t*FPS
    # contact shadow under keeper while on the ground
    kl=ease(1.3,2.8,t)
    if t<2.6:
        fx=WALKX0+230*(1-(1-min(t/1.2,1))**2); sa=0.6*(1-ease(2.2,2.6,t))
        res.append((SHD,fx-160,CFG['GROUND']-38,sa))
    a1=1.0
    if t>=T2: a1=1-ease(T2,T2+0.26,t)
    if t<3.4 and a1>0:
        i=min(int(f1),len(C1)-1); x,y=_ox1(t); res.append((_light(C1[i],kl),x,y,a1))
    f2=(t-T2)*FPS
    if f2>=0:
        i=min(int(f2),len(C2)-1); a2=ease(T2,T2+0.26,t)
        if i>=len(C2)-1: a2=1.0
        res.append((_light(C2[i],kl),O2[0],O2[1],a2))
    return res
_B=np.asarray(BACK).astype(np.float32)
_wm=((_B[...,0]>190)&(_B[...,1]>130)&(_B[...,2]<150)).astype(np.float32)
_wm=cv2.GaussianBlur(_wm,(0,0),3)
_ph=cv2.resize(np.random.default_rng(7).random((H//40+1,W//40+1)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)*6.28
_yy2,_xx2=np.mgrid[0:H,0:W]
def _flick(t):
    f=0.11*np.sin(t*6.0+_ph)+0.05*np.sin(t*13.0+_ph*2.3)
    g=1+_wm*f
    return Image.fromarray(np.clip(_B[...,:3]*g[...,None],0,255).astype(np.uint8),'RGB').convert('RGBA')
SHD=Image.new('RGBA',(320,70),(0,0,0,0)); ImageDraw.Draw(SHD).ellipse((20,15,300,55),fill=(6,0,16,200)); SHD=SHD.filter(ImageFilter.GaussianBlur(9))
def _light(im,k):
    if k<=0: return im
    a=np.asarray(im).astype(float)/255; rgb=a[...,:3]; al=a[...,3]; lum=rgb.mean(axis=2,keepdims=True)
    rgb=rgb*(1-0.18*k)+np.array([0.55,0.30,0.95])*0.20*k*lum*1.6
    fg=al>0.5; sh=ndi.shift(fg.astype(float),(0,-5),order=0); rim=ndi.gaussian_filter((fg&(sh<0.5)).astype(float),2.0)[...,None]
    rgb=np.clip(rgb+rim*np.array([0.75,0.45,1.0])*0.75*k,0,1)
    return Image.fromarray((np.dstack([rgb,al])*255).astype('uint8'),'RGBA')

def particles(t,kind):
    L=Image.new('RGBA',(OW,OH),(0,0,0,0)); d=ImageDraw.Draw(L)
    for i in range(70):
        g=np.random.default_rng(1000+i); x0=g.random()*OW; y0=g.random()*OH; sp=0.5+g.random(); ph=g.random()*6.28; sz=1+2.5*g.random()
        if kind=='snow':
            x=(x0+30*math.sin(t*0.8*sp+ph)+t*18)%OW; y=(y0+t*(55+50*sp))%OH; d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(255,255,255,int(150+80*g.random())))
        elif kind=='petals':
            x=(x0+t*(40+30*sp)+25*math.sin(t*sp+ph))%OW; y=(y0+t*(35+30*sp))%OH; a=t*2*sp+ph; w=3+3*g.random()
            d.ellipse((x-w,y-w*0.5*abs(math.cos(a))-1,x+w,y+w*0.5*abs(math.cos(a))+1),fill=(255,170,205,170))
        elif kind=='embers':
            x=(x0+20*math.sin(t*sp+ph))%OW; y=(y0-t*(40+50*sp))%OH; d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=(255,150+int(80*g.random()),60,int(120+120*math.sin(t*3*sp+ph)**2)))
        elif kind=='dust':
            x=(x0+t*8*sp)%OW; y=(y0+12*math.sin(t*0.5*sp+ph))%OH; d.ellipse((x-sz*1.4,y-sz*1.4,x+sz*1.4,y+sz*1.4),fill=(170,230,170,int(40+40*math.sin(t*sp+ph)**2)))
        elif kind=='data':
            x=x0; y=(y0-t*(60+80*sp))%OH; d.rectangle((x,y,x+2,y+8*sz),fill=(120,230,255,int(70+110*g.random())))
        elif kind=='pixels':
            x=(x0+0)%OW; y=(y0-t*(30+40*sp))%OH; q=int(3+3*g.random()); d.rectangle((x,y,x+q,y+q),fill=(90,255,150,int(80+100*math.sin(t*2*sp+ph)**2)))
    return L.filter(ImageFilter.GaussianBlur(0.6))
def frame1(t):
    base=FRONT.copy()
    _o=ease(1.3,2.8,t); _pulse=0.85+0.15*math.sin(t*5)
    if _o>0.01:
        ys,ye,xs,xe=int(PC[1]-560),min(H,int(PC[1]+300)),int(PC[0]-800),min(W,int(PC[0]+700))
        g=GLOW[ys:ye,xs:xe]; bl=np.zeros((ye-ys,xe-xs,4),'uint8'); bl[...,0]=175; bl[...,1]=95; bl[...,2]=255; bl[...,3]=(g*255*0.60*_o*_pulse).astype('uint8')
        base.alpha_composite(Image.fromarray(bl,'RGBA'),(xs,ys))
        # rising energy beam + tight teal halo + under-shadow for volume
        bx0,bx1=int(PC[0]-300),int(PC[0]+300); by0=int(PC[1]-900); by1=int(PC[1]-40)
        gy,gx=np.mgrid[by0:by1,bx0:bx1]; wv=np.exp(-((gx-PC[0])/(150+60*np.sin(gy*0.01+t*2)))**2)*np.clip((gy-by0)/(by1-by0),0,1)**1.6
        be=np.zeros((by1-by0,bx1-bx0,4),'uint8'); be[...,0]=190; be[...,1]=140; be[...,2]=255; be[...,3]=(wv*255*0.20*_o*_pulse).astype('uint8')
        base.alpha_composite(Image.fromarray(be,'RGBA'),(bx0,by0))
        hl=np.zeros((ye-ys,xe-xs,4),'uint8'); rr2=np.sqrt(((np.arange(xs,xe)[None,:]-PC[0])/430.)**2+((np.arange(ys,ye)[:,None]-PC[1])/250.)**2)
        hl[...,0]=90; hl[...,1]=255; hl[...,2]=230; hl[...,3]=(np.exp(-((rr2-1.0)/0.22)**2)*255*0.30*_o*_pulse).astype("uint8")
        base.alpha_composite(Image.fromarray(hl,'RGBA'),(xs,ys))
        sh2=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh2).ellipse((PC[0]-430,PC[1]-215+34,PC[0]+430,PC[1]+215+34),fill=(8,0,18,int(150*_o))); sh2=sh2.filter(ImageFilter.GaussianBlur(18)); base.alpha_composite(sh2)
        # light spill on the cliff
        sp=np.zeros((H,W,4),'uint8'); sp[...,0]=200; sp[...,1]=130; sp[...,2]=255; sp[...,3]=(GLOW*FGA*255*0.30*_o*_pulse).astype("uint8")
        fgm=np.asarray(FRONT)[...,3]>0; sp[...,3]=np.where(fgm,sp[...,3],0)
        base.alpha_composite(Image.fromarray(sp,'RGBA'))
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
    SUCK1=5.75; LA1=4.48
    HK=hf_keeper(t)
    if HK is not None:
        for (im,x,y,al) in HK:
            if al<=0: continue
            if al<1:
                q=np.asarray(im).copy(); q[...,3]=(q[...,3]*al).astype('uint8'); im=Image.fromarray(q,'RGBA')
            base.alpha_composite(im,(int(x),int(y)))
    # debris and light streaks spiralling into the portal (the pull)
    if p and t>2.8:
        ik=0.25+0.75*ease(3.9,4.6,t); ik*= (1-ease(5.7,6.2,t))
        ov=Image.new('RGBA',(W,H),(0,0,0,0)); dv=ImageDraw.Draw(ov)
        for i in range(90):
            rg_=np.random.default_rng(i); ph=(t*0.5*(0.7+0.6*rg_.random())+rg_.random())%1
            def pp(q): 
                rr=(1-q)**1.7*720; aa=rg_.random()*6.283+q*5.5; return (PC[0]+rr*math.cos(aa),PC[1]+0.5*rr*math.sin(aa)-110*(1-q)*rg_.random())
            pts_=[pp(max(ph-0.055*j/3,0)) for j in range(4)]; al_=int(130*ik*math.sin(math.pi*ph)**0.9)
            dv.line(pts_,fill=(230,190,255,al_) if i%3 else (140,255,235,al_),width=2)
        base.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.8)))
    # ripples + glow when he enters the portal
    if p and SUCK1-0.4<=t<SUCK1+0.8:
        kr=(t-(SUCK1-0.4))/1.2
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
    if p and t>LA1+0.5:
        im,(w,h)=p; ph=np.asarray(im).copy(); m=np.clip((np.arange(h)-h*0.52)/(h*0.06),0,1)[:,None]
        ph[...,3]=(ph[...,3]*m).astype('uint8'); base.alpha_composite(Image.fromarray(ph,'RGBA'),(int(PC[0]-w/2),int(PC[1]-h/2)))
    # portal front lip + flash
    if t>5.45:
        f=ease(5.45,5.95,t)*(1-ease(5.95,6.8,t))
        fl=Image.new('RGBA',(W,H),(225,195,255,int(190*f))); base.alpha_composite(fl)
    # camera
    if t<3.5: z=lerp(1.0,1.1,ease(0,3.5,t)); c=(lerp(W/2,CAM1[0],ease(0,3.5,t)),lerp(H/2,CAM1[1],ease(2.6,3.5,t)))
    else:
        u=ease(3.5,6.4,t); z=lerp(1.1,1.9,u)+0.0; c=(lerp(CAM1[0],PC[0],u)+4*math.sin(t*37)*ease(4.3,5.5,t)*(1-ease(5.6,6.1,t)),lerp(CAM1[1],PC[1]-90,u)+3*math.sin(t*31)*ease(4.3,5.5,t)*(1-ease(5.6,6.1,t)))
    c=(c[0]+6*math.sin(t*0.9),c[1]+4*math.sin(t*0.7+1.0))
    def win(zz,c0,sh=0.0):
        cw,ch=W/zz,H/zz; cxx=min(max(c0[0]+(W/2-c0[0])*sh,cw/2),W-cw/2); cyy=min(max(c0[1]+(H/2-c0[1])*sh,ch/2),H-ch/2)
        return (int(cxx-cw/2),int(cyy-ch/2),int(cxx+cw/2),int(cyy+ch/2))
    # back plane (city, sky): farther -> moves and zooms less
    back=_flick(t).crop(win(z**0.86,c,0.10)).convert('RGBA').resize((OW,OH),Image.LANCZOS)
    back=back.filter(ImageFilter.GaussianBlur(1.1))
    hz=Image.new('RGBA',(OW,OH),(205,150,205,26)); back.alpha_composite(hz)
    back.alpha_composite(_scale_alpha(_roll(RAYS,6*math.sin(t*0.5),0),CFG['rays']))
    out=back
    # mid fog drifts between the city and the cliff
    out.alpha_composite(_scale_alpha(_roll(FOGM,t*14,0),0.75))
    fr=base.crop(win(z,c)).resize((OW,OH),Image.LANCZOS)
    out.alpha_composite(fr)
    # front fog and sparks
    out.alpha_composite(_scale_alpha(_roll(FOGF,-t*28,0),0.35))
    ks=ease(1.3,2.8,t)
    if ks>0:
        out.alpha_composite(_scale_alpha(_roll(SPK,0,-t*22),0.9*ks))
        out.alpha_composite(_scale_alpha(_roll(SPK.transpose(Image.FLIP_LEFT_RIGHT),t*10,-t*48),0.6*ks))
    out.alpha_composite(particles(t,TC['particles']))
    out.alpha_composite(_scale_alpha(VIG,0.9))
    a=np.asarray(out.convert('RGB')).astype(np.float32)/255
    br=np.clip(a-0.62,0,1); a=a+0.45*cv2.GaussianBlur(br,(0,0),14)+0.25*cv2.GaussianBlur(br,(0,0),38)
    lum=a.mean(axis=2,keepdims=True); a=a+(1-lum)**2*np.array([-0.012,0.0,0.035])+lum**2*np.array([0.035,0.006,-0.03])
    a=np.clip(0.5+(a-0.5)*1.06,0,1)*np.array(TC['grade'],dtype=np.float32)
    r_=np.roll(a[...,0],2,axis=1); b_=np.roll(a[...,2],-2,axis=1); ww=np.clip(np.abs(np.linspace(-1,1,OW))[None,:,None]**2,0,1)[...,0]
    a[...,0]=a[...,0]*(1-ww)+r_*ww; a[...,2]=a[...,2]*(1-ww)+b_*ww
    a=a.astype(float)
    a+=np.random.default_rng(int(t*30)).normal(0,0.008,(OH,OW,1))
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in [2.8,3.3,4.2,5.4,6.4]: frame(t).save(f'still_{t}.png')

def frame(t):
    if t<3.5: return frame1(t)
    a=sum(np.asarray(frame1(t+d)).astype(float) for d in (-1/110,-1/220,0,1/220,1/110))/5
    return Image.fromarray(a.astype('uint8'))
