import struct
def parse(b):
    """ShpF 디렉터리: [off BE4][size BE4][tag 4][이름 접미 C문자열(빈 문자열 가능)] x count"""
    assert b[:4]==b'ShpF'
    cnt=struct.unpack('>I',b[8:12])[0]; p=16; out=[]
    for i in range(cnt):
        off,size=struct.unpack('>II',b[p:p+8]); tag=b[p+8:p+12].decode('latin1'); p+=12
        q=b.index(b'\0',p); suf=b[p:q].decode('latin1'); p=q+1
        h=b[off:off+32]; d=struct.unpack('<8I',h)
        out.append(dict(tag=tag,suffix=suf,name=tag+suf,off=off,size=size,code=d[0]&0xff,flags=d[0]>>8,hsz=d[2],dsz=d[3],w=d[6],h=d[7],hdr=h.hex()))
    return out
