# fe fsh 해석기(읽기 전용). 디렉터리: [off BE4][3B][이름\0] 반복. 사용: python3 fshdump.py <fsh|dir> [png출력폴더]
import sys,struct,os
from PIL import Image
def entries(d):
    n=struct.unpack('>I',d[8:12])[0];p=16;L=[]
    for i in range(n):
        off=struct.unpack('>I',d[p:p+4])[0];p+=7;q=d.index(b'\0',p);L.append([d[p:q].decode('latin1'),off]);p=q+1
    for i,e in enumerate(L):e.append((L[i+1][1] if i+1<len(L) else len(d))-e[1])
    return L
def c565(v):return ((v>>11&31)*255//31,(v>>5&63)*255//63,(v&31)*255//31)
def dxt(buf,w,h,a3):
    im=Image.new('RGBA',(w,h));px=im.load();bs=16 if a3 else 8;p=0
    for by in range(0,h,4):
        for bx in range(0,w,4):
            b=buf[p:p+bs];p+=bs
            if len(b)<bs:return im
            c=b[bs-8:];c0,c1=struct.unpack('<HH',c[:4]);r0=c565(c0);r1=c565(c1)
            if c0>c1 or a3:pal=[r0+(255,),r1+(255,),tuple((2*a+b_)//3 for a,b_ in zip(r0,r1))+(255,),tuple((a+2*b_)//3 for a,b_ in zip(r0,r1))+(255,)]
            else:pal=[r0+(255,),r1+(255,),tuple((a+b_)//2 for a,b_ in zip(r0,r1))+(255,),(0,0,0,0)]
            bits=struct.unpack('<I',c[4:])[0]
            for y in range(4):
                for x in range(4):
                    col=pal[bits>>(2*(y*4+x))&3]
                    if a3:
                        al=(b[y*2+x//2]>>(4*(x&1))&15)*17;col=col[:3]+(al,)
                    if bx+x<w and by+y<h:px[bx+x,by+y]=col
    return im
def render(d,off,size):
    e=d[off:off+size];code=e[0];w,h=struct.unpack('<II',e[24:32])
    if code in(0x7d,0x7e):
        im=Image.frombuffer('RGBA',(w,h),e[size-w*h*4:size],'raw','BGRA',0,1) if size>=w*h*4 else None
    elif code==0x60:im=dxt(e[size-((w+3)//4)*((h+3)//4)*8*(1+0):],w,h,False) if False else dxt(e[32:],w,h,False)
    elif code==0x61:im=dxt(e[32:],w,h,True)
    else:im=None
    return code,w,h,im
if __name__=='__main__':
    src=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else None
    fs=[os.path.join(src,f) for f in sorted(os.listdir(src))] if os.path.isdir(src) else [src]
    for f in fs:
        d=open(f,'rb').read()
        try:E=entries(d)
        except Exception as ex:print(os.path.basename(f),'목록 실패',ex);continue
        for nm,off,sz in E:
            code,w,h,im=render(d,off,sz)
            print(f'{os.path.basename(f)[:40]:<40} {nm:<8} 코드{code:#04x} {w}x{h} 크기{sz}'+('' if im else ' (미해석)'))
            if im and out:
                os.makedirs(out,exist_ok=True)
                bg=Image.new('RGBA',im.size,(255,0,255,255));bg.alpha_composite(im);bg=bg.convert('RGB')
                m=max(im.size)
                if m>256:bg=bg.resize((im.size[0]*256//m,im.size[1]*256//m))
                bg.save(os.path.join(out,os.path.basename(f)[:-4]+'_'+nm+'.png'))
