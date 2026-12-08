# 관중 머리를 점·면을 늘려(삼각형 1개 → 4개) 타원체에 맞춰 둥글게 만든 xcrowd3d.viv 복사본. 원본 무수정.
# 사용: python3 crowd_head_subdiv.py <원본 xcrowd3d.viv> <둥글기 0~1> <머리배율> <다리배율> <출력 viv>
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
def subdivide_head(pos,uv,col,idx,hs_mask,s):
    tris=decode_strip(idx);P=[list(p) for p in pos.astype(np.float64)];UV=[list(x) for x in uv.astype(np.float64)];C=[bytes(col[4*i:4*i+4]) for i in range(len(pos))]
    hv=set(np.nonzero(hs_mask)[0].tolist());head_t=[t for t in tris if all(v in hv for v in t)];other=[t for t in tris if not all(v in hv for v in t)]
    Hp=np.array([P[v] for v in sorted(hv)]);c=Hp.mean(0);a=(Hp.max(0)-Hp.min(0))/2*0.9
    def proj(p):
        p=np.array(p);d=(p-c)/a;r=np.linalg.norm(d);t=c+a*d/r if r>1e-9 else p;return (p+(t-p)*s).tolist()
    for v in hv:P[v]=proj(P[v])           # 기존 머리 점도 타원체 쪽으로
    mid={};new=[]
    def m(u,v):
        k=(min(u,v),max(u,v))
        if k in mid:return mid[k]
        P.append(proj([(P[u][i]+P[v][i])/2 for i in range(3)]) if False else None)
        return None
    # 중점은 '투영 전 원래 중점'에서 투영해야 하므로 별도 처리
    orig={v:np.array(P[v]) for v in range(len(P))}
    mid={}
    def mp(u,v):
        k=(min(u,v),max(u,v))
        if k in mid:return mid[k]
        mid_pos=(orig[u]+orig[v])/2;mid_pos=proj(mid_pos) if (u in hv and v in hv) else mid_pos.tolist()
        P.append(mid_pos);UV.append([(UV[u][i]+UV[v][i])/2 for i in range(2)]);C.append(bytes((C[u][i]+C[v][i])//2 for i in range(4)));mid[k]=len(P)-1;return mid[k]
    sub=[]
    for a_,b_,c_ in head_t:
        ab,bc,ca=mp(a_,b_),mp(b_,c_),mp(c_,a_);sub+=[(a_,ab,ca),(ab,b_,bc),(ca,bc,c_),(ab,bc,ca)]
    allt=other+sub;n=len(P);assert n<65536
    return (np.array(P,dtype='<f4').tobytes(),np.array(UV,dtype='<f4').tobytes(),b''.join(C),np.array(stripify(allt),dtype='<u2').tobytes(),len(head_t),n)
def rebuild_ebo(u,s):
    e,sh,t=split_model(u);hn=0;nn=0
    for k,x in enumerate(sh):
        n=len(x['pos'])//12;pos=np.frombuffer(x['pos'],'<f4').reshape(n,3);uv=np.frombuffer(x['uv'],'<f4').reshape(n,2)
        hm,lm=masks(pos,uv);p,u2,c,i,ht,nv=subdivide_head(pos,uv,x['col'],np.frombuffer(x['idx'],'<u2'),hm,s)
        x['pos'],x['uv'],x['col'],x['idx']=p,u2,c,i;hn+=ht;nn+=nv-n
    print('  모양',len(sh),'머리 삼각형',hn,'→',hn*4,'추가된 점',nn)
    return build(e,sh,t,u)
if __name__=='__main__':
    src,s,hs,ls,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
    assert os.path.abspath(src)!=os.path.abspath(out),'원본을 덮어쓰지 않습니다'
    raw=open(src,'rb').read();E,tail=read_viv(raw);E=[list(x) for x in E]
    for x in E:
        if x[0] in('crowd3d__lodB.ebo','crowd3d__lodC.ebo'):
            u=refdec(x[1]) if x[1][:2]==b'\x10\xfb' else x[1]
            if hs!=1 or ls!=1:u,_=edit(u,hs,ls)
            print(x[0]);nu=rebuild_ebo(u,s);x[1]=refcompress(nu)
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out)
