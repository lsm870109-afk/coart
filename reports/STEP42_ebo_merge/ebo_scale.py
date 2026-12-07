# 아틀라 atlastd.ebo의 일부 모양을 원점 기준 균일 축소한 복사본 viv 만들기. 구조는 그대로, 점 좌표(float)만 바꾼다. 원본 무수정.
# 사용: python3 ebo_scale.py <원본 atla.viv> <배율> <출력 viv> [--crowd]   (--crowd: atlastd_3dcrowd.o의 관중 위치도 같은 배율로 축소)
import sys,os,numpy as np
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
KEEP=set([11,13,16,20,21,47,48]+list(range(49,64))+[12,14,15,19,22,46]+[30,31])  # 교집합 28개 + 바닥 장식 30,31: 크기 그대로 둠
import struct
def scale_crowd(d,s):
    # ELF .o: .data 끝쪽에 본(bone) 기록 112바이트 x 본 수. 기록 +32(x,y,z)와 +96(x,y,z)이 위치(둘 다 곱함).
    d=bytearray(d);e_shoff,=struct.unpack_from('<I',d,32);ent,num,sx=struct.unpack_from('<HHH',d,46)
    sh=[struct.unpack_from('<10I',d,e_shoff+i*ent) for i in range(num)]
    doff,dsz=sh[1][4],sh[1][5];sym=sh[4];strt=sh[3][4]
    nb=sum(1 for i in range(sym[5]//16) if d[strt+struct.unpack_from('<I',d,sym[4]+i*16)[0]:].startswith(b'__Bone'))
    base=doff+dsz-nb*112;assert base-doff==14400 and nb==899,(base-doff,nb)
    for i in range(nb):
        for k in(32,96):
            o=base+i*112+k;x,y,z=struct.unpack_from('<3f',d,o);struct.pack_into('<3f',d,o,x*s,y*s,z*s)
    return bytes(d),nb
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
    if '--crowd' in sys.argv:
        for x in E:
            if x[0]=='atlastd_3dcrowd.o':
                u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1];nu,nb=scale_crowd(u,s);print('관중 본',nb,'개 위치 축소');x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail,16));print('저장',out)
