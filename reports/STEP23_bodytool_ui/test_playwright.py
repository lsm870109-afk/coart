import sys
from playwright.sync_api import sync_playwright
A='/mnt/user-data/attachments/11b62cf8-7221-5428-9c7a-ed0c1c68e984/a111aa30-body_tool_head_rev45.html'
B='/tmp/claude-0/b/body_tool_head_rev46.html'
ok=True
def chk(c,m):
    global ok;print(('PASS ' if c else 'FAIL ')+m);ok&=bool(c)
def run(path):
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':1600},accept_downloads=True);errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('file://'+path);pg.wait_for_timeout(1500)
        info={'errs':errs}
        info['vis']={i:pg.is_visible('#'+i) for i in ['lc','comp','tw','tv','sx','gl','gh','arm','ts','tz','sw','leg','shoe']}
        info['help']=(pg.is_visible('#helpBox') if pg.query_selector('#helpBox') else None)
        vals={i:pg.input_value('#'+i) for i in ['lc','comp','tw','tv','sx','gl','gh']};info['vals']=vals
        try:
            with pg.expect_download(timeout=20000) as d: pg.click('#dl3')
            path2='/tmp/claude-0/b/out_'+('A' if path==A else 'B')+'.bin';d.value.save_as(path2);info['out']=open(path2,'rb').read()
        except Exception as e: info['out']=None;info['err']=str(e)[:120]
        if pg.query_selector('#helpTg'):
            pg.check('#helpTg');info['help_after']=pg.is_visible('#helpBox')
        pg.screenshot(path='/tmp/claude-0/b/'+('A' if path==A else 'B')+'.png',full_page=True)
        return info
a=run(A);b=run(B)
print('A vis',a['vis'],a['vals']);print('B vis',b['vis'],b['vals'],'help',b['help'],b.get('help_after'))
chk(not a['errs'] and not b['errs'],'페이지 오류 없음 '+str(a['errs'])+str(b['errs']))
for i in ['lc','comp','tw','tv','sx','gl','gh']:chk(a['vis'][i] and not b['vis'][i],i+' 원본에서는 보이고 사본에서는 숨김')
for i in ['arm','ts','tz','sw','leg','shoe']:chk(b['vis'][i],i+' 항목은 그대로 보임')
chk(a['vals']==b['vals'],'숨긴 항목의 값이 원본과 같음(기본값 유지)')
chk(b['help'] is False and b.get('help_after') is True,'설명은 처음에 숨김, 체크하면 표시')
print('다운로드',None if a['out'] is None else len(a['out']),None if b['out'] is None else len(b['out']),a.get('err'),b.get('err'))
chk(a['out'] is not None and a['out']==b['out'],'기본 상태 저장 결과가 원본 도구와 바이트 동일')
print('ALL PASS' if ok else 'SOME FAIL')
