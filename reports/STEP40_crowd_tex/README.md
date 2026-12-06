# STEP40 관중 그림 넣기 도구 (crowd_tex.py)
원본 무수정, 복사본 viv 생성. 인게임 미확인.
- base: xcrowd.viv crowdbaseN.fsh(256x32, 0x7e=ARGB1555 추정, 40프레임)에 그림 넣기. 모드 sheet(4x10 격자) / rows(가로 띠 여러 줄 + --map) / single(시험용)
- tile: xcrowd3d.viv crowd3d.fsh crowdtile(512x256 RGB565)
- preview: 넣은 결과를 실제 크기로 다시 읽어 PNG
## 확인된 사실
- viv 재조립이 원본과 바이트 동일(build_viv, 두 viv). 다른 항목은 모두 바이트 동일, fsh 길이·머리부 동일.
- tile: 원본 crowdtile PNG를 그대로 넣으면 값 차이 0바이트(565 인코딩 무손실 왕복).
- 분홍(255,0,255 근처) → 투명, 알파 가중 축소로 분홍 테두리 제거, 알파 1비트.
- Gemini 시험 띠 1장(17명)을 single 모드로 넣고 미리보기 확인(prev_single.png).
## 모르는 것
- 0x7e가 ARGB1555인지(미리보기 색은 정상으로 보임) — 인게임 색 확인 필요
- 40프레임 중 어느 구간이 앉음/환호인지(기본 0-11/12-27/28-39는 눈대중)
- 인게임에서 띠가 어떻게 보이고 깜빡이는지
