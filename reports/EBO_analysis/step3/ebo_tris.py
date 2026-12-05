# 4단계: 면 버퍼를 삼각형 목록 / 삼각형 띠로 해석해 비교 (읽기 전용)
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ebo_geoms import *
def as_list(idx):
    k=len(idx)//3*3;return idx[:k].reshape(-1,3)
def as_strip(idx):
    a=idx[:-2];b=idx[1:-1];c=idx[2:]
    par=(np.arange(len(a))&1)==1
    t=np.stack([a,np.where(par,c,b),np.where(par,b,c)],1)  # 홀수 번째는 순서를 뒤집어 방향 통일
    return t
def stats(pos,t):
    nd=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])
    T=t[nd];p=pos[T];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);A=np.linalg.norm(n,axis=1)/2
    live=A>1e-9;n=n[live];A=A[live]
    if len(n)==0:return dict(tri=0,deg=len(t),area=0,same=0,e=0)
    # 같은 방향 비율: 가장 많은 쪽 법선(위/아래) 비율 (평면 메시에서 정상 해석이면 1에 가까움)
    dom=np.abs(n).argmax(1)
    s=np.sign(n[np.arange(len(n)),dom]);same=max((s>0).mean(),(s<0).mean())
    el=np.linalg.norm(p[live][:,1]-p[live][:,0],axis=1).mean()
    return dict(tri=len(n),deg=len(t)-len(n),area=float(A.sum()),same=float(same),e=float(el))
if __name__=='__main__':
    u=load(sys.argv[1]);e=parse(u);G=geoms(u,e);tot=dict(L=0,S=0)
    print(sys.argv[1])
    for i,g in enumerate(G):
        n,ok,pos,uv,idx=read(u,g)
        if not ok:continue
        idx=idx.astype(np.int64);L=stats(pos,as_list(idx));S=stats(pos,as_strip(idx))
        print(f' #{i:2d} 목록: 삼각형{L["tri"]:5d} 퇴화{L["deg"]:4d} 평균변{L["e"]:6.2f} 면적{L["area"]:9.1f} 방향일치{L["same"]*100:4.0f}% | 띠: 삼각형{S["tri"]:5d} 퇴화{S["deg"]:4d} 평균변{S["e"]:6.2f} 면적{S["area"]:9.1f} 방향일치{S["same"]*100:4.0f}%')
