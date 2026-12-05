import asyncio,glob,os
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html';F=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1500});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        th=lambda:pg.evaluate("document.querySelector('#tb tr th:last-child').innerText")
        await pg.set_input_files('#fl',[F[1]]);await pg.wait_for_timeout(3000)  # pgym2만
        await pg.click('#mv');await pg.wait_for_timeout(1000)
        r1=await pg.evaluate("document.querySelectorAll('#sl tr').length");w1=await pg.evaluate("[...document.querySelectorAll('#sl tr')].filter(r=>r.innerText.includes('코트')).length")
        # 다른 파일로 다시 불러오기(pgym4만): 목록이 새 파일 기준이어야 함
        await pg.set_input_files('#fl',[F[3]]);await pg.wait_for_timeout(3000)
        chk(not await pg.is_visible('#mc') and not await pg.is_visible('#sl'),'새로 불러오면 이전 미리보기·목록이 지워짐')
        await pg.click('#mv');await pg.wait_for_timeout(1000)
        w2=await pg.evaluate("[...document.querySelectorAll('#sl tr')].filter(r=>r.innerText.includes('코트')).length")
        chk(w1==20 and w2==16,f'다른 viv를 불러오면 목록이 그 viv 기준으로 바뀜: pgym2 코트 {w1}개 → pgym4 코트 {w2}개(원래 16개)')
        chk(await th()=='넣지 않음','pgym 방식: 열 이름 "넣지 않음"')
        await pg.check('input[name=sm][value=tgt]');await pg.wait_for_timeout(400)
        chk(await th()=='원본 유지','대상 이름 방식: 열 이름 "원본 유지"')
        await pg.check('input[name=sm][value=pgym]');await pg.wait_for_timeout(400);chk(await th()=='넣지 않음','되돌리면 "넣지 않음"')
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_reload_label_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
