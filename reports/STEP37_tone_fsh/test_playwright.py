import asyncio,glob,os,zipfile,io,struct,shutil,math
from playwright.async_api import async_playwright
TOOL='/home/claude/coart/tools/NBA06_얼굴_색조_작업대_fsh.html'
S='/home/claude/lsm870109-afk/fsh-tool/';NAMES=['kakihoo','kisanmi','nahyuil','sajinwo']
HERE=os.path.dirname(os.path.abspath(__file__));R=[]
def chk(c,m):R.append(('PASS ' if c else 'FAIL ')+m);print(R[-1])
FILES=[S+n+s+'.fsh' for n in NAMES for s in ('','r')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1250,'height':1500});errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file://'+TOOL)
        await pg.set_input_files('#files',FILES);await pg.wait_for_timeout(4000)
        n=await pg.evaluate("items.length");chk(n==4 and await pg.evaluate("!demo"),f'fsh 8개(본 4+짝 4) → 얼굴 {n}명, 데모 해제')
        chk(await pg.evaluate("items.every(i=>i.fsh&&i.fsh.pair)"),'짝 파일(…r.fsh)이 본 파일에 붙음')
        # 분류 txt
        txt=os.path.join(HERE,'groups.txt');open(txt,'w',encoding='utf-8-sig').write("# 시험\nkakihoo.fsh\t황\nkisanmi.fsh\t적\nnahyuil.fsh\t흑\nsajinwo.fsh\t기타\nnone.fsh\t청\n")
        await pg.set_input_files('#gtxt',txt);await pg.wait_for_timeout(500)
        g=await pg.evaluate("items.map(i=>i.name+':'+G[groupOf(i)]+(i.manual!=null?'(수동)':''))");print(g);msg=await pg.inner_text('#msg');print(msg)
        chk(g==['kakihoo.fsh:노랑(수동)','kisanmi.fsh:빨강(수동)','nahyuil.fsh:어두운 피부(수동)','sajinwo.fsh:기타·수동(수동)'],'분류 txt 적용: 황→노랑, 적→빨강, 흑→어두운 피부, 기타→기타·수동')
        r=await pg.evaluate("(()=>{const a=applyGroupText('kakihoo.fsh\\t백');return [a.n,G[groupOf(items[0])]]})()");chk(r==[1,'중립'],f'백→중립 연결 {r}')
        await pg.set_input_files('#gtxt',txt);await pg.wait_for_timeout(300)
        chk('목록에 없는 이름 1개' in msg,'없는 이름은 건너뛰고 알려 줌')
        # 보정: 노랑 프리셋 값을 확실히 바꿔 변화를 만든다. sajinwo는 원본 유지
        await pg.evaluate("cfg.presets[0].sat=-30;cfg.presets[0].hue=-8;cfg.presets[1].b=12;cfg.presets[4].bri=10;items[3].keep=true;items.forEach(i=>i.ok=false)")
        async with pg.expect_download() as d:
            await pg.click('#fzip')
        path=os.path.join(HERE,'out.zip');await (await d.value).save_as(path)
        z=zipfile.ZipFile(path);names=sorted(z.namelist());print(names)
        chk(z.testzip() is None,'ZIP 무결성 통과')
        chk(names==sorted([n+'.fsh' for n in NAMES]+[n+'r.fsh' for n in NAMES]+['report.csv']),'ZIP에 보정한 fsh 4개 + 짝 파일 4개 + report.csv')
        for n in NAMES:
            o=open(S+n+'.fsh','rb').read();w=z.read(n+'.fsh')
            same=w==o;print(n,'크기',len(o),'→',len(w),'동일' if same else '변경')
            chk(len(w)==len(o),f'{n}.fsh 크기 동일 {len(o)}')
            if n=='sajinwo':chk(same,'원본 유지로 둔 얼굴은 바이트까지 동일')
            else:chk(not same,f'{n}.fsh는 보정으로 바뀜')
            chk(z.read(n+'r.fsh')==open(S+n+'r.fsh','rb').read(),f'{n}r.fsh(짝 파일)는 원본 그대로')
        # 바뀌지 않은 블록은 원본 바이트 그대로 + 바뀐 블록의 화질
        for n in ('kakihoo','nahyuil'):
            o=open(S+n+'.fsh','rb').read();w=z.read(n+'.fsh');off=48+32
            kind=o[48];bs=8 if kind==0x60 else 16;w_=struct.unpack('<I',o[48+24:48+28])[0]
            nb=(w_//4)**2;ch=0
            for k in range(nb):
                a=off+k*bs;ch+= o[a:a+bs]!=w[a:a+bs]
            hdr_same=o[:off]==w[:off] and o[off+((w_//4)**2)*bs:]==w[off+((w_//4)**2)*bs:] if kind==0x60 else True
            print(n,'레벨0 블록',nb,'바뀐 블록',ch)
            chk(0<ch<=nb,f'{n}: 바뀐 블록 {ch}/{nb}(전부 다 바뀌지 않음 또는 일부)')
            chk(o[:off]==w[:off],f'{n}: 머리부분(32B 헤더 등)은 그대로')
        # 출력 fsh를 도구 안에서 다시 읽어 보정 목표와 비교(화질)
        res=await pg.evaluate("""()=>{const out=window.__fshOut,r=[];
          for(const it of items){const f=out.find(x=>x[0]===it.name);const bytes=f[1],e=it.fsh.e;const d=fshData(bytes),ff=parseFsh(d),en=ff.list.find(x=>!/r$/i.test(x.name))||ff.list[0];
            const px=decodeTex(d,en),tgt=render(it).data;let se=0,n=0,mx=0;for(let i=0;i<px.length;i++){if(i%4===3)continue;const dd=px[i]-tgt[i];se+=dd*dd;n++;if(Math.abs(dd)>mx)mx=Math.abs(dd)}
            r.push([it.name,10*Math.log10(255*255/Math.max(se/n,1e-9)),mx])}return r}""")
        for nme,psnr,mx in res:
            print(nme,'PSNR(출력 fsh 풀기 vs 보정 목표) %.1f dB, 최대 차이 %d'%(psnr,mx))
            chk(psnr>35,f'{nme}: 보정 목표 대비 화질 {psnr:.1f} dB')
        rep=z.read('report.csv').decode('utf-8-sig');print(rep)
        # 같은 도구로 보정본 fsh를 다시 읽을 수 있는지
        chk(await pg.evaluate("window.__fshOut.slice(0,8).every(x=>{try{const f=parseFsh(fshData(x[1]));return f&&f.list.length>0}catch(e){return false}})"),'출력 fsh 전부 다시 읽힘(parseFsh)')
        chk(not errs,'페이지 오류 없음 '+str(errs))
        await pg.screenshot(path=os.path.join(HERE,'tool_screenshot.png'));await b.close()
    open(os.path.join(HERE,'test_result.txt'),'w').write('\n'.join(R)+'\n')
asyncio.run(main())
