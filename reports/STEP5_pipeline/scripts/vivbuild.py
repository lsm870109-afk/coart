import struct
def read_viv(d):
    assert d[:4]==b'BIGF'
    n=struct.unpack('>I',d[8:12])[0]; hs=struct.unpack('>I',d[12:16])[0]; p=16; ents=[]
    for i in range(n):
        off,sz=struct.unpack('>II',d[p:p+8]); z=d.index(b'\0',p+8); ents.append([d[p+8:z].decode(),d[off:off+sz]]); p=z+1
    return ents,hs
def build_viv(ents,hs=None,align=16):
    """BIGF 재조립. 크기 필드는 LE(원본 규격), 항목 수/헤더 크기/오프셋/크기는 BE. 항목은 16바이트 정렬, 0으로 패딩."""
    dirsize=16+sum(8+len(n.encode())+1 for n,_ in ents)
    hdr=(dirsize+3)//4*4 if hs is None else hs
    first=(hdr+align-1)//align*align
    offs=[];pos=first
    for n,b in ents:
        offs.append(pos); pos+=len(b); pos=(pos+align-1)//align*align
    total=offs[-1]+len(ents[-1][1])
    out=bytearray(b'BIGF'+struct.pack('<I',total)+struct.pack('>II',len(ents),hdr))
    for (n,b),o in zip(ents,offs): out+=struct.pack('>II',o,len(b))+n.encode()+b'\0'
    out+=b'\0'*(first-len(out))
    for (n,b),o in zip(ents,offs):
        out+=b'\0'*(o-len(out)); out+=b
    assert len(out)==total,(len(out),total)
    return bytes(out)
