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
    # 2) erase hat: everything above polyline over head
    poly=[(50,0),(270,0),(270,66),(224,66),(224,47),(146,47),(146,64),(50,64)]
    m=Image.new('L',big.size,0); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in poly],fill=255)
    al=np.asarray(big.split()[3]).copy(); al[np.asarray(m)>0]=0
    big.putalpha(Image.fromarray(al))
    under=Image.new('RGBA',big.size,(0,0,0,0)); d=ImageDraw.Draw(under,'RGBA')
    L=lambda pts:[(x*K,y*K) for x,y in pts]
    OUT=(22,12,8,255)
    la=np.asarray(big).astype(float); lum2=la[...,:3].mean(2)
    box=np.zeros(lum2.shape,bool); box[47*K:60*K,168*K:224*K]=True
    dk=box&(lum2<85)&(la[...,3]>0)
    for ch,v in enumerate((138,100,64)): la[...,ch][dk]=la[...,ch][dk]*0.3+v*0.7
    big=Image.fromarray(la.astype('uint8'))
    # 3) head dome (face-plate bronze) with outline
    plate=(150,108,70,255); plate_hi=(190,145,95,255)
    d.ellipse([ (146)*K,(24)*K,(224)*K,(70)*K ],fill=plate,outline=OUT,width=3*K//2)
    d.arc([ (152)*K,(28)*K,(218)*K,(56)*K ],200,300,fill=plate_hi,width=2*K)
    # 4) swept-back copper hair (spiky, back-left in 3/4 view)
    hair=(176,84,36,255); hair_hi=(224,132,60,255); hair_dk=(112,48,22,255)
    def lock(b0,tip,w,bend):
        pts_l=[];pts_r=[]
        for i in range(0,13):
            t=i/12
            cx=b0[0]+(tip[0]-b0[0])*t+bend*math.sin(math.pi*t)*10
            cy=b0[1]+(tip[1]-b0[1])*t-bend*math.sin(math.pi*t)*4
            ww=w*(1-t)**0.75
            pts_l.append((cx-ww/2,cy)); pts_r.append((cx+ww/2,cy))
        return pts_l+pts_r[::-1]
    locks=[((156,44),(98,44),30,-1.0),((160,38),(102,16),32,-1.2),((170,32),(130,-6),34,-1.0),((184,30),(176,-12),34,-0.5),((200,32),(216,-6),32,0.9),((212,38),(246,10),28,1.0)]
    for (b0,tp,w,bd) in locks:
        pts=lock(b0,tp,w,bd); d.polygon(L(pts),fill=hair,outline=OUT)
        d.line(L(pts[2:9]),fill=hair_hi,width=2*K)
    d.ellipse([ 150*K,26*K,220*K,56*K ],fill=hair_dk,outline=OUT,width=K)
    # 5) headband with brass gear plate
    d.polygon(L([(146,40),(172,34),(205,34),(226,40),(226,48),(204,43),(172,43),(146,48)]),fill=(30,36,44,255),outline=OUT)
    gx,gy,gr=186,39,9
    d.ellipse([ (gx-gr)*K,(gy-gr)*K,(gx+gr)*K,(gy+gr)*K ],fill=(196,146,64,255),outline=OUT,width=K)
    for kk in range(8):
        t=kk*math.pi/4; d.line(L([(gx+math.cos(t)*gr*.8,gy+math.sin(t)*gr*.8),(gx+math.cos(t)*(gr+3.5),gy+math.sin(t)*(gr+3.5))]),fill=(196,146,64,255),width=3*K)
    d.ellipse([ (gx-4)*K,(gy-4)*K,(gx+4)*K,(gy+4)*K ],fill=(40,200,220,255),outline=OUT,width=K//2+1)
    d.line(L([(224,42),(236,54),(234,76)]),fill=(30,36,44,255),width=3*K)
    d.line(L([(222,44),(240,60),(246,84)]),fill=(30,36,44,255),width=3*K)
    big2=Image.new('RGBA',big.size,(0,0,0,0)); big2.alpha_composite(under); big2.alpha_composite(big); big=big2
    d=ImageDraw.Draw(big,'RGBA')
    # 6) brass headphones around neck (band under chin over scarf)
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
    c=keeper_costume(); c.save(S+'cs/keeper_naruto_costume_big.png'); print(c.size)
    bg=Image.new('RGBA',c.size,(40,30,50,255)); bg.alpha_composite(c); bg.convert('RGB').resize((c.width//2,c.height//2),Image.LANCZOS).save(S+'cs/costume_prev.jpg',quality=90)
    hd=bg.crop((60*K,0,260*K,170*K)).convert('RGB'); hd.save(S+'cs/costume_head.jpg',quality=90)
