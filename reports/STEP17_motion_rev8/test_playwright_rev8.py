from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_모션_높이_도구_1rev8.html'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    for f in ['/tmp/claude-0/ghf/bt/xanims.viv','/tmp/claude-0/tt/web-tools/motion-tool/xanims.viv']:
        pg.goto('file://'+T);pg.set_input_files('#f1',f)
        pg.wait_for_function("document.getElementById('s1').className.includes('ok')||document.getElementById('s1').className.includes('err')",timeout=300000)
        print(pg.inner_text('#origchk'));print(pg.inner_text('#cnt'))
        print('DRIB checked:',pg.evaluate("[...document.querySelectorAll('.k')].map(x=>x.value+':'+x.checked).join(' ')"))
    pg.goto('file://'+T);pg.set_input_files('#f1','/tmp/claude-0/ghf/bt/xanims.viv')
    pg.wait_for_function("document.getElementById('s1').className.includes('ok')",timeout=300000)
    pg.click('#save');pg.wait_for_timeout(1500);print(pg.inner_text('#r'))
    out=bytes(pg.evaluate("Array.from(window.__saved.bytes)"));open('/tmp/claude-0/s10/out_rev8.viv','wb').write(out)
