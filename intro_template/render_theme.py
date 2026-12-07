"""Usage: python3 render_theme.py THEME "SUBJECT TEXT" out_name   (THEMES: santa anime medieval horror scifi game)"""
import os, sys, math, subprocess
theme,subject,outn=sys.argv[1],sys.argv[2],sys.argv[3]
os.environ['INTRO_THEME']=theme
sys.path.insert(0,'/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/title')
import numpy as np, cv2
from PIL import Image
import drop13 as D, title
BRAND='PARADOX REELS'; BG=D.BG.convert('RGB'); WH0,WH1,TT0=5.95,6.45,6.0
def ease(a,b,t):
    u=min(max((t-a)/(b-a),0),1); return u*u*(3-2*u)
def frame(t):
    if t<WH0: return D.frame(t)
    B=title.title_frame(max(0,t-TT0),BRAND,subject,theme,BG)
    if t>=WH1: return B
    p=ease(WH0,WH1,t); A=D.frame(min(t,6.0)); k=int(1+140*np.sin(np.pi*p))
    out=np.zeros((720,1280,3),'uint8'); xa=int(-p*1280); xb=int((1-p)*1280)
    def put(img,x):
        a=cv2.blur(np.asarray(img),(k,1)) if k>1 else np.asarray(img)
        if x<=0: out[:,0:1280+x]=a[:,-x:] if x<0 else a
        else: out[:,x:1280]=a[:,0:1280-x]
    put(A,xa); put(B,xb); return Image.fromarray(out)
I=frame
def _f(i): return I(i/30).tobytes()
BG.load()
if __name__=='__main__':
    from multiprocessing import Pool
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',f'{outn}_silent.mp4'],stdin=subprocess.PIPE)
    with Pool(4) as pl:
        for b in pl.imap(_f,range(300),chunksize=2): p.stdin.write(b)
    p.stdin.close(); p.wait()
    sfx='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/sfx/'
    subprocess.run(['python3','intro_audio3.py',theme],cwd=sfx,check=True)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{outn}_silent.mp4','-i',sfx+f'intro3_{theme}.wav','-map','0:v','-map','1:a','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'{outn}.mp4'],check=True)
    print('done',outn)
