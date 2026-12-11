# 사용자가 Rhino에서 고친 관중 OBJ(0번 모양, rev3)를 lodC 78개 모양에 적용.
# 머리: OBJ의 머리 면(UV 얼굴칸)을 0번 머리 기준 좌표로 바꿔 각 모양의 머리 위치·방향·크기에 배치(수정된 방향·위치 그대로)
# 몸/다리: 부위별 배율 (0번 모양에서 읽은 값). 마지막에 전체를 D만큼 내림.
# 사용: python3 crowd_from_obj3.py <원본 xcrowd3d.viv> <rev3.obj> <내림 D> <출력 viv> <스컬프트 OBJ ed085c55>
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_crowd_rebuild import split_model,build
from crowd_parts import masks
from crowd_head_subdiv import decode_strip,stripify
from bbox_fix import fix_bbox
# 부위별 배율 (rev3 vs 머리2.5 원본, 0번 모양 기준)
TZ,TY,TZB=0.745,0.676,0.19      # 몸·팔: 높이배율, 앞뒤배율(앞뒤 최대 고정), 바닥 이동
LZ,LTOP,LX,LY=0.60,0.31,0.68,0.554   # 다리: 높이배율, 윗면 내림, 가로배율, 앞뒤배율(앞뒤 최대 고정)
HSC=1.543;LSC=1.0
def head_mask(pos,uv):
    hm,_=masks(pos.astype('<f4'),uv.astype('<f4'))
    return hm|((uv[:,0]<0.0745)&(uv[:,1]>0.495)&(uv[:,1]<0.66)&(pos[:,2]>0.45*pos[:,2].max()))
def head_frame(x):
    n=len(x['pos'])//12;pos=np.frombuffer(x['pos'],'<f4').reshape(n,3).astype(np.float64);uv=np.frombuffer(x['uv'],'<f4').reshape(n,2).astype(np.float64)
    hm=head_mask(pos,uv);H=pos[hm];hc=H.mean(0);zmin=H[:,2].min()
    X=np.c_[H,np.ones(len(H))];cu=np.linalg.lstsq(X,uv[hm,0],rcond=None)[0][:3];a=cu[:2]/np.linalg.norm(cu[:2])
    fwd=-np.array([-a[1],a[0]]);th=np.arctan2(fwd[1],fwd[0])-np.pi/2
    R=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]])
    od=H.max(0)-H.min(0);vol=np.prod(od*1.8*0.9)*HSC
    return dict(pos=pos,uv=uv,hm=hm,hc=hc,zmin=zmin,R=R,vol=vol,n=n)
def load_head(obj):
    V=[];VT=[];F=[]
    for l in open(obj,errors='ignore'):
        t=l.split()
        if not t:continue
        if t[0]=='v':V.append([float(a) for a in t[1:4]])
        elif t[0]=='vt':VT.append([float(a) for a in t[1:3]])
        elif t[0]=='f':F.append([[int(b) for b in (a.split('/')+['0'])[:2]] for a in t[1:]])
    V=np.array(V);VT=np.array(VT);idx={};P=[];U=[];T=[]
    for fc in F:
        uvs=[VT[vt-1] for v,vt in fc]
        if not all(u[0]<0.0745 and 0.495<u[1]<0.66 for u in uvs):continue
        tri=[]
        for (v,vt) in fc[:3]:
            k=(v,vt)
            if k not in idx:idx[k]=len(P);P.append(V[v-1]);U.append(VT[vt-1])
            tri.append(idx[k])
        T.append(tuple(tri))
    return np.array(P),np.array(U),T
HAIR_UV=(0.037,0.504)   # 얼굴 칸 맨 위쪽 머리카락(어두운) 부분 — 뒤통수가 얼굴 그림을 되풀이하지 않게
BACK_D=float(os.environ.get('BACK_D','-0.15'))   # 앞쪽 방향 깊이(−1~1)가 이보다 뒤인 면은 머리카락 UV로
def hair_back(P,U,T):
    fm=(abs(U[:,0]-0.037)<0.012)&(abs(U[:,1]-0.58)<0.03)
    fd=P[fm].mean(0)-P.mean(0);fd[2]=0;fd/=np.linalg.norm(fd);d=(P-P.mean(0))@fd;ext=np.abs(d).max()   # 높이 성분은 빼고 수평 앞쪽만
    P2=list(P);U2=list(U);T2=[];cache={};nb=0
    for a,b,c in T:
        if ((d[a]+d[b]+d[c])/3)/ext<BACK_D:
            tri=[]
            for v in (a,b,c):
                if v not in cache:cache[v]=len(P2);P2.append(P[v]);U2.append(np.array(HAIR_UV))
                tri.append(cache[v])
            T2.append(tuple(tri));nb+=1
        else:T2.append((a,b,c))
    print('뒤통수 면',nb,'/',len(T),'(전방축',fd.round(2),')')
    return np.array(P2),np.array(U2),T2
