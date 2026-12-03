import numpy as np, subprocess, glob, os
from PIL import Image, ImageDraw, ImageFilter
B='/home/claude/paradox-reels/brand/style2/backgrounds/'
CFG={
'BG2_ruined_city_sunset.jpg':[
 ('mid_tower',[(150,30),(250,20),(320,140),(335,330),(150,335),(140,200)],6),
 ('near_statue',[(960,230),(1010,180),(1090,170),(1180,200),(1280,150),(1280,720),(960,720),(900,600),(940,440),(975,340)],26),
 ('fg_ground',[(0,505),(300,500),(700,520),(720,600),(620,720),(0,720)],48)],
'BG3_neon_control_room.jpg':[
 ('mid_monitors',[(640,60),(1280,60),(1280,370),(640,370)],8),
 ('near_desk',[(640,370),(1280,340),(1280,600),(640,600)],24),
 ('near_pillar',[(0,0),(120,0),(130,400),(0,420)],30)],
'BG4_orbital_deck.jpg':[
 ('mid_ship',[(550,250),(760,215),(1000,40),(1200,170),(1240,300),(1000,380),(760,420),(560,330)],6),
 ('near_structures',[(0,0),(310,0),(300,220),(170,440),(0,440)],26),
 ('near_tower',[(1200,0),(1280,0),(1280,440),(1200,440)],26),
 ('fg_deck',[(0,440),(1280,440),(1280,720),(0,720)],50)],
'BG5_alien_portal_desert.png':[
 ('mid_portal',[(780,100),(1140,100),(1200,420),(780,440)],8),
 ('near_rockwall',[(0,0),(160,0),(150,200),(220,400),(250,480),(0,490)],26),
 ('near_crystals',[(1100,540),(1180,500),(1280,470),(1280,720),(1080,720)],28),
 ('fg_slab',[(0,490),(120,480),(450,500),(680,560),(700,720),(0,720)],48)]}
W2,H2=1280,720
for fn,layers in CFG.items():
    k=fn[:3]; src=Image.open(B+fn).convert('RGB'); W,H=src.size; S=W/1280; rgb=np.asarray(src); claimed=np.zeros((H,W)); out=[('far',src.convert('RGBA'),0)]
    for name,p,sp in reversed(layers):  # front first so it claims pixels
        m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(x*S,y*S) for x,y in p],fill=255); a=np.asarray(m.filter(ImageFilter.GaussianBlur(2.5))).astype(float)/255
        a2=np.clip(a-claimed,0,1); claimed=np.maximum(claimed,a); 
        im=Image.fromarray(np.dstack([rgb,(a2*255).astype('uint8')]),'RGBA'); im.save(f'{k}_layer_{name}.png'); out.append((name,im,sp))
    order=[out[0]]+sorted(out[1:],key=lambda t:t[2])
    ims=[(im.resize((int(W2*1.08),int(H2*1.08)),Image.LANCZOS),sp) for _,im,sp in order]
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-crf','21','-preset','veryfast','-pix_fmt','yuv420p',f'{k}_parallax_demo.mp4'],stdin=subprocess.PIPE)
    for i in range(120):
        cam=np.sin(i/119*2*np.pi-np.pi/2)*0.5+0.5; c=Image.new('RGBA',(W2,H2))
        for im,sp in ims:
            c.paste(im,(-(im.width-W2)//2-int((cam-0.5)*2*sp),-(im.height-H2)//2),im)
        p.stdin.write(np.asarray(c.convert('RGB')).tobytes())
    p.stdin.close(); p.wait()
    print(k,'ok',[n for n,_,_ in order])
