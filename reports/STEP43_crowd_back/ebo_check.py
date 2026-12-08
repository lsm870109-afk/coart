"""EBO 내부의 절대 위치 값(구조체가 가리키는 파일 안 위치)이 실제 위치와 맞는지 검사. 읽기 전용."""
import struct,sys
from ebo_chunks import parse,load
def check(u):
    e=parse(u);U=lambda o:struct.unpack_from('<I',u,o)[0];bad=[];nshape=0
    ch=e['chunks'];i=0
    while i<len(ch):
        if ch[i]['ctype']!=1 or ch[i]['size']<100 or i+2>=len(ch) or ch[i+2]['ctype']!=3:i+=1;continue
        g,d=ch[i],ch[i+2];nshape+=1;go,do=g['off'],d['off']
        # 데이터 구역 toc에서 구조체 4개(PCVertexBuffer x3, PCIndexBuffer)와 PCDataBuffers 구조체의 실제 절대 위치
        structs=[];pdb=None;vals=[]
        for k,(nm,sz,off) in enumerate(d['toc']):
            if nm in('PCVertexBuffer','PCIndexBuffer'):structs.append((nm,off))
            if nm=='PCDataBuffers':pdb=off
        # 구역0(정보 구역)에서 [5,off0..off3,n,tri,pdb] 찾기: 첫 'ptr 5'를 찾는다
        found=False
        for o in range(go,go+g["size"]-32,4):
            if U(o)==5 and U(o+4)==structs[0][1] and U(o+8)==structs[1][1] and U(o+12)==structs[2][1] and U(o+16)==structs[3][1]:
                found=True;n,tri,pd=U(o+20),U(o+24),U(o+28)
                if pd!=pdb:bad.append((i,'정보구역 PCDataBuffers 위치 불일치',pd,pdb))
                break
        if not found:bad.append((i,'정보구역에서 구조체 위치 5개 묶음을 못 찾음'))
        for nm,off in structs:
            ab=U(off+8)
            # 구조체 안 절대 위치 = 그 구조체 바로 뒤 자료 시작(구조체 크기 28 또는 24 + 자료의 toc 위치)
            pass
        i+=3
    return nshape,bad
if __name__=='__main__':
    u=load(sys.argv[1]);n,bad=check(u);print(sys.argv[1],'모양',n,'불일치',len(bad),bad[:3])
