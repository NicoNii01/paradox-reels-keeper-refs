import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import costume2 as C
S=C.S; R=C.R
bebas=[f for f in os.listdir(S+'fonts/ttf') if f.startswith('bebas-neue-latin-400')][0]
FT=lambda s: ImageFont.truetype(S+'fonts/ttf/'+bebas,s)
OUT=(58,30,22,255)
def baby(size=1000, K=3):
    W=size*K; im=Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(im)
    s=lambda v:int(v*K)
    def el(box,fill,w=7): d.ellipse([s(box[0]),s(box[1]),s(box[2]),s(box[3])],fill=fill,outline=OUT,width=s(w))
    skin=(246,203,164,255); skin_sh=(232,176,136,255)
    # swaddle body (teal cloth) with glowing seal
    d.rounded_rectangle([s(250),s(560),s(750),s(960)],radius=s(150),fill=(30,128,138,255),outline=OUT,width=s(7))
    d.rounded_rectangle([s(300),s(640),s(700),s(700)],radius=s(30),fill=(24,104,114,255))
    d.rounded_rectangle([s(290),s(760),s(710),s(820)],radius=s(30),fill=(24,104,114,255))
    # tiny hands
    el((205,640,305,740),skin); el((695,640,795,740),skin)
    # head
    el((165,170,835,640),skin,8)
    # ears
    el((120,360,215,470),skin); el((785,360,880,470),skin)
    d.ellipse([s(140),s(385),s(190),s(445)],fill=skin_sh)
    d.ellipse([s(810),s(385),s(860),s(445)],fill=skin_sh)
    # copper hair tuft (curl)
    hair=(205,100,40,255)
    d.polygon([(s(455),s(190)),(s(500),s(70)),(s(545),s(190))],fill=hair,outline=OUT)
    d.polygon([(s(520),s(195)),(s(600),s(95)),(s(610),s(215))],fill=hair,outline=OUT)
    d.polygon([(s(400),s(205)),(s(400),s(105)),(s(470),s(195))],fill=hair,outline=OUT)
    # eyes: big white ovals, angry
    for cx in (385,615):
        d.ellipse([s(cx-82),s(345),s(cx+82),s(500)],fill=(255,255,255,255),outline=OUT,width=s(7))
        d.ellipse([s(cx-38),s(385),s(cx+42),s(475)],fill=(40,24,20,255))
        d.ellipse([s(cx-18),s(398),s(cx+8),s(424)],fill=(255,255,255,255))
    # angry brows
    d.line([(s(300),s(305)),(s(440),s(360))],fill=OUT,width=s(20)); d.line([(s(700),s(305)),(s(560),s(360))],fill=OUT,width=s(20))
    # blush + frown
    for cx in (265,735): d.ellipse([s(cx-48),s(500),s(cx+48),s(560)],fill=(240,120,120,230))
    d.arc([s(430),s(540),s(570),s(600)],200,340,fill=OUT,width=s(10))
    # anger mark
    ax,ay=860,200
    d.polygon([(s(ax),s(ay-60)),(s(ax+18),s(ay-18)),(s(ax+60),s(ay)),(s(ax+18),s(ay+18)),(s(ax),s(ay+60)),(s(ax-18),s(ay+18)),(s(ax-60),s(ay)),(s(ax-18),s(ay-18))],fill=(230,50,50,255),outline=OUT)
    # glowing gear seal on the swaddle
    gl=Image.new('RGBA',im.size,(0,0,0,0)); g=ImageDraw.Draw(gl); gx,gy,gr=500,765,48
    g.ellipse([s(gx-gr),s(gy-gr),s(gx+gr),s(gy+gr)],outline=(80,235,245,255),width=s(10))
    for k in range(10):
        t=k*math.pi/5; g.line([(s(gx+math.cos(t)*gr*.9),s(gy+math.sin(t)*gr*.9)),(s(gx+math.cos(t)*(gr+22)),s(gy+math.sin(t)*(gr+22)))],fill=(80,235,245,255),width=s(10))
    g.ellipse([s(gx-14),s(gy-14),s(gx+14),s(gy+14)],fill=(190,252,255,255))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(s(18)))); im.alpha_composite(gl)
    return im.resize((size,size),Image.LANCZOS)
b=baby(); b.save(S+'baby.png')
# ---------- thumbnail 1280x720, split diagonal
W,H=1280,720; th=Image.new('RGB',(W,H),(20,10,30))
# left: nursery
left=Image.new('RGB',(W,H),(238,214,170)); ld=ImageDraw.Draw(left)
for x in range(0,W,60): ld.rectangle([x,0,x+28,H],fill=(228,202,156))
ld.rectangle([60,60,300,300],fill=(64,30,40),outline=(110,70,40),width=14)      # window, red night sky
ld.ellipse([120,110,260,250],fill=(210,50,50)); ld.polygon([(60,300),(120,230),(180,300)],fill=(30,14,24)); ld.polygon([(180,300),(250,210),(300,300)],fill=(30,14,24))
ld.rectangle([180,60,186,300],fill=(110,70,40)); ld.rectangle([60,176,300,182],fill=(110,70,40))
ld.rectangle([0,640,W,H],fill=(160,110,70))
cradle=Image.new('RGBA',(520,260),(0,0,0,0)); cd=ImageDraw.Draw(cradle)
cd.rounded_rectangle([0,40,520,260],radius=60,fill=(150,96,52,255),outline=OUT,width=8)
for x in range(40,500,56): cd.rectangle([x,50,x+14,230],fill=(120,74,40,255))
bb=b.resize((560,560),Image.LANCZOS)
lay=left.convert('RGBA'); lay.alpha_composite(bb,(40,60)); lay.alpha_composite(cradle,(20,520)); left=lay.convert('RGB')
# right: village + Keeper costume
right=Image.open('/home/claude/paradox-reels/brand/style2/backgrounds/BG1_sky_city_clocktower.jpg').convert('RGB').resize((W,H))
a=np.asarray(right).astype(float); lum=a.mean(2,keepdims=True)/255
tint=lum*np.array([255,95,150.])+(1-lum)*np.array([40,10,70.]); right=Image.fromarray(np.clip(a*.62+tint*.38*1.25,0,255).astype('uint8')).convert('RGBA')
body=Image.open(S+'cs/keeper_naruto_costume_v2_big.png') if os.path.exists(S+'cs/keeper_naruto_costume_v2_big.png') else Image.open(S+'keeper_naruto_costume_v2_big.png')
body=body.crop(body.getbbox()); k=body.resize((int(body.width*500/body.height),500),Image.LANCZOS); right.alpha_composite(k,(940,205))
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon([(0,0),(700,0),(560,H),(0,H)],fill=255)
th=Image.composite(left,right.convert('RGB'),mask)
d=ImageDraw.Draw(th)
d.line([(700,0),(560,H)],fill=(20,10,20),width=10)
def txt(xy,t,f,fill,st=5):
    d.text(xy,t,font=f,fill=fill,stroke_width=st,stroke_fill=(15,8,15))
txt((40,16),'AGE 0',FT(150),(255,255,255)); txt((740,18),'KNOWS',FT(92),(255,200,60)); txt((740,98),'THE STORY',FT(92),(255,200,60)); txt((592,636),'BORN AS NARUTO',FT(64),(255,255,255))
th.save(S+'THUMB_split_naruto_v1.jpg',quality=92); print('ok')
