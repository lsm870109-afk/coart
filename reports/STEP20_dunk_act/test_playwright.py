from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_덩크_판정_도구.html'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1000,'height':1400});pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('file://'+T);pg.set_input_files('#f1','/tmp/claude-0/ai/x/aiact.viv')
    pg.wait_for_function("document.getElementById('s1').textContent.length>8")
    print(pg.inner_text('#s1'));print(pg.inner_text('#stat'))
    pg.check('#cReach');pg.fill('#vReach','-1.0');pg.check('#cDist');pg.fill('#vMin','0.1');pg.fill('#vMax','2.2');pg.check('#cPack')
    pg.dispatch_event('#vMax','input');pg.wait_for_timeout(300)
    print(pg.inner_text('#prevInfo'))
    pg.screenshot(path='/tmp/claude-0/ai/tool.png',full_page=True)
    pg.click('#save');pg.wait_for_timeout(500);print(pg.inner_text('#sv'))
    out=bytes(pg.evaluate("Array.from(window.__saved.bytes)"));open('/tmp/claude-0/ai/aiact_test.viv','wb').write(out)
