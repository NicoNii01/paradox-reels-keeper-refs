import numpy as np, math, subprocess, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import rig
B='/home/claude/paradox-reels/brand/style2/'
BG=Image.open(B+'backgrounds/BG1_sky_city_clocktower.jpg').convert('RGBA'); W,H=BG.size
SC=0.75; PERIOD=1.2
CROP=(380,20,900,768)   # keeper bbox in A coords
def grade(img):
    a=np.asarray(img).astype(float)/255; rgb=a[...,:3]; al=a[...,3]; h,w=al.shape
    lum=rgb.mean(axis=2,keepdims=True); rgb=lum+(rgb-lum)*0.92; rgb=rgb*np.array([0.95,0.90,1.03])
    xx=np.linspace(0,1,w)[None,:,None]; rgb=rgb*(1+(np.array([1.18,1.0,0.80])-1)*np.clip((xx-0.3)/0.7,0,1)*0.6)
    yy=np.linspace(0,1,h)[:,None,None]; rgb=rgb*(1-0.2*np.clip((yy-0.55)/0.45,0,1))
    fg=al>0.5; sh=ndi.shift(fg.astype(float),(0,-6),order=0); rim=ndi.gaussian_filter((fg&(sh<0.5)).astype(float),2.0)[...,None]
    rgb=np.clip(rgb+rim*np.array([1.0,0.62,0.25])*0.6,0,1)
    return Image.fromarray((np.dstack([rgb,al])*255).astype('uint8'),'RGBA')
def frame(t,OW=1280,OH=720,x0=250,feet=905,flip=False):
    phi=2*math.pi*t/PERIOD
    k=grade(rig.to_rgba_image(rig.pose(phi)).crop(CROP))
    k=k.resize((int(k.width*SC),int(k.height*SC)),Image.LANCZOS)
    speed=224/(PERIOD/2)*SC
    if flip:
        k=k.transpose(Image.FLIP_LEFT_RIGHT); xa=(x0+580)-speed*t; x=int(xa-(k.width-320*SC))
    else:
        xa=x0+speed*t; x=int(xa-320*SC)
    y=int(feet-k.height+ 2)
    base=BG.copy()
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sh); d.ellipse((xa-150,feet-12,xa+170,feet+16),fill=(14,6,24,140)); sh=sh.filter(ImageFilter.GaussianBlur(8))
    base.alpha_composite(sh); base.alpha_composite(k,(x,y))
    cw,ch=W/1.12,H/1.12; cx=min(max(xa+(-60 if flip else 60),cw/2),W-cw/2); cy=min(max(640,ch/2),H-ch/2)
    return base.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).convert('RGB').resize((OW,OH),Image.LANCZOS)
if __name__=='__main__':
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','24','-pix_fmt','yuv420p','rigwalk_tmp.mp4'],stdin=subprocess.PIPE)
    FL=len(__import__('sys').argv)>1
    for i in range(72): p.stdin.write(frame(i/30,flip=FL).tobytes())
    p.stdin.close(); p.wait()
    sm=Image.new('RGB',(1280,720))
    for i,t in enumerate((0.0,0.3,0.6,0.9)): sm.paste(frame(t,flip=FL).resize((640,360)),((i%2)*640,(i//2)*360))
    sm.save('rigwalk_contact%s.jpg'%('_L' if FL else ''),quality=88)
