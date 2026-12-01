# STEP 13 백보드/골대 주변 텍스처 (atlabbd.fsh, DXT3)

## 확인된 사실
- atlabbd.fsh의 10개 텍스처는 전부 DXT3(0x61). 기존 DXT1 전용 인코더에 DXT3 인코더(명시 4비트 알파)를 추가(scripts/dxt_enc.py, fshbuild.py replace_dxt3). 원본을 디코드→재인코드→재디코드하면 크기 동일, 알파 완전 일치, RGB PSNR 31~44 dB (tbbd 36.3, tgls 32.5, shot 38.2, tpan 44.4, time 39.8, tnum 31.4).
- 내용: tbbd 512x512 = 백보드 패드/지지대(KIA, State Farm, Spalding 로고 + 빨강), tgls 64x128 = NBA 로고 + 흰 박스, shot 128x128 = DAKTRONICS 샷클락 틀, tpan 512x256 = 경기장 사진(성조기 포함), time/tnum = 시계 숫자(주황/빨강 LED), slit/ledl/orim = LED 띠와 림(주황), ocam = 카메라.
- 수정: tbbd 빨강 → 슬레이트(66,76,94), 로고 전부 제거, 남색 띠 → 어두운 슬레이트; tgls NBA 로고 → 검정; shot 글자 제거; tpan 저채도+성조기 제거.
- 통합 artifacts/TEST_atla_step5/atla.viv: 바뀐 fsh 6개, 나머지 바이트 동일, 이름/순서 동일.

## 추정
- tgls의 검정 영역은 투명/키로 쓰일 것으로 추정(미확인).
- tpan은 백보드 근처가 아니라 경기장 배경/반사용일 가능성이 있음(사용처 미확인).

## 모르는 것
- 백보드 유리, 지지대, 림 중 각각이 게임 안에서 어떻게 보이는지.
- time/tnum(시계), slit/ledl(LED), orim(림 주황), ocam은 기능/가독성 때문에 손대지 않음.

## 다음 단계
- 체육관 천장/윗벽: 현재 확인된 후보는 abox(천장 격자/조명, 수정 완료), mbra/mpan/jraf/sraf(철골, 수정 완료), tpan. 전용 천장 텍스처는 따로 못 찾음(EBO 분석 필요).
