# 수정본 OBJ(0번 모양)에서 읽은 부위별 변화를 78개 모양에 적용 (lodC만). 발 내리기 없음.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
from crowd_parts import masks
from bbox_fix import fix_bbox
LZ,LTOP,LX,LY=0.674,0.31,0.80,0.63   # 다리: 높이배율, 윗면 내림, 가로배율, 앞뒤배율(앞뒤 최대 고정)
TZ,TY=0.82,0.82                      # 몸·팔: 높이·앞뒤 배율
HY=0.19                              # 머리 앞뒤 이동
def parts(u):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)))
    for g in G:
        n,ok,pos,uv,idx=read(bytes(u),g);hm,lm=masks(pos,uv);new=pos.astype(np.float64).copy()
        hm=hm|((uv[:,0]<0.0745)&(uv[:,1]>0.495)&(uv[:,1]<0.66)&(pos[:,2]>0.45*pos[:,2].max()));lm=lm&~hm;om=~hm&~lm
        p=pos.astype(np.float64)
        ztop_o=p[om][:,2].max();zb=p[om][:,2].min();ymx=p[om][:,1].max()
        new[om,2]=zb+0.05+(p[om][:,2]-zb)*TZ;new[om,1]=ymx-(ymx-p[om][:,1])*TY
        dz=ztop_o-(zb+0.05+(ztop_o-zb)*TZ)
        new[hm,2]=p[hm][:,2]-dz;new[hm,1]=p[hm][:,1]+HY
        l=p[lm];top=l[:,2].max();cx=(l[:,0].min()+l[:,0].max())/2;ly=l[:,1].max()
        new[lm,2]=top-LTOP-(top-l[:,2])*LZ;new[lm,0]=cx+(l[:,0]-cx)*LX;new[lm,1]=ly-(ly-l[:,1])*LY
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes()
    return bytes(u)
if __name__=='__main__':
    src,out=sys.argv[1:3]
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E]
    for x in E:
        if x[0]=='crowd3d__lodC.ebo':
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1];x[1]=refcompress(fix_bbox(parts(u)))
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
