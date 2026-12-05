import asyncio,os
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_EBO_모양_미리보기.html'
OUT=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':900});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl','/tmp/claude-0/court/x/pgym1.viv');await pg.wait_for_timeout(2500)
        st=await pg.inner_text('#st');print(st)
        chk('모양 18개' in st and '삼각형 14,404개' in st,'pgymstd: 모양 18, 삼각형 14,404 (파이썬 결과와 동일)')
        chk('기록과 실제 일치' in st,'재질 기록(점·삼각형 수)과 실제 일치')
        rows=await pg.evaluate("[...document.querySelectorAll('#ls tr[data-i]')].map(r=>[...r.querySelectorAll('td')].slice(2,4).map(t=>t.textContent).join('/'))")
        chk(rows[5]=='sideline/bleachers_ta_00' and rows[13]=='StadiumBase/bleachers_ta_00','객석 모양 #5·#13 이름 표시')
        px=await pg.evaluate("(()=>{const c=document.getElementById('cv');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>0)n++;return n})()")
        chk(px>20000,f'화면에 그림이 그려짐(픽셀 {px})')
        await pg.screenshot(path=OUT+'/tool_screenshot.png')
        await pg.click('tr[data-i="5"]');await pg.wait_for_timeout(300)
        chk(await pg.evaluate("SEL")==5,'행 클릭 → 모양 5 선택')
        await pg.screenshot(path=OUT+'/tool_screenshot_selected.png')
        await pg.click('#sn');await pg.wait_for_timeout(200)
        px0=await pg.evaluate("(()=>{const c=document.getElementById('cv');const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>0)n++;return n})()")
        chk(px0==0,'모두 숨김 → 그림 없음')
        await pg.click('#sa')
        await pg.select_option('#es','pgymcrt.ebo');await pg.wait_for_timeout(1200)
        st=await pg.inner_text('#st');print(st);chk('모양 9개' in st and '삼각형 1,349개' in st,'pgymcrt: 모양 9, 삼각형 1,349')
        await pg.screenshot(path=OUT+'/tool_screenshot_court.png')
        await pg.select_option('#es','pgymbbd.ebo');await pg.wait_for_timeout(1000)
        st=await pg.inner_text('#st');print(st);chk('모양 3개' in st and '삼각형 953개' in st,'pgymbbd: 모양 3, 삼각형 953')
        # 압축 안 된 단독 .ebo 입력(풀린 파일)도 읽는지
        open('/tmp/claude-0/ebo/unp.ebo','wb').write(__import__('subprocess').check_output(['python3','-c',"import sys;sys.path.insert(0,'/tmp/claude-0/ebo');from rp import refdec;sys.stdout.buffer.write(refdec(open('/tmp/claude-0/ebo/pgymcrt.ebo','rb').read()))"]))
        await pg.set_input_files('#fl','/tmp/claude-0/ebo/unp.ebo');await pg.wait_for_timeout(1000)
        chk('모양 9개' in await pg.inner_text('#st'),'풀린 .ebo 단독 파일도 읽힘')
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
