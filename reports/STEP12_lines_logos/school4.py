import sys
from PIL import Image, ImageDraw, ImageFont
name=sys.argv[1]; out=sys.argv[2]; size=int(sys.argv[3])
im=Image.open('/tmp/claude-0/s5/tlga_H_nologo.png').convert('RGB')
W,H=im.size; S=3
big=im.resize((W*S,H*S),Image.LANCZOS); dr=ImageDraw.Draw(big)
fp='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
f=None
for i in range(8):
    ft=ImageFont.truetype(fp,size*S,index=i)
    if 'KR' in ft.getname()[0]: f=ft;break
col=(18,18,18)
cx,cy=W*S//2,H*S//2
bb=dr.textbbox((0,0),name,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
dr.text((cx-tw//2-bb[0],cy-th//2-bb[1]),name,font=f,fill=col)
big.resize((W,H),Image.LANCZOS).save(out); print(f.getname(),tw/S,th/S)
