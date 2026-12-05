def refdec(b):
    fl=b[0];assert b[1]==0xFB
    p=2;n=4 if fl&0x80 else 3
    if fl&1:p+=n
    size=int.from_bytes(b[p:p+n],'big');p+=n
    out=bytearray()
    def lits(k):
        nonlocal p
        out.extend(b[p:p+k]);p+=k
    def copy(l,o):
        for _ in range(l):out.append(out[-o])
    while p<len(b):
        c=b[p];p+=1
        if c<0x80:
            c1=b[p];p+=1;lits(c&3);copy(((c&0x1c)>>2)+3,((c&0x60)<<3)+c1+1)
        elif c<0xc0:
            c1=b[p];c2=b[p+1];p+=2;lits(c1>>6);copy((c&0x3f)+4,((c1&0x3f)<<8)+c2+1)
        elif c<0xe0:
            c1,c2,c3=b[p],b[p+1],b[p+2];p+=3;lits(c&3);copy(((c&0x0c)<<6)+c3+5,((c&0x10)<<12)+(c1<<8)+c2+1)
        elif c<0xfc:lits(((c&0x1f)<<2)+4)
        else:lits(c&3);break
    assert len(out)==size,(len(out),size)
    return bytes(out)