def orient(P,T,c):
    s=0
    for a,b,d in T:
        nn=np.cross(P[b]-P[a],P[d]-P[a]);s+=np.sign(nn@((P[a]+P[b]+P[d])/3-c))
    return s
def apply(sh,tpl,D):
    PL,UL,TL,loc0=tpl;ds=[]
    for x in sh:
        f=head_frame(x);pos,uv,hm=f['pos'],f['uv'],f['hm'];hv=set(np.nonzero(hm)[0].tolist())
        tris=decode_strip(np.frombuffer(x['idx'],'<u2'));head_t=[t for t in tris if all(v in hv for v in t)];other=[t for t in tris if not all(v in hv for v in t)]
        col=x['col'];s=(f['vol']/loc0['vol'])**(1/3)*loc0['s']
        W=(PL*s)@f['R'].T+np.array([f['hc'][0],f['hc'][1],f['zmin']-0.02])
        Fn=list(TL)
        if orient(pos,head_t,f['hc'])*orient(W,Fn,W.mean(0))<0:Fn=[(a,c,b) for a,b,c in Fn]
        used=sorted({v for t in other for v in t});remap={v:i for i,v in enumerate(used)}
        P=np.array([pos[v] for v in used]);U=[uv[v] for v in used];C=[bytes(col[4*v:4*v+4]) for v in used]
        # 몸·팔·다리 (머리 제외)
        hmu=head_mask(P,np.array(U));lmu=masks(P.astype('<f4'),np.array(U).astype('<f4'))[1]&~hmu;om=~lmu   # 남은 점 중 다리가 아닌 것(목 연결 점 포함)은 몸으로 같이 이동
        ztop=P[om][:,2].max();zb=P[om][:,2].min();ymx=P[om][:,1].max()
        nP=P.copy();nP[om,2]=zb+TZB+(P[om][:,2]-zb)*TZ;nP[om,1]=ymx-(ymx-P[om][:,1])*TY
        l=P[lmu];top=l[:,2].max();cx=(l[:,0].min()+l[:,0].max())/2;ly=l[:,1].max()
        nP[lmu,2]=top-LTOP-(top-l[:,2])*LZ;nP[lmu,0]=cx+(l[:,0]-cx)*LX;nP[lmu,1]=ly-(ly-l[:,1])*LY
        ccol=bytes(np.mean([np.frombuffer(bytes(col[4*v:4*v+4]),'u1') for v in hv],0).astype('u1'));base=len(nP)
        allP=np.vstack([nP,W]);allP[:,2]-=D
        allt=[(remap[a],remap[b],remap[c]) for a,b,c in other]+[(a+base,b+base,c+base) for a,b,c in Fn]
        assert len(allP)<65536
        x['pos']=allP.astype('<f4').tobytes();x['uv']=np.array(U+list(UL),'<f4').tobytes();x['col']=b''.join(C)+ccol*len(W);x['idx']=np.array(stripify(allt),'<u2').tobytes();ds.append(len(allP)-f['n'])
    return ds
if __name__=='__main__':
    src,obj,D,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
    assert os.path.abspath(src)!=os.path.abspath(out)
    P3,U3,T3=load_head(obj);print('머리 점',len(P3),'면',len(T3))
    if os.environ.get('BACK_HAIR','1')=='1':P3,U3,T3=hair_back(P3,U3,T3)
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E]
    for x in E:
        if x[0]!='crowd3d__lodC.ebo':continue
        u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1];e,sh,t=split_model(u)
        f0=head_frame(sh[0]);s0=1.0   # 기준 배율: 0번 머리 부피 기준 s0=1 로 두고 상대값 사용
        t0=np.array([f0['hc'][0],f0['hc'][1],f0['zmin']-0.02])
        # OBJ 머리 크기 s0는 제작 시 쓴 값(스컬프트 기준)과 같게: 0번에서 s=1.104 였으나 여기서는 상대 배율만 중요(국소좌표를 s0로 나눠 저장)
        from crowd_head_replace import load_obj
        Vs,_=load_obj(sys.argv[5]);S0=(f0['vol']/np.prod(Vs.max(0)-Vs.min(0)))**(1/3);print('0번 머리 크기배율',round(S0,3))
        PL=((P3-t0)@f0['R'])/S0
        tpl=(PL,U3,T3,dict(vol=f0['vol'],s=S0))
        ds=apply(sh,tpl,D);print('점 변화',min(ds),max(ds));x[1]=refcompress(fix_bbox(build(e,sh,t,u)))
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
