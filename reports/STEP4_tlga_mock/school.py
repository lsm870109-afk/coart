import sys
from PIL import Image, ImageDraw, ImageFont
name=sys.argv[1] if len(sys.argv)>1 else '북산고등학교'
out=sys.argv[2] if len(sys.argv)>2 else '/tmp/claude-0/s5/tlga_C_school.png'
im=Image.open('/tmp/claude-0/s5/tlga_A_nologo.png').convert('RGB')
W,H=im.size; S=3
big=im.resize((W*S,H*S),Image.LANCZOS); dr=ImageDraw.Draw(big)
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
f=ImageFont.truetype(fp,78*S,index=1) if False else ImageFont.truetype(fp,78*S)
# find KR face index
for i in range(8):
    try:
        ft=ImageFont.truetype(fp,78*S,index=i)
        if 'KR' in ft.getname()[0] or 'KR' in str(ft.getname()): f=ft;break
    except Exception: break
col=(70,84,108)
cx,cy=W*S//2,H*S//2
# keep center line visible: text sits centered on it, split by a thin gap is not needed
bb=dr.textbbox((0,0),name,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
dr.text((cx-tw//2-bb[0],cy-th//2-bb[1]),name,font=f,fill=col)
big.resize((W,H),Image.LANCZOS).save(out)
print(f.getname(),tw/S,th/S)
