# EBO 분석 5단계: 모양(면 버퍼) ↔ 이름·재질 대응
읽기만 했고 원본은 수정하지 않음. 스크립트: `ebo_names.py`, 결과 표: `mapping_pgymstd.txt`, `mapping_pgymcrt.txt`, `mapping_pgymbbd.txt`.

## 확인된 사실
- 정보 구역(type 1)에 모양 묶음 이름(Geometry)과 재질 목록이 있고, 재질 하나가 데이터 구역의 면 버퍼 하나(모양 하나)에 순서대로 대응한다.
- 검증: 재질 기록 안의 (점 수, 삼각형 수) 값이 실제 버퍼와 모두 일치(삼각형 수 = 면 번호 개수 − 2, 4단계의 띠 해석과 맞음). 일치율: pgymstd 18/18, pgymcrt 9/9, pgymbbd 3/3.
- 경기장(pgymstd): 묶음 3개, 모양 18개. 모양 번호는 3단계 표와 같음.
  - 묶음 roof: #0 scaffold, #1 roof, #2 junk
  - 묶음 sideline: #3 junk, #4 leftwall, #5 bleachers(점 2,831 — 가장 큰 모양), #6 roof, #7 apronsurface(바닥 평면)
  - 묶음 StadiumBase: #8 pipes, #9 stanchtandy, #10 rimarmsa, #11 boardtandytwoa, #12 centerwall, #13 bleachers, #14 roof, #15 junk, #16 rightwall, #17 leftwall
  (재질 이름은 모두 `이름_ta_00` 형식. 같은 이름이 여러 모양에 나옴: bleachers 2개(#5,#13), roof 3개(#1,#6,#14), junk 3개(#2,#3,#15), leftwall 2개(#4,#17).)
- 코트(pgymcrt): 묶음 5개(bbwoodlineShapeGeo, bcwoodlineShapeGeo, bdwoodlineShapeGeo, ccskirtShape, floorShape), 모양 9개. 재질 olio·olip·olir·owod.
  - #8 floorShape(바닥판, 4단계에서 면적 100% 일치한 직사각형)의 재질은 owod. #7 ccskirtShape도 owod.
  - 우드라인 3묶음은 olio/olip/olir 재질 모양들.
- 코트 재질 이름은 텍스처 파일과 이름이 맞는다: pgymcrt.fsh(pgym2 기준)에 olin, olio, olip, oliq, olir, tlga가 있고 pgymcrt_vram.fsh에 owod, owod2가 있음.
- 백보드(pgymbbd): 묶음 BaseBackboard, 모양 3개: #0 tbbd_pGym(점 335), #1 rimtandya_ta_00(점 213), #2 stanchtandy_ta_00(점 414, 위치 범위 x −34~7.8로 큼 = 받침대로 추정).

## 추정
- (8단계에서 정정) 경기장 재질 이름(`*_ta_00`)도 텍스처 이름과 같다. 위 5단계 처음에는 pgym2(B)의 텍스처 목록과만 비교해서 "직접 같지 않다"고 적었으나 틀렸다. pgym1(A) 자신의 텍스처 파일에는 pgymstd_vram.fsh에 pipes_ta_00·roof_ta_00·scaffold_ta_00·bleachers_ta_00·junk_ta_00·apronsurface_ta_00·centerwall_ta_00·leftwall_ta_00·rightwall_ta_00, pgymstd.fsh에 boardtandytwoa_ta_00·rimarmsa_ta_00·stanchtandy_ta_00가 있어 재질 이름 12개가 모두 텍스처로 존재한다(조합 도구 점검에서 12/12 확인). 다른 변형도 경기장·백보드는 100%이나 코트는 B 8/13, C 2/13만 발견되어 "모든 경우에 이름 일치"는 아니다.
- 묶음 이름(roof/sideline/StadiumBase)은 렌더링 단위(그룹)로 보임.

## 모르는 것
- 재질 이름 = 텍스처 이름으로 연결되는 것은 이름 일치로 확인했지만, 텍스처를 바꿨을 때 게임에서 그 모양이 실제로 바뀌는지는 시험하지 않음.
- 같은 재질 이름이 여러 모양에 있을 때(예: roof 3개) 각각 위치(어느 부분)인지는 3단계 위치 범위로만 짐작 가능.

## 실패한 시험
- 처음에 문자열 기준을 −2로 잘못 읽어 이름이 틀리게 나옴 → 재질 이름은 AssetName 항목의 값을 그대로 쓰면 맞음. 포인터 4개가 버퍼 위치와 같다고 본 가정은 틀림(설명용 항목 위치를 가리킴) → 점·삼각형 수 일치로 검증을 바꿈.

## 다음 단계
- 6단계: 점·면(띠) 미리보기 도구 만들기. 모양을 목록으로 보여 주고 재질 이름별 색으로 표시, 클릭하면 해당 모양만 강조. 대상은 pgymstd(18), pgymcrt(9), pgymbbd(3).
