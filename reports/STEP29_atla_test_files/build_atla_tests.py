# atla.viv 시험 파일 만들기 (원본은 읽기만 함). 사용: python3 build_atla_tests.py <원본 atla.viv> <새 atla.viv(내 atlacrt.fsh)> <pgym2.viv> <출력폴더>
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv
def build_atla(ents,al=16,tail=b'\0\0\0'):
    dirend=16+sum(8+len(n)+1 for n,_ in ents);hs=dirend+len(tail);pos=(hs+al-1)//al*al;offs=[]
    for n,b in ents:offs.append(pos);pos=(pos+len(b)+al-1)//al*al
    total=offs[-1]+len(ents[-1][1]);out=bytearray(b'BIGF'+struct.pack('<I',total)+struct.pack('>II',len(ents),hs))
    for (n,b),o in zip(ents,offs):out+=struct.pack('>II',o,len(b))+n.encode('latin1')+b'\0'
    out+=tail
    for (n,b),o in zip(ents,offs):out+=b'\0'*(o-len(out))+b
    return bytes(out)
if __name__=='__main__':
    orig,new,pg,outd=sys.argv[1:5]
    d=open(orig,'rb').read();E,tail=read_viv(d);O=dict(E);order=[n for n,_ in E]
    assert build_atla(E,16,tail)==d,'원본 배치를 그대로 재현하지 못함'
    print('원본 atla.viv 재조립: 바이트 동일(16바이트 정렬, 꼬리 %r)'%tail)
    # 시험 1: 원본 + 수정한 atlacrt.fsh만
    N=dict(read_viv(open(new,'rb').read())[0])
    t1=[(n,N['atlacrt.fsh'] if n=='atlacrt.fsh' else O[n]) for n in order]
    open(os.path.join(outd,'atla_test1_atlacrt_fsh만.viv'),'wb').write(build_atla(t1))
    # 시험 2: pgym2(B) 파일을 atla 이름으로
    P=dict(read_viv(open(pg,'rb').read())[0]);t2=[];rep=[];keep=[]
    for n in order:
        src='pgym'+n[4:] if n.startswith('atla') else n
        if n.startswith('atla') and src in P:t2.append((n,P[src]));rep.append((n,src))
        else:t2.append((n,O[n]));keep.append(n)
    open(os.path.join(outd,'atla_test2_pgym2이름바꿈.viv'),'wb').write(build_atla(t2))
    print('시험2 교체 %d개:'%len(rep));[print('  %-24s ← %s'%r) for r in rep]
    print('시험2 원본 유지 %d개:'%len(keep),keep)
    # 시험 3: 시험 2와 같되 atlastd_scriptorInfo.o만 원본(벤치·터널 표지 있음)으로 되돌림
    t3=[(n,O[n]) if n=='atlastd_scriptorInfo.o' else (n,b) for n,b in t2]
    open(os.path.join(outd,'atla_test3_시험2_scriptorInfo원본.viv'),'wb').write(build_atla(t3))
    print('시험3: 시험2에서 atlastd_scriptorInfo.o 1개만 원본으로 되돌림')
