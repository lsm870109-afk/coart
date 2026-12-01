import sys,pickle; sys.path.insert(0,'/tmp/claude-0/s3'); sys.path.insert(0,'/tmp/claude-0/s6'); sys.path.insert(0,'/tmp/claude-0')
import numpy as np, viv, vivbuild, fshparse, fshdec, fshbuild, refpack_enc
from PIL import Image
SRC='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
d=open(SRC,'rb').read(); E=viv.entries(d)
before,after=pickle.load(open('/tmp/claude-0/s7/ads.pkl','rb'))
tlga=np.array(Image.open('/tmp/claude-0/s5/tlga_H_gyeongan_hs.png').convert('RGB'))
edits={'atlacrt.fsh':{'tlga':tlga}}
for (fn,nm),a in after.items(): edits.setdefault(fn,{})[nm]=a
_,cafter=pickle.load(open('/tmp/claude-0/s7/crowd.pkl','rb'))
for (fn,nm),a in cafter.items(): edits.setdefault(fn,{})[nm]=a
_,wafter=pickle.load(open('/tmp/claude-0/s7/walls.pkl','rb'))
for (fn,nm),a in wafter.items(): edits.setdefault(fn,{})[nm]=a
_,lafter=pickle.load(open('/tmp/claude-0/s7/logos.pkl','rb'))
for (fn,nm),a in lafter.items(): edits.setdefault(fn,{})[nm]=a
_,bafter=pickle.load(open('/tmp/claude-0/s7/bbd.pkl','rb'))
for nm,a in bafter.items(): edits.setdefault('atlabbd.fsh',{})[nm]=a
def psnr(a,b): m=((a.astype(float)-b.astype(float))**2).mean(); return 99 if m==0 else 10*np.log10(255**2/m)
newfsh={}
for fn,m in edits.items():
    b=viv.get(d,E,fn)
    for nm,rgb in m.items():
        b=fshbuild.replace_dxt3(b,nm,rgb[0],rgb[1]) if isinstance(rgb,tuple) else fshbuild.replace_dxt1(b,nm,rgb)
    # 검증
    for nm,rgb in m.items():
        rgb=rgb[0] if isinstance(rgb,tuple) else rgb
        e=[x for x in fshparse.parse(b) if x['name']==nm][0]; print(f'{fn}:{nm} {e["w"]}x{e["h"]} PSNR {psnr(rgb,fshdec.decode(b,e)[:,:,:3]):.1f}dB')
    assert len(b)==len(viv.get(d,E,fn)); newfsh[fn]=b
ents,hs=vivbuild.read_viv(d)
out=[]
for n,raw in ents:
    if n in newfsh: c=refpack_enc.refcompress(newfsh[n]); assert viv.refdec(c)==newfsh[n]; out.append([n,c])
    else: out.append([n,raw])
new=vivbuild.build_viv(out,hs); open('/tmp/claude-0/s7/atla_MOD_step5.viv','wb').write(new)
d2=new; E2=viv.entries(d2)
ch=[n for n in E if viv.get(d2,E2,n)!=viv.get(d,E,n)]; print('changed entries:',ch,'size',len(new),'orig',len(d))
e0,_=vivbuild.read_viv(d); e2,_=vivbuild.read_viv(new)
print('names/order same:',[a[0] for a in e0]==[a[0] for a in e2],'unchanged raw identical:',all(a[1]==b[1] for a,b in zip(e0,e2) if a[0] not in newfsh))
