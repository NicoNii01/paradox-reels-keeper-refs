import numpy as np, subprocess
from PIL import Image
W,H=1280,720; Sx=W/2048
L=[(f,sp) for f,sp in [('BG1_layer0_far.png',0),('BG1_layer1_mid.png',8),('BG1_layer2_nearL.png',22),('BG1_layer3_nearR.png',22),('BG1_layer4_fg.png',48)]]
ims=[]
for f,sp in L:
    im=Image.open(f).convert('RGBA'); 
    # oversize canvas so shifts never reveal edges: scale 1.06 centered
    im=im.resize((int(W*1.08),int(H*1.08)),Image.LANCZOS); ims.append((im,sp))
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','tmp_parallax.mp4'],stdin=subprocess.PIPE)
N=150
for i in range(N):
    t=i/(N-1); cam=np.sin(t*np.pi*2-np.pi/2)*0.5+0.5  # 0..1..0
    canvas=Image.new('RGBA',(W,H))
    for im,sp in ims:
        ox=-(im.width-W)//2 + int((cam-0.5)*2*sp*-1); oy=-(im.height-H)//2
        canvas.alpha_composite(im,(ox,oy)) if False else canvas.paste(im,(ox,oy),im)
    p.stdin.write(np.asarray(canvas.convert('RGB')).tobytes())
p.stdin.close(); p.wait()
