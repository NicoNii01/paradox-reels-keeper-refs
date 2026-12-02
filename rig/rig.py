import numpy as np, cv2, math
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SRC='/root/.claude/projects/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/tool-results/mcp-Huggingface-blob-1796180674794-rl5p5v.webp'
im=Image.open(SRC).convert('RGB'); Wd,Hd=im.size
a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
gd=g-np.maximum(r,b); al=np.clip(1-(gd-40)/60,0,1)
lab,nn=ndi.label(al>0.5); sizes=ndi.sum(al>0.5,lab,range(1,nn+1)); keep=ndi.binary_dilation(lab==(1+int(np.argmax(sizes))),iterations=3)
al=ndi.gaussian_filter(al,0.6)*keep
g2=np.where(gd>0,np.minimum(g,np.maximum(r,b)+5),g); rgb=np.dstack([r,g2,b])
FULL=np.dstack([rgb,al*255]).astype('float32')       # RGBA, A-frame coords
HIP=np.array([668.,398.])
# polygons (A coords)
FRONT_LEG=[(640,384),(668,380),(690,412),(712,452),(726,480),(732,505),(732,535),(752,575),(762,606),(758,640)]  # down to ankle, boot below split
FRONT_BOOT=[(758,640),(776,632),(800,640),(842,636),(858,660),(854,682),(814,720),(788,738),(744,758),(729,744),(716,688),(708,658),(690,640),(700,626)]
FRONT_LEG_FULL=[(640,384),(668,380),(690,412),(712,452),(726,480),(732,505),(732,535),(752,575),(762,606),(760,640),(700,640),(685,640),(676,610),(678,567),(680,520),(676,470),(655,430)]
BACK_LEG=[(557,597),(570,568),(627,593),(628,600),(613,620),(597,627),(593,640),(540,640),(547,618)]
BACK_BOOT=[(593,640),(583,660),(597,707),(630,710),(635,730),(613,738),(560,737),(520,705),(505,695),(520,667),(537,643),(540,640)]
def mask(poly,grow=0):
    m=Image.new('L',(Wd,Hd),0); ImageDraw.Draw(m).polygon(poly,fill=255)
    m=np.asarray(m)>0
    return ndi.binary_dilation(m,iterations=grow) if grow else m
yy,xx=np.mgrid[0:Hd,0:Wd]
vis=(al>0.02)
fl=(mask(FRONT_LEG_FULL,2)&vis&(yy<=572)) | (vis&(yy>572)&(yy<=622)&(xx>=640))
fb=vis&(yy>614)&(xx>=640)
bl=vis&(yy>572)&(yy<=622)&(xx<640)
bb=vis&(yy>614)&(xx<640)
edgeX=np.interp(yy,[240,285,340,400,445],[598,600,575,545,500])
ba=vis&(yy>=238)&(yy<=450)&(xx<edgeX-1)&(xx>430)
fa=vis&(xx>=748)&(yy>=290)&(yy<=445)
def piece(m):
    p=FULL.copy(); p[...,3]*=m; return p
