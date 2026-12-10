# 관중 78개 모양의 머리를 직접 깎은 OBJ 머리로 교체한 xcrowd3d.viv 복사본. 원본 무수정.
# 사용: python3 crowd_head_replace.py <원본 xcrowd3d.viv> <머리.obj> <다리배율> <머리크기보정> <출력 viv> [얼굴 방향 부호: 기본 -1(기존 얼굴 점이 향하는 쪽), +y 지정 시 반대]
# 머리 위치: 기존 머리 점의 중심·아랫면. 방향: 기존 머리 UV 기울기로 얼굴 향하는 축을 구함. UV: 얼굴 칸에 정면 평면 투영(OBJ의 UV는 쓰지 않음).
import sys,os,numpy as np
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_crowd_rebuild import split_model,build
from crowd_parts import masks,edit
from crowd_head_subdiv import decode_strip,stripify
from bbox_fix import fix_bbox
def load_obj(f):
    v=[];F=[]
    for l in open(f):
        t=l.split()
        if t and t[0]=='v':v.append(list(map(float,t[1:4])))
        elif t and t[0]=='f':
            ids=[int(a.split('/')[0])-1 for a in t[1:]]
            for i in range(1,len(ids)-1):F.append((ids[0],ids[i],ids[i+1]))
    return np.array(v),F
NECK=set()
def replace_shape(x,V,F,hscale,front_sign):
    n=len(x['pos'])//12;pos=np.frombuffer(x['pos'],'<f4').reshape(n,3).astype(np.float64);uv=np.frombuffer(x['uv'],'<f4').reshape(n,2).astype(np.float64)
    col=x['col'];hm,_=masks(pos.astype('<f4'),uv.astype('<f4'))
    hm=hm|((uv[:,0]<0.0745)&(uv[:,1]>0.495)&(uv[:,1]<0.66)&(pos[:,2]>0.45*pos[:,2].max()))   # 얼굴 칸 가장자리(u 0.07~0.0745) 점도 머리로
    hv=set(np.nonzero(hm)[0].tolist())
    tris=decode_strip(np.frombuffer(x['idx'],'<u2'));head_t=[t for t in tris if all(v in hv for v in t)];other=[t for t in tris if not all(v in hv for v in t)]
    H=pos[hm];hc=H.mean(0);zmin=H[:,2].min()
    X=np.c_[H,np.ones(len(H))];cu=np.linalg.lstsq(X,uv[hm,0],rcond=None)[0][:3];a=cu[:2]/np.linalg.norm(cu[:2])   # u가 커지는 가로축
    fwd=front_sign*np.array([-a[1],a[0]])                      # 얼굴이 향하는 가로 방향
    th=np.arctan2(fwd[1],fwd[0])-np.pi/2                       # OBJ +y(앞) → fwd
    R=np.array([[np.cos(th),-np.sin(th),0],[np.sin(th),np.cos(th),0],[0,0,1]])
    # 크기: 기존 머리(×1.8, 타원체 0.9) 부피에 맞춤
    od=(H.max(0)-H.min(0));vol_t=np.prod(od*1.8*0.9)*hscale;vol_o=np.prod(V.max(0)-V.min(0));s=(vol_t/vol_o)**(1/3)
    ZS=float(os.environ.get('HEAD_Z','1'));c0=np.array([(V[:,0].min()+V[:,0].max())/2,(V[:,1].min()+V[:,1].max())/2,V[:,2].min()]);W=((V-c0)*s*np.array([1,1,ZS]))@R.T+np.array([hc[0],hc[1],zmin-0.02])
    # 정면 평면 투영 UV: 가로(OBJ x)·세로(z)를 얼굴 칸에 매핑
    # 목 조각(열린 모서리 위쪽)은 얼굴 칸에서 빼고, 머리 본체만 얼굴 칸 전체에 투영(목 조각은 칸 맨 아래 줄)
    zr=V[sorted(NECK)][:,2].max() if NECK else V[:,2].min()
    top=V[:,2].max();L=1-(V[:,0]-V[:,0].min())/(V[:,0].max()-V[:,0].min());Hh=np.clip((top-V[:,2])/(top-zr),0,1)
    NU=np.c_[0.002+L*0.067,0.502+Hh*0.145]
    # 면 방향: 기존 머리면이 바깥(중심에서 멀어지는 쪽)인지 새 머리도 같게
    def orient(P,T,c):
        sgn=0
        for a_,b_,c_ in T:
            nn=np.cross(P[b_]-P[a_],P[c_]-P[a_]);sgn+=np.sign(nn@((P[a_]+P[b_]+P[c_])/3-c))
        return sgn
    so=orient(pos,head_t,hc);Fn=list(F)
    if so*orient(W,Fn,W.mean(0))<0:Fn=[(a_,c_,b_) for a_,b_,c_ in Fn]
    W_=os.environ.get('HEAD_WIND','')
    if W_=='flip':Fn=[(a_,c_,b_) for a_,b_,c_ in Fn]
    if W_=='both':Fn=Fn+[(a_,c_,b_) for a_,b_,c_ in Fn]
    used=sorted({v for t in other for v in t});remap={v:i for i,v in enumerate(used)}
    P=[pos[v] for v in used];U=[uv[v] for v in used];C=[bytes(col[4*v:4*v+4]) for v in used]
    ccol=bytes(np.mean([np.frombuffer(bytes(col[4*v:4*v+4]),'u1') for v in hv],0).astype('u1'));base=len(P)
    P+=list(W);U+=list(NU);C+=[ccol]*len(W)
    allt=[(remap[a_],remap[b_],remap[c_]) for a_,b_,c_ in other]+[(a_+base,b_+base,c_+base) for a_,b_,c_ in Fn]
    assert len(P)<65536
    x['pos']=np.array(P,'<f4').tobytes();x['uv']=np.array(U,'<f4').tobytes();x['col']=b''.join(C);x['idx']=np.array(stripify(allt),'<u2').tobytes()
    return len(P)-n,s
if __name__=='__main__':
    src,obj,ls,hscale,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];fs=1 if (len(sys.argv)>6 and sys.argv[6]=='+y') else -1
    assert os.path.abspath(src)!=os.path.abspath(out)
    V,F=load_obj(obj)
    from collections import Counter
    c=Counter()
    for a_,b_,c_ in F:
        for p_,q_ in((a_,b_),(b_,c_),(c_,a_)):c[tuple(sorted((p_,q_)))]+=1
    NECK.update({i_ for e_,k_ in c.items() if k_==1 for i_ in e_});print('목 열린 점',len(NECK))
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E]
    for x in E:
        if x[0] not in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):continue
        u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
        if os.environ.get('HEAD_ONLY')=='C' and x[0].endswith('lodB.ebo'):print('lodB: 원본 그대로');continue
        if x[0].endswith('lodC.ebo') and not os.environ.get('LODC_HEAD'):u,_=edit(u,1.8,ls);u=fix_bbox(u);x[1]=refcompress(u);print('lodC: 머리 1.8·다리',ls);continue
        u,_=edit(u,1.0,ls);e,sh,t=split_model(u);ds=[]
        for k,s_ in enumerate(sh):d,sc=replace_shape(s_,V,F,hscale,fs);ds.append(d)
        print('lodB 모양',len(sh),'점 변화',min(ds),'~',max(ds),'크기배율',round(sc,3));nu=fix_bbox(build(e,sh,t,u));x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
