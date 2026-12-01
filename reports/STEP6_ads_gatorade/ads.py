import sys; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0/s6'); sys.path.insert(0,'/tmp/claude-0')
import cv2, numpy as np, viv, vivbuild, fshparse, fshdec, fshbuild, refpack_enc
from PIL import Image, ImageDraw
SRC='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
d=open(SRC,'rb').read(); E=viv.entries(d)
def tex(fn,name):
    b=viv.get(d,E,fn); e=[x for x in fshparse.parse(b) if x['name']==name][0]; return fshdec.decode(b,e)[:,:,:3].copy()
SLATE=np.array([92,102,118],np.float32)
def plain_panel(a,tone=SLATE):
    h,w=a.shape[:2]; g=np.linspace(1.06,0.94,h)[:,None,None]
    return np.clip(tone*g*np.ones((h,w,1)),0,255).astype(np.uint8)
def rowmedian(a):
    m=np.median(a,axis=1,keepdims=True); return np.repeat(m,a.shape[1],1).astype(np.uint8)
def desat(a,k):
    L=a.astype(np.float32).mean(2,keepdims=True); return np.clip(L+(a-L)*k,0,255).astype(np.uint8)
def inpaint(a,mask,rad=4,grow=2):
    m=(mask.astype(np.uint8)*255)
    if grow: m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=grow)
    return cv2.inpaint(np.ascontiguousarray(a),m,rad,cv2.INPAINT_TELEA)
def remove_g(a,box,thr):
    x0,y0,x1,y1=box; r=a.copy(); reg=r[y0:y1,x0:x1]
    mask=reg.max(2)>thr
    r[y0:y1,x0:x1]=inpaint(reg,mask,5,3); return r
def garc_fix(a):
    r=a.copy(); x0,y0,x1,y1=64,72,118,128; reg=r[y0:y1,x0:x1].astype(np.int32)
    white=reg.min(2)>130; orange=(reg[...,0]>190)&(reg[...,1]>85)&(reg[...,2]<150)&(reg[...,1]>reg[...,2]+20)
    mask=white|orange
    r[y0:y1,x0:x1]=inpaint(r[y0:y1,x0:x1],mask,4,2)
    return desat(r,0.15)
T={}   # (fsh,name)->new rgb
jobs=[('atlastd_vram.fsh','adbd','panel'),('atlastd.fsh','odrn','panel'),('atladorna.fsh','odrn','panel'),
      ('atlastd.fsh','phar','panel'),('atlastd_vram.fsh','psgn','panel'),('atlastd_vram.fsh','wcolCart','median'),
      ('atlastd_vram.fsh','garc','garc'),('atlastd.fsh','garc','garc'),
      ('atlastd_vram.fsh','tbaj','chair'),('atlastd_vram.fsh','tbak','chair')]
before={};after={}
for fn,nm,kind in jobs:
    a=tex(fn,nm); before[(fn,nm)]=a
    if kind=='panel': n=plain_panel(a)
    elif kind=='median': n=desat(rowmedian(a),0.3)
    elif kind=='garc': n=garc_fix(a)
    else:
        h,w=a.shape[:2]; n=remove_g(a,(int(w*.2),int(h*.1),int(w*.8),int(h*.62)),70) if (w,h)==(128,128) else a
    after[(fn,nm)]=n
import pickle; pickle.dump((before,after),open('/tmp/claude-0/s7/ads.pkl','wb'))
# 비교 시트
S=Image.new('RGB',(1500,2400),(40,40,40)); dr=ImageDraw.Draw(S); x=0;y=0;rh=0
for k in before:
    b,a=before[k],after[k]; sc=2 if b.shape[1]<=128 else 1
    pair=Image.new('RGB',(b.shape[1]*sc*2+8,b.shape[0]*sc),(0,0,0))
    pair.paste(Image.fromarray(b).resize((b.shape[1]*sc,b.shape[0]*sc),Image.NEAREST),(0,0)); pair.paste(Image.fromarray(a).resize((a.shape[1]*sc,a.shape[0]*sc),Image.NEAREST),(b.shape[1]*sc+8,0))
    if x+pair.width>1500: x=0;y+=rh+18;rh=0
    dr.text((x,y),f'{k[0][:-4]}:{k[1]}',fill=(255,255,0)); S.paste(pair,(x,y+14)); x+=pair.width+12; rh=max(rh,pair.height+14)
S.crop((0,0,1500,y+rh+20)).save('/tmp/claude-0/s7/ads_compare.png'); print('ok',y+rh)
