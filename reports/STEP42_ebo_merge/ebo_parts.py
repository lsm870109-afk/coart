"""EBO를 머리말/덩어리 묶음/표로 나눠 다시 조립하는 읽기 시험. 원본은 수정하지 않는다."""
import struct,sys
from viv import read_viv
from refpack import refdec
U32=lambda u,o:struct.unpack_from('<I',u,o)[0]
U16=lambda u,o:struct.unpack_from('<H',u,o)[0]
def load(path,suffix='std.ebo'):
    for n,d in read_viv(open(path,'rb').read())[0]:
        if n.endswith(suffix) and '_' not in n:
            if d[0]&0xfe==0x10 and d[1]==0xfb: d=refdec(d)
            return n,bytes(d)
def split(u):
    assert u[:3]==b'EBO'
    co,usd,t24,t28,st=U32(u,16),U32(u,20),U32(u,24),U32(u,28),U32(u,32)
    nch=U16(u,36);cur=co;ch=[]
    for _ in range(nch):
        sz=U32(u,cur+16);ch.append(u[cur:cur+sz]);cur+=sz
    assert cur==usd
    return dict(head=u[:co],chunks=ch,usd=u[usd:t24],t24=u[t24:t28],t28=u[t28:st],strings=u[st:],hdr_off=(co,usd,t24,t28,st))
def join(p):
    return p['head']+b''.join(p['chunks'])+p['usd']+p['t24']+p['t28']+p['strings']
if __name__=='__main__':
    for path in sys.argv[1:]:
        n,u=load(path);p=split(u)
        print(path.split('/')[-1],n,len(u),'재조립 동일' if join(p)==u else '재조립 다름!',
              '머리말',len(p['head']),'덩어리',len(p['chunks']),'usd',len(p['usd']),'t24',len(p['t24']),'t28',len(p['t28']),'문자열',len(p['strings']))
