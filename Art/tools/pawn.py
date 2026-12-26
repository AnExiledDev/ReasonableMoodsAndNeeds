"""Draws a colonist from the game's layered textures: body, clothes, head, beard, then hat or hair."""
import os,numpy as np
from PIL import Image,ImageFilter,ImageDraw
ART=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; B=ART+'png/'; H=B+'Things/Pawn/Humanlike/'
def up(im,times=3):
    im=im.convert('RGBA'); a=np.asarray(im).astype(np.float32); a[...,:3]*=a[...,3:]/255
    ch=[Image.fromarray(a[...,i]) for i in range(4)]
    out=[]
    f=2**times
    if times==0: return im
    for c in ch:
        c=Image.fromarray(np.clip(np.asarray(c.resize((c.width*f,c.height*f),Image.BICUBIC)),0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(f*0.42))
        n=np.asarray(c).astype(np.float32)
        for k in range(7):
            u=Image.fromarray(np.clip(n,0,255).astype(np.uint8))
            lo=np.asarray(u.filter(ImageFilter.MinFilter(3))).astype(np.float32); hi=np.asarray(u.filter(ImageFilter.MaxFilter(3))).astype(np.float32)
            bl=np.asarray(u.filter(ImageFilter.GaussianBlur(f*0.7))).astype(np.float32)
            n=np.clip(n+1.1*(n-bl),lo,hi)
        out.append(np.asarray(Image.fromarray(n.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32))
    o=np.stack(out,-1); al=np.clip(o[...,3:],0,255); o[...,:3]=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0); o[...,3:]=al
    return Image.fromarray(np.clip(o,0,255).astype(np.uint8),'RGBA')
def tint(im,c):
    a=np.asarray(im).astype(np.float32).copy(); c=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    for i in range(3): a[...,i]*=c[i]
    return Image.fromarray(a.astype(np.uint8),'RGBA')
S=8
def tex(p,c,flip=False):
    im=Image.open(p)
    if im.width!=128: im=im.resize((128,128),Image.LANCZOS)
    im=tint(up(im),c); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def pawn(name,body='Male',head='Male/Male_Average_Normal',hair='Mop',skin='#e3b48c',haircol='#6b3f22',wear=(),hat=None,beard=None,face='south',mood=None,flip=False):
    d=face; W=Image.new('RGBA',(128*S,176*S)); by=48*S; hx={'south':0,'north':0,'east':8}[d]*S; hy=by-29*S
    def put(im,x,y): 
        L=Image.new('RGBA',W.size); L.paste(im,(x,y)); W.alpha_composite(L)
    put(tex(H+f'Bodies/Naked_{body}_{d}.png',skin),0,by)
    for w,c in wear: put(tex(H+f'Apparel/{w}_{body}_{d}.png',c),0,by)
    put(tex(H+f'Heads/{head}_{d}.png',skin),hx,hy)
    if mood=='rage' and d=='south':
        dr=ImageDraw.Draw(W); cx,cy=64*S,hy+66*S
        for s in(-1,1): dr.line([(cx+s*4*S,cy+3*S),(cx+s*15*S,cy-5*S)],fill=(12,8,8,255),width=int(3.4*S))
        dr.ellipse([cx-6*S,cy+11*S,cx+6*S,cy+20*S],fill=(12,8,8,255)); dr.ellipse([cx-3.6*S,cy+15*S,cx+3.6*S,cy+19*S],fill=(170,40,40,255))
    if mood=='calm' and d=='south':
        dr=ImageDraw.Draw(W); cx,cy=64*S,hy+66*S; dr.arc([cx-7*S,cy+5*S,cx+7*S,cy+16*S],25,155,fill=(12,8,8,255),width=int(1.9*S))
    if beard: put(tex(H+f'Beards/{beard}_{d}.png',haircol),hx,hy)
    if hat: put(tex(H+f'Apparel/{hat[0]}_{d}.png',hat[1]),hx,hy)
    else: put(tex(H+f'Hairs/{hair}_{d}.png',haircol),hx,hy)
    if flip: W=W.transpose(Image.FLIP_LEFT_RIGHT)
    A=W.getchannel('A').point(lambda v:0 if v<14 else v); W.putalpha(A); W=W.crop(W.getbbox()); W.save(ART+f'pawn/{name}.png'); print(name,W.size)
