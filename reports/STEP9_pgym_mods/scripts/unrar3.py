import struct,sys,os,zlib
LBase=[0,1,2,3,4,5,6,7,8,10,12,14,16,20,24,28,32,40,48,56,64,80,96,112,128,160,192,224]
LBits=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5]
DBase=[];DBits=[];d=0
for bl,cnt in enumerate([4]+[2]*15+[14,0,12]):
    for _ in range(cnt):DBase.append(d);DBits.append(bl);d+=1<<bl
SDBase=[0,4,8,16,32,64,128,192];SDBits=[2,2,3,4,5,6,6,6]
class Huff:
    def __init__(s,lens):
        cnt=[0]*16
        for l in lens:cnt[l]+=1
        cnt[0]=0
        offs=[0]*17
        for i in range(1,16):offs[i+1]=offs[i]+cnt[i]
        s.sym=[0]*len(lens)
        o=offs[:]
        for i,l in enumerate(lens):
            if l:s.sym[o[l]]=i;o[l]+=1
        s.cnt=cnt
class BR:
    def __init__(s,d):s.d=d;s.pos=0  # bit position
    def peek(s,n):
        p=s.pos>>3;v=int.from_bytes(s.d[p:p+4].ljust(4,b'\0'),'big')
        return (v>>(32-n-(s.pos&7)))&((1<<n)-1)
    def take(s,n):v=s.peek(n);s.pos+=n;return v
    def dec(s,h):
        code=0;first=0;idx=0
        for l in range(1,16):
            code|=s.take(1);c=h.cnt[l]
            if code-c<first:return h.sym[idx+(code-first)]
            idx+=c;first+=c;first<<=1;code<<=1
        raise Exception('bad huff')
