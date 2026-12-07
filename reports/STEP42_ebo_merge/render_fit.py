"""체육관 껍데기(빨강) + 줄인 아틀라 관중석·2층(파랑) 위치 확인용 그림. 게임 데이터가 아니라 그림만 만든다."""
import json,sys,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D=json.load(open(sys.argv[1]))
BOWL=[24,25,26,27,29,32,36,43,44]   # 5번 구역에서 바닥(30,31)을 뺀 것. 이름·위치로 추정한 목록
SC=[0.5,0.4,0.33]
def segs(sh,ax,s=1.0):
    p=np.array(sh['pos']).reshape(-1,3).copy();t=np.array(sh['tri']).reshape(-1,3)
    if len(t)==0:return np.zeros((0,2,2))
    p*=s
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);return p[:,list(ax)][e]
views=[('위에서 (x,z)',(0,2)),('정면 (x,y)',(0,1)),('옆면 (z,y)',(2,1))]
fig,axs=plt.subplots(len(SC),3,figsize=(21,5.5*len(SC)))
for r,s in enumerate(SC):
    for c,(nm,ax) in enumerate(views):
        a=axs[r,c]
        for sh in D['atla']:
            if sh['i'] in BOWL:a.add_collection(LineCollection(segs(sh,ax,s),colors='#4361ee',linewidths=0.25,alpha=0.7))
        for sh in D['pgym']:a.add_collection(LineCollection(segs(sh,ax),colors='#c0392b',linewidths=0.3,alpha=0.8))
        L=160 if c==0 else 150
        if nm.startswith('위'):a.set_xlim(-170,170);a.set_ylim(120,-120)
        elif c==1:a.set_xlim(-170,170);a.set_ylim(-3,85)
        else:a.set_xlim(-120,120);a.set_ylim(-3,85)
        a.set_aspect('equal');a.grid(alpha=0.2);a.set_title(f'아틀라 관중석·2층 {s:.2f}배  {nm}')
plt.suptitle('빨강=체육관 껍데기, 파랑=줄인 아틀라 관중석·2층(원점 기준 균일 축소)',y=0.995)
plt.tight_layout();plt.savefig('fit_scales.png',dpi=55)
