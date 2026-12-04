# 역추정 표시 시험: 원본 / 수정본에서 설정값이 맞게 표시되는지
import sys,re
from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_모션_덩크_통합_도구.html'
ok=True
def chk(c,m):
    global ok;print(('PASS ' if c else 'FAIL ')+m);ok&=bool(c)
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def new():
        pg=b.new_page(viewport={'width':1100,'height':1400});pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('file://'+T);return pg
    # 덩크 탭
    pg=new();pg.set_input_files('#d_f1','/tmp/claude-0/ai/x/aiact.viv');pg.wait_for_function("document.getElementById('d_s1').textContent.length>8")
    t=pg.inner_text('#d_infer');print(t)
    chk('림 도달 높이 원본 그대로' in t and '변경 0개' in t,'덩크 탭: 원본 파일은 변경 없음으로 표시')
    pg=new();pg.set_input_files('#d_f1','/tmp/claude-0/ai/out/lay1/aiact.viv');pg.wait_for_function("document.getElementById('d_s1').textContent.length>8")
    t=pg.inner_text('#d_infer');print(t)
    chk('덩크(DUNK_*) 104개: 림 도달 높이 변경 104개(가장 많은 변화량 +1' in t and '레이업(LAY_*) 37개: 림 도달 높이 변경 37개(가장 많은 변화량 +1' in t,'덩크 탭: 덩크+레이업 +1 파일을 +1로 표시')
    pg=new();pg.set_input_files('#d_f1','/tmp/claude-0/ai/out/aiact_dunk_reach_-0.5.viv');pg.wait_for_function("document.getElementById('d_s1').textContent.length>8")
    t=pg.inner_text('#d_infer');chk('레이업(LAY_*) 37개: 림 도달 높이 원본 그대로' in t and '-0.5' in t,'덩크 탭: 덩크만 -0.5 파일 표시');pg.close()
    # 모션 탭: 원본
    def mot(path):
        pg=new();pg.click('#tabBtnM');pg.set_input_files('#f1',path);pg.wait_for_function("document.getElementById('s1').className.includes('ok')",timeout=300000)
        pg.wait_for_timeout(500);return pg
    pg=mot('/tmp/claude-0/ghf/bt/xanims.viv');t=pg.inner_text('#inferM');print(t)
    chk(t.count('원본 그대로')>=16,'모션 탭: 원본 파일은 전 그룹 원본 그대로');pg.close()
    pg=mot('/tmp/claude-0/s10/o2/xanims.viv');t=pg.inner_text('#inferM');print(t)
    rows={r.split('\t')[0].strip():r for r in t.split('\n') if '\t' in r}
    for key in ['리바운드','블락','슛']:
        r=[v for k,v in rows.items() if k.startswith(key)][0];chk('+1' in r or '+0.99' in r or '+1.0' in r,'모션 탭: '+key+' 그룹 높이 약 +1 로 표시')
    r=[v for k,v in rows.items() if k.startswith('덩크')][0];chk('원본 그대로' in r,'모션 탭: 덩크 그룹 원본 그대로')
    r=[v for k,v in rows.items() if k.startswith('패스')][0];chk('원본 그대로' in r,'모션 탭: 패스 그룹 원본 그대로')
    pg.click('#inferFill');pg.wait_for_timeout(300)
    en=pg.evaluate("GROUPS.filter(g=>g.en).map(g=>g.id+':'+g.dz)");print('채우기 결과',en)
    chk(set(x.split(':')[0] for x in en)>={'reb','blk','sht'},'채우기 버튼: REB/BLK/SHT 그룹 채움');pg.close()
    chk(not errs,'페이지 오류 없음 '+str(errs))
print('ALL PASS' if ok else 'SOME FAIL')