VAR=[3,3]
def unpack(data,size):
    br=BR(data);out=bytearray();old=[0,0,0,0];last=0;oldtab=[0]*404;plow=0;lrep=0
    tabs=None
    def readtables():
        nonlocal oldtab,tabs
        br.pos=(br.pos+7)&~7
        bf=br.peek(16)
        if bf&0x8000:raise Exception('PPM block unsupported')
        if not bf&0x4000:oldtab=[0]*404
        br.take(2)
        bl=[];i=0
        while i<20:
            l=br.take(4)
            if l==15:
                z=br.take(4)
                if z==0:bl.append(15);i+=1
                else:
                    z+=2
                    for _ in range(z):
                        if i<20:bl.append(0);i+=1
            else:bl.append(l);i+=1
        bd=Huff(bl);T=[0]*404;i=0
        while i<404:
            n=br.dec(bd)
            if n<16:T[i]=(n+oldtab[i])&15;i+=1
            elif n<18:
                c=br.take(3)+3 if n==16 else br.take(7)+11
                for _ in range(c):
                    if i<404:T[i]=T[i-1];i+=1
            else:
                c=br.take(3)+3 if n==18 else br.take(7)+11
                for _ in range(c):
                    if i<404:T[i]=0;i+=1
        oldtab=T[:]
        tabs=(Huff(T[:299]),Huff(T[299:359]),Huff(T[359:376]),Huff(T[376:404]))
    filters=[];flist=[];lastf=[0];oldlen={}
    def rdata(r):
        v=r.peek(16);t=v&0xc000
        if t==0:r.take(6);return (v>>10)&15
        if t==0x4000:
            if (v&0x3c00)==0:r.take(14);return 0xffffff00|((v>>2)&0xff)
            r.take(10);return (v>>6)&0xff
        if t==0x8000:r.take(2);x=r.peek(16);r.take(16);return x
        r.take(2);x=r.peek(16)<<16;r.take(16);x|=r.peek(16);r.take(16);return x
    def readvm():
        fb=br.take(8);L=(fb&7)+1
        if L==7:L=br.take(8)+7
        elif L==8:L=br.take(16)
        code=bytes(br.take(8) for _ in range(L));r=BR(code+b'\0\0\0\0')
        if fb&0x80:
            fp=rdata(r)
            if fp==0:flist.clear();oldlen.clear();fp=0
            else:fp-=1
        else:fp=lastf[0]
        lastf[0]=fp;new=fp==len(flist)
        bs=rdata(r)
        if fb&0x40:bs+=258
        start=len(out)+bs
        if fb&0x20:bl=rdata(r)
        else:bl=oldlen.get(fp,0)
        oldlen[fp]=bl
        regs=[0]*7
        if fb&0x10:
            m=r.take(7)
            for i in range(7):
                if m&(1<<i):regs[i]=rdata(r)
        if new:
            n=rdata(r);vc=bytes(r.take(8) for _ in range(n))
            c=zlib.crc32(vc);typ={(53,0xad576887):'E8',(29,0x0e06077d):'RGB',(57,0x3cd7e57e):'E8E9',(19,0x1c2c5dc8):'DELTA'}.get((n,c))
            if not typ:raise Exception('filter %d %x'%(n,c))
            flist.append(typ)
        if fb&8:
            n=rdata(r)
        filters.append((flist[fp],start,bl,regs))
    readtables()
    while len(out)<size:
        LD,DD,LDD,RD=tabs
        n=br.dec(LD)
        if n<256:out.append(n);continue
        if n>=271:
            n-=271;L=LBase[n]+3
            if LBits[n]:L+=br.take(LBits[n])
            dn=br.dec(DD);D=DBase[dn]+1;b=DBits[dn]
            if b:
                if dn>9:
                    if b>4:D+=br.take(b-4)<<4
                    if lrep>0:lrep-=1;D+=plow
                    else:
                        ld=br.dec(LDD)
                        if ld==16:lrep=15;D+=plow
                        else:D+=ld;plow=ld
                else:D+=br.take(b)
            if D>=0x2000:
                L+=1
                if D>=0x40000:L+=1
            old=[D]+old[:3];last=L
        elif n==256:
            if br.take(1):readtables();continue
            nt=br.take(1)
            if nt:readtables();continue
            break
        elif n==257:readvm();continue
        elif n==258:
            if not last:continue
            L=last;D=old[0]
        elif n<263:
            k=n-259;D=old[k];old=[D]+old[:k]+old[k+1:]
            ln=br.dec(RD);L=LBase[ln]+2
            if LBits[ln]:L+=br.take(LBits[ln])
            last=L
        else:
            k=n-263;D=SDBase[k]+1
            if SDBits[k]:D+=br.take(SDBits[k])
            old=[D]+old[:3];L=2;last=L
        s=len(out)-D
        if s<0:raise Exception('bad dist')
        if D>=L:out+=out[s:s+L]
        else:
            for j in range(L):out.append(out[s+j])
    out=bytearray(out[:size])
    for typ,st,bl,regs in filters:
        if typ in('E8','E8E9'):
            seg=out[st:st+bl];n=len(seg);pos=0
            while pos<n-4:
                c=seg[pos];pos+=1
                if c==0xE8 or (typ=='E8E9' and c==0xE9):
                    off=pos+st;a=int.from_bytes(seg[pos:pos+4],'little')
                    if a&0x80000000:
                        if ((a+off)&0xffffffff)<0x80000000:seg[pos:pos+4]=((a+0x1000000)&0xffffffff).to_bytes(4,'little')
                    elif a<0x1000000:seg[pos:pos+4]=((a-off)&0xffffffff).to_bytes(4,'little')
                    pos+=4
            out[st:st+bl]=seg
        elif typ=='RGB':
            seg=out[st:st+bl];n=len(seg);W=regs[0]-VAR[0];posr=regs[1];dst=bytearray(n);k=0
            for ch in range(3):
                prev=0
                for i in range(ch,n,3):
                    if i>=W+VAR[1]:
                        up=dst[i-W];ul=dst[i-W-3];pr=prev+up-ul
                        pa=abs(pr-prev);pb=abs(pr-up);pc=abs(pr-ul)
                        pr=prev if(pa<=pb and pa<=pc) else (up if pb<=pc else ul)
                    else:pr=prev
                    prev=dst[i]=(pr-seg[k])&255;k+=1
            for i in range(posr,n-2,3):
                g=dst[i+1];dst[i]=(dst[i]+g)&255;dst[i+2]=(dst[i+2]+g)&255
            out[st:st+bl]=dst
        else:raise Exception('filter impl '+typ)
    return bytes(out)
def read(path):
    b=open(path,'rb').read();p=7;res={}
    while p+7<=len(b):
        crc,t,fl,hs=struct.unpack('<HBHH',b[p:p+7])
        if t==0x74:
            ps,us,ho,fcrc,ft,ver,meth,nl,at=struct.unpack('<IIBIIBBHI',b[p+7:p+32])
            nm=b[p+32:p+32+nl].decode('latin1');dat=b[p+hs:p+hs+ps]
            if meth==0x30:o=dat
            else:o=unpack(dat,us)
            print(nm,len(o),'crc ok' if zlib.crc32(o)==fcrc else 'CRC MISMATCH')
            res[nm]=o;p+=hs+ps
        else:
            add=struct.unpack('<I',b[p+7:p+11])[0] if fl&0x8000 else 0
            p+=hs+add
            if t==0x7b:break
    return res
if __name__=='__main__':
    r=read(sys.argv[1])
    for n,d in r.items():
        q=os.path.join(sys.argv[2],n);os.makedirs(os.path.dirname(q) or '.',exist_ok=True);open(q,'wb').write(d)
