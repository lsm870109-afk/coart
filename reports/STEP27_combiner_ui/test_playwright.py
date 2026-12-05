import asyncio,glob,os,struct
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_코트_조합_도구.html'
FILES=sorted(glob.glob('/tmp/claude-0/court/x/pgym*.viv'));OUT=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
def rd(d):
    n=struct.unpack('>I',d[8:12])[0];p=16;E={}
    for i in range(n):
        off,sz=struct.unpack('>II',d[p:p+8]);z=d.index(b'\0',p+8);E[d[p+8:z].decode()]=d[off:off+sz];p=z+1
    return E
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1100});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto('file://'+TOOL)
        await pg.set_input_files('#fl',FILES);await pg.wait_for_timeout(5000)
        chk('4종류' in await pg.inner_text('#fst'),'4종류 불러옴')
        ncard=await pg.evaluate("document.querySelectorAll('.gcard').length");nb=await pg.evaluate("document.querySelectorAll('.gcard button.gb').length")
        chk(ncard==3 and nb==12,f'덩어리 카드 {ncard}개, 선택 버튼 {nb}개(3×4)')
        on=await pg.evaluate("[...document.querySelectorAll('.gcard')].map(c=>[...c.querySelectorAll('button.gb')].map(b=>b.classList.contains('on')?1:0).join(''))");chk(on==['1000']*3,f'처음엔 3덩어리 모두 A {on}')
        chk(not await pg.is_visible('#tb2'),'고급 끔: 파일별 표는 숨김')
        indep=await pg.evaluate("[...document.querySelectorAll('#tb tr[data-n]')].map(r=>r.dataset.n)");print(indep)
        chk(set(indep)=={'pgym_lightbloom.fsh','pgym_lightmap.fsh','pgymstd_3dcrowd.o','pgymstd_bloom.o','pgymstd_flash.o','pgymstd_scriptorInfo.o','tnet.fsh'},'따로 고르는 파일 7개(조명 번짐·맵·관중·번짐·플래시·벤치·tnet)')
        async def save():
            await pg.evaluate("window.__saved=null");await pg.click('#sv');await pg.wait_for_timeout(600)
            return bytes(await pg.evaluate("Array.from(window.__saved)"))
        o=open(FILES[0],'rb').read();s=await save();chk(s==o,'처음 상태 저장 = pgym1.viv와 바이트 동일')
        # 코트를 C(id 2)로
        await pg.click('.gcard:nth-of-type(2) button.gb[data-s="2"]');await pg.wait_for_timeout(1500)
        on=await pg.evaluate("[...document.querySelectorAll('.gcard')].map(c=>[...c.querySelectorAll('button.gb')].map(b=>b.classList.contains('on')?1:0).join(''))");chk(on==['1000','0010','1000'],f'코트만 C로, 나머지 A {on}')
        s=await save();E=rd(s);E1=rd(o);E4=rd(open(FILES[3],'rb').read())
        chk(all(E[k]==E4[k] for k in E if k.startswith('pgymcrt')),'pgymcrt 덩어리 전부가 pgym4의 것')
        chk(all(E[k]==E1[k] for k in E if not k.startswith('pgymcrt')),'나머지는 pgym1의 것')
        chk(len(E)==20,'항목 수 20')
        # 따로 고르는 파일: flash.o는 C에만 있음 → C 선택하면 21개
        await pg.click('#tb td.pk[data-n="pgymstd_flash.o"][data-s="2"]');await pg.wait_for_timeout(500)
        s=await save();E=rd(s);chk(len(E)==21 and E['pgymstd_flash.o']==E4['pgymstd_flash.o'],'flash.o를 C로 고르면 21개 항목, 내용은 pgym4의 것')
        # 경기장을 D(id 3)로
        await pg.click('.gcard:nth-of-type(1) button.gb[data-s="3"]');await pg.wait_for_timeout(1500)
        s=await save();E=rd(s);E6=rd(open(FILES[6-0] if False else sorted(glob.glob('/tmp/claude-0/court/x/pgym6.viv'))[0],'rb').read())
        chk(all(E[k]==E6[k] for k in E if k.startswith('pgymstd.') or k in('pgymstd_vram.fsh','pgymstd_lowref.ebo','pgymstd_highref.ebo','pgymstd_trans.ebo')),'경기장 덩어리 전부가 pgym6의 것')
        # 한 덩어리 안에서는 한 viv만: 경기장 카드에서 on이 하나뿐
        on=await pg.evaluate("[...document.querySelectorAll('.gcard')[0].querySelectorAll('button.gb.on')].length");chk(on==1,'덩어리 안에서 하나만 선택됨')
        lis=await pg.evaluate("[...document.querySelectorAll('#chk li')].map(l=>l.className+': '+l.textContent)");chk(not any('섞임' in l for l in lis),'덩어리 선택에서는 "섞임" 경고가 나오지 않음')
        # 고급: 파일별로 풀기
        await pg.check('#adv');await pg.wait_for_timeout(500)
        chk(await pg.is_visible('#tb2'),'고급 켬: 파일별 표 보임')
        dis=await pg.evaluate("[...document.querySelectorAll('.gcard button.gb')].every(b=>b.disabled)");chk(dis,'고급 켬: 덩어리 버튼은 비활성')
        await pg.click('#tb2 td.pk[data-n="pgymstd.ebo"][data-s="1"]');await pg.wait_for_timeout(1500)
        lis=await pg.evaluate("[...document.querySelectorAll('#chk li')].map(l=>l.className+': '+l.textContent)");print('\n'.join(lis))
        chk(any(l.startswith('wn') and '섞임' in l for l in lis),'고급에서 모델만 B로 → 섞임 경고')
        chk(any(l.startswith('wn') and '찾았는데' in l for l in lis),'모델 B + 텍스처 D → 텍스처를 덜 찾음 경고')
        await pg.uncheck('#adv');await pg.wait_for_timeout(1500)
        on=await pg.evaluate("[...document.querySelectorAll('.gcard')].map(c=>[...c.querySelectorAll('button.gb')].map(b=>b.classList.contains('on')?1:0).join(''))");chk(on[0]=='0100','고급 끄면 경기장 덩어리가 모델 쪽 viv(B)로 맞춰짐 '+str(on))
        s=await save();E=rd(s);E2=rd(open(FILES[1],'rb').read());chk(all(E[k]==E2[k] for k in E if k=='pgymstd.fsh' or k=='pgymstd.ebo' or k=='pgymstd_vram.fsh'),'맞춰진 뒤 경기장 파일이 모두 pgym2의 것')
        # 미리보기
        await pg.click('.gcard:nth-of-type(1) button[data-pv]');await pg.wait_for_timeout(2500)
        n=await pg.evaluate("document.querySelectorAll('canvas.mini').length");chk(n==4,f'모델 미리보기 미니 3D {n}개')
        await pg.click('#mv');await pg.wait_for_timeout(2500)
        px=await pg.evaluate("(c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i]>0)n++;return n})(document.getElementById('mc'))");chk(px>3000,f'조합 모델 미리보기 그려짐({px})')
        await pg.screenshot(path=OUT+'/tool_screenshot.png',full_page=True)
        rep=await pg.inner_text('#rep');chk('덩어리: 경기장' in rep and '따로 고른 파일' in rep,'저장 결과에 덩어리·따로 고른 파일 요약: '+rep.replace(chr(10),' ')[:160])
        chk(not errs,'페이지 오류 없음 '+str(errs));await b.close()
    open(OUT+'/test_result.txt','w').write('\n'.join(R)+('\nALL PASS\n' if all(r.startswith('PASS') for r in R) else '\nFAILED\n'))
asyncio.run(main())
