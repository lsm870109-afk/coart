import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0'); sys.path.insert(0,'/tmp/claude-0/s6')
import numpy as np, cv2, viv, fshparse, fshdec
from PIL import Image, ImageDraw
d=open('/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv','rb').read();E=viv.entries(d)
b=viv.get(d,E,'atlabbd.fsh')
def get(nm):
    e=[x for x in fshparse.parse(b) if x['name']==nm][0];a=fshdec.decode(b,e);return a[:,:,:3].astype(np.uint8).copy(),a[:,:,3].astype(np.uint8).copy()
SL=np.array([66,76,94],np.uint8);DK=np.array([44,52,70],np.uint8)
before={};after={}
# tbbd: 빨간 패드 + 로고(KIA/State Farm/Spalding) 제거, 남색 띠는 어두운 슬레이트
c,a=get('tbbd');before['tbbd']=c;n=c.copy()
n[8:272,:]=SL; n[0:8,0:256]=DK
n[246:326,0:132]=DK; n[485:512,:]=DK
ci=c.astype(int);red=(ci[...,0]>ci[...,1]+50)&(ci[...,0]>ci[...,2]+50)
red=cv2.dilate(red.astype(np.uint8),np.ones((3,3),np.uint8),iterations=1).astype(bool)
n[red]=SL
after['tbbd']=(n,a)
# tgls: 유리 위 NBA 로고 제거(검정), 아래 흰 부분 유지
c,a=get('tgls');before['tgls']=c;n=c.copy();n[:94,:]=0;after['tgls']=(n,a)
# shot: DAKTRONICS 글자 제거
c,a=get('shot');before['shot']=c;n=c.copy();n[:16,:]=0;after['shot']=(n,a)
# tpan: 경기장 사진 저채도 + 성조기 지움
c,a=get('tpan');before['tpan']=c;n=c.copy()
m=np.zeros(n.shape[:2],np.uint8);m[200:252,4:84]=255
n=cv2.inpaint(np.ascontiguousarray(n),m,5,cv2.INPAINT_TELEA)
f=n.astype(np.float32);L=f.mean(2,keepdims=True);f=L+(f-L)*0.25;f=f*0.85+np.array([105,117,131],np.float32)*(L/L.mean())*0.15
after['tpan']=(np.clip(f,0,255).astype(np.uint8),a)
pickle.dump((before,after),open('bbd.pkl','wb'))
S=Image.new('RGB',(1500,1000),(70,70,70));dr=ImageDraw.Draw(S);x=y=rh=0
for k in before:
    sc=0.5 if before[k].shape[1]>=512 else 2
    for im0 in (before[k],after[k][0]):
        im=Image.fromarray(im0).resize((int(im0.shape[1]*sc),int(im0.shape[0]*sc)),Image.NEAREST)
        if x+im.width>1500:x=0;y+=rh+6;rh=0
        dr.text((x,y),k,fill=(255,255,0));S.paste(im,(x,y+12));x+=im.width+10;rh=max(rh,im.height+12)
S.crop((0,0,1500,y+rh+8)).save('bbd_compare.png')
