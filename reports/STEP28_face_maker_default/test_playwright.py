import asyncio,os,struct,numpy as np
from playwright.async_api import async_playwright
NEW='/home/claude/coart/tools/NBA_Live_custom_face_maker_기본얼굴.html'
ORIG='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/842db2c7-NBA_Live_custom_face_maker.html'
EBO='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/c9b86891-kabaehoB.ebo'
OUT=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
b=open(EBO,'rb').read();off=struct.unpack('<I',b[0x120:0x124])[0];D=np.frombuffer(b,'<f4',573*3,off)
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']);errs=[]
        async def grab(path,tag):
            pg=await br.new_page(viewport={'width':1250,'height':820});pg.on('pageerror',lambda e:errs.append(tag+': '+str(e)))
            await pg.goto('file://'+path);await pg.wait_for_timeout(2500);return pg
        pg=await grab(NEW,'new');po=await grab(ORIG,'orig')
        async def get_ebo(page):
            async with page.expect_download() as dl:
                await page.evaluate("document.getElementById('oe').click()")
            f=await dl.value;pth=OUT+'/_dl.ebo';await f.save_as(pth);return open(pth,'rb').read()
        def delta(x):
            o=struct.unpack('<I',x[0x120:0x124])[0];return np.frombuffer(x,'<f4',573*3,o)
        out=await get_ebo(pg);outo=await get_ebo(po);os.remove(OUT+'/_dl.ebo')
        Dn=delta(out);Do=delta(outo)
        chk(np.abs(Dn-D).max()<1e-5,'새 파일: 슬라이더 0으로 [EBO 받기] → 변위가 kabaehoB.ebo와 일치(573점×3, 최대 차 %g)'%np.abs(Dn-D).max())
        chk(np.abs(Do-D).max()>1e-3,'원본 페이지는 kabaehoB와 다름(비교용, 평균 차 %.4f, 다른 점 %d)'%(np.abs(Do-D).mean(),int((np.abs(Do-D).reshape(-1,3).max(1)>1e-6).sum())))
        chk(len(out)==len(outo),'출력 EBO 크기 동일(템플릿 변경 없음) %d B'%len(out))
        lab=await pg.evaluate("document.querySelector('input[name=bs][value=sd]').parentElement.textContent.trim()")
        chk(lab=='기본 얼굴','라디오 이름 "기본 얼굴" 그대로: %r'%lab)
        body=await pg.evaluate("document.body.innerText")
        chk('default face.ebo' not in body and 'default face' not in (await pg.content()).replace('DEFAULT_FACE_EBO',''),'화면과 코드에 옛 이름 default face.ebo 없음')
        rb=await pg.inner_text('#rb');chk('기본 얼굴 기준' in rb,'상태 줄: %r'%rb)
        await pg.evaluate("document.getElementById('hmsd').click()");await pg.wait_for_timeout(500)
        hm=await pg.inner_text('#hmi');chk('기본 얼굴 형태' in hm,'머리형 불러오기 버튼 동작/이름: %r'%hm[:50])
        await pg.screenshot(path=OUT+'/tool_screenshot_new.png');await po.screenshot(path=OUT+'/tool_screenshot_original.png')
        chk(not errs,'페이지 오류 없음 %s'%errs);await br.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
