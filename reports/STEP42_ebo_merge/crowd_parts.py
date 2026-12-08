# 관중 3D 모델(crowd3d__lodB/lodC.ebo) 머리·다리 배율 복사본 xcrowd3d.viv 만들기. 원본 무수정.
# 사용: python3 crowd_parts.py <원본 xcrowd3d.viv> <머리배율> <다리배율> <출력 viv>
# 머리: 얼굴 영역 점, 목(머리 아래 중심) 기준 확대.  다리: 바지 영역(텍스처 좌하) 점, 엉덩이(바지 윗부분) 고정(A방식) 기준 3D 균일 축소.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
def masks(pos,uv):
    uc=uv[:,0]/0.25;vc=(uv[:,1]-0.5)/0.5
    head=(uv[:,0]<0.07)&(uv[:,1]<0.655)&(pos[:,2]>0.45*pos[:,2].max())
    leg=(uc<0.5)&(vc>=0.31)&~head
    return head,leg
def edit(u,hs,ls):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));cnt=[]
    for g in G:
        n,ok,pos,uv,idx=read(bytes(u),g);hm,lm=masks(pos,uv);new=pos.astype(np.float64).copy()
        if hm.any():
            h=pos[hm].astype(np.float64);c=np.array([h[:,0].mean(),h[:,1].mean(),h[:,2].min()],dtype=np.float64);new[hm]=c+(h-c)*hs
        if lm.any():
            l=pos[lm].astype(np.float64);top=l[:,2]>=l[:,2].max()-0.15;c=np.array([l[top,0].mean(),l[top,1].mean(),l[:,2].max()],dtype=np.float64);new[lm]=c+(l-c)*ls
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes();cnt.append((int(hm.sum()),int(lm.sum())))
    return bytes(u),cnt
if __name__=='__main__':
    src,hs,ls,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    for x in E:
        if x[0] in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            nu,cnt=edit(u,hs,ls);print(x[0],'모양',len(cnt),'머리점',min(c[0] for c in cnt),max(c[0] for c in cnt),'다리점',min(c[1] for c in cnt),max(c[1] for c in cnt))
            x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
