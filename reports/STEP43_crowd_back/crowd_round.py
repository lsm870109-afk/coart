# 관중 머리를 타원체 쪽으로 둥글게 다듬은 xcrowd3d.viv 복사본 만들기. 점 개수·연결은 그대로, 머리 점 좌표만 이동. 원본 무수정.
# 사용: python3 crowd_round.py <원본 xcrowd3d.viv> <둥글기 0~1> <머리배율> <다리배율> <출력 viv>
import sys,os,numpy as np
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
from crowd_parts import masks,edit
def roundify(u,s):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));st=[]
    for g in G:
        n,ok,pos,uv,idx=read(bytes(u),g);hm,lm=masks(pos,uv);new=pos.astype(np.float64).copy()
        P=pos[hm].astype(np.float64);c=P.mean(0);a=(P.max(0)-P.min(0))/2*0.9   # 타원체 반지름(축별 반폭의 0.9)
        d=(P-c)/a;r=np.linalg.norm(d,axis=1);t=c+a*d/r[:,None]                     # 중심에서 같은 방향의 타원체 표면 위치
        new[hm]=P+(t-P)*s
        st.append((float((r.std()/r.mean())),float((np.linalg.norm((new[hm]-c)/a,axis=1)).std()/np.linalg.norm((new[hm]-c)/a,axis=1).mean())))
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes()
    return bytes(u),st
if __name__=='__main__':
    src,rs,hs,ls,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    for x in E:
        if x[0] in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            if hs!=1 or ls!=1:u,_=edit(u,hs,ls)
            nu,st=roundify(u,rs);print(x[0],'모양',len(st),'머리 점 반지름 편차(평균 대비) 전 → 후',round(np.mean([a for a,b in st]),3),'→',round(np.mean([b for a,b in st]),3))
            x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
