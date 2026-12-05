import asyncio,glob,os
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'));HERE=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1500});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(5000)
        bi=await pg.evaluate("SRC.findIndex(s=>s.files.some(f=>f.includes('pgym2')))")
        await pg.evaluate(f"for(const g of GROUPS3)applyGroup(g,{bi});render()");await pg.wait_for_timeout(800)
        chk(not await pg.is_visible('#sl'),'미리보기 누르기 전에는 모양 목록이 숨겨져 있음')
        await pg.click('#mv');await pg.wait_for_timeout(1500)
        rows=await pg.evaluate("document.querySelectorAll('#sl tr').length-1");print('행',rows)
        chk(await pg.is_visible('#sl') and rows>=40,f'모양 목록 표시: {rows}개 행(경기장+코트+백보드)')
        miss=await pg.evaluate("[...document.querySelectorAll('#sl tr')].filter(r=>r.innerText.includes('이름 못 찾음')&&r.innerText.includes('코트')).map(r=>r.children[3].innerText)");print('코트 못 찾음',miss)
        chk(sorted(miss)==sorted(['tlgs','tlgd','tnba','tlge','owodw','owodw']),'pgym2 코트: 이름 못 찾은 모양 = tlgs,tlgd,tnba,tlge,owodw×2 (STEP31 표와 일치)')
        await pg.screenshot(path=os.path.join(HERE,'shot_src_color.png'),full_page=True)
        def px(): return pg.evaluate("(()=>{const c=$('mc'),g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data;let r=0,gr=0,n=0;for(let i=0;i<d.length;i+=4){if(d[i+3]){n++;if(d[i]>180&&d[i+1]<80)r++;}}return [n,r]})()")
        n0,r0=await px();chk(r0>0,f'빨강 픽셀 있음({r0}/{n0})')
        # owodw 숨기기 → 칠한 픽셀 수 변화
        await pg.evaluate("[...document.querySelectorAll('#sl tr')].filter(r=>r.innerText.includes('owodw')).forEach(r=>{const c=r.querySelector('input');c.checked=true;c.dispatchEvent(new Event('change'))})");await pg.wait_for_timeout(500)
        n1,r1=await px();chk(n1<n0 and r1<r0,f'owodw 2개 숨기면 칠한 픽셀 {n0}→{n1}, 빨강 {r0}→{r1}')
        # 출처 모드/재질 모드 전환
        await pg.uncheck('#cmiss');await pg.wait_for_timeout(500)
        n2,r2=await px();chk(r2==0,f'출처 색+빨강 끔: 빨강 픽셀 0({r2})')
        await pg.check('#cmiss');await pg.check('input[name=cmode][value=src]')
        # 코트를 A로 바꾸면 목록 갱신
        await pg.evaluate("applyGroup('pgymcrt',0);render()");await pg.wait_for_timeout(800)
        src=await pg.evaluate("[...new Set([...document.querySelectorAll('#sl tr')].filter(r=>r.innerText.includes('코트')).map(r=>r.children[4].innerText))]");print(src)
        chk(src==['A'],'코트만 A로 바꾸면 목록의 코트 출처가 A로 갱신')
        # 저장은 영향 없음
        await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(600)
        chk(await pg.evaluate("!!window.__saved"),'저장 동작 정상(숨김은 viv에 영향 없음)')
        chk(not errs,'페이지 오류 없음 '+str(errs))
        await pg.screenshot(path=os.path.join(HERE,'shot_after.png'),full_page=True);await b.close()
    open(os.path.join(HERE,'test_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
