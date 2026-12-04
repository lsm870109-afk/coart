# 드리블 공 Z +0.5 파일을 만들어 다시 열었을 때 "공 이동 X/Y/Z 0/0/0.5"로 표시되는지
import sys
from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_모션_덩크_통합_도구.html'
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page();pg.goto('file://'+T);pg.click('#tabBtnM')
    pg.set_input_files('#f1','/tmp/claude-0/ghf/bt/xanims.viv');pg.wait_for_function("document.getElementById('s1').className.includes('ok')",timeout=300000)
    pg.evaluate("()=>{const g=GROUPS[6];g.en=true;g.bz=0.5}");pg.evaluate("refresh()");pg.click('#save');pg.wait_for_timeout(2500)
    out=bytes(pg.evaluate("Array.from(window.__saved.bytes)"));open('/tmp/claude-0/u/drb.viv','wb').write(out);pg.close()
    pg=b.new_page();pg.goto('file://'+T);pg.click('#tabBtnM')
    pg.set_input_files('#f1','/tmp/claude-0/u/drb.viv');pg.wait_for_function("document.getElementById('s1').className.includes('ok')",timeout=300000);pg.wait_for_timeout(500)
    t=pg.inner_text('#inferM');print(t)
    r=[l for l in t.split('\n') if l.startswith('드리블')][0]
    ok='0/0/0.5' in r and '몸통' not in r
    print('PASS 드리블 공 Z +0.5 역추정' if '0/0/0.5' in r else 'FAIL',r)
    print('ALL PASS' if ok else 'SOME FAIL')
