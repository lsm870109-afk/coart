# STEP 3 구조 및 호환성 분석 보고서 (atla.viv 기준)

작성일 2026-12-01. 모든 작업은 `atla.viv` 복사본 위에서 읽기 전용으로 수행했고 원본은 변경하지 않았다.
GitHub(coart)에는 **업로드하지 못했다** (이 세션에 GitHub 계정이 연결되어 있지 않아 쓰기 불가). 이 보고서와 스크립트는 파일로 전달한다.

## A. 확인된 파일 구조와 포맷

### A-1. atla.viv (BIGF)
- 항목 23개. 전부 EA refpack(0x10FB)으로 압축되어 있음. 아래는 압축 해제 후 크기.
- 코트 관련: atlacrt.ebo 73,554 / atlacrt.fsh 1,429,664 / atlacrt_vram.fsh 649,472 / atladorna.fsh 163,920 / atla_lightmap.fsh 327,776
- 경기장 관련: atlastd.ebo 481,096, atlastd.fsh 257,168, atlastd_vram.fsh 411,120, atlastd_trans/highref/lowref.ebo, crowd3d.fsh 262,224, atlabbd*(백보드), tnet.fsh(네트)
- hous.viv는 이 세션에 없어 미확인. `atla`와 같은 구성이라는 것은 사용자 진술(미검증).

### A-2. FSH (`ShpF`)
- 헤더: 'ShpF'(4) / 파일 크기 LE(4) / 항목 수 BE(4) / 디렉터리 ID(4)
- 항목: 오프셋 BE(4) + 크기 BE(4) + 이름 4글자 + 널(1) = 13바이트씩, 16바이트부터
- 항목 헤더 32바이트(LE): [0] 하위 바이트=포맷코드 / [2]=헤더 크기(32) / [3]=데이터 크기 / [6]=가로 / [7]=세로
- 포맷코드: 0x60=DXT1, 0x61=DXT3, 0x78=RGB565(16비트), 0x7d=32비트(BGRA 순), 0x7e=16비트(1555로 추정, 미검증)
- 데이터 크기가 밉맵 포함 값과 일치 (예: 512x512 DXT1 + 256x256 = 163,840).
- 디코딩 결과를 PNG로 만들어 눈으로 확인 (DXT1, DXT3, 565). 첨부 미리보기 참조.

### A-3. 코트 텍스처 목록 (atla.viv)
| 파일 | 이름 | 크기 | 포맷 | 내용 |
|---|---|---|---|---|
| atlacrt.fsh | tlga | 2048x1024 | DXT1 | 코트 바닥 전체 (선, 중앙 로고, PHILIPS ARENA, HAWKS.COM, 엔드라인 팀명 포함) |
| atlacrt.fsh | olin~olis | 64x32 x6 | 0x7e | 용도 미확인 |
| atlacrt_vram.fsh | tnba | 1024x512 | DXT1 | 기록석 NBA 로고, 팀 엠블럼 |
| atlacrt_vram.fsh | tlgb | 256x512 | DXT1 | 매 머리 로고 |
| atlacrt_vram.fsh | tend | 1024x128 | DXT1 | 팀 이름 띠 |
| atlacrt_vram.fsh | kwod, owod, pwdd | 256x256 | DXT1 | 목재 질감 |
| atlacrt_vram.fsh | tlgs | 4x4 | DXT1 | 용도 미확인 |
| atladorna.fsh | odrn | 512x512 | DXT1 | 광고판(Gentleman Jack, 93.7FM, STARTER, 680 THE FAN) |
| atla_lightmap.fsh | cour | 512x256 | 565 | 코트 조명맵 (미리보기 미확인) |

### A-4. EBO (`EBO\0`, 버전 0x11)
- 헤더의 파일 크기 필드가 실제 크기와 일치.
- 파일 끝에 이름 문자열 표가 있다. Shape 이름: aaabprimaryLogoShape, aaabsecondaryLogoShape, aaalogo1Shape, bbwoodline2ShapeGeo, bbwoodlineShapeGeo, bcwoodlineShapeGeo, cckey1Shape, ccskirt1Shape, floor4Shape. 클래스명 EagleRend::Geometry, gNBACourt_RMRuntime, PCVertexBuffer, PCIndexBuffer, Float3, Float2, Colour.

