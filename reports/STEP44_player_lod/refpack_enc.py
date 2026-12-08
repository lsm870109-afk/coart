def refcompress(data):
    """EA refpack(0x10FB) 압축. 해시 체인 LZ77. 반환: 헤더(10 fb + 3바이트 크기) 포함 바이트."""
    n=len(data); assert n<(1<<24)
    out=bytearray(b'\x10\xfb'+n.to_bytes(3,'big'))
    head={}; prev=[-1]*n
    lit=bytearray(); i=0
    def flush_lits(keep):
        nonlocal lit
        while len(lit)-keep>=4:
            k=min(112,((len(lit)-keep)//4)*4)
            out.append(0xE0+((k-4)>>2)); out.extend(lit[:k]); del lit[:k]
    def emit_copy(L,O):
        nonlocal lit
        flush_lits(3 if len(lit)>=3 else len(lit))
        # now len(lit)<=3 after flush? ensure
        while len(lit)>3:
            k=min(112,((len(lit)-3)//4*4) or 4); out.append(0xE0+((k-4)>>2)); out.extend(lit[:k]); del lit[:k]
        nl=len(lit); o=O-1
        if L<=10 and O<=1024:
            out.append(((o>>3)&0x60)|((L-3)<<2)|nl); out.append(o&255)
        elif L<=67 and O<=16384:
            out.append(0x80|(L-4)); out.append((nl<<6)|(o>>8)); out.append(o&255)
        else:
            l=L-5; out.append(0xC0|((o>>12)&0x10)|((l>>6)&0x0c)|nl); out.append((o>>8)&255); out.append(o&255); out.append(l&255)
        out.extend(lit); lit.clear()
    def insert(p):
        if p+4<=n:
            h=data[p:p+4]; prev[p]=head.get(h,-1); head[h]=p
    while i<n:
        bl=0;bo=0
        if i+4<=n:
            c=head.get(data[i:i+4],-1);ch=0
            while c>=0 and ch<24 and i-c<=131072:
                m=0;mx=min(1028,n-i)
                while m<mx and data[c+m]==data[i+m]: m+=1
                if m>bl: bl,bo=m,i-c
                if m==mx: break
                c=prev[c];ch+=1
        if bl>=4 and not (bl>10 and bo>16384 and bl<5) :
            L=bl
            if L>10 and bo>1024 and L<4: L=0
            if (L<=10 and bo<=1024) or (4<=L<=67 and bo<=16384) or (5<=L<=1028):
                emit_copy(L,bo)
                for p in range(i,i+L): insert(p)
                i+=L; continue
        lit.append(data[i]); insert(i); i+=1
    # 마무리: 남은 리터럴
    while len(lit)>3:
        k=min(112,((len(lit)-3)//4*4) or 4); 
        if k>len(lit): k=len(lit)//4*4
        out.append(0xE0+((k-4)>>2)); out.extend(lit[:k]); del lit[:k]
    out.append(0xFC|len(lit)) if False else out.append(0xFC+len(lit)); out.extend(lit)
    return bytes(out)
