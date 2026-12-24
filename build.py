import numpy as np, subprocess, wave, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS,D=1080,1920,30,30
F='anton.woff' if os.path.exists('anton.woff') else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
src=Image.open('thumb.jpg').convert('RGB')
# fundo: ceu da propria arte, desfocado
bg=src.crop((830,0,1235,720)).resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(40)).point(lambda v:int(v*.42))
# arte da Terra com borda suave
S=1120
art=src.crop((625,108,1170,653)).resize((S,S),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
y,x=np.mgrid[0:S,0:S]; r=np.hypot(x-S/2,y-S/2)/(S/2)
mask=Image.fromarray((np.clip((1-r)/.22,0,1)*255).astype(np.uint8))
logo=src.crop((28,515,248,695)).resize((308,252),Image.LANCZOS)
ly,lx=np.mgrid[0:252,0:308]
edge=np.clip(np.minimum.reduce([lx,307-lx,ly,251-ly])/30,0,1)[...,None]
def text(lines,size,color,glow,cy,maxw=940):
    f=ImageFont.truetype(F,size)
    while max(f.getlength(t) for t in lines)>maxw: size-=2; f=ImageFont.truetype(F,size)
    lay=Image.new('RGBA',(W,H)); g=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay); dg=ImageDraw.Draw(g)
    lh=int(size*1.28); top=cy-lh*len(lines)/2
    for i,t in enumerate(lines):
        p=(W/2,top+lh*i+lh/2)
        dg.text(p,t,font=f,fill=glow,anchor='mm',stroke_width=6,stroke_fill=glow)
        d.text(p,t,font=f,fill=color,anchor='mm',stroke_width=2,stroke_fill=(10,5,25))
    return Image.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)),lay)
GOLD=(255,200,60,255); WH=(255,255,255,255); PU=(150,70,255,255); OR=(255,160,30,170)
title=Image.alpha_composite(text(['7,83 Hz'],250,GOLD,OR,285),text(['BATIMENTO DA TERRA'],90,WH,PU,480))
caps=[(0.3,6,['A TERRA TEM UM PULSO','E ELE VIBRA EM 7,83 Hz']),
      (6,12,['É A RESSONÂNCIA','SCHUMANN']),
      (12,18,['COLOQUE OS FONES','E FECHE OS OLHOS']),
      (18,23.5,['RESPIRE FUNDO','E DESACELERE']),
      (23.5,30,['VÍDEO COMPLETO: 3 HORAS','NO CANAL ZEN HERTZ LAB'])]
caps=[(a,b,text(l,76,WH,PU,1420,900)) for a,b,l in caps]
# audio: batida binaural 7,83 Hz + cama suave
sr=48000; t=np.arange(sr*D)/sr; s=lambda f:np.sin(2*np.pi*f*t)
pad=(s(100)*.5+s(150)*.22+s(300)*.08)*(.8+.2*np.sin(2*np.pi*t/8))
L=s(200)*.45+pad*.5; R=s(207.83)*.45+pad*.5
env=np.clip(t/2,0,1)*np.clip((D-t)/2.5,0,1)
a=(np.stack([L*env,R*env],1)*.55*32767).astype(np.int16)
with wave.open('audio.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.tobytes())
def frame(tm):
    im=bg.copy()
    z=1+.07*tm/D+.012*np.sin(2*np.pi*tm/8); n=int(S*z)
    im.paste(art.resize((n,n),Image.BICUBIC),((W-n)//2,950-n//2),mask.resize((n,n)))
    im.paste(title,(0,0),title)
    for a0,b,c in caps:
        if a0<=tm<b:
            k=min(1,(tm-a0)/.4,(b-tm)/.4 if b<D else 1)
            al=c.getchannel('A').point(lambda v:int(v*k)); im.paste(c,(0,0),al)
    reg=(386,1590,694,1842)
    under=im.crop(reg); li=ImageChops.lighter(under,logo)
    im.paste(Image.fromarray((np.asarray(li)*edge+np.asarray(under)*(1-edge)).astype(np.uint8)),reg)
    return im
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','audio.wav','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-shortest','-movflags','+faststart','short_783hz.mp4'],stdin=subprocess.PIPE)
for i in range(FPS*D): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); assert p.wait()==0
sheet=Image.new('RGB',(1350,480))
for i,tm in enumerate([2,8,14,20,27]): sheet.paste(frame(tm).resize((270,480)),(i*270,0))
sheet.save('sheet.jpg')
