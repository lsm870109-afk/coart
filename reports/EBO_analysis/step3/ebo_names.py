# 5단계: 모양(면 버퍼) ↔ 이름·재질 대응 (읽기 전용). 사용: python3 ebo_names.py <ebo>
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ebo_geoms import *
def strtab(u):
    g=struct.unpack('<I',u[32:36])[0];nstr=struct.unpack('<H',u[44:46])[0];pos=g+4;d={}
    for _ in range(nstr):
        e=u.index(b'\0',pos);s=u[pos:e].decode('latin1');d[pos-g]=s;rl=len(s)+1;pos+=rl+(rl&1)
    return d
def names(u,e):
    S=strtab(u);R=[];gi=0
    nm=lambda v:S.get(v-2,'?%x'%v)
    for ci,c in enumerate(e['chunks']):
        if c['ctype']!=1 or not c['toc']:continue
        t=c['toc'];gname=None;mats=[]
        i=0
        while i<len(t):
            if t[i][0]=='Geometry':
                # Geometry 레코드: +0x14 위치에 이름 문자열 번호(+2 보정)
                o=t[i][2];gname=S.get(struct.unpack('<I',u[o+0x10:o+0x14])[0],'?')
            if t[i][0]=='Material':
                n=t[i][1];j=i+1
                for m in range(n):
                    grp=[]
                    while j<len(t) and t[j][0]!='Material':
                        grp.append(t[j]);j+=1
                        if grp[-1][0]=='AssetName':break
                    pair=[x for x in grp if x[0]=='i8' and x[1] in (8,24)]
                    nv,nt=struct.unpack('<2I',u[pair[0][2]:pair[0][2]+8]) if pair else (-1,-1)
                    asset=[x for x in grp if x[0]=='AssetName']
                    mat=S.get(struct.unpack('<I',u[asset[0][2]:asset[0][2]+4])[0],'?') if asset else '-'
                    mats.append(dict(nv=nv,nt=nt,mat=mat))
                i=j;continue
            i+=1
        R.append(dict(chunk=ci,geom=gname,mats=mats))
    return R
if __name__=='__main__':
    u=load(sys.argv[1]);e=parse(u);G=geoms(u,e);N=names(u,e)
    k=0;ok=0;tot=0
    print(sys.argv[1])
    for r in N:
        # 정보 구역 r['chunk'] 바로 뒤 구역+2 가 데이터 구역
        data=[g for g in G if g['chunk']==r['chunk']+2]
        print(f' 정보구역{r["chunk"]:2d} 이름={r["geom"]} 재질 {len(r["mats"])}개 / 데이터 구역 모양 {len(data)}개')
        for m,g in zip(r['mats'],data):
            n=g['vb'][0][0]//12;ni=g['ib'][0]//2
            same=(m['nv']==n and m['nt']==ni-2)
            tot+=1;ok+=same
            print(f'    모양#{k:2d} 점{n:5d} 면색인{ni:5d} | 재질={m["mat"]:<12} 기록(점,삼각형)=({m["nv"]},{m["nt"]}) 일치={"예" if same else "아니오"}')
            k+=1

    print(' 기록과 실제 일치:',ok,'/',tot)
