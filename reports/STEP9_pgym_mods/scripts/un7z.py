import struct,lzma,sys,os
class R:
    def __init__(s,b):s.b=b;s.p=0
    def u8(s):v=s.b[s.p];s.p+=1;return v
    def num(s):
        f=s.u8();m=0x80;v=0
        for i in range(8):
            if not f&m:return v|((f&(m-1))<<(8*i))
            v|=s.u8()<<(8*i);m>>=1
        return v
    def rd(s,n):v=s.b[s.p:s.p+n];s.p+=n;return v
def bits(r,n):
    a=0;m=0;o=[]
    for i in range(n):
        if m==0:a=r.u8();m=0x80
        o.append(bool(a&m));m>>=1
    return o
def digests(r,n):
    d=[True]*n if r.u8() else bits(r,n)
    for x in d:
        if x:r.rd(4)
def packinfo(r):
    pos=r.num();n=r.num();sz=[]
    while True:
        t=r.u8()
        if t==0:break
        if t==9:sz=[r.num() for _ in range(n)]
        elif t==10:digests(r,n)
    return pos,sz
def unpackinfo(r):
    assert r.u8()==11;nf=r.num();assert r.u8()==0;fs=[]
    for _ in range(nf):
        nc=r.num();cs=[]
        for _ in range(nc):
            fl=r.u8();idn=r.rd(fl&15);ni=no=1
            if fl&0x10:ni=r.num();no=r.num()
            pr=r.rd(r.num()) if fl&0x20 else b''
            cs.append((idn,pr,ni,no))
        tin=sum(c[2] for c in cs);tout=sum(c[3] for c in cs)
        bp=[(r.num(),r.num()) for _ in range(tout-1)]
        if tin-len(bp)>1:[r.num() for _ in range(tin-len(bp))]
        fs.append(dict(cs=cs,bp=bp,tout=tout))
    assert r.u8()==12
    for f in fs:f['unp']=[r.num() for _ in range(f['tout'])]
    while True:
        t=r.u8()
        if t==0:break
        if t==10:digests(r,nf)
    return fs
def substreams(r,fs):
    nums=[1]*len(fs);sizes=None
    while True:
        t=r.u8()
        if t==0:break
        if t==13:nums=[r.num() for _ in fs]
        elif t==9:
            sizes=[]
            for f,n in zip(fs,nums):
                tot=f['unp'][-1] if False else f['main'];s=[r.num() for _ in range(n-1)] if n>0 else []
                sizes+=s+([tot-sum(s)] if n>0 else [])
        elif t==10:
            cnt=sum(1 for f,n in zip(fs,nums) if n!=1)  # approx
            digests(r,sum(n for n in nums)) if False else None
    if sizes is None:
        sizes=[f['main'] for f,n in zip(fs,nums) for _ in range(1)]
    return nums,sizes
def mainsize(f):
    bound={b[1] for b in f['bp']}
    return [f['unp'][i] for i in range(f['tout']) if i not in bound][0]
def decf(f,data):
    cs=f['cs'];ins=[];k=0
    for c in cs:ins.append(k);k+=c[2]
    bound_in={b[0]:b[1] for b in f['bp']}
    i=[j for j in range(len(cs)) if ins[j] not in bound_in][0];cur=data
    while True:
        idn,pr,ni,no=cs[i]
        if idn==b'\x03\x01\x01':
            p=pr[0];ds=struct.unpack('<I',pr[1:5])[0]
            cur=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA1,dict_size=max(ds,4096),lc=p%9,lp=(p//9)%5,pb=p//45)]).decompress(cur,max_length=f['unp'][i])
        elif idn==b'\x21':
            ds=pr[0];dsz=(2|(ds&1))<<(ds//2+11)
            cur=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_LZMA2,dict_size=dsz)]).decompress(cur)
        elif idn==b'\x03\x03\x01\x03':
            cur=lzma.LZMADecompressor(format=lzma.FORMAT_RAW,filters=[dict(id=lzma.FILTER_X86)]).decompress(cur)
        elif idn==b'\x00':pass
        else:raise Exception('coder '+idn.hex())
        nxt=[b for b in f['bp'] if b[1]==i]
        # outIndex i -> consumed by coder having inIndex b[0]
        o0=sum(c[3] for c in cs[:i])
        nx=[b for b in f['bp'] if b[1]==o0]
        if not nx:break
        inn=nx[0][0];i=[j for j in range(len(cs)) if ins[j]<=inn<ins[j]+cs[j][2]][0]
    return cur
def read(path):
    b=open(path,'rb').read()
    off,sz,_=struct.unpack('<QQI',b[12:32]);h=b[32+off:32+off+sz]
    while h[0]==0x17:
        r=R(h);r.u8();pack=None
        while True:
            t=r.u8()
            if t==0:break
            if t==6:pack=packinfo(r)
            elif t==7:fs=unpackinfo(r)
        data=b[32+pack[0]:32+pack[0]+pack[1][0]];h=decf(fs[0],data)
    r=R(h);assert r.u8()==1;pack=fs=None;names=[];es=None;nums=None;sizes=None
    while True:
        t=r.u8()
        if t==0:break
        if t==4:
            while True:
                t2=r.u8()
                if t2==0:break
                if t2==6:pack=packinfo(r)
                elif t2==7:
                    fs=unpackinfo(r)
                    for f in fs:f['main']=mainsize(f)
                elif t2==8:nums,sizes=substreams(r,fs)
        elif t==5:
            nf=r.num()
            while True:
                t2=r.u8()
                if t2==0:break
                sz=r.num();d=r.rd(sz)
                if t2==17:names=d[1:].decode('utf-16le').split('\0')[:-1]
                elif t2==14:es=bits(R(d),nf)
    # unpack folders
    out={};pos=32+pack[0];pi=0;si=0;fidx=0
    nonempty=[n for i,n in enumerate(names) if not (es and es[i])]
    ni=0
    for f,n in zip(fs,nums):
        raw=b[pos:pos+pack[1][pi]];pos+=pack[1][pi];pi+=1
        data=decf(f,raw);q=0
        for _ in range(n):
            s=sizes[si];si+=1;out[nonempty[ni]]=data[q:q+s];q+=s;ni+=1
    for i,n in enumerate(names):
        if es and es[i] and n not in out:out[n]=None
    return out
if __name__=='__main__':
    o=read(sys.argv[1]);dst=sys.argv[2]
    for n,d in o.items():
        p=os.path.join(dst,n)
        if d is None:os.makedirs(p,exist_ok=True);continue
        os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(d);print(len(d),n)
