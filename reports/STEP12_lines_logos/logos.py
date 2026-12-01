import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0')
import numpy as np, viv, fshparse, fshdec
from PIL import Image, ImageDraw
d=open('/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv','rb').read();E=viv.entries(d)
def tex(fn,name):
    b=viv.get(d,E,fn); e=[x for x in fshparse.parse(b) if x['name']==name][0]; return fshdec.decode(b,e)[:,:,:3].copy()
def panel(a,tone):
    h,w=a.shape[:2]; g=np.linspace(1.06,0.94,h)[:,None,None]
    return np.clip(np.array(tone,np.float32)*g*np.ones((h,w,1)),0,255).astype(np.uint8)
def desat(a,k):
    L=a.astype(np.float32).mean(2,keepdims=True); return np.clip(L+(a-L)*k,0,255).astype(np.uint8)
jobs=[('atlacrt_vram.fsh','tend','slate'),('atlastd_vram.fsh','ban2','slate'),('atlastd_vram.fsh','bann','slate'),
      ('atlastd_vram.fsh','cban','slate'),('atlastd_vram.fsh','clth','slate'),('atlastd_vram.fsh','jt06','slate'),('atlastd_vram.fsh','vida','slate'),
      ('atlastd_vram.fsh','jumb','dark'),('atlacrt_vram.fsh','tlgb','black'),('atlacrt_vram.fsh','tnba','black'),
      ('atlastd_vram.fsh','ocan','desat'),('atlastd_vram.fsh','ousa','desat')]
before={};after={}
for fn,nm,k in jobs:
    a=tex(fn,nm);before[(fn,nm)]=a
    after[(fn,nm)]={'slate':lambda a:panel(a,(92,102,118)),'dark':lambda a:panel(a,(48,54,64)),'black':lambda a:np.zeros_like(a),'desat':lambda a:desat(a,0.3)}[k](a)
pickle.dump((before,after),open('logos.pkl','wb'))
S=Image.new('RGB',(1500,1500),(40,40,40));dr=ImageDraw.Draw(S);x=y=rh=0
for k in before:
    b,a=before[k],after[k];sc=0.25 if b.shape[1]>=1024 else 0.5 if b.shape[0]>=256 else 1 if b.shape[1]>=256 else 2
    sz=lambda im:(max(1,int(im.shape[1]*sc)),max(1,int(im.shape[0]*sc)))
    pair=Image.new('RGB',(sz(b)[0]*2+8,sz(b)[1]),(0,0,0))
    pair.paste(Image.fromarray(b).resize(sz(b),Image.NEAREST),(0,0));pair.paste(Image.fromarray(a).resize(sz(a),Image.NEAREST),(sz(b)[0]+8,0))
    if x+pair.width>1500:x=0;y+=rh+8;rh=0
    dr.text((x,y),f'{k[0][5:-4]}:{k[1]}',fill=(255,255,0));S.paste(pair,(x,y+12));x+=pair.width+14;rh=max(rh,pair.height+12)
S.crop((0,0,1500,y+rh+10)).save('logos_compare.png')
