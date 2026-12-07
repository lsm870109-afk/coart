# 관중 그림 넣기 도구 (복사본 viv 생성, 원본 무수정)
#  base : xcrowd.viv 의 crowdbaseN.fsh(256x32, 16비트 ARGB1555, 40프레임)에 그림 넣기
#  tile : xcrowd3d.viv 의 crowd3d.fsh crowdtile(512x256, RGB565)에 그림 넣기
#  preview : 넣은 결과를 게임 실제 크기로 다시 읽어 PNG로 저장
# 사용:
#  python3 crowd_tex.py base <xcrowd.viv> <N 1~4> <그림.png> <출력.viv> [--mode sheet|rows|single] [--rows 줄수] [--map 0-11:0,12-14:1,15-27:2,28-28:3,29-39:4]
#     sheet : 그림이 4칸x10줄 격자(프레임 40장, 순서 왼→오, 위→아래)
#     rows  : 그림이 가로 띠 여러 줄(위→아래). --map 으로 프레임 구간을 줄 번호에 연결 (기본 3줄 균등)
#     single: 가로 띠 1장을 40프레임 전부에 사용(시험용)
#     compose: 앉은 줄+전원 환호 줄(같은 16명) 2줄만 주면, 원본 곡선(팔 든 정도)에 맞춰 프레임마다 환호 인원을 열 단위로 합성. 옵션 --rows 2 --seated 0 --raised 1 --maxp 16
#  python3 crowd_tex.py tile <xcrowd3d.viv> <그림.png> <출력.viv>
#  python3 crowd_tex.py preview <viv> <base N | tile> <출력.png>
# 분홍(255,0,255 근처)은 투명 처리. 원본 파일은 덮어쓰지 않음.
import sys,os,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv,build_viv
from refpack import refdec
from refpack_enc import refcompress
from fshdump import entries
from PIL import Image
FW,FH=256,32
def keyed(im,tol=70):
    """분홍 배경 판정. 가장자리 보라색 테두리(JPEG 번짐)까지 배경으로 보고, 불투명 영역을 1픽셀 깎아 테두리 제거."""
    from scipy import ndimage as ndi
    a=np.asarray(im.convert('RGB')).astype(np.int32);r,g,b=a[...,0],a[...,1],a[...,2]
    mag=(np.abs(r-255)<tol)&(g<tol+20)&(np.abs(b-255)<tol)
    mag|=((r-g)>25)&((b-g)>25)&(np.abs(r-b)<70)
    opaque=ndi.binary_erosion(~mag,iterations=1)
    return a.astype(np.float64),opaque.astype(np.float64)
def to_frame(src,tol=70):
    """고해상도 조각 -> 256x32 (불투명 가중 평균으로 축소해 분홍 테두리 제거), 알파 1비트"""
    rgb,al=keyed(src,tol);h,w=al.shape
    pm=Image.fromarray((rgb*al[...,None]).clip(0,255).astype('uint8'))  # 불투명 부분만 색 유지
    # 축소: 색*알파, 알파를 각각 축소 후 나눔
    c=np.stack([np.asarray(Image.fromarray((rgb[...,i]*al).clip(0,255).astype('uint8')).resize((FW,FH),Image.BOX)).astype(np.float64) for i in range(3)],-1)
    a=np.asarray(Image.fromarray((al*255).astype('uint8')).resize((FW,FH),Image.BOX)).astype(np.float64)/255
    col=np.where(a[...,None]>0,c/np.maximum(a[...,None],1e-6),0).clip(0,255)
    return col.astype('uint8'),(a>=0.5)
def enc1555(col,op):
    r=(col[...,0].astype(np.uint16)*31+127)//255;g=(col[...,1].astype(np.uint16)*31+127)//255;b=(col[...,2].astype(np.uint16)*31+127)//255
    v=(r<<10)|(g<<5)|b|(op.astype(np.uint16)<<15);v=np.where(op,v,0).astype('<u2');return v.tobytes()
def enc565(col):
    r=(col[...,0].astype(np.uint16)*31+127)//255;g=(col[...,1].astype(np.uint16)*63+127)//255;b=(col[...,2].astype(np.uint16)*31+127)//255
    return ((r<<11)|(g<<5)|b).astype('<u2').tobytes()
