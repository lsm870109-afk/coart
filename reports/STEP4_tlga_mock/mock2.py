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
def fill(box,feather=6):
    x0,y0,x1,y1=box; h,w=y1-y0,x1-x0
    g=grain(h,w,0.032)[...,None]
    new=mean_in*g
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
wood=hsv_adjust(out,0.42,1.04)
oak=np.array([226,205,170],np.float32)
lum=wood.mean(2,keepdims=True)/(wood.mean()+1e-6)
wood=0.55*wood+0.45*(oak*lum)
final=wood.copy()
bg=np.array([104,118,138],np.float32)
yy,xx=np.mgrid[0:H,0:W]
outside=~((xx>=cx0)&(xx<=cx1)&(yy>=cy0)&(yy<=cy1))
og=grain(H,W,0.03)[...,None]
final[outside]=(bg*og)[outside]
kb=(out[...,2]>out[...,0]+25)&(out.mean(2)<120)
ky0,ky1=int(275*s),int(425*s)
kb_zone=(yy>=ky0)&(yy<=ky1)&(((xx>=cx0)&(xx<=int(388*s)))|((xx>=int(1013*s))&(xx<=cx1)))
final[kb&kb_zone]=bg*0.92
ln=kb&(~kb_zone)&(~outside)
final[ln]=np.array([58,70,92],np.float32)
res=np.clip(final,0,255).astype(np.uint8)
Image.fromarray(res).save("/tmp/claude-0/s5/tlga_A_nologo.png")

# variant B: small ball symbol
big=Image.fromarray(res).resize((W*2,H*2),Image.LANCZOS); dr=ImageDraw.Draw(big)
cx,cy=int(700*s)*2,int(350*s)*2; r=int(34*s)*2; col=(78,92,116); w=int(3.2*s)
dr.ellipse((cx-r,cy-r,cx+r,cy+r),outline=col,width=w)
dr.line((cx-r,cy,cx+r,cy),fill=col,width=w); dr.line((cx,cy-r,cx,cy+r),fill=col,width=w)
dr.arc((cx-r*1.9,cy-r,cx+r*0.1,cy+r),-60,60,fill=col,width=w); dr.arc((cx-r*0.1,cy-r,cx+r*1.9,cy+r),120,240,fill=col,width=w)
big.resize((W,H),Image.LANCZOS).save('/tmp/claude-0/s5/tlga_B_symbol.png')
# compare sheet
a=Image.open('/tmp/claude-0/s5/orig.png').resize((1000,500)); c=Image.open('/tmp/claude-0/s5/tlga_A_nologo.png').resize((1000,500)); d2=Image.open('/tmp/claude-0/s5/tlga_B_symbol.png').resize((1000,500))
sh=Image.new('RGB',(1000,1520),(30,30,30)); sh.paste(a,(0,0)); sh.paste(c,(0,510)); sh.paste(d2,(0,1020)); sh.save('/tmp/claude-0/s5/compare.png')
