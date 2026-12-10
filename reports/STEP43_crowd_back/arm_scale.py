# 팔 길이 배율(기하 추정): 머리·다리 영역이 아니고 몸 중심에서 가로로 TH 이상 떨어진 점을 어깨 기준으로 축소. lodC만.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
from crowd_parts import masks
from bbox_fix import fix_bbox
def arms(u,s,TH=0.6):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));cnt=0
    for g in G:
        n,ok,pos,uv,idx=read(bytes(u),g);hm,lm=masks(pos,uv);new=pos.astype(np.float64).copy()
        cx=pos[hm][:,0].mean() if hm.any() else pos[:,0].mean();cy=pos[hm][:,1].mean() if hm.any() else pos[:,1].mean()
        zs=pos[hm][:,2].min()-0.4 if hm.any() else pos[:,2].max()-1
        m=~hm&~lm&(np.abs(pos[:,0]-cx)>TH);cnt+=int(m.sum())
        for sg in(-1,1):
            k=m&(np.sign(pos[:,0]-cx)==sg);piv=np.array([cx+sg*0.5,cy,zs]);new[k]=piv+(pos[k]-piv)*s
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes()
    return bytes(u),cnt
if __name__=='__main__':
    src,s,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E]
    for x in E:
        if x[0]=='crowd3d__lodC.ebo':
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1];nu,c=arms(u,s);print('팔 점',c);x[1]=refcompress(fix_bbox(nu))
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
