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
