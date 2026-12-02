# STEP 15 경기장 분석 1차: .o(ELF) 파일과 EBO 재질 목록

## 확인된 사실
- `.o` 파일은 ELF(머신 코드 8) 오브젝트이고 `.data`, `.symtab`, `.strtab`로 구성됨. 내용은 코드가 아니라 "뼈대(Bone) 노드" 목록임.
  - `atlastd_3dcrowd.o`(167KB): `crowdGroupRoot.crowdPosition01…` 796개 + `crowdNDnullN` 102개 = 3D 관중 배치 노드.
  - `atlastd_bloom.o`(18KB): `LightBloomRoot.bloomNullN` 약 100개 = 조명 번짐 위치.
  - `atlastd_flash.o`(12KB): `CameraFlashRoot.flashNull_N` 약 66개 = 카메라 플래시 위치.
  - `atlastd_scriptorInfo.o`(1.4KB): `home_bench`, `away_bench`, `home_tunnel`, `away_tunnel` = 벤치·터널 위치 노드.
- 연습코트(Hangar `pgym.viv`)의 같은 파일은 거의 비어 있음: `pgymstd_3dcrowd.o` 704바이트(관중 루트만 있고 관중 위치 0개), `pgymstd_scriptorInfo.o` 704바이트(벤치/터널 노드 없음), `pgymstd_bloom.o` 3KB(노드 약 19개). 즉 연습코트는 3D 관중과 벤치가 없는 구조.
- EBO 재질 이름(`atlastd.ebo`): tcon, otwl, ocan, ousa, sraf, adbd, watb, jumb, psgn, vida, jt06, bioh, cool, side, garc, garb, wcolCart, trai, wtbl, ebox, ohde, brar, bsty, wltb, vent, abox, arch, star, bstr, clth, ttun, bann, ban2, tdwl, oftc, wtbw, mwal, glas, twal, wcon, tlwl, otvs, odrn, otbl, mediajacket*/mediaskin*, headphones, ovnl 등. STEP 11~12에서 수정한 텍스처 이름이 실제로 이 목록에 있어 수정 대상이 EBO에서 쓰이는 이름과 일치함(사용 위치는 별개).
- 연습코트 `pgymstd.ebo` 재질: rftr(서까래), cei2(천장), balc(발코니), door, ball, garb, wcol, wcolCart, base, blea(관람석), ocld, owod, banc/bana/banb(배너), carpet, panl, walb, wall, orim, scor(스코어). atla에는 없는 천장(cei2)과 서까래(rftr)가 연습코트에는 있음.

## 추정
- 3D 관중은 `atlastd_3dcrowd.o`의 위치 노드를 따라 배치되고, 연습코트처럼 노드를 비우면 3D 관중이 사라질 것으로 추정. 게임 확인 전.
- 사용자가 말한 "체육관 위"(천장)는 atla에서는 `roof` 재질 정도가 해당할 가능성. 연습코트의 `cei2`/`rftr`는 천장·서까래로 추정(이름 기반).

## 모르는 것
- 노드 변환값(위치, 회전)이 어디에 저장되는지: 심볼 값은 .data 안의 16바이트 단위 노드 항목을 가리키는데, 그 항목만으로는 좌표가 읽히지 않음(대부분 0). 좌표는 다른 영역이나 재배치 정보에 있을 수 있음. 미해독.
- EBO의 정점·UV 레이아웃과 재질-면 대응(이전 단계부터 미해결).
- 3D 관중이 사용하는 텍스처(`crowd3d.fsh`)와의 대응.

## 안 한 것
- 어떤 파일도 수정하지 않음(분석만).

## 다음 단계
1. `.o`의 ELF 재배치/노드 구조를 풀어 위치 좌표를 읽기(관중, 벤치, 터널, 번짐, 플래시).
2. 관중 노드 수를 줄이거나 비운 `atlastd_3dcrowd.o` 시험본 만들기(노트북 필요).
3. EBO 재질-면 대응 분석.
