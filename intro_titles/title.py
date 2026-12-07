import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/tmp/claude-0/-home-claude/5eed4c8e-98ed-587f-b7ea-ea8fa48c33f0/scratchpad/fonts/ttf/'
OW,OH=1280,720
def ease(a,b,t):
    u=min(max((t-a)/(b-a),0),1); return u*u*(3-2*u)
THEMES={
 'scifi':  dict(font='orbitron-latin-700-normal.ttf',bs=84,ss=56,bg=((205,255,255),(120,160,255)),sg=((235,240,255),(160,190,255)),glow=(150,110,255),tint=(40,12,70),accent=(130,240,255),sp=0.10),
 'santa':  dict(font='mountains-of-christmas-latin-700-normal.ttf',bs=104,ss=74,bg=((255,240,190),(255,170,70)),sg=((255,120,120),(255,210,210)),glow=(255,70,70),tint=(120,18,32),accent=(255,215,120),sp=0.04),
 'game':   dict(font='press-start-2p-latin-400-normal.ttf',bs=52,ss=34,bg=((150,255,160),(40,200,100)),sg=((215,255,220),(130,230,170)),glow=(60,255,120),tint=(8,60,28),accent=(120,255,150),sp=0.06),
 'medieval':dict(font='uncial-antiqua-latin-400-normal.ttf',bs=92,ss=62,bg=((240,236,222),(150,175,210)),sg=((225,230,240),(160,185,220)),glow=(120,170,255),tint=(16,30,58),accent=(190,215,255),sp=0.05),
 'horror': dict(font='creepster-latin-400-normal.ttf',bs=104,ss=72,bg=((205,240,130),(90,150,45)),sg=((200,235,150),(130,180,70)),glow=(120,210,60),tint=(28,48,12),accent=(170,230,90),sp=0.05),
 'anime':  dict(font='bebas-neue-latin-400-normal.ttf',bs=132,ss=84,bg=((255,255,255),(255,200,70)),sg=((255,255,255),(255,150,190)),glow=(255,60,110),tint=(46,10,40),accent=(255,205,80),sp=0.03),
 'egypt':  dict(font='cinzel-decorative-latin-700-normal.ttf',bs=80,ss=54,bg=((255,238,160),(220,160,40)),sg=((255,240,190),(235,190,90)),glow=(60,225,220),tint=(58,38,8),accent=(255,215,110),sp=0.06),
}
def grad_fill(size,c1,c2):
    h=size[1]; g=np.linspace(0,1,h)[:,None,None]; a=np.array(c1)[None,None,:]*(1-g)+np.array(c2)[None,None,:]*g
    return Image.fromarray(np.repeat(a,size[0],axis=1).astype('uint8'),'RGB')
def layout(text,font,maxw,spacing):
    words=text.split(' '); lines=[]; cur=''
    for w in words:
        test=(cur+' '+w).strip(); wd=sum(font.getlength(ch)+spacing*font.size for ch in test)
        if wd>maxw and cur: lines.append(cur); cur=w
        else: cur=test
    lines.append(cur); return lines
def text_block(text,theme,kind,tl,t0,cy,maxw=1120):
    """tl = local time; reveal letter by letter from t0. returns RGBA layer"""
    T=THEMES[theme]; size=T['bs'] if kind=='brand' else T['ss']; font=ImageFont.truetype(FD+T['font'],size)
    cols=T['bg'] if kind=='brand' else T['sg']; lines=layout(text,font,maxw,T['sp'])
    L=Image.new('RGBA',(OW,OH),(0,0,0,0)); G=Image.new('RGBA',(OW,OH),(0,0,0,0)); idx=0
    lh=int(size*1.18); y0=cy-lh*len(lines)/2
    for li,line in enumerate(lines):
        adv=[font.getlength(ch)+T['sp']*size for ch in line]; tw=sum(adv); x=(OW-tw)/2
        for ci,ch in enumerate(line):
            st=t0+idx*0.045; p=ease(st,st+0.38,tl); idx+=1
            if p>0 and ch!=' ':
                dy=(1-p)*26; sc=1.0
                m=Image.new('L',(OW,OH),0); ImageDraw.Draw(m).text((x,y0+li*lh+dy),ch,font=font,fill=int(255*p))
                gl=Image.new('RGBA',(OW,OH),T['glow']+(0,)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(10+14*(1-p))))
                G.alpha_composite(gl)
                fill=grad_fill((OW,OH),*cols)
                st_m=m.filter(ImageFilter.MaxFilter(5)); out=Image.new('RGBA',(OW,OH),(10,6,18,0)); out.putalpha(st_m.point(lambda v:int(v*0.9)))
                L.alpha_composite(out); face=fill.convert('RGBA'); face.putalpha(m); L.alpha_composite(face)
            x+=adv[ci]
    G=Image.fromarray((np.asarray(G).astype(float)*np.array([1,1,1,0.85])).astype('uint8'),'RGBA')
    return G,L,(y0,lh*len(lines))
