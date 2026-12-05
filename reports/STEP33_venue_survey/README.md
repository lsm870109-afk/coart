# STEP33 — 경기장 viv 8개 조사 (읽기 전용)

`survey.py <viv>` → `out/<이름>.txt` (항목 목록·배치·덩어리별 모양/재질/텍스처 이름 일치). 원본은 읽기만 함.

| viv | 항목 | 배치 | 크기 필드@4 | 모양 std/crt/bbd | 재질→텍스처 이름 일치 | 따로 있는 파일 |
|---|---|---|---|---|---|---|
| pgym | 20 | 128정렬, L234 꼬리 | LE | 18/9/3 | 전부 | tnet.fsh |
| wash | 22 | 128정렬, L234 꼬리 | LE | 74/18/12 | 전부 | tnet.fsh, crowd3d.fsh, washdorna.fsh |
| easp | 22 | 128정렬, L234 꼬리 | LE | 70/7/12 | 전부 | tnet.fsh, crowd3d.fsh |
| alls | 22 | 틈 없이 붙여 저장, 꼬리 없음 | BE | 51/16/13 | 전부 | tnet.fsh, dunk.fsh, allsdorna.fsh |
| dunk | 24 | 틈 없이, 꼬리 없음 | BE | 68/15/13 | 66/68 (jumbotrontva 없음) | tnet.fsh + 3dsecurity.o, 3dcamera.o |
| dkdy | 24 | 틈 없이, 꼬리 없음 | BE | 68/15/13 | 66/68 (동일) | tnet.fsh, dunk.fsh, 3dsecurity.o, 3dcamera.o |
| dk3p | 24 | 틈 없이, 꼬리 없음 | BE | 70/15/13 | 68/70 (동일) | tnet.fsh, dunk.fsh, 3dsecurity.o, 3dcamera.o |
| chic | 22 | 틈 없이, 꼬리 없음 | BE | 84/15/13 | 전부 | tnet.fsh, crowd3d.fsh |
| (이전 조사) atla | 23 | 16정렬, 꼬리 00 00 00 | LE | — | — | atladorna.fsh, crowd3d.fsh, tnet.fsh |

## 5분류
**확인된 사실**
- 이름 규칙: 8개 전부 `<이름>std.ebo / <이름>crt.ebo / <이름>bbd.ebo`와 `.fsh`, `_vram.fsh`, `_trans.ebo` 등이 같은 접두사로 묶임(pgym·atla 포함 총 9종 모두 같은 규칙). 도구가 `pgym`만 찾던 것을 접두사 자동 감지로 바꾸면 모두 잡힘.
- 배치는 세 종류: ① 128정렬+L234 꼬리(pgym, wash, easp), ② 틈 없이 붙여 저장·꼬리 없음·크기 필드 BE(alls, dunk, dkdy, dk3p, chic), ③ 16정렬+00 00 00 꼬리(atla).
- 따로 있는 파일: `tnet.fsh`는 전부, `crowd3d.fsh`는 일부(wash, easp, chic, atla), `<이름>dorna.fsh`는 일부(wash, alls, atla). `dunk.fsh`(약 490KB)는 alls, dkdy, dk3p에 따로 들어 있음.
- dunk 계열(dunk, dkdy, dk3p)은 `.o`가 5종(3dsecurity, 3dcamera 추가). 이 3개에서 `jumbotrontva` 재질만 텍스처 이름을 못 찾음.
- chic의 crt 모델은 머리말 크기 필드가 실제 길이와 다름(앞서 본 4바이트 차이와는 다른 값일 수 있음; 미확인).
**추정**
- dunk/dkdy/dk3p는 같은 계열의 변형(모양·재질 수와 파일 크기가 거의 같음).
- 크기 필드의 BE/LE 차이는 게임이 어느 쪽이든 읽는다는 뜻일 수 있음(조합 도구는 LE로만 씀).
**모르는 것**
- 게임이 BE/LE, 정렬, 꼬리 차이에 민감한지. 대상 이름 방식에서 대상 원본 배치를 그대로 재현하는 이유가 이것(안전한 쪽).
- `dunk.fsh`, `crowd3d.fsh`, `dorna.fsh`가 어떤 모델과 짝인지.
- `jumbotrontva`의 정체.
**실패한 시험**
- 처음 배치 재현이 5개에서 실패 → 크기 필드가 BE라서였음(항목 위치 자체는 틈 없이 연속).
**다음 단계(지시 전 미실행)**
- 조합 도구가 접두사를 자동으로 찾아 덩어리로 묶도록 고침. 대상 배치 재현도 BE/LE·정렬·꼬리 세 종류를 다루게 함.
