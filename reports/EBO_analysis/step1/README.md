# EBO 분석 1단계: 헤더와 구역 구조 (pgymstd / pgymcrt / pgymbbd, pgym1.viv 안의 것)
읽기만 했고 원본은 수정하지 않음. 스크립트: `step1_dump.py`(+`refpack.py`).

## 확인된 사실
- .ebo 파일 자체가 RefPack 압축(0x10FB)이다. 풀면 `EBO\0` 헤더가 나온다. (pgymstd 184,462 B → 381,382 B, pgymcrt 18,050 → 70,468, pgymbbd 19,081 → 38,976. 풀린 크기는 헤더 크기 필드와 일치.)
- 헤더(풀린 상태): `EBO\0`, u32 버전=17, u32 전체 크기, u32 0, u32 0x60(본문 시작), u32 ×4 = 뒤쪽 표 4개의 시작 위치, 이어서 u16 값 7개, 0x60까지 0.
- 구조: [헤더 0x60] [본문(대부분의 용량)] [표1 56 B] [표2 가변] [표3 가변] [표4 + 문자열 약 340~500 B]. 표 4개는 본문 뒤, 파일 끝에 모여 있다.
  - pgymstd: 본문 380,560 B(0x60~0x5cef0), 표1 56, 표2 132, 표3 36, 표4~끝 502
  - pgymcrt: 본문 69,768 B, 표1 56, 표2 104, 표3 60, 표4~끝 384
  - pgymbbd: 본문 38,408 B, 표1 56, 표2 64, 표3 12, 표4~끝 340
- 표1은 u32 14개(문자열 위치 목록, 마지막은 끝 위치). 14개 이름은 세 파일 모두 같은 앞부분: Geometry, BoundingInfo, Material, i32, ptr, AssetName, PCVertexBuffer, Float3, Float2, Colour(또는 Float4/i16 순서 차이), PCIndexBuffer, i16, PCDataBuffers 등. → EA의 EaglCore/EaglRend "Geometry 외부 변수" 형식으로 보임(문자열에 `EaglCore::ExternalVariable`, `EaglRend::Geometry`가 있음).
- 문자열로 모양(Geometry) 이름과 재질 이름이 보임:
  - pgymstd: scaffold, roof, junk, leftwall, bleachers, apronsurface, pipes, stanchtandy, rimarmsa, boardtandytwoa, centerwall, rightwall (모양 이름 `*_ta_00` 12개); 재질류 이름 roof, sideline, StadiumBase; 텍스처 묶음 이름 gTextureStadium_RMRuntime.
  - pgymcrt: bbwoodlineShapeGeo, bcwoodlineShapeGeo, bdwoodlineShapeGeo, ccskirtShape, floorShape; 재질 olio, olip, olir, owod; gNBACourt_RMRuntime.
  - pgymbbd: tbbd_pGym, rimtandya_ta_00, stanchtandy_ta_00; 재질 BaseBackboard; gNbaBackboardSkin_RMRuntime.

## 추정
- 본문(0x60~표1)에 점 버퍼(PCVertexBuffer)와 면 버퍼(PCIndexBuffer)가 들어 있고, 표들은 각 버퍼의 종류·크기·위치를 가리킬 것이다(이름 기반 추정).
- 헤더의 u16 값 7개는 개수(예: pgymstd 5, 9, 14, 2, 3, 32, 0) 같지만 의미는 미확인. 14는 세 파일 모두 같아 문자열 종류 수로 보인다.

## 모르는 것
- 표2, 표3의 각 항목 의미(어느 버퍼가 어디서 시작·몇 바이트인지).
- u16 필드 7개의 정확한 의미.
- 모양 12개(pgymstd)가 본문에서 어떤 순서로 놓이는지.

## 실패한 시험
- 없음.

## 다음 단계
- 2단계: 선수 몸 EBO(바디툴이 읽는 형식)와 헤더·표 구조 비교. (바디툴 쪽 EBO가 같은 `EBO\0` 형식이면 점/면 읽는 방법을 재활용할 수 있는지 확인)