_bgcache={}
def background(bgimg,theme,tl):
    T=THEMES[theme]
    k=(theme,id(bgimg))
    if k not in _bgcache:
        b=bgimg.convert('RGB').resize((OW,OH)).filter(ImageFilter.GaussianBlur(8)); a=np.asarray(b).astype(float)/255
        tint=np.array(T['tint'])/255.; a=a*0.62+tint[None,None,:]*0.34; _bgcache[k]=a
    a=_bgcache[k].copy()
    yy,xx=np.mgrid[0:OH,0:OW]; cx,cy=OW/2,OH/2; r=np.sqrt(((xx-cx)/OW)**2+((yy-cy)/OH)**2); th=np.arctan2(yy-cy,xx-cx)
    spiral=0.5+0.5*np.sin(5*th+14*r-tl*1.6); ring=np.clip(1-r*1.9,0,1)**1.5
    acc=np.array(T['accent'])/255.
    a=a+acc[None,None,:]*(spiral*ring*0.16)[...,None]
    a=a+np.array(T['glow'])[None,None,:]/255.*(np.exp(-(r/0.22)**2)*0.20)[...,None]
    v=1-np.clip(r*1.5,0,1)**2*0.8; a=a*v[...,None]
    img=Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).convert('RGBA')
    # accent sparks drifting up
    sp=Image.new('RGBA',(OW,OH),(0,0,0,0)); d=ImageDraw.Draw(sp)
    for i in range(80):
        rg=np.random.default_rng(i); x=rg.random()*OW; y=(rg.random()*OH-tl*(20+30*rg.random()))%OH; s=1+3*rg.random()
        d.ellipse((x-s,y-s,x+s,y+s),fill=T['accent']+(int(80+120*rg.random()),))
    sp=sp.filter(ImageFilter.GaussianBlur(0.7)); img.alpha_composite(sp)
    return img
def title_frame(tl,brand,subject,theme,bgimg):
    img=background(bgimg,theme,tl); T=THEMES[theme]
    zoom=1.0+0.035*ease(0,4,tl)
    G1,L1,(by,bh)=text_block(brand,theme,'brand',tl,0.25,250)
    G2,L2,_=text_block(subject,theme,'subject',tl,1.35,440)
    # accent rule between brand and subject
    rl=Image.new('RGBA',(OW,OH),(0,0,0,0)); d=ImageDraw.Draw(rl); p=ease(1.0,1.5,tl); w=int(340*p)
    d.line([(OW/2-w,350),(OW/2+w,350)],fill=T['accent']+(int(220*p),),width=3); d.ellipse((OW/2-6,344,OW/2+6,356),fill=T['accent']+(int(255*p),))
    txt=Image.new('RGBA',(OW,OH),(0,0,0,0))
    for l in (G1,G2,rl,L1,L2): txt.alpha_composite(l)
    # light sweep over the text
    sw=ease(2.0,3.2,tl)
    if 0<sw<1:
        xx=np.arange(OW)[None,:]; band=np.exp(-((xx-(-200+sw*1700))/90.)**2); a=np.asarray(txt).astype(float); a[...,:3]=np.clip(a[...,:3]+band[...,None]*110*(a[...,3:4]/255),0,255); txt=Image.fromarray(a.astype('uint8'),'RGBA')
    img.alpha_composite(txt)
    if zoom>1.0001:
        cw,ch=OW/zoom,OH/zoom; img=img.crop((int((OW-cw)/2),int((OH-ch)/2),int((OW+cw)/2),int((OH+ch)/2))).resize((OW,OH),Image.LANCZOS)
    return img.convert('RGB')
