# 10a(1): EBO 전체 배치 확인 (읽기 전용). 사용: python3 layout_check.py <viv>...
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv
from ebo_chunks import parse
from refpack import refdec
bad=0;n=0
for f in sys.argv[1:]:
    for name,raw in read_viv(open(f,'rb').read())[0]:
        if not name.endswith('.ebo'):continue
        u=refdec(raw) if raw[1]==0xFB else raw
        if u[:4]!=b'EBO\0':continue
        try:e=parse(u)
        except Exception as ex:print(os.path.basename(f),name,'읽기 실패',ex);continue
        g=lambda o:struct.unpack('<I',u[o:o+4])[0]
        sz,co,usd,t1,t2,st=g(8),g(16),g(20),g(24),g(28),g(32);nusd=struct.unpack('<H',u[38:40])[0]
        ok=(sz==len(u),co==0x60,usd==e['chunksEnd'],t1==usd+4*nusd,t1<t2<st<=len(u))
        n+=1
        if not all(ok):bad+=1;print(os.path.basename(f),name,'어긋남',ok,'t1크기',t2-t1,'t2크기',st-t2)
print('검사한 EBO',n,'개 / 배치 가정이 어긋난 것',bad)
