import asyncio,sys
from playwright.sync_api import sync_playwright
orig='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('file:///tmp/claude-0/s8/NBA06_texture_tool.html')
    pg.set_input_files('#fileMain',orig)
    pg.wait_for_function("document.querySelectorAll('.th').length>0",timeout=120000)
    print(pg.inner_text('#fileInfo'),pg.inner_text('#layoutInfo'))
    pg.fill('#flt','tlga');pg.wait_for_timeout(300)
    pg.click('.th')
    pg.set_input_files('#imgFile','/tmp/claude-0/s5/tlga_E_gyeongan_hs.png')
    pg.select_option('#fit','stretch');pg.wait_for_timeout(500)
    pg.click('#btnAdd')
    pg.click('#btnSave')
    pg.wait_for_function("window.__lastSave||document.getElementById('log').textContent.includes('실패')",timeout=300000)
    print(pg.inner_text('#log'))
    d=pg.evaluate("Array.from(window.__lastSave.bytes)")
    open('/tmp/claude-0/s8/out.viv','wb').write(bytes(d))
