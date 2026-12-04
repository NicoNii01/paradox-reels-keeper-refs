import subprocess, intro_full as I
I.BG.load()
def _f(i): return I.frame(i/30).tobytes()
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','INTRO_tmp.mp4'],stdin=subprocess.PIPE)
import concurrent.futures as cf
from multiprocessing import Pool
with Pool(4) as pl:
    for b in pl.imap(_f,range(300),chunksize=2): p.stdin.write(b)
p.stdin.close(); p.wait()
