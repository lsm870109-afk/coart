import asyncio,glob,os
from playwright.async_api import async_playwright
C='/home/claude/coart/tools/NBA06_코트_조합_도구.html';P='/home/claude/coart/tools/NBA06_EBO_모양_미리보기.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'));OUT=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
BB="(si)=>{const sh=eboShapes(si,'pgymstd.ebo');const q=bbox(sh);return q.mx[0]-q.mn[0]}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1000});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+C);await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(3500)
        sh=await pg.evaluate("[0,1,2,3].map(i=>eboShapes(i,'pgymstd.ebo').filter(x=>x.shell).map(x=>x.mat))");print(sh)
        chk(sh==[[],['ocld'],[],['skyDome']],'껍질 판정: B=ocld, D=skyDome, A·C=없음')
        on=await pg.evaluate("[0,1,2,3].map(i=>{const q=bbox(eboShapes(i,'pgymstd.ebo'));return Math.round(q.mx[0]-q.mn[0])})");print('숨김 켬 폭',on)
        await pg.evaluate("document.getElementById('hs').checked=false")
        off=await pg.evaluate("[0,1,2,3].map(i=>{const q=bbox(eboShapes(i,'pgymstd.ebo'));return Math.round(q.mx[0]-q.mn[0])})");print('숨김 끔 폭',off)
        chk(on[1]<200 and off[1]>450,f'B 가로 폭 {off[1]} → {on[1]} (껍질 숨김)')
        chk(on[0]==off[0] and on[2]==off[2],'껍질 없는 A·C는 변화 없음')
        await pg.evaluate("document.getElementById('hs').checked=true")
        await pg.click('tr[data-n="pgymstd.ebo"] td:first-child');await pg.wait_for_timeout(2500)
        txt=await pg.evaluate("[...document.querySelectorAll('#pvs .pv .m')].map(m=>m.textContent)");print(txt)
        chk(any('껍질 ocld' in t for t in txt) and any('껍질 skyDome' in t for t in txt),'미니 아래 껍질 표시')
        await pg.screenshot(path=OUT+'/tool_screenshot_combiner.png',full_page=True)
        # 조합 점검 경고(크기)가 껍질 숨김과 무관하게 동작하는지: 껍질 포함 폭 기준 → 기존 동작 유지 확인은 step8 테스트로
        # 미리보기 도구
        pg2=await b.new_page(viewport={'width':1250,'height':900});pg2.on('pageerror',lambda e:errs.append(str(e)))
        await pg2.goto('file://'+P);await pg2.set_input_files('#fl','/tmp/claude-0/court/x/pgym2.viv');await pg2.wait_for_timeout(2500)
        await pg2.select_option('#es','pgymstd.ebo');await pg2.wait_for_timeout(1500)
        R1=await pg2.evaluate("V.R");await pg2.evaluate("document.getElementById('hs').checked=false;document.getElementById('hs').onchange()");R0=await pg2.evaluate("V.R")
        print('반지름',R1,R0);chk(R1<120 and R0>200,f'미리보기 도구 B: 화면 반지름 {R0:.0f} → {R1:.0f}')
        await pg2.evaluate("document.getElementById('hs').checked=true;document.getElementById('hs').onchange()");await pg2.wait_for_timeout(500)
        await pg2.screenshot(path=OUT+'/tool_screenshot_preview_B.png')
        chk('(껍질)' in await pg2.inner_text('#ls'),'모양 표에 (껍질) 표시')
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
