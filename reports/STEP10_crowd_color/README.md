# STEP 10 관중 색 수정 (저채도)

## 확인된 사실
- 대상(모두 DXT1): atlastd.fsh의 taud1~4, mediaskinc / atlastd_vram.fsh의 scrb·scrd·scrh·scri·scrk(서 있는 관중), tcra(앉은 관중), mediajacket a/b/e, mediaskin a/b/d/e/f/g.
- 처리: 채도 줄임(관중 0.22~0.25, 옷 0.30, 피부 0.55) + 약한 청회색 틴트 + 대비 90%. 거의 검은 픽셀(투명 키/그림자)은 보존.
- 포함: tlga_G(센터서클 포함) + STEP6 광고 중립화 + 이번 관중 색. 결과 artifacts/TEST_atla_step2/atla.viv, 바뀐 항목 atlacrt/atladorna/atlastd/atlastd_vram.fsh 4개, 나머지는 원본과 바이트 동일, 항목 이름·순서 동일. 재추출 PSNR 31.9~47.7 dB.
- 비교 시트: crowd_compare.png (좌 원본, 우 수정).

## 추정
- 검은 배경은 투명 키로 쓰인 것으로 보이며 색만 바꿔도 가장자리는 유지될 것 (게임 확인 전).
- 피부 0.55는 얼굴이 읽히는 선에서 정한 값. 취향에 따라 조정 필요.

## 모르는 것
- 3D 관중(atlastd_3dcrowd.o)이 이 텍스처들을 쓰는지, 관중 수/배치/동작 변경 가능 여부.
- 게임 내 실제 모습, 게임이 수정 viv를 받아들이는지.

## 실패/한계
- tcra(앉은 관중 128x32)는 PSNR 31.9 dB로 가장 낮음(작고 디테일 많음).

## 다음 단계
- 벽/관중석 톤, 라인 가늘게, 중앙선 이음 자국 정리.
