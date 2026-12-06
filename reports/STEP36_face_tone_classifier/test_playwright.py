import asyncio,glob,os,json,zipfile,io,shutil
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_얼굴_피부톤_분류기.html'
SRC=sorted(glob.glob('/home/claude/lsm870109-afk/fsh-tool/*.fsh'));HERE=os.path.dirname(os.path.abspath(__file__));R=[]
TMP='/tmp/claude-0/facefsh';shutil.rmtree(TMP,ignore_errors=True);os.makedirs(TMP)
for f in SRC:shutil.copy(f,TMP)
# 규모 시험용: 이름을 바꾼 복사본 36명분(본 파일+짝)
for k in range(9):
    for n in ('kakihoo','kisanmi','nahyuil','sajinwo'):
        shutil.copy(f'{TMP}/{n}.fsh',f'{TMP}/{n}{k}.fsh');shutil.copy(f'{TMP}/{n}r.fsh',f'{TMP}/{n}{k}r.fsh')
FILES=sorted(glob.glob(TMP+'/*.fsh'))
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1100});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        chk(not await pg.is_visible('#grid .fc'),'불러오기 전에는 카드가 없음')
        await pg.set_input_files('#files',FILES);await pg.wait_for_timeout(2500)
        n=await pg.evaluate("document.querySelectorAll('#grid .fc').length");chk(n==40,f'파일 {len(FILES)}개 → 얼굴 카드 {n}개(짝 묶음)')
        ok=await pg.evaluate("ITEMS.every(i=>i.th.px&&i.pair)");chk(ok,'모든 카드에 그림이 있고 짝 파일이 묶임')
        sz=await pg.evaluate("[...new Set(ITEMS.map(i=>i.th.w+'x'+i.th.h))]");print(sz)
        # 드롭다운으로 지정
        await pg.evaluate("ITEMS[0].g=1;render()");
        sel=pg.locator('#grid .fc select').nth(1);await sel.select_option('3');
        # 숫자키
        await pg.locator('#grid .fc').nth(2).hover();await pg.keyboard.press('5')
        g=await pg.evaluate("ITEMS.slice(0,3).map(i=>i.g)");chk(g==[1,3,5],f'드롭다운·숫자키 지정 {g}')
        # 일괄 지정: 카드 클릭으로 선택 후 '청'(2)
        for i in (3,4,5):await pg.locator('#grid .fc canvas').nth(i).click()
        await pg.select_option('#bulk','2');await pg.click('#bapply')
        g=await pg.evaluate("ITEMS.slice(3,6).map(i=>i.g)");chk(g==[2,2,2],f'일괄 지정 {g}')
        # 흑(4)도 몇 개
        await pg.evaluate("ITEMS[6].g=4;ITEMS[7].g=4;render()")
        cnt=await pg.evaluate("ITEMS.reduce((a,i)=>(a[i.g]=(a[i.g]||0)+1,a),{})");print(cnt)
        # 필터
        await pg.select_option('#flt','2');await pg.wait_for_timeout(200)
        chk(await pg.evaluate("document.querySelectorAll('#grid .fc').length")==3,'보기 필터: 청 3명만 표시')
        await pg.select_option('#flt','all')
        # ZIP 내려받기: 청
        async with pg.expect_download() as d:
            await pg.click('button[data-z="2"]')
        dl=await d.value;path=os.path.join(HERE,'out_청.zip');await dl.save_as(path)
        z=zipfile.ZipFile(path);names=z.namelist();print(names)
        chk(z.testzip() is None,'ZIP 무결성 통과(zipfile.testzip)')
        names_expected=[]
        for i in await pg.evaluate("ITEMS.map((i,k)=>i.g===2?[i.name,i.pair.name]:null).filter(x=>x)"):names_expected+=i
        chk(sorted(names)==sorted(names_expected),f'청 ZIP에 선택한 3명의 본 파일·짝 파일 {len(names)}개')
        same=all(z.read(n)==open(os.path.join(TMP,n),'rb').read() for n in names);chk(same,'ZIP 안 파일이 원본과 바이트 동일')
        # 저장/불러오기
        async with pg.expect_download() as d2:
            await pg.click('#sv')
        jp=os.path.join(HERE,'out_groups.json');await (await d2.value).save_as(jp);J=json.load(open(jp));print(len(J['assign']))
        chk(len(J['assign'])==sum(v for k,v in cnt.items() if k!='0'),f'분류 JSON {len(J["assign"])}명 저장')
        await pg.evaluate("ITEMS.forEach(i=>i.g=0);render()")
        await pg.set_input_files('#ld',jp);await pg.wait_for_timeout(400)
        g=await pg.evaluate("ITEMS.slice(0,8).map(i=>i.g)");chk(g==[1,3,5,2,2,2,4,4],f'JSON 불러오기로 분류 복원 {g}')
        # 원본은 그대로
        chk(all(open(f,'rb').read()==open(os.path.join(TMP,os.path.basename(f)),'rb').read() for f in SRC),'불러온 원본은 바뀌지 않음')
        chk(not errs,'페이지 오류 없음 '+str(errs))
        await pg.screenshot(path=os.path.join(HERE,'tool_screenshot.png'),full_page=False);await b.close()
    open(os.path.join(HERE,'test_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
