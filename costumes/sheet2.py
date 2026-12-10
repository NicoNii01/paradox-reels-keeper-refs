import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import costume
S=costume.S; R=costume.R
bebas=[f for f in os.listdir(S+'fonts/ttf') if f.startswith('bebas-neue-latin-400')][0]
F=lambda s: ImageFont.truetype(S+'fonts/ttf/'+bebas,s)
body=Image.open(S+'cs/keeper_naruto_costume_big.png').convert('RGBA')
orig=Image.open(R+'keeper_v3/cutouts/pose_3q_left.png').convert('RGBA')
W,H=2000,1300
sheet=Image.new('RGB',(W,H),(14,12,22)); d=ImageDraw.Draw(sheet)
d.text((40,28),'THE KEEPER  |  NARUTO-SERIES COSTUME  (first pass, built in code)',font=F(54),fill=(255,170,40))
d.text((40,92),'Same Keeper model, dressed for the ninja-village world. Original headband symbol, hair and seal glow. Layout pass only: final art comes from image generation.',font=ImageFont.truetype(S+'fonts/ttf/'+bebas,26),fill=(190,180,200))
def fit(im,h):
    w=int(im.width*h/im.height); return im.resize((w,h),Image.LANCZOS)
# before / after
bf=fit(orig,980); af=fit(body.crop(body.getbbox()),1010)
sheet.paste(bf,(60,200),bf)
sheet.paste(af,(430,170),af)
d.text((120,1190),'BEFORE',font=F(34),fill=(240,225,200)); d.text((520,1190),'AFTER',font=F(34),fill=(240,225,200))
# thumbnail mock
bg=Image.open('/home/claude/paradox-reels/brand/style2/backgrounds/BG1_sky_city_clocktower.jpg').convert('RGB').resize((1280,720))
a=np.asarray(bg).astype(float); lum=a.mean(2,keepdims=True)/255
t=np.array([255,95,150.]); tint=lum*t+(1-lum)*np.array([40,10,70.]); bg=Image.fromarray(np.clip(a*.62+tint*.38*1.25,0,255).astype('uint8')).convert('RGBA')
k=fit(body.crop(body.getbbox()),640); bg.alpha_composite(k,(780,70))
dd=ImageDraw.Draw(bg)
big=ImageFont.truetype(S+'fonts/ttf/'+bebas,130); mid=ImageFont.truetype(S+'fonts/ttf/'+bebas,98)
def txt(xy,t,f,fill):
    for ox,oy in [(-4,0),(4,0),(0,-4),(0,4),(5,5)]: dd.text((xy[0]+ox,xy[1]+oy),t,font=f,fill=(10,5,20),stroke_width=2)
    dd.text(xy,t,font=f,fill=fill)
txt((40,40),'WHAT IF YOU WERE',mid,(255,255,255)); txt((40,130),'BORN AS NARUTO?',big,(255,200,60)); txt((40,590),'...BUT YOU KNOW THE STORY',mid,(255,150,190))
bg=bg.convert('RGB').resize((900,506),Image.LANCZOS); sheet.paste(bg,(1030,200))
d.text((1030,720),'THUMBNAIL MOCK (title carries the franchise name; the Keeper carries the world)',font=ImageFont.truetype(S+'fonts/ttf/'+bebas,28),fill=(255,170,40))
notes=['WHAT CHANGED','- Hat removed, swept-back copper hair (original)','- Headband with our brass-gear symbol (not the village emblem)','- Scarf recoloured red to teal','- Glowing cyan gear seal on the stomach (the premise)','- Pocket-watch cracked: the "memory" mark','- Cyan steam from the arm cuff','LEFT OFF ON PURPOSE','- No orange outfit, no face marks, no leaf emblem','','KNOWN WEAKNESSES','- Hair is a crude vector shape; the head needs real art','- Seam on the face plate where the hat was','- Final version needs image generation (credits / ChatGPT)']
y=780
for i,n in enumerate(notes):
    c=(255,170,40) if n.isupper() and n else (225,215,230)
    d.text((1030,y),n,font=ImageFont.truetype(S+'fonts/ttf/'+bebas,30),fill=c); y+=36
sheet.save(S+'COSTUME_SHEET_naruto_v1.jpg',quality=90); print(sheet.size)
