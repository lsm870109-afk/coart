"""관중 모델(crowd3d__lod*.ebo)처럼 '정보 구역 + 빈 구역 + 데이터 구역'이 모양마다 한 벌씩 있는 EBO를
모양별 점·면 개수를 바꿔서 다시 쓰는 시험 도구. 사용: 먼저 verify로 '바꾸지 않고 다시 쓰면 원본과 같은지' 확인."""
import struct,sys
from ebo_chunks import parse
U=lambda b,o:struct.unpack_from('<I',b,o)[0];I=lambda b,o:struct.unpack_from('<i',b,o)[0]
def P(b,o,v):struct.pack_into('<I',b,o,v&0xffffffff)
def split_model(u):
    e=parse(u);ch=e['chunks'];shapes=[];i=0
    co=ch[0]['off']
    assert [c['ctype'] for c in ch[:3]]==[1,1,3] and len(ch)%3==0
    for s in range(len(ch)//3):
        a,b,c=ch[3*s:3*s+3];D=u[c['off']:c['off']+c['size']]
        toc=c['toc'];loc=lambda t:t[2]-c['off']
        assert [t[0] for t in toc]==['PCVertexBuffer','i8','PCVertexBuffer','i8','PCVertexBuffer','i8','PCIndexBuffer','i8','PCDataBuffers']
        L=[loc(t) for t in toc]
        vb=[D[L[1]:L[1]+toc[1][1]],D[L[3]:L[3]+toc[3][1]],D[L[5]:L[5]+toc[5][1]]];ib=D[L[7]:L[7]+toc[7][1]]
        pad=D[L[7]+toc[7][1]:L[8]];shapes.append(dict(pad=pad,info=bytearray(u[a['off']:a['off']+a['size']]),mid=u[b['off']:b['off']+b['size']],pos=vb[0],uv=vb[1],col=vb[2],idx=ib,hdr=D[:20],toc=D[20:164],oldlocal=L))
    tail=dict(head=u[:co],usd=u[e['chunksEnd']:U(u,24)],t24=u[U(u,24):U(u,28)],t28=u[U(u,28):U(u,32)],strings=u[U(u,32):],chunksEnd=e['chunksEnd'])
    return e,shapes,tail
def build_chunk2(s,base_abs):
    """데이터 구역 새로 만들기. 돌려주는 값: (바이트, 구조체 절대위치 4개, PDB 절대위치, 블록 지도[(옛 시작,옛 길이,새 시작)])"""
    n=len(s['pos'])//12;assert len(s['uv'])==n*8 and len(s['col'])==n*4
    body=bytearray();loc={}
    def add(name,blob):
        loc[name]=164+len(body);body.extend(blob)
    def structV(size,stride):return struct.pack('<7I',size,stride,0,0,0,240,0)
    for k,(nm,blob,stride) in enumerate((('0',s['pos'],12),('1',s['uv'],8),('2',s['col'],4))):
        add('S'+nm,structV(len(blob),stride));add('D'+nm,blob)
    add('SI',struct.pack('<6I',len(s['idx']),2,0,0,240,0));add('DI',s['idx'])
    body.extend(s['pad']) if (164+len(body))%4 else None
    while (164+len(body))%4:body.append(0xdf)
    add('PDB',b'\0'*32)
    total=164+len(body);hdr=bytearray(s['hdr']);P(hdr,16,total)
    toc=bytearray(s['toc'])
    def tocset(k,target_loc,size=None):
        o=k*16;P(toc,o+12,(target_loc-(20+o))&0xffffffff)
        if size is not None:P(toc,o+4,size)
    tocset(0,loc['S0']);tocset(1,loc['D0'],len(s['pos']));tocset(2,loc['S1']);tocset(3,loc['D1'],len(s['uv']))
    tocset(4,loc['S2']);tocset(5,loc['D2'],len(s['col']));tocset(6,loc['SI']);tocset(7,loc['DI'],len(s['idx']));tocset(8,loc['PDB'])
    b=bytearray(hdr)+bytearray(toc)+body;assert len(b)==total
    ab=lambda name:base_abs+loc[name]
    for nm,key in(('S0','D0'),('S1','D1'),('S2','D2')):P(b,loc[nm]+8,ab(key))
    P(b,loc['SI']+8,ab('DI'))
    pdb=loc['PDB'];P(b,pdb,ab('SI'));P(b,pdb+4,0);P(b,pdb+8,n);P(b,pdb+12,3);P(b,pdb+16,0);P(b,pdb+20,ab('S0'));P(b,pdb+24,ab('S1'));P(b,pdb+28,ab('S2'))
    return bytes(b),[ab('S0'),ab('S1'),ab('S2'),ab('SI')],ab('PDB'),loc,n
def build(e,shapes,tail,u_old):
    """전체 다시 쓰기. t24/t28의 상대 포인터는 '옛 대상 위치→새 위치'로 다시 계산."""
    out=bytearray(tail['head']);newstart=[];newloc=[]  # 각 구역의 새 시작 위치
    oldch=e['chunks'];chunks=[]
    for si,s in enumerate(shapes):
        info_abs=len(out);info=bytearray(s['info']);newstart.append(info_abs);out_info_pos=len(out);out.extend(info)
        mid_abs=len(out);newstart.append(mid_abs);out.extend(s['mid'])
        d_abs=len(out);newstart.append(d_abs)
        d,sabs,pabs,loc,n=build_chunk2(s,d_abs);newloc.append(loc)
        # 정보 구역 안의 [5, S0,S1,S2,SI, n, tri, PDB] 묶음 고치기
        go=out_info_pos;found=False
        for o in range(0,len(info)-32,4):
            if U(info,o)==5 and U(info,o+4)==oldch[3*si+2]['toc'][0][2] and U(info,o+8)==oldch[3*si+2]['toc'][2][2]:
                found=True
                for k in range(4):P(out,go+o+4+4*k,sabs[k])
                P(out,go+o+20,n);P(out,go+o+24,len(s['idx'])//2-2);P(out,go+o+28,pabs);break
        assert found,'정보 구역에서 위치 묶음을 못 찾음 (모양 %d)'%si
        # 정보 구역 안의 자기 자신을 가리키는 절대 위치(0xac,0xd0,0x110): 구역이 옮겨 가면 같이 이동
        old_abs=oldch[3*si]['off']
        for fo in(0xac,0xd0,0x110):
            v=U(info,fo);assert old_abs<=v<old_abs+len(info),(si,hex(fo),v)
            P(out,go+fo,v-old_abs+info_abs)
        out.extend(d)
    chunks_end=len(out)
    # 옛 위치 → 새 위치 지도
    def newpos(old):
        for ci,c in enumerate(oldch):
            if c['off']<=old<c['off']+c['size']:
                loc=old-c['off']
                if ci%3==2:
                    s=shapes[ci//3];nl=newloc[ci//3];ol=s['oldlocal']
                    # 옛 블록 시작 후보: 구조체/자료 시작. loc가 어느 블록 안인지 찾아 같은 깊이로
                    names=['S0','D0','S1','D1','S2','D2','SI','DI','PDB'];olds=[ol[0],ol[1],ol[2],ol[3],ol[4],ol[5],ol[6],ol[7],ol[8]]
                    best=None
                    for nm,os_ in zip(names,olds):
                        if os_<=loc and (best is None or os_>best[1]):best=(nm,os_)
                    if best and loc>=164:return newstart[ci]+newloc[ci//3][best[0]]+(loc-best[1])
                return newstart[ci]+loc
        raise ValueError('구역 밖 대상 %x'%old)
    usd=bytearray(tail['usd']);t24=bytearray(tail['t24']);t28=bytearray(tail['t28'])
    usd_off=chunks_end;t24_off=usd_off+len(usd);t28_off=t24_off+len(t24);str_off=t28_off+len(t28)
    oldt24,oldt28=U(u_old,24),U(u_old,28)
    for i in range(12,len(t24)//4):
        p_old=oldt24+4*i;t=p_old+I(t24,4*i);P(t24,4*i,newpos(t)-(t24_off+4*i))
    for k in range(len(t28)//12):
        p_old=oldt28+12*k+8;t=p_old+I(t28,12*k+8);P(t28,12*k+8,newpos(t)-(t28_off+12*k+8))
    out.extend(usd);out.extend(t24);out.extend(t28);out.extend(tail['strings'])
    P(out,8,U(u_old,8)+len(out)-len(u_old));P(out,20,usd_off);P(out,24,t24_off);P(out,28,t28_off);P(out,32,str_off)
    # 머리말에 문자열 시작 위치가 한 곳 더 쓰였는지: 0x40.. 값 중 옛 문자열 위치가 있으면 같이 이동 (검증에서 확인)
    return bytes(out)
def verify(u):
    e,sh,tail=split_model(u);r=build(e,sh,tail,u);print('다시 쓰기 결과 동일' if r==u else '다름! 첫 차이 위치 %s'%next((i for i in range(min(len(r),len(u))) if r[i]!=u[i]),'길이'),len(r),len(u));return r==u
if __name__=='__main__':
    from ebo_chunks import load
    verify(load(sys.argv[1]))
