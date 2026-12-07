# EBO의 점·면 버퍼 읽기 (읽기 전용). 사용: python3 ebo_geoms.py <ebo> [-v]
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ebo_chunks import load,parse
import numpy as np
def geoms(u,e):
    G=[]
    for ci,c in enumerate(e['chunks']):
        if c['ctype']!=3:continue
        t=c['toc'];vb=[];ib=None
        for i in range(len(t)-1):
            if t[i][0]=='PCVertexBuffer':vb.append((t[i+1][1],t[i+1][2]))
            elif t[i][0]=='PCIndexBuffer':ib=(t[i+1][1],t[i+1][2]);
            if t[i][0]=='PCDataBuffers' or (t[i][0]=='PCIndexBuffer'):pass
        # 점 버퍼 3개 + 면 버퍼 1개씩 묶음
        k=0;seq=[]
        for i in range(len(t)):
            if t[i][0]=='PCVertexBuffer':seq.append(('V',t[i+1]))
            elif t[i][0]=='PCIndexBuffer':seq.append(('I',t[i+1]))
        g=[];
        for kind,(nm,sz,off) in [(s[0],(s[1][0],s[1][1],s[1][2])) for s in seq]:
            g.append((kind,sz,off))
        # 3V+1I 단위로 자르기
        j=0
        while j+3<len(g):
            a,b,cc,d=g[j:j+4]
            assert [a[0],b[0],cc[0],d[0]]==['V','V','V','I'],(ci,j,[x[0] for x in g[j:j+4]])
            G.append(dict(chunk=ci,vb=[(a[1],a[2]),(b[1],b[2]),(cc[1],cc[2])],ib=(d[1],d[2])));j+=4
    return G
def read(u,g):
    (b0,o0),(b1,o1),(b2,o2)=g['vb'];n=b0//12
    ok=(b0%12==0 and b1==n*8 and b2==n*4)
    pos=np.frombuffer(u,'<f4',n*3,o0).reshape(n,3)
    uv=np.frombuffer(u,'<f4',n*2,o1).reshape(n,2) if b1==n*8 else None
    ni=g['ib'][0]//2;idx=np.frombuffer(u,'<u2',ni,g['ib'][1])
    return n,ok,pos,uv,idx
if __name__=='__main__':
    u=load(sys.argv[1]);e=parse(u);G=geoms(u,e)
    print(sys.argv[1],'모양(면 버퍼) 수',len(G))
    allp=[]
    for i,g in enumerate(G):
        n,ok,pos,uv,idx=read(u,g);allp.append(pos)
        print(f' #{i:2d} 구역{g["chunk"]:2d} 점{n:5d} 크기비 12:8:4={"예" if ok else "아니오"} 면색인 {len(idx):5d}(3의 배수 {"예" if len(idx)%3==0 else "아니오, 나머지 %d"%(len(idx)%3)}) 최대번호 {int(idx.max()) if len(idx) else -1} {"<" if len(idx) and idx.max()<n else ">="} 점수 | 위치 min {np.round(pos.min(0),2).tolist()} max {np.round(pos.max(0),2).tolist()}'+(f' uv {np.round(uv.min(0),2).tolist()}~{np.round(uv.max(0),2).tolist()}' if uv is not None else ''))
    P=np.concatenate(allp);print(' 전체 위치 min',np.round(P.min(0),2).tolist(),'max',np.round(P.max(0),2).tolist())
