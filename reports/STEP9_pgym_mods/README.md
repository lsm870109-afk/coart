# STEP 9 올려진 NLSC 연습 코트 자료 확인

## 확인된 사실
- `original_gym_practice_court.7z`, `the_hangar_06.7z`: 직접 만든 7z 해제 코드(scripts/un7z.py)로 열림. 각각 `pgym.viv`(+원본 Tandy Rec 백업), `readme.txt` 포함. 제작자 Andrew(NLSC), 2025-01-03.
- 설치 위치(readme): `NBA Live 06\sgsm\stadia\pgym.viv` 덮어쓰기. 원복은 Original (Tandy Rec)의 pgym.viv.
- pgym.viv 구성: pgymcrt.fsh/.ebo(코트), pgymcrt_vram.fsh, pgymstd*.fsh/.ebo(관중석/벽), pgymbbd*(백보드), pgym_lightmap.fsh 등 20개 항목. atla.viv와 같은 계열 구조.
- The Hangar 모드: 바닥 tlga가 **256x256 타일**(atla는 2048x1024 통짜). 즉 연습코트는 타일 반복 방식. 이미지 규격이 다름.
- 우리 도구로 Hangar pgym.viv가 열리고 "정렬 1바이트, 크기 BE"로 재조립 일치 확인(atla.viv는 정렬 16, LE). 실제 배포된 모드가 atla와 다른 패킹이라는 뜻이므로, 게임이 패킹 규칙에 엄격하지 않을 가능성이 있음(추정).
- Original(Tandy Rec) pgym.viv는 도구가 재조립 규칙을 못 찾아 저장 차단됨(보기만 가능).

## 추정
- 게임은 viv 패킹 방식에 관대할 것(여러 모드가 다른 방식으로 만들어 배포됨). 게임 테스트 전에는 단정 불가.

## 모르는 것
- `Gatorade practice gym by magiciangirl06.rar`: RAR 3.x(압축 방식 0x33)라 이 환경에서 풀 도구가 없어 미해제. 안에 pgym.viv(압축 전 3.4MB), 미리보기 jpg, 읽어보세요 txt가 있는 것까지만 확인.
- Hangar 모드 사용 텍스처가 EBO의 어느 shape에 대응하는지.

## 다음 단계
- RAR는 7z/zip으로 다시 올려주시거나, 제가 RAR3 해제 코드를 만들어 풀기.
- Hangar의 tlga 256x256 타일과 owod/pwdd/tend를 분석해 우드타일 규격 정하기.
