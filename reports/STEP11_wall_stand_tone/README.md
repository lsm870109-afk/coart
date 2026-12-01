# STEP 11 벽/관중석 톤 (저채도 청회색)

## 확인된 사실
- 대상 41개 텍스처(DXT1): atlastd_vram.fsh(twal,wcon,tcon,mwal,wltb,wtbw,watb,vent,side,trai,otwl,otbl,glas,jraf,sraf,mbra,mpan,stchrcrowd,ebox,abox,bioh,cool,star,bstr,bsty,ttun,tdwl), atlastd.fsh(ovnl,ovnlcrowd,tbakcrowd,side,sida,sidd,tdwl,tlwl,arch,bioh,cool,brar), atlacrt_vram.fsh(owod,pwdd).
- 처리: 채도 0.3배, 청회색(105,117,131) 틴트 20%, 대비 92%, 밝기 1.08배. 거의 검은 픽셀은 보존. owod/pwdd는 새 코트 목재색(212,185,152) 기준으로 재색.
- 통합 결과: artifacts/TEST_atla_step3/atla.viv (tlga_G + 광고 + 관중 + 벽/관중석). 바뀐 fsh 5개, 나머지 항목은 원본과 바이트 동일, 이름/순서 동일. PSNR 최저 30.5 dB.
- 비교 시트: walls_compare.png (좌 원본, 우 수정).

## 추정
- 슬램덩크 스크린샷의 벽 색(105,117,131)을 목표색으로 사용. 게임에서 어떻게 보일지는 미확인.
- owod/pwdd(256x256 목재)는 코트 가장자리/구조물용 목재로 추정, 실제 사용처 미확인. 어색하면 되돌릴 대상.

## 모르는 것
- 각 텍스처가 게임 안 어느 면(벽/관중석/통로)에 쓰이는지 정확한 대응 (EBO 미분석).
- 조명(라이트맵) 때문에 실제 밝기가 달라지는 정도.

## 손대지 않은 것
- tend(ATLANTA HAWKS 띠), tlgb(호크스 로고), tnba(NBA/호크스 로고 간판), 깃발/배너(cban, clth, ocan, ousa), 스코어보드(jumb), 사진(jt06, vida): 로고·정책 결정 대기.

## 다음 단계
- 위 로고류 처리 방침 결정, 라인 가늘게, 중앙선 이음 자국 정리.
