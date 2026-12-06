# STEP38 fe 조사 (screens/overlays/misc.viv)
원본 무수정, 읽기 전용 스캔. 인게임 확인 안 됨.
## 확인된 사실
- misc~lnsflare.big: lnsflare.apt/.const/.ebo/.fsh(393,520B). 분류기 썸네일 파서는 항목 범위 오류(내가 만든 파서 한계). 이미지 미확인.
- screens~playnow~glow.big: glow.fsh 512x512, 흰 부드러운 빛덩어리(좌상단) 썸네일 확인.
- misc~glow~bg1fade.big: bg1fade.fsh 256x256, 위는 반투명 회색 → 아래로 흰색으로 변하는 세로 그라디언트.
- screens~load~load5bg1 / loadtemp: 512x512, 둘 다 NBA LIVE 2005 스플래시 그림(06 일반경기 로딩인지 불명).
## 모르는 것
- 왼쪽 반투명 검정 패널 위치(fsh 미발견, apt 도형일 수도 있음)
- 일반경기 로딩이 어느 load big인지
- 별빛이 lnsflare인지 playnow glow인지
## 파일
fe_scan.py viv.py refpack.py *_scan.txt fe_thumbs*.png

## STEP38c 관중 모델 후보 (xcrowd3d/xguest/xcrowd.viv)
- xcrowd3d.viv: crowd3d__lodB.ebo(78모양, 점~187, 앉은 사람 형태), lodC(점111), security3d(12모양), camera3d(10모양), crowd3d.fsh(crowdtile 512x256)
- 78모양 모두 같은 uv 영역 사용 → 자세 변형 추정(미확인)
- xguest.viv: guest00~09(head/hand/clothes fsh, C.ebo), guestbaseC(점48)
- xcrowd.viv: crowdbase1~4.fsh (용도 미확인)
- 그림: crowd_lodB_points.png

## STEP38d 관중 텍스처
- crowd3d.fsh crowdtile 512x256 = 128x128 칸 8개(얼굴/피부/바지/상의). 78모양은 한 칸만 사용.
- xcrowd.viv crowdbase1~4.fsh: 각 256x32(16비트 0x7e, ARGB1555 추정) 40장, 앉은 사람 가로띠(응원 동작 프레임 추정). 먼 곳 2D 관중으로 추정(미확인).
- 그림: crowdtile.png, crowdbase_sheet.png
