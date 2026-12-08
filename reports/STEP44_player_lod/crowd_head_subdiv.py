# 관중 머리를 점·면을 늘려(삼각형 1개 → 4개) 타원체에 맞춰 둥글게 만든 xcrowd3d.viv 복사본. 원본 무수정.
# 사용: python3 crowd_head_subdiv.py <원본 xcrowd3d.viv> <둥글기 0~1> <머리배율> <다리배율> <출력 viv> [분할횟수] [lodB만]
import sys,os,struct,numpy as np
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from ebo_crowd_rebuild import split_model,build
from ebo_chunks import parse
from crowd_parts import masks,edit
def decode_strip(idx):
    t=[]
    for i in range(len(idx)-2):
        a,b,c=int(idx[i]),int(idx[i+1]),int(idx[i+2])
        if len({a,b,c})<3:continue
        t.append((a,b,c) if i%2==0 else (b,a,c))
    return t
def stripify(tris):
    out=[]
    for a,b,c in tris:
        if not out:out=[a,b,c];continue
        L=len(out);cp=out[-1]
        if L%2==0:out+=[cp,a,a,b,c]
        else:out+=[cp,b,b,a,c]
    return out
import os
SHAPE=os.environ.get('CROWD_SHAPE','ell')   # ell=타원체(기본) / cyl=원통 / mix=반반
def subdivide_head(pos,uv,col,idx,hs_mask,s,levels=1):
    tris=decode_strip(idx);P=[list(p) for p in pos.astype(np.float64)];UV=[list(x) for x in uv.astype(np.float64)];C=[bytes(col[4*i:4*i+4]) for i in range(len(pos))]
    hv=set(np.nonzero(hs_mask)[0].tolist());head_t=[t for t in tris if all(v in hv for v in t)];other=[t for t in tris if not all(v in hv for v in t)]
    Hp=np.array([P[v] for v in sorted(hv)]);c=Hp.mean(0);a=(Hp.max(0)-Hp.min(0))/2*0.9
    def proj(p):
        p=np.array(p);d=(p-c)/a;r=np.linalg.norm(d);te=c+a*d/r if r>1e-9 else p
        r2=np.linalg.norm(d[:2]);tc=p.copy()                      # 원통: 수직축(z)은 두고 가로(x,y)만 타원 단면에 붙임
        if r2>1e-9:tc[:2]=c[:2]+a[:2]*d[:2]/r2
        t={'ell':te,'cyl':tc,'mix':(te+tc)/2}[SHAPE];return (p+(t-p)*s).tolist()
    for v in hv:P[v]=proj(P[v])           # 기존 머리 점도 타원체 쪽으로
    orig=None
    def mp(u,v):
        k=(min(u,v),max(u,v))
        if k in mid:return mid[k]
        mid_pos=[(P[u][i]+P[v][i])/2 for i in range(3)]
        if u in hv and v in hv:mid_pos=proj(mid_pos)
        P.append(mid_pos);UV.append([(UV[u][i]+UV[v][i])/2 for i in range(2)]);C.append(bytes((C[u][i]+C[v][i])//2 for i in range(4)));mid[k]=len(P)-1;hv.add(len(P)-1) if (u in hv and v in hv) else None;return mid[k]
    sub=head_t;nh0=len(head_t)
    for _ in range(levels):
        mid={};nxt=[]
        for a_,b_,c_ in sub:
            ab,bc,ca=mp(a_,b_),mp(b_,c_),mp(c_,a_);nxt+=[(a_,ab,ca),(ab,b_,bc),(ca,bc,c_),(ab,bc,ca)]
        sub=nxt
    allt=other+sub;n=len(P);assert n<65536
    return (np.array(P,dtype='<f4').tobytes(),np.array(UV,dtype='<f4').tobytes(),b''.join(C),np.array(stripify(allt),dtype='<u2').tobytes(),nh0,n)
def rebuild_ebo(u,s,levels=1):
    e,sh,t=split_model(u);hn=0;nn=0
    for k,x in enumerate(sh):
        n=len(x['pos'])//12;pos=np.frombuffer(x['pos'],'<f4').reshape(n,3);uv=np.frombuffer(x['uv'],'<f4').reshape(n,2)
        hm,lm=masks(pos,uv);p,u2,c,i,ht,nv=subdivide_head(pos,uv,x['col'],np.frombuffer(x['idx'],'<u2'),hm,s,levels)
        x['pos'],x['uv'],x['col'],x['idx']=p,u2,c,i;hn+=ht;nn+=nv-n
    print('  모양',len(sh),'분할',levels,'회 머리 삼각형',hn,'→',hn*4**levels,'추가된 점',nn)
    return build(e,sh,t,u)
if __name__=='__main__':
    src,s,hs,ls,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];LV=int(sys.argv[6]) if len(sys.argv)>6 else 1;BONLY=len(sys.argv)>7 and sys.argv[7]=='lodB만'
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    for x in E:
        if x[0] in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            if hs!=1 or ls!=1:u,_=edit(u,hs,ls)
            if BONLY and x[0].endswith('lodC.ebo'):print(x[0],'분할 없이 머리·다리 배율만');x[1]=refcompress(u);continue
            print(x[0]);nu=rebuild_ebo(u,s,LV);x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
