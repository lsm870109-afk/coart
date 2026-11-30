import sys,struct,numpy as np
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import fshparse,fshdec,dxt_enc
def levels_of(e): return (struct.unpack('<I',bytes.fromhex(e['hdr'])[:4])[0]>>28)+1
def replace_dxt1(fsh,tag,rgb):
    """tag 텍스처(DXT1, 코드 0x60)의 픽셀을 rgb(HxWx3, 원래 크기)로 교체. 파일 크기와 다른 항목은 그대로."""
    es=fshparse.parse(fsh); e=[x for x in es if x['name']==tag][0]
    assert e['code']==0x60 and rgb.shape[0]==e['h'] and rgb.shape[1]==e['w'],(e['code'],rgb.shape,e['w'],e['h'])
    old=fsh[e['off']+32:e['off']+e['size']]
    new=dxt_enc.encode_with_mips(rgb,levels_of(e))
    assert len(new)==len(old),(len(new),len(old))
    return fsh[:e['off']+32]+new+fsh[e['off']+32+len(new):]
