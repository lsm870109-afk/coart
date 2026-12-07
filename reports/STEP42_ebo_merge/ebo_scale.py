# 아틀라 atlastd.ebo의 일부 모양을 원점 기준 균일 축소한 복사본 viv 만들기. 구조는 그대로, 점 좌표(float)만 바꾼다. 원본 무수정.
# 사용: python3 ebo_scale.py <원본 atla.viv> <배율> <출력 viv>
import sys,os,numpy as np
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
KEEP=set([11,13,16,20,21,47,48]+list(range(49,64))+[12,14,15,19,22,46]+[30,31])  # 교집합 28개 + 바닥 장식 30,31: 크기 그대로 둠
def scale(u,s):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));n_sc=0
    for i,g in enumerate(G):
        if i in KEEP:continue
        n,ok,pos,uv,idx=read(bytes(u),g);new=(pos.astype(np.float64)*s).astype('<f4')
        off=g['vb'][0][1];u[off:off+n*12]=new.tobytes();n_sc+=1
    return bytes(u),n_sc
if __name__=='__main__':
    src,s,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    assert build_viv([tuple(x) for x in E],tail,16)==raw,'원본 재현 실패'
    for x in E:
        if x[0]=='atlastd.ebo':
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            nu,n=scale(u,s);print('축소한 모양',n,'/ 64, 배율',s);x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail,16));print('저장',out)
