import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
R='/home/claude/paradox-reels-keeper-refs/'; S='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/'
F=lambda n,s: ImageFont.truetype(S+'fonts/ttf/'+n,s)
import os
bebas=[f for f in os.listdir(S+'fonts/ttf') if f.startswith('bebas-neue-latin-400')][0]
def grade(im,k=.38):
    a=np.asarray(im.convert('RGB')).astype(float); t=np.array([255,95,150.]); lum=a.mean(2,keepdims=True)/255
    tint=lum*t+(1-lum)*np.array([40,10,70.]); return Image.fromarray(np.clip(a*(1-k)+tint*k*1.25,0,255).astype('uint8'))
def hue(im,deg):
    a=np.asarray(im.convert('RGB')).astype(float)/255; t=math.radians(deg); c,s=math.cos(t),math.sin(t)
    M=np.array([[.299+.701*c+.168*s,.587-.587*c+.330*s,.114-.114*c-.497*s],[.299-.299*c-.328*s,.587+.413*c+.035*s,.114-.114*c+.292*s],[.299-.3*c+1.25*s,.587-.588*c-1.05*s,.114+.886*c-.203*s]])
    return Image.fromarray((np.clip(a@M.T,0,1)*255).astype('uint8'))
def glow(im,col,rad,a=1.0):
    P=int(rad*3); big=Image.new('L',(im.width+2*P,im.height+2*P),0); big.paste(im.split()[3],(P,P)); al=big.filter(ImageFilter.GaussianBlur(rad)); g=Image.new('RGBA',big.size,col+(0,)); g.putalpha(al.point(lambda v:int(v*a))); return g
def silhouette(h,seed=0):
    """original placeholder hero: spiky copper hair, goggles, scarf, brass gear aura (layout stand-in)"""
    w=int(h*.62); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=w//2
    d.polygon([(cx-w*.22,h*.30),(cx-w*.1,h*.97),(cx+w*.1,h*.97),(cx+w*.24,h*.30)],fill=(26,22,30,255)) # coat
    d.ellipse([cx-w*.16,h*.08,cx+w*.16,h*.34],fill=(34,28,36,255)) # head
    for i,(dx,dy) in enumerate([(-.30,.02),(-.20,-.04),(-.08,-.08),(.06,-.07),(.18,-.03),(.30,.04)]): # swept hair
        d.polygon([(cx+dx*w-w*.07,h*.16),(cx+dx*w+w*.01,h*(.02+dy)),(cx+dx*w+w*.08,h*.18)],fill=(150,70,30,255))
    d.rectangle([cx-w*.17,h*.17,cx+w*.17,h*.215],fill=(60,45,30,255)) # goggle strap
    for sx in (-1,1): d.ellipse([cx+sx*w*.085-w*.055,h*.17,cx+sx*w*.085+w*.055,h*.225],fill=(255,190,90,255))
    d.polygon([(cx-w*.2,h*.33),(cx+w*.2,h*.33),(cx+w*.34,h*.42),(cx+w*.05,h*.40)],fill=(20,110,120,255)) # teal scarf
    gx,gy,gr=cx+w*.30,h*.55,w*.17
    d.ellipse([gx-gr,gy-gr,gx+gr,gy+gr],outline=(205,150,60,255),width=int(w*.035))
    for k in range(8):
        a=k*math.pi/4; d.line([(gx+math.cos(a)*gr*.7,gy+math.sin(a)*gr*.7),(gx+math.cos(a)*gr*1.25,gy+math.sin(a)*gr*1.25)],fill=(205,150,60,255),width=int(w*.04))
    return im
def title(d,txt,font,xy,fill1=(255,255,255),fill2=(255,170,200),glowc=(255,60,110),size=None):
    pass
def vignette(im,k=.55):
    w,h=im.size; y,x=np.ogrid[:h,:w]; r=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2); m=np.clip(1-k*(r**2)*.6,0,1)
    return Image.fromarray((np.asarray(im).astype(float)*m[...,None]).astype('uint8'))
def paste(bg,sp,xy):
    bg=bg.convert('RGBA'); bg.alpha_composite(sp,(int(xy[0]),int(xy[1]))); return bg
