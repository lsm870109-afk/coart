import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0')
import numpy as np, viv, fshparse, fshdec
from PIL import Image, ImageDraw
d=open('/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv','rb').read();E=viv.entries(d)
def tex(fn,name):
    b=viv.get(d,E,fn); e=[x for x in fshparse.parse(b) if x['name']==name][0]; return fshdec.decode(b,e)[:,:,:3].copy()
TINT=np.array([105,117,131],np.float32)
def wall(a,sat=0.3,tint=0.2,bright=1.08,con=0.92):
    f=a.astype(np.float32);L=f.mean(2,keepdims=True)
    m=np.clip((L-22)/28,0,1)                      # 검은 키/그림자 보존
    g=L+(f-L)*sat
    g=g*(1-tint)+TINT*(L/(L.mean()+1e-6)).clip(0.4,1.8)*tint*1.0
    mid=g[m[...,0]>0.5].mean() if (m>0.5).any() else g.mean()
    g=(mid+(g-mid)*con)*bright
    return np.clip(g*m+f*(1-m),0,255).astype(np.uint8)
OAK=np.array([212,185,152],np.float32)
def wood(a):
    f=a.astype(np.float32);L=f.mean(2,keepdims=True);rel=np.clip(1+0.55*(L/L.mean()-1),0.75,1.2)
    return np.clip(OAK*rel,0,255).astype(np.uint8)
jobs=[]
for fn,names in {'atlastd_vram.fsh':['twal','wcon','tcon','mwal','wltb','wtbw','watb','vent','side','trai','otwl','otbl','glas','jraf','sraf','mbra','mpan','stchrcrowd','ebox','abox','bioh','cool','star','bstr','bsty','ttun','tdwl'],
                   'atlastd.fsh':['ovnl','ovnlcrowd','tbakcrowd','side','sida','sidd','tdwl','tlwl','arch','bioh','cool','brar'],
                   }.items():
    for n in names:jobs.append((fn,n,'wall'))
jobs+=[('atlacrt_vram.fsh','owod','wood'),('atlacrt_vram.fsh','pwdd','wood')]
before={};after={}
for fn,nm,k in jobs:
    a=tex(fn,nm);before[(fn,nm)]=a;after[(fn,nm)]=wall(a) if k=='wall' else wood(a)
pickle.dump((before,after),open('walls.pkl','wb'))
S=Image.new('RGB',(1600,2600),(40,40,40));dr=ImageDraw.Draw(S);x=y=rh=0
for k in before:
    b,a=before[k],after[k];sc=1 if b.shape[1]>=256 else 2 if b.shape[1]>=64 else 3
    pair=Image.new('RGB',(b.shape[1]*sc*2+8,b.shape[0]*sc),(0,0,0))
    pair.paste(Image.fromarray(b).resize((b.shape[1]*sc,b.shape[0]*sc),Image.NEAREST),(0,0));pair.paste(Image.fromarray(a).resize((a.shape[1]*sc,a.shape[0]*sc),Image.NEAREST),(b.shape[1]*sc+8,0))
    if x+pair.width>1600:x=0;y+=rh+8;rh=0
    dr.text((x,y),f'{k[0][5:-4]}:{k[1]}',fill=(255,255,0));S.paste(pair,(x,y+12));x+=pair.width+14;rh=max(rh,pair.height+12)
S.crop((0,0,1600,y+rh+10)).save('walls_compare.png');print(len(jobs))
