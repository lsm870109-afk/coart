import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0')
import numpy as np, viv, fshparse, fshdec
from PIL import Image, ImageDraw
SRC='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
d=open(SRC,'rb').read(); E=viv.entries(d)
def tex(fn,name):
    b=viv.get(d,E,fn); e=[x for x in fshparse.parse(b) if x['name']==name][0]; return fshdec.decode(b,e)[:,:,:3].copy()
def style(a,sat,tint=0.10,con=0.9):
    f=a.astype(np.float32); L=f.mean(2,keepdims=True)
    g=L+(f-L)*sat
    m=np.clip((L-25)/30,0,1)            # 거의 검은 픽셀(키/그림자)은 보존
    g=g*(1-tint*m)+np.array([112,122,138],np.float32)*tint*m
    mid=g.mean()
    g=mid+(g-mid)*con
    return np.clip(g*m+f*(1-m)*0+g*(1-m),0,255).astype(np.uint8)
jobs=[('atlastd.fsh',f'taud{i}',0.22) for i in (1,2,3,4)]
jobs+=[('atlastd_vram.fsh',n,0.25) for n in ('scrb','scrd','scrh','scri','scrk','tcra')]
jobs+=[('atlastd_vram.fsh',n,0.30) for n in ('mediajacketa','mediajacketb','mediajackete')]
jobs+=[('atlastd_vram.fsh',n,0.55) for n in ('mediaskina','mediaskinb','mediaskind','mediaskine','mediaskinf','mediasking')]
jobs+=[('atlastd.fsh','mediaskinc',0.55)]
before={};after={}
for fn,nm,s in jobs:
    a=tex(fn,nm);before[(fn,nm)]=a;after[(fn,nm)]=style(a,s)
pickle.dump((before,after),open('/tmp/claude-0/s7/crowd.pkl','wb'))
S=Image.new('RGB',(1500,2200),(40,40,40));dr=ImageDraw.Draw(S);x=y=rh=0
for k in before:
    b,a=before[k],after[k];sc=1 if b.shape[1]>=256 else 2
    pair=Image.new('RGB',(b.shape[1]*sc*2+8,b.shape[0]*sc),(0,0,0))
    pair.paste(Image.fromarray(b).resize((b.shape[1]*sc,b.shape[0]*sc),Image.NEAREST),(0,0));pair.paste(Image.fromarray(a).resize((a.shape[1]*sc,a.shape[0]*sc),Image.NEAREST),(b.shape[1]*sc+8,0))
    if x+pair.width>1500:x=0;y+=rh+18;rh=0
    dr.text((x,y),f'{k[0][:-4]}:{k[1]}',fill=(255,255,0));S.paste(pair,(x,y+14));x+=pair.width+12;rh=max(rh,pair.height+14)
S.crop((0,0,1500,y+rh+20)).save('/tmp/claude-0/s7/crowd_compare.png')
