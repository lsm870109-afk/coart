> **정정 (2026-12-01, STEP 6 작업 중 발견)**: 아래 "광고, Gatorade, 관중 위치" 절의 텍스처 이름 일부가 틀렸다. 목록 이미지에서 이름 라벨을 이미지 아래에 붙였던 탓에 한 칸씩 어긋나 읽었다. 올바른 대응은 `reports/STEP6_ads_gatorade/README.md`를 따른다. 틀린 항목: `mediajackete`(광고가 아니라 미디어 인물 옷 텍스처), `mwal`(PHILIPS ARENA가 아님, 실제는 `psgn`), `tcra`(GATORADE 배너가 아니라 앉은 관중 줄, 실제는 `wcolCart`), `scrb/scrd/scrh`(G 의자가 아니라 서 있는 사람 컷아웃, 실제 G 의자는 `tbaj`, `tbak`). `adbd`(광고판 512x256), `garc`, `odrn`, `phar`는 맞다.
> 또 `replace_dxt1`은 일부 항목(phar, psgn)에 픽셀 데이터 뒤 16바이트 부가 데이터가 붙어 있어 이를 보존하도록 수정했다.

# STEP 5 보고: 경기장 FSH 구조, DXT1 재인코딩, viv 재조립 (atla.viv 기준)

2026-12-01. 모든 작업은 원본 `atla.viv`를 읽기만 하고 별도 파일로 출력했다. **게임에서의 동작은 검증하지 않았다.**

## 1. 확인된 사실

### FSH 디렉터리 (STEP 3 보고서의 구조 설명을 수정함)
- 항목 = `[오프셋 BE4][크기 BE4][태그 4글자][이름 접미 C문자열(비어 있을 수 있음)]`.
  - 접미가 비어 있으면 항목이 13바이트라서 STEP 3 보고서에는 "13바이트 고정"으로 적었는데, 접미가 있는 항목(`crowd`, `phones`, 숫자 등)이 있어 **고정 길이가 아니다.**
- 이 구조로 `atlastd.fsh`(26개), `atlastd_vram.fsh`(62개)가 모두 읽혔고, 항목들이 빈틈없이 이어져 파일 끝과 정확히 일치했다 (STEP 3에서 실패한 원인이 이것).
- 항목 헤더(32바이트, LE) 첫 dword: 하위 바이트=포맷, 최상위 4비트=추가 밉맵 수 (`levels = (d0>>28)+1`).
  - tlga: 0x60000160 -> 7단계, odrn(atladorna): 0x10000160 -> 2단계. 각 단계의 평균색이 일치하는 것으로 확인.
- 포맷코드는 경기장 텍스처 대부분이 0x60(DXT1). atlastd_vram.fsh 62개는 전부 DXT1.

### 광고, Gatorade, 관중 위치
- `atlastd_vram.fsh`: `garc`(Gatorade 쿨러 텍스처 128x128), `tcra`(GATORADE 배너 128x32), `scrb`, `scrd`, `scrh`(G 로고가 있는 의자 커버 64x128), `mediajackete`(Geico/Budweiser/Comcast/T-Mobile 광고, 64x64), `mwal`(PHILIPS ARENA, 64x32), `bstr`(NBA 점수판, 128x32), `jt06`/`vida`(256x256 사진), 관중 컷아웃 `ocan`, `oftc`, `ohde`, `otbl`, `otvs`, `abox`(스탠드 문양), 국기(`clth`, `mpan`) 등.
- `atlastd.fsh`: `odrn`(512x512, xfinity/Aaron's/PHILIPS 광고), `garc`(Gatorade, 128x128), 관중 `taud1~4`(256x128), `phar`(PHILIPS 로고 64x16) 등.
- 코트 옆 광고판(`atladorna.fsh`의 odrn)은 Gentleman Jack/93.7FM/STARTER/680 THE FAN으로 따로 있다.
- 미리보기: `preview/sheet_std_vram.png`, `preview/sheet_std.png`.

### 도구와 검증 (전부 파일로 확인)
- DXT1 인코더(bounding-box 방식, 밉맵 포함): 원본 tlga를 디코드 -> 재인코딩해서 원본과 비교하면 **PSNR 39.4 dB**. 시안 PNG를 인코딩해 다시 디코드하면 PNG와 **40.8 dB**. FSH 항목 크기는 원본과 동일(밉맵 포함 1,398,016바이트).
- refpack(0x10FB) 압축기: `atlacrt.fsh`(1,429,664바이트) -> 788,345바이트. 원본 viv 안 압축본은 1,001,571바이트. 우리 압축기로 압축 -> 기존 `refdec`로 풀면 원문과 일치.
- viv 재조립(`vivbuild.py`): **수정 없이 재조립하면 원본 `atla.viv`와 바이트 단위로 완전히 같다** (2,567,740바이트). 형식 확인: 크기 필드는 LE, 항목 수/헤더 크기/오프셋/크기는 BE, 항목은 16바이트 정렬과 0 패딩.
- 시안(tlga_E)을 적용한 `atla.viv` 후보를 만들었다. 재추출 결과: 23개 중 22개 항목의 압축본 바이트가 원본과 같고, 바뀐 것은 `atlacrt.fsh` 하나. 파일 크기 2,354,508바이트(원본 2,567,740).

## 2. 미확인 / 한계
- **게임이 이 파일을 정상적으로 읽는지는 확인하지 못했다.** 특히 우리 압축기가 만든 refpack 스트림을 게임 내장 압축 해제기가 받아들이는지, viv 크기가 원본과 달라졌을 때 문제가 없는지는 모른다.
- viv 안 항목 순서와 이름은 바뀌지 않았다. 다른 파일(`.dbf` 등)이 viv 크기나 오프셋을 따로 기록하는지는 확인하지 못했다.
- 인코딩 품질은 단순 방식(39~41 dB)이라 가는 선에서 약한 번짐이 있을 수 있다. 게임에서 확인해야 한다.
- `olin`~`olis`(0x7e 포맷)은 이번 인코더가 다루지 않는다.
- 이 단계는 바닥 텍스처(tlga) 한 장만 교체해 봤다. 광고와 관중 텍스처는 위치만 확인했고 수정하지 않았다.

## 3. 적용 방법 (테스트용 후보)
1. 게임 폴더의 `atla.viv`를 **복사해서 백업**한다 (예: `atla.viv.orig`).
2. `TEST_viv/atla.viv`를 같은 위치에 넣는다.
3. 경기를 열어 코트가 보이는지 확인한다.
4. 문제가 있으면 백업한 파일로 되돌린다.
이 파일은 **검증되지 않은 테스트 후보**이며 완성본이 아니다.

## 4. 스크립트
- `scripts/apply_texture.py 원본.viv 출력.viv atlacrt.fsh tlga 새이미지.png` (원본 덮어쓰기는 거부)
- fshparse.py(디렉터리), fshdec.py(디코드), dxt_enc.py(인코드), refpack_enc.py(압축), vivbuild.py(재조립), fshbuild.py(텍스처 교체), viv_helper.py(읽기)
- 필요 패키지: numpy, pillow
