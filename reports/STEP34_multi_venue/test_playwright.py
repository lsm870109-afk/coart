import asyncio,glob,os
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
A='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/'
V={'atla':A+'cd8a48b8-atla.viv','alls':A+'cd0d0c99-alls.viv','wash':A+'299bc19e-wash.viv','pgym':A+'4239ad96-pgym.viv','easp':A+'d8d68630-easp.viv','dunk':A+'a21353b6-dunk.viv','dkdy':A+'cf3e0307-dkdy.viv','dk3p':A+'8a5b2a0b-dk3p.viv','chic':A+'439cfc81-chic.viv'}
HERE=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1400});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+TOOL)
        # 1) 각 viv를 혼자 불러와 인식 + 자기 자신을 대상으로 저장하면 원본과 바이트 동일
        for n,f in V.items():
            await pg.set_input_files('#fl',[f]);await pg.wait_for_timeout(2500)
            ncard=await pg.evaluate("document.querySelectorAll('.gcard').length");pre=await pg.evaluate("SRC[0]&&SRC[0].pre")
            await pg.check('input[name=sm][value=tgt]');await pg.set_input_files('#tf',[f]);await pg.wait_for_timeout(600)
            await pg.uncheck('#ks')   # scriptorInfo도 자기 것이므로 상관없음
            await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(700)
            out=bytes(await pg.evaluate("window.__saved?Array.from(window.__saved):[]"));orig=open(f,'rb').read()
            note=await pg.inner_text('#tfs')
            chk(ncard==3 and pre in (n,) or (ncard==3 and pre),f'{n}: 덩어리 3개 인식, 경기장 이름 {pre}')
            chk(out==orig,f'{n}: 자기 자신을 대상으로 저장 = 원본과 바이트 동일 ({len(orig):,}B) [{note.split("·")[-1].strip()[:40]}]')
            await pg.check('input[name=sm][value=pgym]')
        # 2) 섞어서: atla(대상) 위에 wash의 경기장 + pgym2 코트
        await pg.set_input_files('#fl',[V['wash'],'/tmp/claude-0/court/x/pgym2.viv']);await pg.wait_for_timeout(5000)
        lab=await pg.evaluate("SRC.map(s=>s.pre+':'+s.files[0])");print(lab)
        iw=[i for i,l in enumerate(lab) if l.startswith('wash')][0];ip=[i for i,l in enumerate(lab) if 'pgym2' in l][0]
        await pg.evaluate(f"applyGroup('pgymstd',{iw});applyGroup('pgymcrt',{ip});applyGroup('pgymbbd',{iw});render()")
        await pg.check('input[name=sm][value=tgt]');await pg.set_input_files('#tf',[V['alls']]);await pg.wait_for_timeout(600)
        await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(800)
        rep=await pg.inner_text('#rep');out=bytes(await pg.evaluate("window.__saved?Array.from(window.__saved):[]"))
        chk('다시 읽기 검증 통과' in rep and out[:4]==b'BIGF','wash 경기장+pgym2 코트를 alls 이름으로 저장: 검증 통과')
        import struct
        chk(struct.unpack('>I',out[4:8])[0]==len(out),'크기 필드가 alls 원본처럼 BE로 기록됨')
        print(rep[:600])
        await pg.screenshot(path=os.path.join(HERE,'tool_screenshot.png'),full_page=True)
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(os.path.join(HERE,'test_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