## B. 실제로 확인된 EBO와 FSH의 관계
- EBO 문자열 표의 텍스처 이름(olin, olio, olip, oliq, olir, olis, tlga, tlgs, tnba, tend, tlgc 등)이 FSH 디렉터리 이름(atlacrt.fsh 7개, atlacrt_vram.fsh 7개)과 4글자 이름으로 겹친다. 즉 이름 기반 연결 구조는 맞다.
- 일부 이름은 EBO에 있는데 FSH에서 이름이 조금 다르다 (예: EBO 문자열의 tlgc 대 FSH의 tlgb). 이 차이는 해석하지 않았다.

## C. 아직 확인되지 않은 연결 관계
- 어느 Shape(floor4Shape, 로고 Shape 등)가 어느 텍스처를 쓰는지 매핑은 미확인.
- 정점·인덱스 버퍼의 위치와 레이아웃(UV 포함)은 미확정. 휴리스틱 탐색에서 후보가 여러 개로 갈렸다.
- 로고 Shape가 바닥 텍스처의 로고와 겹쳐 그려지는지, 바닥 텍스처에만 로고가 있는지는 미확인. 이름으로 보면 별도 Shape이지만 추정이다.
- olin~olis(0x7e)의 정확한 포맷과 용도.

## D. 수정 가능한 항목과 추가 분석이 필요한 항목
수정 가능성이 높은 항목 (텍스처만 교체, 크기와 포맷 유지):
- tlga 바닥: 채도 낮추기, 중앙 로고와 PHILIPS ARENA, HAWKS.COM 제거, 엔드라인 팀명 제거, 색 정돈
- odrn 광고판 단순화
- tnba, tlgb, tend 정리

추가 분석이 필요한 항목:
- 관중석 채도와 대비 감소: atlastd.fsh, atlastd_vram.fsh는 동일 파서로 읽히지 않았다 (구조 분석 필요). crowd3d.fsh(512x256, 565 한 장)는 파싱됨.
- Gatorade 광고: atla의 코트 광고판에는 없었다. 다른 파일(atlabbd의 tpan 등, atlastd 계열)에 있을 수 있으나 미확인.
- 재인코딩: DXT1 압축(밉맵 포함)과 FSH 재조립, 압축된 viv 항목 교체 방식은 아직 만들지 않았다.

## E. 현재 단계의 기술적 한계
- 게임에서 수정본이 어떻게 보이는지는 노트북이 오기 전에는 검증할 수 없다.
- EBO Geometry 수정(UV 등)은 정점 레이아웃 미확정으로 시작하지 않았다. 텍스처 교체로 목표 대부분을 달성할 가능성이 있으나 검증 전이다.
- 재패키징(STEP 5의 C)은 이 단계에서 테스트하지 않았다. viv 헬퍼는 읽기와 추출만 확인됨.

## F. 첨부 지침 PNG 3장에 대한 메모 (STEP 3 이후 기준으로 반영)
- 1/3: 목표는 밝은 저채도 목재 + 청회색 페인트존과 외곽, 중앙 로고 축소 또는 제거, 광고판 단순화, 관중석 채도와 대비 감소.
- 2/3: 시안 A(밝은 오크), 시안 B(저채도 우드톤, 목표 톤), 로고 3안(소형 심볼, 텍스트, 로고 없음), 광고판 무지 패널.
- 3/3: 개념도. 이미지 안의 한글 일부가 깨져 있고 "실제 파일 연결 관계는 분석 후 확정"이라고 적혀 있어, 구조 근거로는 쓰지 않았다.

## 첨부 파일
- scripts/fshparse.py, scripts/fshdec.py, scripts/viv_helper.py
- preview/_floor.png, preview/_others.png
