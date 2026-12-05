# STEP29 atla.viv 시험 파일 (이름을 atla로 맞춘 조합)
스크립트: `build_atla_tests.py`(+`viv.py`), 로그 `build_log.txt`. 결과 viv는 용량이 커서 커밋하지 않고 채팅으로 전달.
※ 게임 안 동작은 확인되지 않았습니다. 원본 atla.viv를 백업하고 사용하세요(도구는 원본을 수정하지 않음).

## 배경
사용자가 첨부한 atla.viv(3eebaaf9)는 `pgym…` 파일 19개(pgym2 B의 것)와 atlacrt.ebo·수정한 atlacrt.fsh·atlastd_3dcrowd.o가 섞인 파일이었고, 원본 atla.viv에 있던 `atlastd.ebo` 등 19개 이름이 없었다. 게임이 경기장 파일을 `atla…` 이름으로 찾는다면 못 찾아 터질 수 있다는 추정에서, 사용자가 "동일한 이름으로 해야 한다"며 2번을 선택.

## 확인된 사실
- 원본 atla.viv(cd8a48b8) 배치: 항목 23개, 16바이트 정렬, 꼬리 `00 00 00`, 첫 항목 오프셋 576. 이 배치로 다시 조립하면 원본과 바이트 동일(스크립트가 먼저 검증).
- 시험1 `atla_test1_atlacrt_fsh만.viv`: 원본 atla와 `atlacrt.fsh` 하나만 다름(첨부 파일의 수정본). 항목 이름·순서·배치는 원본과 동일.
- 시험2 `atla_test2_pgym2이름바꿈.viv`: pgym2(B)의 파일 19개를 `pgym…` → `atla…` 이름으로 바꿔 원본 자리에 넣음(교체한 19개는 원본과 이름·순서가 같고 내용이 pgym2의 해당 파일과 동일하게 확인). 이름 변환 규칙: 앞의 `pgym` → `atla`(예: pgymstd.ebo→atlastd.ebo, pgym_lightmap.fsh→atla_lightmap.fsh, pgymcrt_vram.fsh→atlacrt_vram.fsh).
- 시험2에서 원본 atla의 것을 그대로 둔 4개: atladorna.fsh, tnet.fsh, crowd3d.fsh(pgym2에 대응 파일이 없거나 이름이 경기장 이름이 아님), atlastd_flash.o(pgym2에는 flash.o가 없음).
- 두 파일 모두 다시 읽어 항목 23개, 크기 필드와 EOF 일치.

## 추정
- 게임은 atla 경기장의 파일을 `atla…` 이름으로 찾을 것이다(원본 viv의 이름 구성에서 추정, 미확인).
- 시험2에서 flash.o·crowd3d.fsh·atladorna.fsh를 원본 atla 것으로 둔 것이 새 모델과 안 맞을 수 있다(플래시·관중 위치가 모델에 맞춰진 값일 가능성).
- 이전에 터진 원인이 이름 불일치라면 시험2는 켜질 것이고, 시험1은 켜질 것이다.

## 모르는 것
- 게임에서 켜지는지, 켜진 뒤 모습이 어떤지.
- 이 시험 파일 외에 이전 viv가 터진 직접 원인(첨부 파일이 터진 파일이라는 확인은 받지 못함).

## 실패한 시험
- 없음(구조 검증만 했고 게임 시험은 하지 않음).

## 다음 단계
- 시험1 → 시험2 순서로 게임에 넣어 확인(시험1이 터지면 수정한 atlacrt.fsh가 문제, 시험1이 되고 시험2가 터지면 pgym2 파일 조합이나 남겨둔 4개가 문제).
- 결과를 알려 주시면 조합 도구에 "대상 경기장 이름으로 저장 + 원본 배치 유지" 기능을 넣겠습니다.

## 시험 3 추가 (STEP29b)
- `atla_test3_시험2_scriptorInfo원본.viv`: 시험 2와 같고 `atlastd_scriptorInfo.o` 1개만 원본으로 되돌림 (시험 2와 다른 항목 1개, 확인함).
- 근거(확인된 사실): 원본 scriptorInfo.o(압축 해제 1,424B)에는 home_bench/away_bench/home_tunnel/away_tunnel 표지가 있고, pgym2의 것(704B)에는 없음.
- 추정: 표지가 없어서 후보가 원점(코트 중앙)에 선다. 모르는 것: 게임이 원점에 놓는지, 표지 좌표 형식. 인게임 동작은 미확인.
