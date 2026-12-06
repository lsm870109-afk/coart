import struct
def read_viv(d):
    assert d[:4]==b'BIGF'
    n,hs=struct.unpack('>II',d[8:16]);p=16;E=[]
    for i in range(n):
        o,s=struct.unpack('>II',d[p:p+8]);z=d.index(b'\0',p+8);E.append([d[p+8:z].decode('latin1'),d[o:o+s]]);p=z+1
    return E,d[p:hs]
def build_viv(E,trailer=b'L234\0\0\0\1',al=128):
    dirend=16+sum(8+len(n.encode('latin1'))+1 for n,_ in E);hs=dirend+len(trailer)
    pos=(hs+al-1)//al*al;offs=[]
    for n,b in E:
        offs.append(pos);pos=(pos+len(b)+al-1)//al*al
    total=offs[-1]+len(E[-1][1])
    out=bytearray(b'BIGF'+struct.pack('<I',total)+struct.pack('>II',len(E),hs))
    for (n,b),o in zip(E,offs):out+=struct.pack('>II',o,len(b))+n.encode('latin1')+b'\0'
    out+=trailer
    for (n,b),o in zip(E,offs):
        out+=b'\0'*(o-len(out));out+=b
    return bytes(out)