keeper=Image.open(R+'poses_greenscreen/keeper_front_view_cutout.png').convert('RGBA')
# ---------- Short 9:16 mocks
def short(beat,cap,hero_x,hero_scale,hero_col,k_side):
    bg=Image.open(R+'backgrounds_vertical/BG1_sky_city_clocktower_9x16_C.jpg').convert('RGB'); bg=grade(bg); bg=vignette(bg,.7)
    im=bg.convert('RGBA')
    # petals
    d=ImageDraw.Draw(im); rng=np.random.default_rng(beat)
    for _ in range(40):
        x,y=rng.integers(0,1080),rng.integers(0,1920); d.ellipse([x,y,x+rng.integers(6,14),y+rng.integers(4,9)],fill=(255,160,190,int(rng.integers(90,200))))
    h=int(1920*hero_scale); hs=silhouette(h); 
    if hero_col: im=paste(im,glow(hs,hero_col,28,.9),(hero_x-int(28*3),1500-h-int(28*3)))
    im=paste(im,hs,(hero_x,1500-h))
    kh=int(1920*.30); kp=keeper.resize((int(266*kh/711),kh),Image.LANCZOS)
    if k_side<0: kp=kp.transpose(Image.FLIP_LEFT_RIGHT)
    im=paste(im,kp,(70 if k_side>0 else 1080-70-kp.width,1540-kh+60))
    d=ImageDraw.Draw(im)
    # caption bar
    f=F(bebas,74); 
    ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov); od.rounded_rectangle([60,1480,1020,1640],20,fill=(8,6,14,170)); im.alpha_composite(ov); d=ImageDraw.Draw(im)
    lines=cap.split('|'); y=1500
    for ln in lines:
        w=d.textlength(ln,font=f); d.text(((1080-w)/2,y),ln,font=f,fill=(255,235,200),stroke_width=3,stroke_fill=(10,8,16)); y+=68
    # UI safe zones hint
    d.rectangle([0,1620,1080,1920],fill=None)
    return im.convert('RGB')
shorts=[short(1,'EVERY VILLAGE HAS A NIGHT|IT NEVER FORGETS',470,.52,None,1),
        short(2,'FIRE IN THE SKY.|SCREAMING IN THE STREETS.',470,.58,(255,90,60),1),
        short(3,'YOU\'VE JUST BEEN HANDED|A POWER THE VILLAGE FEARS',470,.62,(60,220,230),-1)]
# ---------- thumbnails 16:9
def thumb(hue_deg,bgfile,txt1,txt2,col):
    bg=Image.open('/home/claude/paradox-reels/brand/style2/backgrounds/'+bgfile).convert('RGB').resize((1280,720)); bg=vignette(grade(bg) if hue_deg==-40 else hue(bg,hue_deg),.9); im=bg.convert('RGBA')
    hs=silhouette(640); im=paste(im,glow(hs,col,30,1),(790-90,80-90)); im=paste(im,hs,(790,80))
    kp=keeper.resize((int(266*300/711),300),Image.LANCZOS); im=paste(im,kp,(40,400))
    d=ImageDraw.Draw(im); f1=F(bebas,120); f2=F(bebas,170)
    for t,f,y,c in [(txt1,f1,40,(255,255,255)),(txt2,f2,150,(255,205,90))]:
        for o in range(8,0,-2): d.text((50,y),t,font=f,fill=(0,0,0,255),stroke_width=o+6,stroke_fill=(0,0,0))
        d.text((50,y),t,font=f,fill=c,stroke_width=4,stroke_fill=(15,10,20))
    return im.convert('RGB')

thumbs=[thumb(-40,'BG1_sky_city_clocktower.jpg','WHAT IF YOU WERE','BORN AS NARUTO?',(255,90,150)),
        thumb(-100,'BG2_ruined_city_sunset.jpg','WHAT IF YOU WERE','BORN AS GOKU?',(70,255,160))]
# ---------- compose sheet
W=1920; pad=24; label=F(bebas,44); small=F(bebas,30)
sheet=Image.new('RGB',(W,2400),(14,12,20)); d=ImageDraw.Draw(sheet)
def lab(t,y): d.text((pad,y),t,font=label,fill=(255,200,120))
y=pad; lab('1  INTRO (10 s, same every video, anime theme)  - real render',y); y+=60
iw=(W-pad*4)//3
for i,t in enumerate(['0.9','4.4','8.2']):
    im=Image.open(S+f'sk/intro_{t}.png').convert('RGB').resize((iw,int(iw*9/16))); sheet.paste(im,(pad+i*(iw+pad),y))
y+=int(iw*9/16)+30
lab('2  SHORT (9:16, 30-60 s)  - layout sketch, hero is a stand-in silhouette',y); y+=60
sw=int(520*9/16*1.0); sh=520*1; 
sw=(W-pad*4)//3; shh=int(sw*16/9)
# keep it compact: scale shorts to height 760
H=760; sw=int(H*9/16)
x0=pad
for i,s in enumerate(shorts):
    sheet.paste(s.resize((sw,H)),(x0+i*(sw+pad),y))
# notes beside
nx=x0+3*(sw+pad)+10
notes=['Keeper narrates, bottom corner','Hero art + power colour per beat','Big caption, safe above app UI','Anime theme: petals, pink grade','Hero look locked after art pass']
for i,n in enumerate(notes): d.text((nx,y+40+i*60),'- '+n,font=small,fill=(230,225,235))
y+=H+30
lab('3  THUMBNAILS (16:9)  - layout sketch',y); y+=60
tw=(W-pad*3)//2
for i,t in enumerate(thumbs): sheet.paste(t.resize((tw,int(tw*9/16))),(pad+i*(tw+pad),y))
y+=int(tw*9/16)+pad
sheet=sheet.crop((0,0,W,y)); sheet.save(S+'sk/STORYBOARD_anime_v1.jpg',quality=88); print(sheet.size)
