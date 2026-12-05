import asyncio,hashlib,glob,os,sys
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'))
OUT=os.path.dirname(os.path.abspath(__file__))
R=[]
def chk(c,m):
    R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1100,'height':900})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(1500)
        chk('4종류' in await pg.inner_text('#fst'),'7개 중 같은 내용 묶음 → 4종류: '+await pg.inner_text('#fst'))
        n=await pg.evaluate("NAMES.length");chk(n>=21,f'항목 이름 합집합 {n}개')
        # 기준 A 그대로 저장 → pgym1과 바이트 동일
        async def save():
            await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(500)
            return bytes(await pg.evaluate("Array.from(window.__saved)"))
        s=await save();o=open(FILES[0],'rb').read()
        chk(s==o,'기준 A 그대로 저장 = pgym1.viv와 바이트 동일')
        chk('검증 통과' in await pg.inner_text('#rep'),'다시 읽기 검증 통과')
        # 조합: pgymcrt 묶음을 4번(D)에서
        await pg.select_option('select[data-g=pgymcrt]','2');await pg.wait_for_timeout(200)
        s2=await save()
        import struct
        def rd(d):
            n=struct.unpack('>I',d[8:12])[0];p=16;E={}
            for i in range(n):
                off,sz=struct.unpack('>II',d[p:p+8]);z=d.index(b'\0',p+8);E[d[p+8:z].decode()]=d[off:off+sz];p=z+1
            return E
        E2=rd(s2);E4=rd(open(FILES[3],'rb').read());E1=rd(o)
        chk(all(E2[k]==E4[k] for k in E2 if k.startswith('pgymcrt')),'pgymcrt 묶음 파일이 4번 것과 동일')
        chk(all(E2[k]==E1[k] for k in E2 if not k.startswith('pgymcrt')),'나머지는 기준(1번) 것과 동일')
        chk(len(E2)==len(E1),'항목 수 유지 %d'%len(E2))
        chk('검증 통과' in await pg.inner_text('#rep'),'조합 저장도 다시 읽기 검증 통과')
        # 미리보기
        await pg.click('tr[data-n="pgymcrt.fsh"] td:first-child');await pg.wait_for_timeout(500)
        nc=await pg.evaluate("document.querySelectorAll('#pvs canvas').length");chk(nc>0,f'pgymcrt.fsh 미리보기 그림 {nc}개')
        per=await pg.evaluate("[...document.querySelectorAll('#pvs .pv')].map(d=>d.querySelectorAll('canvas').length)");chk(all(v>0 for v in per),f'4종류 모두 그림이 나옴(압축 파일 포함) {per}')
        await pg.click('tr[data-n="pgymstd.fsh"] td:first-child');await pg.wait_for_timeout(600)
        per2=await pg.evaluate("[...document.querySelectorAll('#pvs .pv')].map(d=>d.querySelectorAll('canvas').length)");chk(all(v>0 for v in per2),f'pgymstd.fsh도 4종류 모두 그림 {per2}')
        await pg.screenshot(path=OUT+'/tool_screenshot.png',full_page=True)
        chk(not errs,'페이지 오류 없음 '+str(errs))
        await b.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
