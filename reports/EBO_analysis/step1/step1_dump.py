# 사용: python3 step1_dump.py <viv에서 꺼낸 .ebo 파일> (읽기 전용)
import sys,struct,re
sys.path.insert(0,__import__('os').path.dirname(__file__))
from refpack import refdec
raw=open(sys.argv[1],'rb').read()
d=refdec(raw) if raw[1]==0xFB else raw
assert d[:4]==b'EBO\0'
ver,size=struct.unpack('<2I',d[4:12]);s=struct.unpack('<4I',d[20:36])
print('압축 해제 크기',len(d),'버전',ver,'크기필드 일치',size==len(d),'본문 시작',hex(struct.unpack('<I',d[16:20])[0]))
print('표 시작 오프셋',[hex(x) for x in s],'끝',hex(len(d)))
print('u16 필드(@34..)',struct.unpack('<7H',d[34:48]))
print('문자열',[x.decode('latin1') for x in re.findall(rb'[\x20-\x7e]{3,}',d[s[3]:])])
