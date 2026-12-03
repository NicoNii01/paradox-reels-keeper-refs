import numpy as np, sys, math, os
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/wan')
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/walk')
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage as ndi
B='/home/claude/paradox-reels/brand/style2/'
BG=Image.open(B+'backgrounds/BG1_sky_city_clocktower.jpg').convert('RGBA'); W,H=BG.size

import cv2
LY='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/layers/'
FX='/home/claude/paradox-reels-keeper-refs/effects/'
_fg=Image.open(LY+'BG1_layer4_fg.png'); _nl=Image.open(LY+'BG1_layer2_nearL.png')
FRONT=Image.alpha_composite(_fg,_nl)           # cliff + left building (front plane, RGBA)
FGA=np.asarray(_fg)[...,3].astype(float)/255
_hole=(np.maximum(np.asarray(_fg)[...,3],np.asarray(_nl)[...,3])>5).astype('uint8')*255
_hole=cv2.dilate(_hole,np.ones((15,15),'uint8'))
_rgb=np.asarray(BG.convert('RGB')); _sm=cv2.resize(_rgb,(W//4,H//4)); _hs=cv2.resize(_hole,(W//4,H//4),interpolation=cv2.INTER_NEAREST)
_inp=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(_sm,cv2.COLOR_RGB2BGR),_hs,11,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
_inp=cv2.GaussianBlur(cv2.resize(_inp,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),4)
BACK=Image.fromarray(np.where(_hole[...,None]>0,_inp,_rgb).astype('uint8')).convert('RGBA')
def _fx(n,size=(1280,720)): return Image.open(FX+n).convert('RGBA').resize(size,Image.LANCZOS)
FOGM=_fx('fog_purple_low.png'); FOGF=_fx('fog_warm_low.png'); RAYS=_fx('light_rays_warm_topright.png'); SPK=_fx('sparks_dust.png'); VIG=_fx('vignette_dark.png')
def _scale_alpha(im,k):
    a=np.asarray(im).copy(); a[...,3]=(a[...,3]*k).astype('uint8'); return Image.fromarray(a,'RGBA')
def _roll(im,dx,dy):
    return Image.fromarray(np.roll(np.roll(np.asarray(im),int(dx),axis=1),int(dy),axis=0),'RGBA')
_yy,_xx=np.mgrid[0:H,0:W]
_rad=np.sqrt(((_xx-1250)/760.)**2+((_yy-985)/520.)**2); GLOW=np.clip(1-_rad,0,1)**2.0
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
    CR0,CR1,LA0,LA1=3.5,3.78,3.78,4.48; SUCK1=5.75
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
    SCL=0.74
    X1,Y1=PC[0]-280,PC[1]-150
    if LA0<=t<=LA1:
        u=min((t-LA0)/(LA1-LA0),1.0)
        x=lerp(EDGE,X1,u); y=lerp(910,Y1,u)-85*math.sin(math.pi*u)
        sc=lerp(1.0,SCL,ease(0,1,u)); a_in=ease(0,0.12,u); up=ease(0.35,0.55,u); tn=0.3*u
        if up<1: put(tint(flutter(KJ,4,t),tn),x,y,alpha=a_in*(1-up),rot=lerp(-5,2,u),sx=sc,sy=sc)
        if up>0: put(tint(flutter(KF,6,t),tn),x,y,alpha=up,rot=lerp(-5,2,u),sx=sc,sy=sc)
    if LA1<t<=SUCK1:
        # pulled into the portal like a black hole: spiral inward, stretch toward the centre, shrink, spin
        tau=(t-LA1)/(SUCK1-LA1); tt_=tau**1.35
        r=280*(1-tt_)**1.1; th=math.pi-2*math.pi*2.1*tt_
        lift=150*(1-tt_)**0.8
        cx2=PC[0]+r*math.cos(th); cy2=PC[1]-lift+0.5*r*math.sin(th)
        nx,ny=PC[0]-cx2,PC[1]-cy2; dd=math.hypot(nx,ny)+1e-6
        phi=math.degrees(math.atan2(nx/dd,ny/dd))
        stretch=1+1.9*tau**1.2; sc=SCL*(1-tau)**0.85
        kk=tint(flutter(KF,10*(1-tau),t),0.5+0.5*tau)
        kk=kk.resize((max(2,int(kk.width*sc/math.sqrt(stretch))),max(2,int(kk.height*sc*stretch))),Image.LANCZOS)
        # long axis (feet) points at the centre
        kk=kk.rotate(phi,expand=True,resample=Image.BICUBIC)
        al=1.0-ease(0.8,1.0,tau)
        q=np.asarray(kk).copy(); q[...,3]=(q[...,3]*al).astype('uint8'); kk=Image.fromarray(q,'RGBA')
        base.alpha_composite(kk,(int(cx2-kk.width/2),int(cy2-kk.height/2)))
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
    if t<3.5: z=lerp(1.0,1.1,ease(0,3.5,t)); c=(lerp(1024,900,ease(0,3.5,t)),lerp(576,640,ease(2.6,3.5,t)))
    else:
        u=ease(3.5,6.4,t); z=lerp(1.1,1.9,u)+0.0; c=(lerp(900,PC[0],u)+4*math.sin(t*37)*ease(4.3,5.5,t)*(1-ease(5.6,6.1,t)),lerp(640,PC[1]-90,u)+3*math.sin(t*31)*ease(4.3,5.5,t)*(1-ease(5.6,6.1,t)))
    def win(zz,c0,sh=0.0):
        cw,ch=W/zz,H/zz; cxx=min(max(c0[0]+(W/2-c0[0])*sh,cw/2),W-cw/2); cyy=min(max(c0[1]+(H/2-c0[1])*sh,ch/2),H-ch/2)
        return (int(cxx-cw/2),int(cyy-ch/2),int(cxx+cw/2),int(cyy+ch/2))
    # back plane (city, sky): farther -> moves and zooms less
    back=BACK.crop(win(z**0.86,c,0.10)).convert('RGBA').resize((OW,OH),Image.LANCZOS)
    back=back.filter(ImageFilter.GaussianBlur(1.1))
    hz=Image.new('RGBA',(OW,OH),(205,150,205,26)); back.alpha_composite(hz)
    back.alpha_composite(_scale_alpha(_roll(RAYS,6*math.sin(t*0.5),0),0.55))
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
    out.alpha_composite(_scale_alpha(VIG,0.9))
    a=np.asarray(out.convert('RGB')).astype(float)/255
    a+=np.random.default_rng(int(t*30)).normal(0,0.008,(OH,OW,1))
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in [2.8,3.3,4.2,5.4,6.4]: frame(t).save(f'still_{t}.png')

def frame(t):
    if t<3.5: return frame1(t)
    a=sum(np.asarray(frame1(t+d)).astype(float) for d in (-1/110,-1/220,0,1/220,1/110))/5
    return Image.fromarray(a.astype('uint8'))
