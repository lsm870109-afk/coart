import struct,numpy as np
def c565(c):
    r=((c>>11)&31)*255//31; g=((c>>5)&63)*255//63; b=(c&31)*255//31
    return np.stack([r,g,b],-1)
def dxt(data,w,h,kind):
    bw,bh=(w+3)//4,(h+3)//4; bs=8 if kind==1 else 16
    a=np.frombuffer(data[:bw*bh*bs],np.uint8).reshape(bh*bw,bs)
    co=a[:,-8:]
    c0=co[:,0].astype(np.uint32)|(co[:,1].astype(np.uint32)<<8)
    c1=co[:,2].astype(np.uint32)|(co[:,3].astype(np.uint32)<<8)
    p0=c565(c0).astype(np.int32);p1=c565(c1).astype(np.int32)
    pal=np.zeros((len(a),4,3),np.int32)
    pal[:,0]=p0;pal[:,1]=p1
    m=(c0>c1)[:,None]
    pal[:,2]=np.where(m,(2*p0+p1)//3,(p0+p1)//2)
    pal[:,3]=np.where(m,(p0+2*p1)//3,0)
    idx=co[:,4:8].astype(np.uint32); bits=idx[:,0]|(idx[:,1]<<8)|(idx[:,2]<<16)|(idx[:,3]<<24)
    sel=np.stack([(bits>>(2*i))&3 for i in range(16)],1)
    rgb=np.take_along_axis(pal,sel[:,:,None].repeat(3,2),1)
    al=np.full((len(a),16),255,np.int32)
    if kind==3:
        ab=a[:,:8].astype(np.uint64); v=np.zeros(len(a),np.uint64)
        for i in range(8): v|=ab[:,i]<<np.uint64(8*i)
        al=np.stack([((v>>np.uint64(4*i))&np.uint64(15)).astype(np.int32)*17 for i in range(16)],1)
    px=np.concatenate([rgb,al[:,:,None]],2).reshape(bh,bw,4,4,4).transpose(0,2,1,3,4).reshape(bh*4,bw*4,4)
    return px[:h,:w].astype(np.uint8)
def raw16(data,w,h,mode):
    v=np.frombuffer(data[:w*h*2],'<u2').astype(np.int32).reshape(h,w)
    if mode=='565':
        r=((v>>11)&31)*255//31;g=((v>>5)&63)*255//63;b=(v&31)*255//31;a=v*0+255
    elif mode=='1555':
        a=((v>>15)&1)*255;r=((v>>10)&31)*255//31;g=((v>>5)&31)*255//31;b=(v&31)*255//31
    else:
        a=((v>>12)&15)*17;r=((v>>8)&15)*17;g=((v>>4)&15)*17;b=(v&15)*17
    return np.stack([r,g,b,a],-1).astype(np.uint8)
def decode(b,e,mode16='1555'):
    d=b[e['off']+32:e['off']+e['size']]; w,h=e['w'],e['h']; c=e['code']
    if c==0x60: return dxt(d,w,h,1)
    if c==0x61: return dxt(d,w,h,3)
    if c==0x78: return raw16(d,w,h,'565')
    if c==0x7e: return raw16(d,w,h,mode16)
    if c==0x7d:
        v=np.frombuffer(d[:w*h*4],np.uint8).reshape(h,w,4); return v[:,:,[2,1,0,3]]
    raise ValueError(hex(c))
