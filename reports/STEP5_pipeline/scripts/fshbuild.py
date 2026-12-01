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
    # 일부 항목은 픽셀 데이터 뒤에 추가 바이트(예: 16바이트 부가 블록)가 붙어 있다. 그 부분은 원본 그대로 유지한다.
    assert len(old)>=len(new) and len(old)-len(new)<=64,(len(new),len(old))
    tail=old[len(new):]
    return fsh[:e['off']+32]+new+tail+fsh[e['off']+e['size']:]
