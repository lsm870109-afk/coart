import asyncio,glob,os
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'));OUT=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
PIX="(c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>0)n++;return n})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1000});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(4000)
        txt=await pg.inner_text('#chk');print(txt)
        chk('wn' not in await pg.evaluate("[...document.querySelectorAll('#chk li')].map(l=>l.className).join(' ')"),'기준 A 그대로: 경고 없음')
        # 경기장 모델 행 선택 → 4종류 미니 미리보기
        await pg.click('tr[data-n="pgymstd.ebo"] td:first-child');await pg.wait_for_timeout(2500)
        n=await pg.evaluate("document.querySelectorAll('canvas.mini').length");chk(n==4,f'pgymstd.ebo 선택 → 변형별 미니 3D {n}개')
        px=await pg.evaluate("[...document.querySelectorAll('canvas.mini')].map(c=>("+PIX+")(c))");chk(all(v>3000 for v in px),f'4개 모두 그림이 그려짐 {px}')
        txts=await pg.evaluate("[...document.querySelectorAll('#pvs .pv .m')].map(m=>m.textContent)")
        chk(any('모양 18개' in t for t in txts) and any('모양 72개' in t for t in txts),'모양 수 표시(A 18, D 72) '+str(txts))
        # 반사용 모델은 읽지 못함 표시
        await pg.click('tr[data-n="pgymstd_lowref.ebo"] td:first-child');await pg.wait_for_timeout(1500)
        t2=await pg.evaluate("[...document.querySelectorAll('#pvs .pv')].map(d=>d.textContent)")
        chk(any('읽지 못함' in t or '모양' in t for t in t2),'lowref 선택해도 오류 없이 처리')
        # 회전: 미니 하나를 드래그 → 모든 미니 다시 그려짐(회전 값 변화)
        await pg.click('tr[data-n="pgymstd.ebo"] td:first-child');await pg.wait_for_timeout(1500)
        await pg.locator('canvas.mini').first.scroll_into_view_if_needed();y0=await pg.evaluate("VW.yaw");box=await pg.evaluate("(()=>{const r=document.querySelector('canvas.mini').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        await pg.mouse.move(*box);await pg.mouse.down();await pg.mouse.move(box[0]+80,box[1]+10);await pg.mouse.up()
        chk(abs(await pg.evaluate("VW.yaw")-y0)>0.3,'미니 드래그로 회전')
        # 경기장 묶음을 D에서 → 코트(A)와 가로 폭 비율이 D 원래 짝과 비슷하면 크기 경고 없음(코트 폭이 비슷함)
        await pg.select_option('select[data-g=pgymstd]','3');await pg.wait_for_timeout(1500)
        lis=await pg.evaluate("[...document.querySelectorAll('#chk li')].map(l=>l.className+': '+l.textContent)");print('\n'.join(lis))
        chk(any(l.startswith('ok') and '크기' in l for l in lis),'경기장 D + 코트 A: 코트 폭이 D 코트와 비슷해 크기 경고 없음')
        # 경기장 모델만 B로, 텍스처는 A → 섞임/텍스처 경고
        await pg.select_option('select[data-g=pgymstd]','0');await pg.wait_for_timeout(500)
        await pg.select_option('tr[data-n="pgymstd.ebo"] select','1');await pg.wait_for_timeout(1500)
        lis=await pg.evaluate("[...document.querySelectorAll('#chk li')].map(l=>l.className+': '+l.textContent)");print('\n'.join(lis))
        chk(any(l.startswith('wn') and '섞임' in l for l in lis),'모델만 B, 나머지 A → 묶음 섞임 경고')
        chk(any(l.startswith('wn') and '찾았는데' in l and '0개만' in l for l in lis),'모델 B + 텍스처 A → 텍스처 0개만 찾음 경고')
        chk(any(l.startswith('wn') and l.count('크기')>0 for l in lis),'경기장 B + 코트 A → 크기 차이 경고')
        # 조합 모델 보기
        await pg.click('#mv');await pg.wait_for_timeout(2500)
        pxm=await pg.evaluate("("+PIX+")(document.getElementById('mc'))");chk(pxm>3000,f'조합 모델 미리보기 그려짐({pxm})')
        await pg.screenshot(path=OUT+'/tool_screenshot.png',full_page=True)
        # 저장 시험(기존 기능 유지): 기준 A로 되돌려 저장 → pgym1 동일
        await pg.select_option('#base','0');await pg.wait_for_timeout(500)
        await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(600)
        s=bytes(await pg.evaluate("Array.from(window.__saved)"));chk(s==open(FILES[0],'rb').read(),'기준 A 저장 = pgym1.viv와 바이트 동일(기존 기능 유지)')
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
