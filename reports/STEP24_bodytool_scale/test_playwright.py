# 바디툴 rev47 전체 크기 슬라이더 시험
import sys,json
from playwright.sync_api import sync_playwright
OLD='/home/claude/coart/tools/body_tool_head_rev46.html'
NEW='/tmp/claude-0/b/body_tool_head_rev47.html'
ok=True
def chk(c,m):
    global ok;print(('PASS ' if c else 'FAIL ')+m);ok&=bool(c)
HASH="""(()=>{const h=u=>{let x=0x811c9dc5;for(let i=0;i<u.length;i++)x=Math.imul(x^u[i],0x01000193)>>>0;return x};
 return outFiles().map(f=>f.name+':'+f.data.length+':'+h(f.data))})()"""
def setv(pg,id,v):
    pg.evaluate("([id,v])=>{const e=document.getElementById(id);e.value=v;document.getElementById(id+'N').value=v;e.dispatchEvent(new Event('input'))}",[id,v])
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(path):
        pg=b.new_page(viewport={'width':1300,'height':1500});pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('file://'+path);pg.wait_for_timeout(2000);return pg
    po=page(OLD);pn=page(NEW)
    chk(pn.is_visible('#gs') and not pn.is_visible('#ts'),'새 전체 크기 슬라이더가 보이고 몸통 전체 크기는 숨김')
    chk(pn.input_value('#gs')=='1','초기값 1(원본)')
    print('바닥 기준 확인: 원본 메시 최소 높이(y) =',pn.evaluate("(()=>{const d=new DataView(D.buffer);let m=1e9;for(const s of SH)for(let i=0;i<s.c;i++)m=Math.min(m,d.getFloat32(s.off+i*12+4,true));return m})()"))
    # T1: 크기 1이면 기존과 동일
    for nm,btn in (('원본 비율','#nt'),('SD 프리셋','#rs')):
        po.click(btn);pn.click(btn);po.wait_for_timeout(800);pn.wait_for_timeout(800)
        a=po.evaluate(HASH);bb=pn.evaluate(HASH)
        chk(a==bb,'전체 크기 1: '+nm+' 저장 파일 %d개가 rev46과 바이트 동일'%len(a))
    # T2: 0.8 배
    base=pn.evaluate("""(()=>{const f=outFiles();window.__base=f.map(x=>[x.name,Array.from(x.data)]);return f.map(x=>x.name)})()""")
    print('저장 파일:',base)
    setv(pn,'gs',0.8);pn.wait_for_timeout(1200)
    res=pn.evaluate("""(()=>{
      const g=0.8,r={ebo:{},sk:{}};const F=outFiles();
      for(const [nm,arr] of window.__base){const f=F.find(x=>x.name===nm);if(!f){r.ebo[nm]='없음';continue}
        const u0=new Uint8Array(arr),u1=f.data;
        if(nm.endsWith('.ebo')&&nm.startsWith('base_lod')){
          const s0=scan(u0),s1=scan(u1);let worst=0,n=0;
          if(s0.length!==s1.length){r.ebo[nm]='묶음 수 불일치';continue}
          const d0=new DataView(u0.buffer),d1=new DataView(u1.buffer.slice(u1.byteOffset,u1.byteOffset+u1.byteLength));
          s0.forEach((s,k)=>{for(let i=0;i<s.c*3;i++){const a=d0.getFloat32(s.off+i*4,true),c=d1.getFloat32(s1[k].off+i*4,true);worst=Math.max(worst,Math.abs(c-a*g));n++}});
          r.ebo[nm]={n,worst}}
        else if(nm.endsWith('.o')){
          const P0=skPos(u0),P1=skPos(u1);let worst=0,hipsSame=null,hipsIdx=Object.keys(P0.names).find(q=>P0.names[q]==='Hips');
          for(let i=0;i<P0.P.length;i++){const isH=String(i)===hipsIdx;const e=[0,1,2].map(a=>isH?Math.abs(P1.P[i][a]-P0.P[i][a]):Math.abs(P1.P[i][a]-P0.P[i][a]*g));if(isH)hipsSame=Math.max(...e);else worst=Math.max(worst,...e)}
          r.sk[nm]={n:P0.P.length,worst,hipsSame}}}
      return r})()""")
    for k,v in res['ebo'].items():
        chk(isinstance(v,dict) and v['worst']<2e-5,'0.8배 메시 '+k+' 정점 %s개: 모두 원본×0.8 (최대 오차 %.2e)'%(v.get('n'),v.get('worst',-1)) if isinstance(v,dict) else k+' '+str(v))
    for k,v in res['sk'].items():
        chk(v['worst']<2e-4 and v['hipsSame']<2e-4,'0.8배 뼈대 '+k+' 관절 %d개: Hips 제외 ×0.8, 루트 고정 시 Hips 불변 (오차 %.1e / %.1e)'%(v['n'],v['worst'],v['hipsSame']))
    # 루트 고정 해제 시 Hips도 같은 비율
    pn.evaluate("document.getElementById('hf').checked=false;document.getElementById('hf').dispatchEvent(new Event('change'))");pn.wait_for_timeout(1200)
    pn.evaluate("document.getElementById('hf').checked=true");setv(pn,'gs',1);pn.wait_for_timeout(500)
    pn.evaluate("document.getElementById('hf').checked=false;document.getElementById('hf').dispatchEvent(new Event('change'))");pn.wait_for_timeout(1000)
    b1=pn.evaluate("(()=>{const P=skPos(window.__sout),i=Object.keys(P.names).find(q=>P.names[q]==='Hips');return P.P[i]})()")
    setv(pn,'gs',0.8);pn.wait_for_timeout(1000)
    b2=pn.evaluate("(()=>{const P=skPos(window.__sout),i=Object.keys(P.names).find(q=>P.names[q]==='Hips');return P.P[i]})()")
    chk(all(abs(b2[a]-0.8*b1[a])<2e-4 for a in range(3)),'루트 고정 해제: Hips도 ×0.8 (%s → %s)'%([round(x,3) for x in b1],[round(x,3) for x in b2]))
    pn.evaluate("document.getElementById('hf').checked=true;document.getElementById('hf').dispatchEvent(new Event('change'))")
    # 소품 좌표
    r=pn.evaluate("""(()=>{const k=Object.assign({},window.__kref);k.gs=1;const a=accHead([1,5,0.2],k);k.gs=0.7;const b=accHead([1,5,0.2],k);return [a,b]})()""")
    chk(all(abs(r[1][i]-0.7*r[0][i])<1e-9 for i in range(3)),'소품 좌표 변환이 전체 크기와 같은 비율')
    # 보정 참고 표
    setv(pn,'gs',0.65);pn.wait_for_timeout(1000)
    txt=pn.inner_text('#rep');print(txt[txt.index('전체 크기 보정 참고'):][:700])
    chk('같은 높이에 닿으려면 부족한 높이' in txt and '65%' in txt,'미리보기에 보정 참고 표시')
    # 설정 txt
    cfg=pn.evaluate("window.__cfgCollect()");chk('gs=0.65' in cfg,'설정값 txt에 gs 포함')
    pn.screenshot(path='tool_screenshot.png',full_page=False)
    chk(not errs,'페이지 오류 없음 '+str(errs))
print('ALL PASS' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
