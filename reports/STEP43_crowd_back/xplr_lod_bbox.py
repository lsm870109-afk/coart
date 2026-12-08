"""xplrgeo의 base_lodB/C/D 모양별 BoundingInfo(실제 크기 상자)를 겹쳐 그린다. 읽기 전용."""
import sys,struct,numpy as np
from viv import read_viv
from ebo_chunks import parse
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
def boxes(u):
    e=parse(u);out=[]
    for c in e['chunks']:
        for j,t in enumerate(c['toc']):
            if t[0]=='Geometry' and j+1<len(c['toc']) and c['toc'][j+1][0]=='i8' and c['toc'][j+1][1]==40:
                v=np.frombuffer(u[c['toc'][j+1][2]:c['toc'][j+1][2]+24],'<f4');out.append(v.copy())
    return out
if __name__=='__main__':
    d=dict(read_viv(open(sys.argv[1],'rb').read())[0])
    fig,axs=plt.subplots(1,2,figsize=(13,9))
    for nm,col,lw in(('base_lodB','#2980b9',2.2),('base_lodC','#e67e22',1.4),('base_lodD','#27ae60',1.0)):
        for v in boxes(d[nm+'.ebo']):
            for a,(i,j) in zip(axs,((0,1),(2,1))):
                a.add_patch(Rectangle((v[i],v[j]),v[i+3]-v[i],v[j+3]-v[j],fill=False,ec=col,lw=lw,label=nm if v is boxes(d[nm+'.ebo'])[0] else None))
    for a,t in zip(axs,('앞 (x,y)','옆 (z,y)')):
        a.set_xlim(-3.6,3.6) if t[0]=='앞' else a.set_xlim(-0.7,1.1);a.set_ylim(-0.2,6.6);a.set_aspect('equal');a.set_title(t+'  파랑=B 주황=C 초록=D')
    plt.tight_layout();plt.savefig('xplr_lod_bbox.png',dpi=60)
