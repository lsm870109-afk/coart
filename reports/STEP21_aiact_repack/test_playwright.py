# aiact.viv 도구 시험: 무수정 재조립, dunk.act 수정, 항목 교체(크기 변경), 추출
import struct,sys,hashlib
from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_덩크_판정_도구.html'
SRC=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/ai/x/aiact.viv'
def ents(b):
    n=struct.unpack('>H',b[4:6])[0];p=6;r=[]
    for _ in range(n):
        o,s=struct.unpack('>HI',b[p:p+6]);p+=6;e=b.index(0,p);r.append((b[p:e].decode('latin1'),o<<8,s));p=e+1
    return r
orig=open(SRC,'rb').read();E=ents(orig);ok=True
def chk(c,m):
    global ok;print(('PASS ' if c else 'FAIL ')+m);ok&=bool(c)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1000,'height':1400});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+T);pg.set_input_files('#f1',SRC)
    pg.wait_for_function("document.getElementById('s1').textContent.length>8")
    chk('바이트 단위로 같게' in pg.inner_text('#s1'),'무수정 재조립 일치 표시')
    chk(pg.is_disabled('#save'),'변경 없으면 저장 비활성')
    # A: dunk.act 수정
    pg.check('#cReach');pg.fill('#vReach','-1.0');pg.dispatch_event('#vReach','input');pg.wait_for_timeout(300)
    chk(not pg.is_disabled('#save'),'수정 후 저장 활성')
    pg.click('#save');pg.wait_for_timeout(500)
    A=bytes(pg.evaluate("Array.from(window.__saved.bytes)"));print(pg.inner_text('#sv'))
    EA=ents(A);chk([e[0] for e in EA]==[e[0] for e in E],'항목 이름·순서 동일')
    di=[e[0] for e in E].index('dunk.act')
    for i,(e,f) in enumerate(zip(E,EA)):
        da=orig[e[1]:e[1]+e[2]];db=A[f[1]:f[1]+f[2]]
        if i!=di: chk(da==db,f'{e[0]} 내용 동일')
    chk(EA[di][1]==E[di][1] and EA[-1][1]+EA[-1][2]==len(A),'dunk.act 위치 유지, 마지막 항목이 파일 끝(크기 %d→%d: 숫자 자릿수 변화)'%(len(orig),len(A)))
    # B: 항목 교체(크기 변경): 다른 항목 하나를 +1000바이트로
    pg.uncheck('#cReach');pg.dispatch_event('#vReach','input')
    k=0 if di!=0 else 1;name=E[k][0]
    new=orig[E[k][1]:E[k][1]+E[k][2]]+b'\n'+b'x'*1000
    open('/tmp/claude-0/ai/rep.bin','wb').write(new)
    pg.select_option('#itSel',str(k));pg.set_input_files('#itRep','/tmp/claude-0/ai/rep.bin');pg.wait_for_timeout(300)
    chk(not pg.is_disabled('#save'),'교체만으로 저장 활성')
    pg.click('#save');pg.wait_for_timeout(500);print(pg.inner_text('#sv'))
    B=bytes(pg.evaluate("Array.from(window.__saved.bytes)"));EB=ents(B)
    chk(B[EB[k][1]:EB[k][1]+EB[k][2]]==new,f'{name} 교체 내용 일치')
    chk(all(f[1]%0x800==0 for f in EB),'모든 위치 0x800 배수')
    for i,(e,f) in enumerate(zip(E,EB)):
        if i!=k: chk(orig[e[1]:e[1]+e[2]]==B[f[1]:f[1]+f[2]],f'{e[0]} 유지')
    chk(EB[-1][1]+EB[-1][2]==len(B),'마지막 항목이 파일 끝')
    # C: 추출
    pg.select_option('#itSel',str(di))
    with pg.expect_download() as d: pg.click('#itExtract')
    d.value.save_as('/tmp/claude-0/ai/ex.act')
    chk(open('/tmp/claude-0/ai/ex.act','rb').read()==orig[E[di][1]:E[di][1]+E[di][2]],'dunk.act 추출이 원본과 동일')
    pg.screenshot(path='tool_screenshot.png',full_page=True)
    chk(not errs,'페이지 오류 없음 '+str(errs))
print('ALL PASS' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
