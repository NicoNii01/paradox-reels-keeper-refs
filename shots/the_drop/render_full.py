import subprocess, intro_full as I
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','INTRO_tmp.mp4'],stdin=subprocess.PIPE)
for i in range(300): p.stdin.write(I.frame(i/30).tobytes())
p.stdin.close(); p.wait()
