import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
S=1.6
src=Image.open('/home/claude/paradox-reels/brand/style2/backgrounds/BG1_sky_city_clocktower.jpg').convert('RGB'); W,H=src.size
polys={
'fg':[(0,505),(120,512),(300,520),(440,540),(600,565),(618,600),(600,700),(570,720),(0,720)],
'nearL':[(0,0),(160,0),(165,60),(190,170),(190,260),(215,430),(218,505),(0,505)],
'nearR':[(1050,420),(1100,395),(1170,380),(1190,330),(1230,260),(1255,230),(1280,225),(1280,720),(1045,720),(1050,540)],
'mid':[(665,0),(700,90),(750,100),(770,200),(780,290),(830,380),(1050,410),(1050,560),(830,590),(800,590),(780,520),(700,640),(600,630),(560,560),(400,470),(385,425),(430,380),(545,270),(550,160),(590,100),(640,40)],
}
masks={}
for k,p in polys.items():
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in p],fill=255)
    masks[k]=m.filter(ImageFilter.GaussianBlur(2.5))
# nearR/mid overlap: remove nearR from mid, fg/near from mid
a=lambda k:np.asarray(masks[k]).astype(float)/255
mid=np.clip(a('mid')-np.maximum(a('nearR'),np.maximum(a('fg'),a('nearL'))),0,1)
alphas={'fg':a('fg'),'nearL':np.clip(a('nearL')-a('fg'),0,1),'nearR':a('nearR'),'mid':mid}
rgb=np.asarray(src)
# far = inpaint everything covered
cov=np.clip(sum(alphas.values()),0,1); hole=(cv2.dilate((cov>0.02).astype('uint8')*255,np.ones((9,9),'uint8')))
small=cv2.resize(rgb,(W//4,H//4)); hs=cv2.resize(hole,(W//4,H//4),interpolation=cv2.INTER_NEAREST)
inp=cv2.inpaint(cv2.cvtColor(small,cv2.COLOR_RGB2BGR),hs,9,cv2.INPAINT_TELEA); inp=cv2.cvtColor(inp,cv2.COLOR_BGR2RGB)
inp=cv2.GaussianBlur(cv2.resize(inp,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),3)
far=np.where(hole[...,None]>0,inp,rgb).astype('uint8')
Image.fromarray(far).save('BG1_layer0_far.png')
for i,k in enumerate(['mid','nearL','nearR','fg'],1):
    Image.fromarray(np.dstack([rgb,(alphas[k]*255).astype('uint8')]),'RGBA').save(f'BG1_layer{i}_{k}.png')
