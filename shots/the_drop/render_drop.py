import subprocess, drop10 as drop
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','THE_DROP_A_tmp.mp4'],stdin=subprocess.PIPE)
for i in range(240):
    p.stdin.write(drop.frame(i/30).tobytes())
p.stdin.close(); p.wait()
