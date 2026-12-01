import sys; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0')
import numpy as np, viv, fshparse, fshdec
from PIL import Image, ImageDraw
f='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
d=open(f,'rb').read(); E=viv.entries(d); b=viv.get(d,E,'atlacrt.fsh')
e=[x for x in fshparse.parse(b) if x['tag']=='tlga'][0]
im=fshdec.decode(b,e)[:,:,:3].astype(np.float32)   # 1024x2048
Image.fromarray(im.astype(np.uint8)).save('/tmp/claude-0/s5/orig.png')
s=2048/1400
R=lambda x0,y0,x1,y1:(int(x0*s),int(y0*s),int(x1*s),int(y1*s))
cx0,cy0,cx1,cy1=R(177,115,1223,585)
H,W=im.shape[:2]
out=im.copy()

from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(7)
H,W=im.shape[:2]
def grain(h,w,amp):
    n=rng.standard_normal((h,w)); n=gaussian_filter(n,(0.8,14)); n/= (n.std()+1e-6); return 1+amp*n
mean_in=im[170:405,940:1010].reshape(-1,3).mean(0)
src=im[int(180*s/1.4*1.0*1.0):,:][0:0]
def tilepatch(h,w):
    p=im[185:385,1034:1280]
    ph,pw=p.shape[:2]
    big=np.concatenate([p,p[:,::-1]],1); big=np.concatenate([big,big[::-1]],0)
    ry=(h//(2*ph))+1; rx=(w//(2*pw))+1
    return np.tile(big,(ry,rx,1))[:h,:w]
def fill(box,feather=6):
    x0,y0,x1,y1=box; h,w=y1-y0,x1-x0
    new=tilepatch(h,w)
    m=np.zeros((h,w),np.float32); m[feather:-feather,feather:-feather]=1; m=gaussian_filter(m,feather/2)[...,None]
    out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-m)+new*m
out=im.copy()
for bx in [R(548,278,852,424),R(498,138,646,196),R(754,492,898,552),R(1064,190,1156,250),R(241,450,336,512)]: fill(bx)
lx=int(700*s)
ref=im[int(160*s):int(260*s),lx-2:lx+3].mean(0)
out[int(283*s):int(418*s),lx-2:lx+3]=ref
cx0,cy0,cx1,cy1=R(177,115,1223,585)
def hsv_adjust(a,sat,val):
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('HSV'); h=np.array(img).astype(np.float32)
    h[...,1]*=sat; h[...,2]=np.clip(h[...,2]*val,0,255)
    return np.array(Image.fromarray(h.astype(np.uint8),'HSV').convert('RGB')).astype(np.float32)
oak=np.array([212,185,152],np.float32)
L=out.mean(2,keepdims=True)
wm=((out[...,0]-out[...,2])>35).astype(np.float32)
Lm=(gaussian_filter(L[...,0]*wm,40)/(gaussian_filter(wm,40)+1e-3))[...,None]
rel=L/(Lm+1e-6)
rel=np.clip(1+0.55*(rel-1),0.8,1.15)
wood=oak*rel
final=wood.copy()
bg=np.array([104,118,138],np.float32)
yy,xx=np.mgrid[0:H,0:W]
outside=~((xx>=cx0)&(xx<=cx1)&(yy>=cy0)&(yy<=cy1))
og=grain(H,W,0.018)[...,None]
final[outside]=(bg*og)[outside]
kb=(out[...,2]>out[...,0]+25)&(out.mean(2)<120)
ky0,ky1=int(275*s),int(425*s)
kb_zone=(yy>=ky0)&(yy<=ky1)&(((xx>=cx0)&(xx<=int(388*s)))|((xx>=int(1013*s))&(xx<=cx1)))
final[kb&kb_zone]=bg*0.92
ln=kb&(~kb_zone)&(~outside)
import cv2
lnm=ln.astype(np.uint8)
grow=cv2.dilate(lnm,np.ones((3,3),np.uint8),iterations=1)
base=cv2.inpaint(np.clip(final,0,255).astype(np.uint8),grow*255,3,cv2.INPAINT_TELEA).astype(np.float32)
# 소프트 알파: 원본 라인의 어두움 -> 알파, 약간 얇게
lum=out.mean(2)
al=np.clip((150-lum)/90,0,1)*(grow>0)
al=gaussian_filter(al,0.6)
al=np.clip((al-0.30)/0.55,0,1)*0.92*(grow>0)
col=np.array([80,92,114],np.float32)
final=base*(1-al[...,None])+col*al[...,None]
final=np.where((grow[...,None]>0),final,final)
wl=(out.min(2)>185)&(~outside)
final[wl]=np.array([232,230,222],np.float32)
res=np.clip(final,0,255).astype(np.uint8)
from PIL import ImageDraw
SS=4;big=Image.fromarray(res).resize((W*SS,H*SS),Image.LANCZOS);dr=ImageDraw.Draw(big)
ccx,ccy,rr=1024.5*SS,512*SS,97.7*SS
dr.ellipse((ccx-rr,ccy-rr,ccx+rr,ccy+rr),outline=(78,90,112),width=int(2.4*SS))
res=np.array(big.resize((W,H),Image.LANCZOS))
Image.fromarray(res).save("/tmp/claude-0/s5/tlga_H_nologo.png")

