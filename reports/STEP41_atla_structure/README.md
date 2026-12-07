# STEP41 아틀라 원본 구조 (읽기 전용 분석)
- cd8a48b8-atla.viv = 원본(16정렬): atlastd 64모양(점16458), atlacrt 16모양, atlabbd 12모양
- 3eebaaf9-atla.viv = 조합기 결과(pgym 이름 + atlacrt 잔존)
- pgymstd 18모양(점13167). atlastd에는 코트 범위(x±59,z±37) 안 바닥 높이(y0.5~4) 평면이 약 15개(#47-#63 등), pgymstd는 1개.
- atlacrt: #0,#1,#4,#5가 코트 밖 z -113~-181의 납작한 사각형, 본체 #2(126x76)
- 추정: 아틀라는 경기장 파일에 코트 둘레 바닥 요소가 포함 → 경기장만 가져와도 코트 근처가 같이 옴. 사용자의 "스타디움 전체" 관찰과의 일치 여부는 미확인.

## atlastd 64모양 재질 이름·위치 (atlastd_shapes.json, 조합기 eboShapes로 추출)
구역 6개 제안(추정, 약어 뜻은 미확인): 1 바닥·코트둘레 / 2 미디어석(mediajacket*,mediaskin*,headphones) / 3 전광판·표지(jumb,psgn,vida,jt06,ocan,ousa) / 4 광고판·배너(adbd,bann,ban2) / 5 관중석·층·터널 / 6 지붕·외벽·철골(sraf,otwl,watb,oftc,wtbw,mwal,glas,twal,tcon).
사용자 범위: 실내 내부(코트 둘레, 관중석 층, 전광판, 난간)만, 바깥 껍데기·돔은 제외. 구역 배정 확인 대기.
