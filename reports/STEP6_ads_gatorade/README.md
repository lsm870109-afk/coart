# STEP 6 (작업 순서 1): 광고와 Gatorade 정리 시안 + 테스트 viv

2026-12-01. 원본 `atla.viv`는 읽기만 했다. **게임에서의 동작은 검증하지 않았다.**

## 1. 확인된 사실
### 올바른 텍스처 대응 (이름 라벨을 이미지 위에 두고 다시 확인)
| 파일 | 이름 | 크기 | 내용 |
|---|---|---|---|
| atlastd_vram.fsh | adbd | 512x256 | 광고판 (GEICO, Budweiser, Comcast, Bud Light, Foot Locker, T-Mobile) |
| atlastd_vram.fsh | psgn | 128x16 | PHILIPS ARENA 사인 |
| atlastd_vram.fsh | wcolCart | 128x64 | GATORADE 글자 배너 |
| atlastd_vram.fsh | garc | 128x128 | Gatorade 쿨러가 포함된 아틀라스 |
| atlastd_vram.fsh | tbaj, tbak | 128x128 | G 로고 의자 등받이 |
| atlastd_vram.fsh | ban2, bann, cban, clth | - | Atlanta Hawks 배너와 깃발 (이번에 수정하지 않음) |
| atlastd_vram.fsh | jumb | 128x128 | NBA 로고 점수판 (수정하지 않음) |
| atlastd_vram.fsh | jt06, vida | 256x256 | 사진 두 장 (수정하지 않음) |
| atlastd_vram.fsh | scrb, scrd, scrh, scri, scrk, tcra | - | 서 있거나 앉은 관중 컷아웃 |
| atlastd_vram.fsh | mediajacket*, mediaskin* | 64x64 | 미디어 인물 옷, 피부 |
| atlastd.fsh | odrn | 512x512 | xfinity, 복권, Aaron's, PHILIPS 광고 |
| atlastd.fsh | phar | 64x16 | PHILIPS 로고 |
| atlastd.fsh | garc | 128x128 | Gatorade 쿨러 아틀라스 (vram과 동일 계열, 밉맵 3단계) |
| atladorna.fsh | odrn | 512x512 | 코트 옆 광고 (Gentleman Jack, 93.7FM, STARTER, 680 THE FAN) |

- 밉맵 규칙: 헤더 첫 dword 최상위 4비트 = 추가 밉맵 수. 일부 항목(`phar`, `psgn`)은 픽셀 데이터 뒤에 16바이트 부가 데이터가 있다 (인코더가 그대로 보존).
- 수정한 텍스처는 11개, 모두 DXT1. 인코딩 후 디코드와 시안 PNG의 PSNR은 37.0~47.7 dB.
- 만든 테스트 viv: 4개 항목(atlacrt.fsh, atladorna.fsh, atlastd.fsh, atlastd_vram.fsh)만 바뀌고 나머지 19개는 원본 바이트 그대로. 파일 목록과 순서 동일. 크기 2,188,092바이트(원본 2,567,740).

### 적용한 변경 (시안)
- adbd, odrn(x2), phar, psgn: 청회색 단색 패널(약한 세로 그라데이션)로 교체
- wcolCart: 글자 제거(행 중앙값), 채도 낮춤
- garc(x2): 흰색 G와 주황 번개를 인페인팅으로 지우고 채도를 크게 낮춤
- tbaj, tbak: 흰색 G와 번개를 인페인팅으로 제거
- tlga: 지난번 "경안고등학교" 시안(STEP 4)

## 2. 기술적 추정
- 광고판과 Gatorade가 이 텍스처들로 실제 화면에 그려진다는 것은 이름과 이미지 내용으로 본 추정이다. 어느 모양이 어느 텍스처를 쓰는지는 미확인.
- 코트 옆 광고판은 `atladorna.fsh`의 `odrn`일 가능성이 높다.

## 3. 미확인
- 게임에서 수정본이 정상적으로 읽히는지, 단색 패널이 어떻게 보이는지.
- 압축기가 만든 스트림을 게임이 받아들이는지 (STEP 5 보고서와 동일한 위험).
- 인페인팅 흔적(어두운 얼룩)이 게임에서 눈에 띄는지.

## 4. 실패한 테스트와 원인
- 첫 인코딩에서 `phar`, `psgn`의 크기 불일치(1040 대 1024바이트)로 중단됨. 원인은 픽셀 데이터 뒤 16바이트 부가 데이터. 보존하도록 `fshbuild.replace_dxt1`을 수정해 해결.
- 첫 Gatorade G 제거는 흰색 부분만 지워 윤곽이 남고 사각형 얼룩이 생김. 인페인팅으로 개선.
- 이전 보고서의 텍스처 이름 대응 오류(위 정정 참조).

## 5. 다음 작업
- 관중 채도 낮추기(taud1~4, 컷아웃), 벽과 스탠드 톤, 조명맵 `cour` 광택 실험.
- Hawks 배너, 깃발, NBA 점수판, 사진 두 장의 처리 방침 결정.
- 노트북 도착 후 게임 테스트(`artifacts/TEST_atla_step1/atla.viv`).

## 파일
- ads_compare.png: 전후 비교, v1.png/v2.png: atlastd_vram.fsh 전체 목록(라벨 위)
- ads.py, build1.py: 시안과 viv 생성 스크립트 (작업용 경로가 코드에 박혀 있음)
