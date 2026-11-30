import struct
A='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/'
def entries(d):
    n=struct.unpack('>I',d[8:12])[0];p=16;e={}
    for i in range(n):
        off,sz=struct.unpack('>II',d[p:p+8]);z=d.index(b'\0',p+8);e[d[p+8:z].decode()]=(off,sz);p=z+1
    return e
def refdec(b):
    fl=b[0];assert b[1]==0xFB;p=2;n=4 if fl&0x80 else 3
    if fl&1:p+=n
    size=int.from_bytes(b[p:p+n],'big');p+=n;out=bytearray()
    while p<len(b):
        c=b[p];p+=1
        if c<0x80:
            c1=b[p];p+=1;nl=c&3;out+=b[p:p+nl];p+=nl;l=((c&0x1c)>>2)+3;o=((c&0x60)<<3)+c1+1
            for _ in range(l):out.append(out[-o])
        elif c<0xc0:
            c1=b[p];c2=b[p+1];p+=2;nl=c1>>6;out+=b[p:p+nl];p+=nl;l=(c&0x3f)+4;o=((c1&0x3f)<<8)+c2+1
            for _ in range(l):out.append(out[-o])
        elif c<0xe0:
            c1=b[p];c2=b[p+1];c3=b[p+2];p+=3;nl=c&3;out+=b[p:p+nl];p+=nl;l=((c&0x0c)<<6)+c3+5;o=((c&0x10)<<12)+(c1<<8)+c2+1
            for _ in range(l):out.append(out[-o])
        elif c<0xfc:
            nl=((c&0x1f)<<2)+4;out+=b[p:p+nl];p+=nl
        else:
            nl=c&3;out+=b[p:p+nl];p+=nl;break
    assert len(out)==size,(len(out),size)
    return bytes(out)
def get(d,e,n):
    o,s=e[n];b=d[o:o+s]
    return refdec(b) if b[1:2]==b'\xfb' else b
