import asyncio,sys,base64,hashlib
from playwright.async_api import async_playwright
SRC='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
TOOL='/home/claude/coart/tools/NBA06_코트_텍스처_교체도구.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1200,'height':900})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fileMain',SRC)
        await pg.wait_for_selector('.th')
        # find textures
        names=await pg.evaluate("[...document.querySelectorAll('.th')].map(d=>d.textContent)")
        print([n for n in names if 'ight' in n or 'lblo' in n or 'tbbd' in n or 'tlga' in n][:10])
        for tgt in ['courtLightMapTexture']:
            idx=[i for i,n in enumerate(names) if tgt in n]
            print(tgt,idx)
            await pg.evaluate(f"document.querySelectorAll('.th')[{idx[0]}].click()")
            print(await pg.inner_text('#selInfo'))
            await pg.select_option('#mode','light'); await pg.click('#pPin')
            await pg.screenshot(path='light_pin.png',clip=None)
            await pg.click('#btnAdd')
        # DXT3: tbbd? find a 0x61 entry
        d3=await pg.evaluate("[...document.querySelectorAll('.th')].findIndex(d=>false)")
        await pg.click('#btnSave')
        await pg.wait_for_timeout(1500)
        print(await pg.inner_text('#log'))
        r=await pg.evaluate("btoa(String.fromCharCode(...window.__lastSave.bytes.slice(0,0)))")
        data=await pg.evaluate("(()=>{const b=window.__lastSave.bytes;let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));return btoa(s)})()")
        open('light_out.viv','wb').write(base64.b64decode(data))
        print('errs',errs)
        await b.close()
asyncio.run(main())
