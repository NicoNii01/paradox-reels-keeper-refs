import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R='/home/claude/paradox-reels-keeper-refs/'; S='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/'
K=4  # supersample
def keeper_costume(pose='pose_3q_left'):
    im=Image.open(R+f'keeper_v3/cutouts/{pose}.png').convert('RGBA')
    W,H=im.size
    big=im.resize((W*K,H*K),Image.LANCZOS)
    a=np.asarray(big).copy()
    # 1) recolour red scarf -> teal (only pixels strongly red, y in neck zone)
    r,g,b=[a[...,i].astype(int) for i in range(3)]
    red=(g<r*0.43)&(b<r*0.43)&(r>60)
    yy=np.arange(a.shape[0])[:,None]*np.ones((1,a.shape[1]))
    xx=np.arange(a.shape[1])[None,:]*np.ones((a.shape[0],1)); red&=(yy>70*K)&(yy<160*K)&(xx>120*K)&(xx<250*K)
    lum=(r+g+b)/3
    a[...,0][red]=np.clip(lum[red]*0.35,0,255); a[...,1][red]=np.clip(lum[red]*1.05,0,255); a[...,2][red]=np.clip(lum[red]*1.0,0,255)
    big=Image.fromarray(a)
    OUT=(22,12,8,255)
    L=lambda pts:[(x*K,y*K) for x,y in pts]
    # ribbon tails behind the hat (teal cloth, same colour as the scarf)
    under=Image.new('RGBA',big.size,(0,0,0,0)); u=ImageDraw.Draw(under,'RGBA')
    def ribbon(p0,p1,p2,w):
        pts_a=[];pts_b=[]
        for i in range(0,17):
            t=i/16; x=(1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0]; y=(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]
            ww=w*(1-0.55*t); pts_a.append((x,y-ww/2)); pts_b.append((x,y+ww/2))
        return pts_a+pts_b[::-1]
    for p0,p1,p2,w in [((150,30),(112,34),(84,58),11),((152,34),(118,50),(100,86),10)]:
        pts=ribbon(p0,p1,p2,w); u.polygon(L(pts),fill=(24,128,138,255),outline=OUT)
        u.line(L(pts[2:12]),fill=(70,200,205,255),width=K)
    big2=Image.new('RGBA',big.size,(0,0,0,0)); big2.alpha_composite(under); big2.alpha_composite(big); big=big2
    d=ImageDraw.Draw(big,'RGBA')
    # brass gear plate over the goggles' buckle on the hat band
    gx,gy,gr=198,27,11
    d.ellipse([ (gx-gr-2)*K,(gy-gr-2)*K,(gx+gr+2)*K,(gy+gr+2)*K ],fill=(46,34,22,255),outline=OUT,width=K)
    for kk in range(10):
        t=kk*math.pi/5; d.line(L([(gx+math.cos(t)*gr*.8,gy+math.sin(t)*gr*.8),(gx+math.cos(t)*(gr+3.5),gy+math.sin(t)*(gr+3.5))]),fill=(196,146,64,255),width=3*K)
    d.ellipse([ (gx-gr+1)*K,(gy-gr+1)*K,(gx+gr-1)*K,(gy+gr-1)*K ],fill=(196,146,64,255),outline=OUT,width=K)
    d.ellipse([ (gx-5)*K,(gy-5)*K,(gx+5)*K,(gy+5)*K ],fill=(46,34,22,255))
    d.ellipse([ (gx-3)*K,(gy-3)*K,(gx+3)*K,(gy+3)*K ],fill=(70,225,235,255))
    # 7) sealed gear glyph on stomach (glow) + cracked pocket-watch
    glow=Image.new('RGBA',big.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
    sx,sy,sr=206,190,15
    gd.ellipse([ (sx-sr)*K,(sy-sr)*K,(sx+sr)*K,(sy+sr)*K ],outline=(60,230,240,230),width=3*K)
    for kk in range(10):
        t=kk*math.pi/5; gd.line(L([(sx+math.cos(t)*sr*.95,sy+math.sin(t)*sr*.95),(sx+math.cos(t)*(sr+5),sy+math.sin(t)*(sr+5))]),fill=(60,230,240,230),width=3*K)
    gd.ellipse([ (sx-5)*K,(sy-5)*K,(sx+5)*K,(sy+5)*K ],fill=(120,250,255,230))
    bl=glow.filter(ImageFilter.GaussianBlur(7*K)); big.alpha_composite(bl); big.alpha_composite(glow)
    d=ImageDraw.Draw(big,'RGBA')
    wx,wy=213,238
    for seg in [[(wx-4,wy-14),(wx+2,wy-5),(wx-3,wy+1),(wx+4,wy+12)],[(wx+2,wy-5),(wx+12,wy-8)]]:
        d.line(L(seg),fill=(10,6,4,255),width=2*K); d.line(L(seg),fill=(80,235,245,200),width=1*K)
    # 8) steam from arm cuff (cyan, translucent wisps)
    st=Image.new('RGBA',big.size,(0,0,0,0)); sd=ImageDraw.Draw(st)
    for (x0,y0,s) in [(98,230,1.0),(92,214,.8),(104,206,.6)]:
        for i in range(6):
            cx=x0+math.sin(i*1.3)*8*s; cy=y0-i*13*s; rr=(6+i*2.4)*s
            sd.ellipse([ (cx-rr)*K,(cy-rr)*K,(cx+rr)*K,(cy+rr)*K ],fill=(150,240,250,int(150-i*20)))
    st=st.filter(ImageFilter.GaussianBlur(3*K)); big.alpha_composite(st)
    return big
if __name__=='__main__':
    c=keeper_costume(); c.save(S+'cs/keeper_naruto_costume_v2_big.png'); print(c.size)
    bg=Image.new('RGBA',c.size,(40,30,50,255)); bg.alpha_composite(c); bg.convert('RGB').resize((c.width//2,c.height//2),Image.LANCZOS).save(S+'cs/costume_prev.jpg',quality=90)
    hd=bg.crop((60*K,0,260*K,170*K)).convert('RGB'); hd.save(S+'cs/costume_head.jpg',quality=90)
