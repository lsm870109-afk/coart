# STEP31 — pgym2 코트 모델: 모양별 재질과 텍스처 유무 (읽기 전용)

`court_material_table.txt`: pgym2 코트 모델(pgymcrt.ebo) 20개 모양의 재질 이름, 위치 범위, pgym2 코트 텍스처/원본 atla 코트 텍스처에 같은 이름이 있는지.

## 5분류
**확인된 사실**
- 텍스처가 없는 모양 6개: #1 tlgs, #4 tlgd, #5 tnba, #6 tlge (점 4~8개짜리 작은 모양), #16·#17 owodw (점 124·112개, 큰 판. #17은 x ±63, z ±38로 코트 바닥 주변 전체를 덮는 범위).
- 코트 바닥 본체(olip/oliq/olir/olin/pwdd/owod, x ±47, z ±25)는 전부 텍스처가 있음.
- 원본 atla 코트 모델의 재질은 tlga, tlgs, tnba, tend, tlgc, oliq, olir, olio, olip, olin, olis, pwdd, owod뿐이라 owodw, tlgd, tlge는 원본 atla 텍스처에도 없음 → 원본 atla 것으로 채울 수 없음.
- tlgs, tnba는 원본 atla 코트 텍스처에 있음.
**추정**
- 갈색 반투명 띠는 owodw(#16·#17) 모양이 텍스처 없이 그려진 것일 수 있음. #17이 코트 주변을 크게 덮기 때문. 확인된 것은 아님.
**모르는 것**
- 게임이 텍스처 없는 재질을 어떻게 그리는지. owodw가 실제로 무엇인지(이름만 알고 용도는 모름; pgym2 코트 fsh에는 owod2라는 텍스처가 있으나 owodw와 연결되는지 모름).
**실패한 시험**
- 없음.
**다음 단계(지시 전 미실행)**
- 시험 4: pgym2 코트 fsh의 owod2를 owodw 이름으로 넣은 것 등, 한 번에 하나만 바꾼 시험 파일.
