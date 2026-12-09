# EBO 모양별 경계 상자(Geometry 뒤 i8 40바이트의 앞 24바이트 = min xyz, max xyz)를 실제 점 범위로 갱신
import numpy as np
from ebo_chunks import parse
from ebo_geoms import geoms,read
def fix_bbox(u):
    u=bytearray(u);G=geoms(bytes(u),parse(bytes(u)));e=parse(bytes(u));k=0;fixed=0
    for c in e['chunks']:
        for j,t in enumerate(c['toc']):
            if t[0]=='Geometry' and j+1<len(c['toc']) and c['toc'][j+1][0]=='i8' and c['toc'][j+1][1]==40:
                p=read(bytes(u),G[k])[2].astype(np.float64);o=c['toc'][j+1][2]
                u[o:o+24]=np.r_[p.min(0),p.max(0)].astype('<f4').tobytes();k+=1;fixed+=1
    assert fixed==len(G),(fixed,len(G));return bytes(u)