def dec1555(b,w,h):
    v=np.frombuffer(b,'<u2').reshape(h,w).astype(np.uint16);col=np.stack([((v>>10)&31)*255//31,((v>>5)&31)*255//31,(v&31)*255//31],-1).astype('uint8');return col,(v>>15).astype(bool)
def parse_map(s,nf=40,nrow=3):
    m=[None]*nf
    if not s:
        for i in range(nf):m[i]=min(nrow-1,i*nrow//nf)
        return m
    for part in s.split(','):
        rg,r=part.split(':');a,b=(rg.split('-')+[rg])[:2] if '-' in rg else (rg,rg)
        for i in range(int(a),int(b)+1):m[i]=int(r)
    assert None not in m,'--map 이 40프레임 전부를 덮어야 합니다';return m
ORDER=[10,3,14,7,12,1,16,5,9,13,2,8,15,6,11,4]
def curve(d,L):
    v=[]
    for _,o,sz in L:
        c,op=dec1555(d[o+sz-FW*FH*2:o+sz],FW,FH);v.append(int(op[:8].sum()))
    return v
def compose_frames(path,d,L,sr,rr,maxp,order,tol=70):
    im=Image.open(path).convert('RGB');W,H=im.size
    nrow=int(round(H/(W/8))) if False else None
    import math
    rows=getattr(compose_frames,'rows',2);h=H//rows;cw=W/16
    S=im.crop((0,sr*h,W,(sr+1)*h));R=im.crop((0,rr*h,W,(rr+1)*h));v=curve(d,L);vm=max(v);out=[]
    for i,x in enumerate(v):
        k=int(round(x/vm*maxp));f=S.copy()
        for c in order[:k]:
            x0,x1=round((c-1)*cw),round(c*cw);f.paste(R.crop((x0,0,x1,h)),(x0,0))
        out.append(to_frame(f))
    print('프레임별 환호 인원',[int(round(x/vm*maxp)) for x in v]);return out
def frames_from_image(path,mode,mapstr,rows=None):
    im=Image.open(path).convert('RGB');W,H=im.size;out=[]
    if mode=='sheet':
        cw,ch=W/4,H/10
        for i in range(40):
            x,y=(i%4)*cw,(i//4)*ch;out.append(to_frame(im.crop((round(x),round(y),round(x+cw),round(y+ch)))))
    else:
        nrow=1 if mode=='single' else (rows or int(round(H/(W/8))))
        rows=[to_frame(im.crop((0,round(r*H/nrow),W,round((r+1)*H/nrow)))) for r in range(nrow)]
        m=[0]*40 if mode=='single' else parse_map(mapstr,40,nrow)
        out=[rows[m[i]] for i in range(40)]
        print('줄 수',nrow,'프레임-줄 연결',m)
    return out
def write_viv(E,tail,out,src):
    assert os.path.abspath(out)!=os.path.abspath(src),'원본을 덮어쓰지 않습니다'
    open(out,'wb').write(build_viv([tuple(x) for x in E],tail));print('저장',out,os.path.getsize(out))
def cmd_base(a):
    src,N,img,out=a[0],a[1],a[2],a[3];mode='sheet';mapstr=None
    if '--mode' in a:mode=a[a.index('--mode')+1]
    if '--map' in a:mapstr=a[a.index('--map')+1]
    E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E];name=f'crowdbase{N}.fsh'
    k=[x[0] for x in E].index(name);d=bytearray(refdec(E[k][1]));L=entries(bytes(d));assert len(L)==40
    rows=int(a[a.index('--rows')+1]) if '--rows' in a else None
    if mode=='compose':
        compose_frames.rows=rows or 2;sr=int(a[a.index('--seated')+1]) if '--seated' in a else 0;rr=int(a[a.index('--raised')+1]) if '--raised' in a else 1
        maxp=int(a[a.index('--maxp')+1]) if '--maxp' in a else 16
        fr=compose_frames(img,d,L,sr,rr,maxp,ORDER)
    else:fr=frames_from_image(img,mode,mapstr,rows)
    for (nm,off,sz),(col,op) in zip(L,fr):
        c=d[off+24:off+32];w,h=struct.unpack('<II',c);assert (w,h)==(FW,FH) and d[off]==0x7e and sz==32+FW*FH*2,(nm,w,h,sz)
        d[off+sz-FW*FH*2:off+sz]=enc1555(col,op)
    E[k][1]=refcompress(bytes(d));write_viv(E,tail,out,src)
def cmd_tile(a):
    src,img,out=a;E,tail=read_viv(open(src,'rb').read());E=[list(x) for x in E]
    k=[x[0] for x in E].index('crowd3d.fsh');d=bytearray(refdec(E[k][1]));nm,off,sz=entries(bytes(d))[0]
    w,h=struct.unpack('<II',d[off+24:off+32]);assert (w,h)==(512,256) and d[off]==0x78 and sz==32+512*256*2
    im=Image.open(img).convert('RGB').resize((512,256),Image.LANCZOS);col=np.asarray(im)
    d[off+sz-512*256*2:off+sz]=enc565(col);E[k][1]=refcompress(bytes(d));write_viv(E,tail,out,src)
def cmd_preview(a):
    src,what=a[0],a[1];E=dict(read_viv(open(src,'rb').read())[0])
    if what=='base':
        d=refdec(E[f'crowdbase{a[2]}.fsh']);L=entries(d);out=a[3];ims=[]
        for i in (0,10,20,30,39):
            nm,off,sz=L[i];col,op=dec1555(d[off+sz-FW*FH*2:off+sz],FW,FH);bg=np.where(op[...,None],col,np.array([255,0,255],'uint8'));ims.append(Image.fromarray(bg.astype('uint8')))
        sh=Image.new('RGB',(FW*4,FH*4*len(ims)),(60,60,60))
        for j,im in enumerate(ims):sh.paste(im.resize((FW*4,FH*4),Image.NEAREST),(0,j*FH*4))
        sh.save(out)
    else:
        d=refdec(E['crowd3d.fsh']);nm,off,sz=entries(d)[0];b=np.frombuffer(d[off+sz-512*256*2:off+sz],'<u2').reshape(256,512)
        col=np.stack([((b>>11)&31)*255//31,((b>>5)&63)*255//63,(b&31)*255//31],-1).astype('uint8');Image.fromarray(col).save(a[2])
    print('미리보기 저장',a[-1])
if __name__=='__main__':
    c=sys.argv[1];{'base':cmd_base,'tile':cmd_tile,'preview':cmd_preview}[c](sys.argv[2:])
