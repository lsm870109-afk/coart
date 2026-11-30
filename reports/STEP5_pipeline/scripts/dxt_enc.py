import numpy as np
def _q565(rgb):
    r=(rgb[...,0]*31+127)//255; g=(rgb[...,1]*63+127)//255; b=(rgb[...,2]*255*0+rgb[...,2]*31+127)//255
    return (r.astype(np.uint32)<<11)|(g.astype(np.uint32)<<5)|b.astype(np.uint32)
def _d565(c):
    r=((c>>11)&31)*255//31; g=((c>>5)&63)*255//63; b=(c&31)*255//31
    return np.stack([r,g,b],-1).astype(np.int32)
def encode_dxt1(rgb):
    """rgb: HxWx3 uint8 -> DXT1 bytes (4x4 블록, 행 우선). 간단한 bounding-box 방식."""
    h,w=rgb.shape[:2]
    if h%4 or w%4:
        ph,pw=(-h)%4,(-w)%4; rgb=np.pad(rgb,((0,ph),(0,pw),(0,0)),mode='edge'); h,w=rgb.shape[:2]
    bh,bw=h//4,w//4
    blk=rgb.reshape(bh,4,bw,4,3).transpose(0,2,1,3,4).reshape(bh*bw,16,3).astype(np.int32)
    mx=blk.max(1); mn=blk.min(1)
    inset=(mx-mn)>>4; mx=mx-inset; mn=mn+inset
    c0=_q565(mx.astype(np.int32)); c1=_q565(mn.astype(np.int32))
    sw=c0<c1
    c0n=np.where(sw,c1,c0); c1n=np.where(sw,c0,c1); c0,c1=c0n,c1n
    p0=_d565(c0); p1=_d565(c1)
    pal=np.stack([p0,p1,(2*p0+p1)//3,(p0+2*p1)//3],1)   # N,4,3
    four=(c0>c1)[:,None]
    pal[:,2]=np.where(four[:,:,None][:,0],pal[:,2],(p0+p1)//2)
    pal[:,3]=np.where(four[:,:,None][:,0],pal[:,3],0)
    dist=((blk[:,:,None,:]-pal[:,None,:,:])**2).sum(3)  # N,16,4
    # 3색 모드(c0==c1)에서는 인덱스 3(투명)을 쓰지 않는다
    dist[~(c0>c1),:,3]=1<<30
    idx=dist.argmin(2).astype(np.uint32)
    bits=np.zeros(len(blk),np.uint32)
    for i in range(16): bits|=idx[:,i]<<(2*i)
    out=np.zeros((len(blk),8),np.uint8)
    out[:,0]=c0&255; out[:,1]=(c0>>8)&255; out[:,2]=c1&255; out[:,3]=(c1>>8)&255
    for k in range(4): out[:,4+k]=(bits>>(8*k))&255
    return out.tobytes()
def box_down(rgb):
    h,w=rgb.shape[:2]; h2,w2=max(1,h//2),max(1,w//2)
    a=rgb[:h2*2,:w2*2].astype(np.float32).reshape(h2,2,w2,2,3).mean((1,3))
    return np.clip(a+0.5,0,255).astype(np.uint8)
def encode_with_mips(rgb,levels):
    out=[];cur=rgb
    for i in range(levels):
        out.append(encode_dxt1(cur)); cur=box_down(cur)
    return b''.join(out)
