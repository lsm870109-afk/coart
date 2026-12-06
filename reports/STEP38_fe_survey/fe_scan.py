# fe 폴더 viv 조사 (읽기 전용). 사용: python3 fe_scan.py <viv> ... > out.txt
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv
from refpack import refdec
dec=lambda r:refdec(r) if r[:2] in (b'\x10\xfb',b'\x11\xfb') else r
def fsh_list(d):   # ShpF: 8바이트 [오프셋][크기] + 태그4 + 이름\0 반복. 항목 머리: 코드 1B, 폭·높이 u32 @+24,+28
    if d[:4]!=b'ShpF':return None
    cnt=struct.unpack('>I',d[8:12])[0];p=16;L=[]
    for i in range(min(cnt,200)):
        off,size=struct.unpack('>II',d[p:p+8]);tag=d[p+8:p+12].decode('latin1');p+=12;q=d.index(b'\0',p);nm=tag+d[p:q].decode('latin1');p=q+1
        code=d[off];w,h=struct.unpack('<II',d[off+24:off+32]);L.append(f'{nm}({code:#x} {w}x{h})')
    return L
for f in sys.argv[1:]:
    raw=open(f,'rb').read();E,tail=read_viv(raw)
    print('####',os.path.basename(f),len(raw),'항목',len(E))
    for n,b in E:
        d=dec(b);kind=d[:4]
        print(f'{n:<44}{len(b):>10}  {kind!r}')
        if kind==b'BIGF':
            try:
                I,_=read_viv(d)
                for m,c in I:
                    dd=dec(c)
                    try:fl=fsh_list(dd)
                    except Exception:fl=['(이름 읽기 실패)']
                    print(f'      └ {m:<40}{len(c):>9}  {dd[:4]!r}'+(f'  fsh {len(fl)}개: {fl[:6]}' if fl else ''))
            except Exception as ex:print('      └ 읽기 실패',ex)
