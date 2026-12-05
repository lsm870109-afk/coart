# EBO 구역(chunk)·목차(toc) 읽기 (읽기 전용). 바디툴 rev48의 parseEboGeneric을 파이썬으로 옮긴 것.
import sys,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from refpack import refdec
def load(path):
    r=open(path,'rb').read()
    return refdec(r) if r[1]==0xFB else r
def parse(u):
    g=lambda f,o:struct.unpack('<'+f,u[o:o+struct.calcsize(f)])[0]
    assert u[:4]==b'EBO\0'
    chunksOff,usdOff,stringsOff=g('I',16),g('I',20),g('I',32)
    nch,nusd,nstr=g('H',36),g('H',38),g('H',44)
    pos=stringsOff+4;rel={};strs=[]
    for _ in range(nstr):
        e=u.index(b'\0',pos);s=u[pos:e].decode('latin1');rel[pos-stringsOff]=s;strs.append(s);rl=len(s)+1;pos+=rl+(rl&1)
    usd=[rel.get(g('I',usdOff+4*k),'?') for k in range(nusd)]
    cur=chunksOff;ch=[]
    for c in range(nch):
        tc,rt,ctype,csz=g('H',cur+2),g('I',cur+4),g('I',cur+8),g('I',cur+16)
        toc=[]
        for t in range(tc):
            to=cur+rt+t*16;rd=struct.unpack('<i',u[to+12:to+16])[0]
            toc.append((usd[g('H',to+2)],g('I',to+4),to+rd))
        ch.append(dict(off=cur,size=csz,ctype=ctype,toc=toc));cur+=csz
    return dict(size=len(u),chunksOff=chunksOff,nch=nch,usd=usd,strs=strs,chunks=ch,chunksEnd=cur)
if __name__=='__main__':
    u=load(sys.argv[1]);e=parse(u)
    print(sys.argv[1],'크기',e['size'],'구역 수',e['nch'],'구역 끝',hex(e['chunksEnd']),'usd',len(e['usd']))
    for i,c in enumerate(e['chunks']):
        print(f" 구역{i} off={hex(c['off'])} size={c['size']} type={hex(c['ctype'])} toc={len(c['toc'])}")
        if '-v' in sys.argv:
            for t in c['toc']:print('    ',t[0],t[1],hex(t[2]))
