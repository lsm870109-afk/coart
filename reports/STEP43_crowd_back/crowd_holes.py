"""관중 모델 한 모양의 열린 가장자리(삼각형 1개만 쓰는 변)를 찾아 그림으로 보여준다. 읽기 전용."""
import sys,collections,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from ebo_chunks import parse
from ebo_geoms import geoms,read
def analyze(u,k):
    G=geoms(u,parse(u));n,ok,pos,uv,idx=read(u,G[k]);idx=list(idx)
    # 인덱스는 삼각형 띠(strip)로 읽는다(홀수번째는 방향 뒤집음). 퇴화 삼각형은 띠를 잇는 용도.
    tris=[((idx[i],idx[i+1],idx[i+2]) if i%2==0 else (idx[i+1],idx[i],idx[i+2])) for i in range(len(idx)-2)]
    deg=[t for t in tris if len(set(t))<3];good=[t for t in tris if len(set(t))==3]
    # 같은 위치의 점은 하나로 본다(UV 때문에 갈라진 점 합치기)
    key={};rep=[]
    for i,p in enumerate(pos):rep.append(key.setdefault(tuple(np.round(p,3)),i))
    good_w=[tuple(rep[v] for v in t) for t in good];good_w=[t for t in good_w if len(set(t))==3]
    E=collections.Counter()
    for a,b,c in good_w:
        for e in((a,b),(b,c),(c,a)):E[tuple(sorted(e))]+=1
    openE=[e for e,c in E.items() if c==1]
    return pos,good,deg,openE,uv
if __name__=='__main__':
    u=open(sys.argv[1],'rb').read();ks=[int(x) for x in sys.argv[2:]] or [0]
    fig,axs=plt.subplots(len(ks),3,figsize=(15,5*len(ks)),squeeze=False)
    for r,k in enumerate(ks):
        pos,good,deg,openE,uv=analyze(u,k)
        print('모양',k,'점',len(pos),'정상 삼각형',len(good),'퇴화',len(deg),'열린 변',len(openE),'열린 변에 쓰인 점',len({v for e in openE for v in e}))
        for c,(nm,ax) in enumerate((('앞(x,z)',(0,2)),('옆(y,z)',(1,2)),('위(x,y)',(0,1)))):
            a=axs[r,c];P=pos[:,list(ax)]
            a.add_collection(LineCollection([P[[t[0],t[1]]] for t in good]+[P[[t[1],t[2]]] for t in good]+[P[[t[2],t[0]]] for t in good],colors='#bbbbbb',linewidths=0.4))
            a.add_collection(LineCollection([P[list(e)] for e in openE],colors='#c0392b',linewidths=1.6))
            a.set_xlim(P[:,0].min()-.3,P[:,0].max()+.3);a.set_ylim(P[:,1].min()-.3,P[:,1].max()+.3);a.set_aspect('equal');a.set_title(f'모양 {k} {nm}  빨강=열린 변 {len(openE)}')
    plt.tight_layout();plt.savefig('crowd_holes.png',dpi=60)
