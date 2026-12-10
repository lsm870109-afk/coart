# 다리 축소 후 뜬 몸을 내려 발(최저점)을 원본 높이로 되돌림. lodC만.
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_chunks import parse
from ebo_geoms import geoms,read
from bbox_fix import fix_bbox
def drop(u,o):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));GO=geoms(bytes(o),parse(bytes(o)));ds=[]
    for g,go in zip(G,GO):
        n,ok,pos,uv,idx=read(bytes(u),g);po=read(bytes(o),go)[2]
        dz=float(pos[:,2].min()-po[:,2].min());new=pos.astype(np.float64);new[:,2]-=dz;ds.append(dz)
        off=g['vb'][0][1];u[off:off+n*12]=new.astype('<f4').tobytes()
    return bytes(u),ds
if __name__=='__main__':
    src,orig,out=sys.argv[1:4]
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E];O=dict(read_viv(open(orig,'rb').read())[0])
    d=lambda b:refdec(b) if b[:2]==b'\x10\xfb' else b
    for x in E:
        if x[0]=='crowd3d__lodC.ebo':
            nu,ds=drop(d(x[1]),d(O[x[0]]));print('내린 높이 최소/최대',round(min(ds),2),round(max(ds),2));x[1]=refcompress(fix_bbox(nu))
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
