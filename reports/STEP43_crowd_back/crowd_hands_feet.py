"""관중 모델에서 손·발 점을 찾는 마스크를 그림으로 확인한다. 읽기 전용."""
import sys,numpy as np
from viv import read_viv
from refpack import refdec
from ebo_chunks import parse
from ebo_geoms import geoms,read
from crowd_parts import masks
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
def hf_masks(pos,uv):
    z=pos[:,2];x=pos[:,0]
    foot=z<0.45
    hand=(np.abs(x)>0.8)&(z<1.75)&(z>1.2)
    return hand,foot
def tris(idx):
    t=[]
    for i in range(len(idx)-2):
        a,b,c=int(idx[i]),int(idx[i+1]),int(idx[i+2])
        if len({a,b,c})==3:t.append((a,b,c))
    return t
if __name__=='__main__':
    E,_=read_viv(open(sys.argv[1],'rb').read());u=dict((n,x) for n,x in E)['crowd3d__lodB.ebo'];u=refdec(u) if u[:2]==b'\x10\xfb' else u
    G=geoms(u,parse(u));ks=[0,20,40,60]
    fig,axs=plt.subplots(len(ks),2,figsize=(10,5*len(ks)),squeeze=False)
    for r,k in enumerate(ks):
        n,ok,pos,uv,idx=read(u,G[k]);hand,foot=hf_masks(pos,uv);head,leg=masks(pos,uv);T=tris(idx)
        print(k,'손',int(hand.sum()),'발',int(foot.sum()),'머리',int(head.sum()))
        for c,(i,j) in enumerate(((0,2),(1,2))):
            a=axs[r,c];P=pos[:,[i,j]]
            a.add_collection(LineCollection([P[[t[0],t[1]]] for t in T]+[P[[t[1],t[2]]] for t in T],colors='#cccccc',linewidths=.4))
            for m,col,nm in((head,'#2980b9','머리'),(hand,'#e67e22','손'),(foot,'#27ae60','발')):a.scatter(P[m,0],P[m,1],c=col,s=14,label=nm)
            a.set_xlim(P[:,0].min()-.2,P[:,0].max()+.2);a.set_ylim(-.2,P[:,1].max()+.2);a.set_aspect('equal');a.set_title(f'모양{k} {"앞(x,z)" if c==0 else "옆(y,z)"}')
            if r==0 and c==0:a.legend()
    plt.tight_layout();plt.savefig('crowd_hands_feet.png',dpi=60)
