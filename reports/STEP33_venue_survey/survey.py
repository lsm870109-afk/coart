# 경기장 viv 한 개 조사 (읽기 전용). 사용: python3 survey.py <viv> > out/<이름>.txt
import sys,os,struct,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv
from ebo_chunks import parse
from ebo_names import names
from ebo_geoms import geoms
from refpack import refdec
dec=lambda r:refdec(r) if r[:2]==b'\x10\xfb' else r
def build(ents,al,tail):
    dirend=16+sum(8+len(n)+1 for n,_ in ents);hs=dirend+len(tail);pos=(hs+al-1)//al*al;offs=[]
    for n,b in ents:offs.append(pos);pos=(pos+len(b)+al-1)//al*al
    total=offs[-1]+len(ents[-1][1]);out=bytearray(b'BIGF'+struct.pack('<I',total)+struct.pack('>II',len(ents),hs))
    for (n,b),o in zip(ents,offs):out+=struct.pack('>II',o,len(b))+n.encode('latin1')+b'\0'
    out+=tail
    for (n,b),o in zip(ents,offs):out+=b'\0'*(o-len(out))+b
    return bytes(out)
def texn(raw):
    d=dec(raw)
    if d[:4]!=b'ShpF':return None
    cnt=struct.unpack('>I',d[8:12])[0];p=16;S=[]
    for i in range(cnt):
        p+=8;tag=d[p:p+4].decode('latin1');p+=4;q=d.index(b'\0',p);S.append((tag+d[p:q].decode('latin1')).lower());p=q+1
    return S
f=sys.argv[1];d=open(f,'rb').read();E,tail=read_viv(d);D=dict(E)
print('파일',os.path.basename(f),'크기',len(d),'항목',len(E))
al=[a for a in (128,64,32,16,8,4,2,1) if build(E,a,tail)==d]
print('배치: 정렬',al[0] if al else '재현 실패','꼬리',tail.hex(),'첫 항목 시작',struct.unpack('>I',d[16:20])[0]);print('항목 순서가 이름순:',[n for n,_ in E]==sorted(n for n,_ in E))
print('--- 항목 ---')
for n,b in E:print(f'  {n:<34}{len(b):>9}  {"압축" if b[:2]==b"\x10\xfb" else "원본"}  {b[:4]!r}')
pre=sorted({n[:-7] for n in D if n.endswith('std.ebo') and not n.endswith(('_trans.ebo',))})
print('--- 경기장 이름 후보(…std.ebo):',pre)
for p in pre:
    mem=[n for n in D if n.startswith(p)]
    print(f'=== {p}: 이름이 {p}로 시작하는 항목 {len(mem)}개; 나머지 {len(D)-len(mem)}개:',[n for n in D if not n.startswith(p)])
    for g in ('std','crt','bbd'):
        n=p+g+'.ebo'
        if n not in D:print(f'  {n}: 없음');continue
        u=dec(D[n])
        try:
            e=parse(u);N=names(u,e);G=geoms(u,e)
            mats=[m['mat'].lower() for r in N for m in r['mats']]
            tex=set()
            for fn in (p+g+'.fsh',p+g+'_vram.fsh'):
                if fn in D:
                    t=texn(D[fn]);tex|=set(t or [])
            sz=struct.unpack('<I',u[8:12])[0]
            print(f'  {n}: 모양 {len(G)}개 재질 {len(mats)}개(서로 다른 {len(set(mats))}) 텍스처 {len(tex)}개 | 재질 중 텍스처 이름 있음 {sum(m in tex for m in mats)}/{len(mats)} | 못 찾음 {sorted({m for m in mats if m not in tex})} | 머리말크기==길이 {sz==len(u)}')
        except Exception as ex:print(f'  {n}: 읽기 실패 {ex!r}')
    print('  .o 파일:',{n:len(D[n]) for n in D if n.endswith('.o')})
print('--- 짝 없는 .fsh/.ebo ---',[n for n in D if n.endswith(('.fsh','.ebo')) and not any(n.startswith(p) for p in pre)])