P={'fl':piece(fl),'fb':piece(fb),'bl':piece(bl),'bb':piece(bb),'ba':piece(ba),'fa':piece(fa)}
body=FULL.copy(); allm=fl|fb|bl|bb|ba|fa
body[...,3]*=(~allm)
# fill the front-thigh hole with dark coat lining
yy,xx=np.mgrid[0:Hd,0:Wd]
LINING=[(560,450),(640,380),(735,380),(727,480),(731,520),(690,578),(670,590),(647,602),(600,583),(560,560)]
hole=(fl&(yy<=572))
holeL=hole&mask(LINING,0)
src8=np.asarray(im).copy(); src8[al<0.3]=(24,13,26)
inp=cv2.inpaint(src8,(hole*255).astype('uint8'),9,cv2.INPAINT_TELEA)
lin=np.zeros((Hd,Wd,3),'float32'); grad=np.clip((yy-380)/220.,0,1)[...,None]
lin[:]=np.array([20,11,24.])*(1-grad)+np.array([34,19,36.])*grad
rng=np.random.default_rng(3); lin+=rng.normal(0,1.5,(Hd,Wd,1))
softh=ndi.gaussian_filter(holeL.astype('float32'),1.2)
body[...,:3]=body[...,:3]*(1-softh[...,None])+lin*softh[...,None]
body[...,3]=np.maximum(body[...,3],softh*255)
# back leg hidden pants tube (hip -> cuff), drawn behind body
tube=Image.new('L',(Wd,Hd),0); d=ImageDraw.Draw(tube)
d.polygon([(642,392),(698,392),(626,598),(566,592)],fill=255)
tube=np.asarray(tube)/255.
tubep=np.zeros((Hd,Wd,4),'float32'); tg=np.clip((yy-392)/210.,0,1)[...,None]; tubep[...,:3]=np.array([40,27,24.])*(1-tg)+np.array([66,44,35.])*tg
edge=ndi.binary_dilation(tube>0.5,iterations=3)&~ndi.binary_erosion(tube>0.5,iterations=1)
tubep[edge,:3]=np.array([16,9,9.]); tubep[...,3]=np.maximum(tube,edge)*255
P['bl']=np.where(P['bl'][...,3:4]>0,P['bl'],tubep)   # visible leg pixels over tube
# compose helper
def warp(p,M):
    pm=p.copy(); pm[...,:3]*=pm[...,3:4]/255.
    out=cv2.warpAffine(pm,M,(Wd,Hd),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    return out
def rotM(center,deg,shift=(0,0)):
    M=cv2.getRotationMatrix2D((float(center[0]),float(center[1])),deg,1.0)  # positive = CCW
    M[:,2]+=np.array(shift); return M
def over(dst,src):
    sa=src[...,3:4]/255.
    dst[...,:3]=src[...,:3]+dst[...,:3]*(1-sa); dst[...,3:4]=src[...,3:4]+dst[...,3:4]*(1-sa)
ANK_F=np.array([740.,630.]); ANK_B=np.array([575.,630.])
def rot_pt(pt,center,deg):
    t=math.radians(-deg)   # cv2 positive = CCW on screen -> screen y down
    d=pt-center; return center+np.array([d[0]*math.cos(t)-d[1]*math.sin(t), d[0]*math.sin(t)+d[1]*math.cos(t)])
def pose(phi,tilt=None):
    if tilt is None: tilt=1.0*math.cos(2*phi)
    A_=22.0; L=300.
    th1=A_*math.cos(phi); th2=-A_*math.cos(phi)    # leg1 = near/front-in-A leg: + = forward (right)
    # screen rotation: forward(right) leg tilt means foot moves right -> clockwise in screen? use cv2 deg negative for clockwise
    lift1=26*max(0,-math.sin(phi)); lift2=26*max(0,math.sin(phi))
    dy=-22*math.sin(phi)**2                      # body rises at passing (relative to contact)
    out=np.zeros((Hd,Wd,4),'float32')
    def leg(pl,pb,th,lift,ank,hipshift):
        deg=-th+(-22.0 if False else 0)            # clockwise for +th
        # reference pose A has leg1 at +22 and leg2 at -22 already -> relative angle = th - th_ref
        return deg
    # relative to pose A: leg1 ref=+22, leg2 ref=-22
    rel1=(th1-22.0); rel2=(th2+22.0)            # cv2 degrees (CCW positive): foot moves left when positive
    boot1=0.6*rel1*0+(-0.55)*(rel1)+0.0
    layers=[]
    for key_l,key_b,rel,lift,ank in (('bl','bb',rel2,lift2,ANK_B),('fl','fb',rel1,lift1,ANK_F)):
        sh=(0,dy-lift)
        Ml=rotM(HIP,rel,sh)
        ank1=rot_pt(ank,HIP,rel)+np.array(sh)
        brel=rel+(-0.6*rel)+(-10*(lift/26.0))     # keep boot flatter; toe-down while lifted
        Mb=rotM(ank,brel,(0,0)); Mb[:,2]+= (ank1-rot_pt(ank,ank,brel)) - (ank-ank)  # place pivot at ank1
        # compute properly: want ank -> ank1 under Mb
        c=np.array([Mb[0,0]*ank[0]+Mb[0,1]*ank[1]+Mb[0,2],Mb[1,0]*ank[0]+Mb[1,1]*ank[1]+Mb[1,2]])
        Mb[:,2]+=ank1-c
        layers.append((key_l,warp(P[key_l],Ml),key_b,warp(P[key_b],Mb)))
    Mbody=rotM(HIP,tilt,(0,dy))
    # coat sway: smooth displacement field on the body layer
    wgt=np.clip((610-xx)/170,0,1)*np.clip((yy-360)/160,0,1)
    dxs=7.0*np.sin(phi-1.0)*wgt**1.3; dys=-4.0*np.cos(2*phi-0.5)*wgt**1.3
    mapx=(xx-dxs).astype('float32'); mapy=(yy-dys).astype('float32')
    bpm=body.copy(); bpm[...,:3]*=bpm[...,3:4]/255.
    bsw=cv2.remap(bpm,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    bw=cv2.warpAffine(bsw,Mbody,(Wd,Hd),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    relF=16.0*(math.cos(phi)-1.0); relB=-16.0*(math.cos(phi)-1.0)
    Mfa=rotM((748,325),relF,(0,dy)); Mba=rotM((572,270),relB,(0,dy))
    arm_b=warp(P['ba'],Mba); arm_f=warp(P['fa'],Mfa)
    # order: back leg, back boot, body, front leg, front boot
    over(out,layers[0][3]); over(out,layers[0][1]); over(out,arm_b); over(out,bw); over(out,layers[1][3]); over(out,layers[1][1]); over(out,arm_f)
    return out
def to_rgba_image(o):
    al=np.clip(o[...,3:4],1e-3,255); rgb=np.clip(o[...,:3]/(al/255.),0,255)
    return Image.fromarray(np.dstack([rgb,o[...,3:4]]).astype('uint8'),'RGBA')
if __name__=='__main__':
    ph=[0,math.pi/4,math.pi/2,3*math.pi/4,math.pi,5*math.pi/4,3*math.pi/2,7*math.pi/4]
    ims=[to_rgba_image(pose(p)).crop((380,20,900,768)) for p in ph]
    s=Image.new('RGB',(520*4+50,748*2+30),(60,40,90))
    for i,x in enumerate(ims): s.paste(x,(10+(i%4)*530,10+(i//4)*758),x)
    s.save('rig_phases.png')
    # overlay of masks for debug
    dbg=np.asarray(im).copy(); 
    for m,c in ((fl,(255,0,0)),(fb,(255,255,0)),(bl,(0,0,255)),(bb,(0,255,255))): dbg[m]=(dbg[m]*0.5+np.array(c)*0.5).astype('uint8')
    Image.fromarray(dbg).crop((380,360,900,768)).resize((1040,816)).save('rig_masks.png')
