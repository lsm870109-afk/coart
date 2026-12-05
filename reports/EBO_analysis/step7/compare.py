# 7단계: 코트모음 변형(A/B/C/D)의 EBO 비교 (읽기 전용). 사용: python3 compare.py <pgym1.viv pgym2.viv pgym4.viv pgym6.viv>
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from viv import read_viv
from ebo_chunks import parse
from ebo_geoms import geoms,read
from ebo_names import names
from ebo_tris import as_strip,stats
from refpack import refdec
import numpy as np
EB=['pgymstd.ebo','pgymcrt.ebo','pgymbbd.ebo','pgymstd_lowref.ebo','pgymstd_highref.ebo','pgymstd_trans.ebo','pgymcrt.ebo']
def info(raw):
    u=refdec(raw) if raw[:2]==b'\x10\xfb' else raw
    if u[:4]!=b'EBO\0':return dict(err='EBO 아님 (시작 %r, %d바이트)'%(u[:4],len(u)))
    try:
        e=parse(u);G=geoms(u,e);N=names(u,e)
    except Exception as ex:return dict(err='읽기 실패: %s'%ex)
    mats=[];tri=0;V=0;P=[];bad=0
    for r in N:
        for m in r['mats']:mats.append(r['geom']+'/'+m['mat'])
    for g in G:
        n,ok,pos,uv,idx=read(u,g);V+=n;P.append(pos)
        if len(idx) and idx.max()>=n:bad+=1;continue
        tri+=stats(pos,as_strip(idx.astype(np.int64)))['tri']
    P=np.concatenate(P) if P else np.zeros((1,3))
    return dict(size=len(raw),dec=len(u),shapes=len(G),pts=V,tri=tri,mn=P.min(0).round(1).tolist(),mx=P.max(0).round(1).tolist(),mats=mats,bad=bad)
if __name__=='__main__':
    names_=['A=pgym1','B=pgym2','C=pgym4','D=pgym6'];R={}
    for lab,f in zip(names_,sys.argv[1:]):
        E=dict(read_viv(open(f,'rb').read())[0]);R[lab]={n:info(E[n]) for n in dict.fromkeys(EB) if n in E}
    for n in dict.fromkeys(EB):
        print('##',n)
        for lab in names_:
            r=R[lab].get(n)
            if r is None:print(f'  {lab}: 없음');continue
            if 'err' in r:print(f'  {lab}: {r["err"]}');continue
            print(f'  {lab}: 파일 {r["size"]:>7,} B(풀면 {r["dec"]:,}) 모양 {r["shapes"]:>2} 점 {r["pts"]:>6,} 삼각형 {r["tri"]:>6,}{" (번호 범위 밖 모양 %d개 제외)"%r["bad"] if r["bad"] else ""} 범위 x{r["mn"][0]}~{r["mx"][0]} y{r["mn"][1]}~{r["mx"][1]} z{r["mn"][2]}~{r["mx"][2]}')
            print('      재질:',', '.join(r['mats']))
