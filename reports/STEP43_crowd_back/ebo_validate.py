"""다시 쓴 EBO가 읽기 도구로 앞뒤가 맞는지 검사: 모양별 점/면 배열, 정보 구역의 절대 위치, t24/t28 포인터 대상."""
import struct,numpy as np
from ebo_chunks import parse
from ebo_geoms import geoms,read
from ebo_check import check
U=lambda b,o:struct.unpack_from('<I',b,o)[0];I=lambda b,o:struct.unpack_from('<i',b,o)[0]
def targets(u):
    e=parse(u);t24,t28=U(u,24),U(u,28);starts=[c['off'] for c in e['chunks']];ends=[c['off']+c['size'] for c in e['chunks']]
    def where(t):
        for i,(s,en) in enumerate(zip(starts,ends)):
            if s<=t<en:return i,t-s
        return None
    r24=[where(t24+4*i+I(u,t24+4*i)) for i in range(12,(t28-t24)//4)]
    r28=[where(t28+12*k+8+I(u,t28+12*k+8)) for k in range((U(u,32)-t28)//12)]
    return r24,r28
def validate(new,old,changed):
    ok=True;e=parse(new);G=geoms(new,e);Go=geoms(old,parse(old))
    print('모양 수',len(G),'(원본',len(Go),')')
    for k,(g,go) in enumerate(zip(G,Go)):
        n,okk,p,uv,idx=read(new,g);m,_,po,uvo,io=read(old,go)
        if k in changed:
            if not okk or int(idx.max())>=n:print(' 모양',k,'변경: 크기비/인덱스 범위 이상');ok=False
        elif not(n==m and np.array_equal(p,po) and np.array_equal(uv,uvo) and np.array_equal(idx,io)):print(' 모양',k,'변하지 않아야 하는데 달라짐');ok=False
    n,bad=check(new);print('정보 구역 위치 검사: 모양',n,'불일치',len(bad));ok&=not bad
    # 정보 구역 안 자기 위치 값(0xac,0xd0,0x110)이 그 구역 안을 가리키는지
    ch=e['chunks'];bad2=0
    for k in range(len(ch)//3):
        c=ch[3*k]
        for fo in(0xac,0xd0,0x110):
            vv=U(new,c['off']+fo)
            if not(c['off']<=vv<c['off']+c['size']):bad2+=1
    print('정보 구역 자기 위치 값 어긋남',bad2);ok&=(bad2==0)
    a24,a28=targets(old);b24,b28=targets(new);d=0
    for x,y in zip(a24+a28,b24+b28):
        if x is None or y is None or x[0]!=y[0] or (x[1]!=y[1] and x[0]%3!=2):d+=1
    print('t24/t28 포인터: 대상 구역이 달라진 것',d);ok&=(d==0)
    print('결과','통과' if ok else '실패');return ok
