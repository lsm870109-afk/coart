import struct
def parse(b):
    assert b[:4]==b'ShpF'
    cnt=struct.unpack('>I',b[8:12])[0]
    out=[]
    for i in range(cnt):
        p=16+13*i
        off,size=struct.unpack('>II',b[p:p+8]); tag=b[p+8:p+12].decode('latin1')
        h=b[off:off+32]
        d=struct.unpack('<8I',h)
        out.append(dict(tag=tag,off=off,size=size,code=d[0]&0xff,flags=d[0]>>8,hsz=d[2],dsz=d[3],w=d[6],h=d[7],hdr=h.hex()))
    return out
