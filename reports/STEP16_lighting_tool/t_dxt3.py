import asyncio,base64
from playwright.async_api import async_playwright
SRC='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/cd8a48b8-atla.viv'
TOOL='/home/claude/coart/tools/NBA06_코트_텍스처_교체도구.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1200,'height':900})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+TOOL);await pg.set_input_files('#fileMain',SRC);await pg.wait_for_selector('.th')
        names=await pg.evaluate("[...document.querySelectorAll('.th')].map(d=>d.textContent)")
        i=[k for k,n in enumerate(names) if n.startswith('tbbd512')][0]
        await pg.evaluate(f"document.querySelectorAll('.th')[{i}].click()")
        print(await pg.inner_text('#selInfo'))
        await pg.select_option('#mode','replace');await pg.click('#btnFlat')
        # compare alpha: orig vs result
        res=await pg.evaluate("(()=>{const o=S.cur.orig,r=S.cur.result.data;let d=0;for(let i=3;i<o.length;i+=4)if(o[i]!==r[i])d++;return d})()")
        print('alpha diffs in compose',res)
        await pg.click('#btnAdd');await pg.click('#btnSave');await pg.wait_for_timeout(1500)
        print(await pg.inner_text('#log'));print(errs)
        await b.close()
asyncio.run(main())
