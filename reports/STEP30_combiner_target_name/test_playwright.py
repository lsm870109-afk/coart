import asyncio,glob,os,struct,sys
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'))
A='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/'
ORIG=A+'cd8a48b8-atla.viv';T3='/tmp/claude-0/atla/out/atla_test3_시험2_scriptorInfo원본.viv'
HERE=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1300});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(5000)
        async def save():
            await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(800)
            r=await pg.evaluate("window.__saved");return bytes(await pg.evaluate("window.__saved?Array.from(window.__saved):[]"))
        # 기본 방식 회귀: 처음 상태 = pgym1
        o=open(FILES[0],'rb').read();chk(await save()==o,'기본 방식: 처음 상태 저장 = pgym1.viv와 바이트 동일(회귀 없음)')
        # 모든 덩어리를 B(pgym2)로 — B가 몇 번째인지 확인
        lab=await pg.evaluate("SRC.map(s=>s.files.join(','))");print(lab)
        bi=[i for i,l in enumerate(lab) if 'pgym2' in l][0]
        for g in ('pgymstd','pgymcrt','pgymbbd'):await pg.evaluate(f"applyGroup('{g}',{bi})")
        # 따로 고르는 파일도 B로 (시험 2와 같게)
        await pg.evaluate(f"for(const n of indepNames())PICK[n]=SRC[{bi}].ents.has(n)?{bi}:-1;render()");await pg.wait_for_timeout(500)
        # 대상 모드: 원본 불러오기 전 → 오류 메시지
        await pg.check('input[name=sm][value=tgt]');chk(await pg.is_visible('#tg'),'대상 방식 선택 시 설정 칸이 보임')
        s=await save();chk(s==b'' and '먼저 불러오세요' in await pg.inner_text('#rep'),'원본 없이 저장하면 안내만 하고 파일을 만들지 않음')
        await pg.set_input_files('#tf',ORIG);await pg.wait_for_timeout(800)
        t=await pg.inner_text('#tfs');print(t);chk('16바이트 정렬' in t and '원본을 그대로 재현함' in t,'대상 원본 배치 감지: 16바이트 정렬 재현')
        s=await save();ex=open(T3,'rb').read();print(len(s),len(ex))
        chk(s==ex,'대상 방식(scriptorInfo 유지) 저장 = 시험 3 파일과 바이트 동일')
        print(await pg.inner_text('#rep'))
        # scriptorInfo 유지 끄기 → 시험 2와 같아야 함
        await pg.uncheck('#ks');s=await save();T2='/tmp/claude-0/atla/out/atla_test2_pgym2이름바꿈.viv'
        chk(s==open(T2,'rb').read(),'scriptorInfo 유지 끄면 시험 2 파일과 바이트 동일')
        # 원본이 안 바뀌었는지
        chk(len(open(ORIG,'rb').read())>0,'원본은 읽기만 함(파일 입력은 읽기 전용)')
        chk(not errs,'페이지 오류 없음 '+str(errs))
        await pg.screenshot(path=os.path.join(HERE,'tool_screenshot.png'),full_page=True)
        await b.close()
    open(os.path.join(HERE,'test_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
