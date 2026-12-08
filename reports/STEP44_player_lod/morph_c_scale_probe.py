"""공용 C 얼굴 모프의 coord 스트림 값을 배수로 키운 시험 파일. 원본 무수정. 값만 바꾸고 크기·구조는 그대로.
사용: python3 morph_c_scale_probe.py <C모프.ebo> <배수> <출력.ebo>
※ 시험용: 이 스트림이 '변화량'인지 '머리 크기'를 정하는지 확인되지 않음."""
import sys,struct,numpy as np
from refpack import refdec
from ebo_chunks import parse
def scale(u,k):
    u=bytearray(u);c=parse(bytes(u))['chunks'][0];i8=[t for t in c['toc'] if t[0]=='i8'][0][2];n=0
    for t in c['toc']:
        if t[0]!='MorphStreamHeader':continue
        v=struct.unpack('<8I',bytes(u[t[2]:t[2]+32]))
        if v[0]!=0x5e:continue                      # coord 스트림만
        a=i8+v[4];m=v[3]//4;x=np.frombuffer(bytes(u[a:a+m*4]),'<f4').copy()
        ok=np.isfinite(x)&(np.abs(x)<10)             # 정수가 float로 읽힌 값(±1e19 등)은 건드리지 않음
        x[ok]*=k;u[a:a+m*4]=x.astype('<f4').tobytes();n+=int(ok.sum())
    return bytes(u),n
if __name__=='__main__':
    r=open(sys.argv[1],'rb').read();u=refdec(r) if r[:2]==b'\x10\xfb' else r
    nu,n=scale(u,float(sys.argv[2]));assert len(nu)==len(u)
    open(sys.argv[3],'wb').write(nu);print('바뀐 값',n,'크기',len(nu))
