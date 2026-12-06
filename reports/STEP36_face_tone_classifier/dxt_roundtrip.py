# DXT 재압축 화질 시험 (읽기 전용): fsh 그림을 풀었다가 간단한 방식으로 다시 압축해 원본과 비교. 사용: python3 dxt_roundtrip.py <fsh>...
import sys,struct,numpy as np
def rd565(v):return np.array([((v>>11)&31)*255/31,((v>>5)&63)*255/63,(v&31)*255/31])
def to565(c):c=np.clip(np.round(c),0,255);return (int(round(c[0]*31/255))<<11)|(int(round(c[1]*63/255))<<5)|int(round(c[2]*31/255))
def dec_block(b):
    c0,c1=struct.unpack('<HH',b[:4]);idx=struct.unpack('<I',b[4:8])[0];p0,p1=rd565(c0),rd565(c1)
    pal=[p0,p1,(2*p0+p1)/3,(p0+2*p1)/3] if c0>c1 else [p0,p1,(p0+p1)/2,np.zeros(3)]
    return np.array([pal[(idx>>(2*i))&3] for i in range(16)])
def enc_block(px):                 # px 16x3. 주축 위의 최소/최대를 끝점으로(범위 맞춤)
    m=px.mean(0);u,s,vt=np.linalg.svd(px-m,full_matrices=False);ax=vt[0];t=(px-m)@ax;lo,hi=px[t.argmin()],px[t.argmax()]
    c0,c1=to565(hi),to565(lo)
    if c0<c1:c0,c1=c1,c0
    if c0==c1:return struct.pack('<HHI',c0,c1,0),px*0+rd565(c0)
    p0,p1=rd565(c0),rd565(c1);pal=np.array([p0,p1,(2*p0+p1)/3,(p0+2*p1)/3]);idx=0;out=[]
    for i,q in enumerate(px):
        k=int(((pal-q)**2).sum(1).argmin());idx|=k<<(2*i);out.append(pal[k])
    return struct.pack('<HHI',c0,c1,idx),np.array(out)
for f in sys.argv[1:]:
    d=open(f,'rb').read();off=struct.unpack('>I',d[16:20])[0];code=d[off];w,h=struct.unpack('<II',d[off+24:off+32]);bs=8 if code==0x60 else 16
    base=off+32;mse=0;n=0;changed=0
    for by in range(h//4):
        for bx in range(w//4):
            p=base+(by*(w//4)+bx)*bs;blk=d[p+(0 if bs==8 else 8):p+(0 if bs==8 else 8)+8];px=dec_block(blk);_,rec=enc_block(px)
            mse+=((px-rec)**2).sum();n+=48;changed+=1
    mse/=n;psnr=10*np.log10(255**2/mse) if mse else 99
    print(f.split('/')[-1],f'코드 {hex(code)} {w}x{h}','PSNR(재압축 후 vs 원본) %.1f dB'%psnr)
