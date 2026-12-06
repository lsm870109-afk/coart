# 관중 3D 모델(crowd3d__lodB/lodC.ebo)의 머리를 키운 복사본 xcrowd3d.viv 만들기. 원본 무수정.
# 사용: python3 crowd_head.py <원본 xcrowd3d.viv> <배율> <출력 viv>   (배율 1.0=그대로)
# 머리 점 = 텍스처 칸의 얼굴 영역(u<0.07, v<0.655)에 붙은 점 중 키 0.45배 이상. 머리 아래 중심(목)을 기준으로 확대.
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
def head_mask(pos,uv):
    return (uv[:,0]<0.07)&(uv[:,1]<0.655)&(pos[:,2]>0.45*pos[:,2].max())
def scale_heads(u,s):
    u=bytearray(u);e=parse(bytes(u));G=geoms(bytes(u),e);cnt=[]
    for g in G:
        n,ok,pos,uv,idx=read(bytes(u),g)
        m=head_mask(pos,uv);cnt.append(int(m.sum()))
        if not m.any():continue
        h=pos[m];c=np.array([h[:,0].mean(),h[:,1].mean(),h[:,2].min()],dtype=np.float64)
        new=pos.copy().astype(np.float64);new[m]=c+(h-c)*s
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes()
    return bytes(u),cnt
if __name__=='__main__':
    src,s,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    for x in E:
        if x[0] in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            nu,cnt=scale_heads(u,s);print(x[0],'모양',len(cnt),'머리 점 수 최소/최대',min(cnt),max(cnt))
            x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail))
    print('저장',out)
