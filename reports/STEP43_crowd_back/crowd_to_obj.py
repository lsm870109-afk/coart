"""관중 모델(crowd3d__lodB.ebo)의 한 모양을 OBJ로 내보낸다. 읽기 전용.
사용: python3 crowd_to_obj.py <xcrowd3d.viv> <모양번호> <출력.obj>"""
import sys,numpy as np
from viv import read_viv
from refpack import refdec
from ebo_chunks import parse
from ebo_geoms import geoms,read
from crowd_head_subdiv import decode_strip
def export(viv,k,out,name='crowd3d__lodB.ebo'):
    u=dict(read_viv(open(viv,'rb').read())[0])[name];u=refdec(u) if u[:2]==b'\x10\xfb' else u
    n,ok,pos,uv,idx=read(u,geoms(u,parse(u))[k]);T=decode_strip(np.asarray(idx))
    with open(out,'w') as f:
        f.write(f'# {viv.split("/")[-1]} 모양{k} 점{n} 삼각형{len(T)}\no shape{k}\n')
        for p in pos:f.write('v %.6f %.6f %.6f\n'%tuple(p))
        for t in uv:f.write('vt %.6f %.6f\n'%(t[0],1-t[1]))
        for a,b,c in T:f.write(f'f {a+1}/{a+1} {b+1}/{b+1} {c+1}/{c+1}\n')
    return n,len(T)
if __name__=='__main__':print(export(sys.argv[1],int(sys.argv[2]),sys.argv[3]))
