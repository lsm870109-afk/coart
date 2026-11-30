#!/usr/bin/env python3
"""viv 안의 FSH 텍스처(DXT1) 한 장을 PNG로 교체해 새 viv를 만든다. 원본 viv는 읽기만 한다.
사용: python3 apply_texture.py 원본.viv 출력.viv atlacrt.fsh tlga 새이미지.png
- PNG 크기는 텍스처 원래 크기와 같아야 한다(예: tlga 2048x1024).
- FSH 항목 크기는 그대로이고, viv 안 항목 크기는 압축 결과에 따라 달라진다.
"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import viv_helper as viv, vivbuild, fshbuild, refpack_enc
src,dst,fshname,tag,png=sys.argv[1:6]
if os.path.abspath(src)==os.path.abspath(dst): sys.exit('출력 경로가 원본과 같다. 원본은 덮어쓰지 않는다.')
d=open(src,'rb').read(); E=viv.entries(d)
fsh=viv.get(d,E,fshname)
rgb=np.array(Image.open(png).convert('RGB'))
new=fshbuild.replace_dxt1(fsh,tag,rgb)
comp=refpack_enc.refcompress(new); assert viv.refdec(comp)==new
ents,hs=vivbuild.read_viv(d)
ents=[[n,(comp if n==fshname else b)] for n,b in ents]
open(dst,'wb').write(vivbuild.build_viv(ents,hs))
print('완료:',dst)
