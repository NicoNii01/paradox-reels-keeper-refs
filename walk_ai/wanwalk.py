import numpy as np, json, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0,'../walk')
import walkrig_scene as ws
K=np.load('keyed.npy'); m=json.load(open('meta.json')); tx=m['tx']; y0,y1=m['y0'],m['y1']; s,P=m['loop']
W_=300
def sprite(i):
    x=int(round(tx[i])); im=Image.fromarray(K[i]).crop((x-W_//2,y0,x+W_//2,y1)); a=np.asarray(im).astype(float)
    a[...,:3]*=a[...,3:4]/255.; return a      # premultiplied
S={i:sprite(i) for i in range(len(K))}
def blend(p):
    a=int(p)%P; f=p-int(p); 
    def fr(q):
        q=q%P; w=max(0,(q-(P-6)))/6.0 if q>=P-6 else 0
        base=S[s+q]
        return base*(1-w*0.5)+S[s+q-P]*(w*0.5) if w>0 else base
    return fr(a)*(1-f)+fr((a+1)%P)*f
def sprite_img(p):
    a=blend(p); al=np.clip(a[...,3:4],1e-3,255); rgb=np.clip(a[...,:3]/(al/255.),0,255)
    return Image.fromarray(np.dstack([rgb,a[...,3:4]]).astype('uint8'),'RGBA')
SC=540/(y1-y0); SPEED=256.0
def frame(t,OW=1280,OH=720,x0=250,feet=905):
    p=(t*16.0)%P
    k=ws.grade(sprite_img(p)); k=k.resize((int(k.width*SC),int(k.height*SC)),Image.LANCZOS)
    xa=x0+SPEED*t; x=int(xa-k.width/2); y=int(feet-k.height+4)
    base=ws.BG.copy()
    sh=Image.new('RGBA',(ws.W,ws.H),(0,0,0,0)); d=ImageDraw.Draw(sh); d.ellipse((xa-130,feet-12,xa+150,feet+16),fill=(14,6,24,140)); sh=sh.filter(ImageFilter.GaussianBlur(8))
    base.alpha_composite(sh); base.alpha_composite(k,(x,y))
    cw,ch=ws.W/1.12,ws.H/1.12; cx=min(max(xa+60,cw/2),ws.W-cw/2); cy=min(max(640,ch/2),ws.H-ch/2)
    return base.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).convert('RGB').resize((OW,OH),Image.LANCZOS)
if __name__=='__main__':
    pr=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','24','-pix_fmt','yuv420p','wan_tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(72): pr.stdin.write(frame(i/30).tobytes())
    pr.stdin.close(); pr.wait()
    sm=Image.new('RGB',(1280,720))
    for i,t in enumerate((0.0,0.45,0.9,1.35)): sm.paste(frame(t).resize((640,360)),((i%2)*640,(i//2)*360))
    sm.save('wanwalk_contact.jpg',quality=88)
