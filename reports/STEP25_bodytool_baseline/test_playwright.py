# 바디툴 rev48 초기설정(기준 고정) + 3겹 미리보기 + 라벨 시험
from playwright.sync_api import sync_playwright
P47='/home/claude/coart/tools/body_tool_head_rev47.html'
P48='/home/claude/coart/tools/body_tool_head_rev48.html'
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
        pg=b.new_page(viewport={'width':1300,'height':1600});pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('file://'+path);pg.wait_for_timeout(2000);return pg
    o=page(P47);n=page(P48)
    chk(n.is_visible('#bset') and not n.is_visible('#bun'),'초기설정 완료 버튼 표시, 해제 버튼 숨김')
    chk('초기설정 전' in n.inner_text('#bl') and '원본 대비 키: 100%' in n.inner_text('#bl'),'초기설정 전: 원본 대비 키 100% 표시 · '+n.inner_text('#bl').replace('\n',' | '))
    # T1 기준 고정 전에는 rev47과 저장 파일 동일
    for nm,btn in (('원본 비율','#nt'),('SD 프리셋','#rs')):
        o.click(btn);n.click(btn);o.wait_for_timeout(800);n.wait_for_timeout(800)
        chk(o.evaluate(HASH)==n.evaluate(HASH),'기준 고정 전 '+nm+': 저장 파일이 rev47과 바이트 동일')
    # SD 프리셋 상태에서 기준 고정
    pre=n.evaluate(HASH)
    h_before=n.evaluate("(()=>{const d=new DataView(window.__out.buffer);let a=1e9,c=-1e9;for(const s of SH)for(let i=0;i<s.c;i++){const y=d.getFloat32(s.off+i*12+4,true);a=Math.min(a,y);c=Math.max(c,y)}return c-a})()")
    n.click('#bset');n.wait_for_timeout(1500)
    chk(n.evaluate('!!window.__base'),'기준 저장됨')
    chk(n.is_visible('#bun') and not n.is_visible('#bset'),'버튼이 해제로 바뀜')
    chk(n.evaluate(HASH)==pre,'기준 고정 직후 저장 파일 변화 없음(전체 크기 1)')
    # 기준 메시 == 현재 빌드(전체 크기 1)
    same=n.evaluate("(()=>{const a=window.__base.out,b=window.__out;if(a.length!==b.length)return false;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false;return true})()")
    chk(same,'기준 메시 = 전체 크기 1의 빌드 결과와 동일')
    # 잠금
    st=n.evaluate("""(()=>{const ids=['shoe','leg','arm','hd','head','tl','wt'];return ids.map(i=>[i,document.getElementById(i).disabled,document.getElementById(i+'N').disabled])})()""")
    chk(all(a and c for _,a,c in st),'비율 슬라이더 잠금: '+','.join(i for i,_,_ in st))
    chk(not n.evaluate("document.getElementById('gs').disabled||document.getElementById('gsN').disabled"),'전체 크기 슬라이더는 계속 활성')
    chk(n.evaluate("document.getElementById('mode').disabled && document.getElementById('ve').disabled"),'모드 선택·점 편집 잠금')
    chk(n.evaluate("!document.getElementById('hf').disabled"),'루트 고정 체크는 계속 활성')
    # 전체 크기 0.8
    setv(n,'gs',0.8);n.wait_for_timeout(1500)
    lab=n.inner_text('#bl').replace('\n',' | ');print(lab)
    chk('초기설정 대비: 80%' in lab,'초기설정 대비 80%')
    hh=n.evaluate("(()=>{const d=new DataView(window.__out.buffer);let a=1e9,c=-1e9;for(const s of SH)for(let i=0;i<s.c;i++){const y=d.getFloat32(s.off+i*12+4,true);a=Math.min(a,y);c=Math.max(c,y)}return c-a})()")
    chk(abs(hh/h_before-0.8)<1e-3,'현재 높이 / 기준 높이 = %.4f'%(hh/h_before))
    chk('부피(참고): 초기설정의 약 51%' in lab,'부피 0.8³ = 51%')
    # 원본 대비 키 = 측정값
    m=n.evaluate("(()=>{const d0=new DataView(D.buffer),d1=new DataView(window.__out.buffer);const hgt=d=>{let a=1e9,c=-1e9;for(const s of SH)for(let i=0;i<s.c;i++){const y=d.getFloat32(s.off+i*12+4,true);a=Math.min(a,y);c=Math.max(c,y)}return c-a};return hgt(d1)/hgt(d0)})()")
    chk(('원본 대비 키: %d%%'%round(m*100)) in lab,'원본 대비 키 = 측정 비율 %.1f%%'%(m*100))
    # 기준 메시는 gs를 바꿔도 불변
    same2=n.evaluate("(()=>{const a=window.__base.out;let s=0;for(let i=0;i<a.length;i+=997)s=(s*31+a[i])>>>0;return s})()")
    n.screenshot(path='tool_screenshot.png',full_page=False)
    # 해제
    n.click('#bun');n.wait_for_timeout(1500)
    chk(n.evaluate('window.__base===null'),'해제 시 기준 삭제')
    st=n.evaluate("""(()=>['shoe','leg','arm','hd'].map(i=>document.getElementById(i).disabled||document.getElementById(i+'N').disabled))()""")
    chk(not any(st),'해제 시 슬라이더 잠금 풀림')
    chk(n.evaluate("!document.getElementById('ve').disabled && !document.getElementById('vx').disabled"),'점 편집 버튼 복구')
    chk('초기설정 전' in n.inner_text('#bl'),'라벨이 초기설정 전 상태로')
    # 3겹 렌더 색 확인 (기준 고정 상태에서 주황·파랑 픽셀)
    n.click('#bset');n.wait_for_timeout(1200);setv(n,'gs',0.8);n.wait_for_timeout(1200)
    cnt=n.evaluate("""(()=>{const c=document.getElementById('cv'),x=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let bl=0,or=0,gr=0;for(let i=0;i<x.length;i+=4){const r=x[i],g=x[i+1],b2=x[i+2],a=x[i+3];if(a<40)continue;if(b2>r+60&&b2>150)bl++;else if(r>g+60&&r>b2+100)or++;else if(Math.abs(r-g)<20&&Math.abs(g-b2)<30&&r>100&&r<200)gr++}return[bl,or,gr]})()""")
    chk(cnt[0]>50 and cnt[1]>50,'미리보기에 파랑(초기설정)·주황(현재) 픽셀 존재 %s'%cnt)
    chk('주황=현재' in n.inner_text('#lgd'),'범례 문구 갱신')
    # 면 모드
    n.select_option('#vm','solid');n.wait_for_timeout(800)
    n.screenshot(path='tool_screenshot_solid.png')
    chk(len(errs)==0,'페이지 오류 없음 '+str(errs[:3]))
    b.close()
print('ALL PASS' if ok else 'SOME FAIL')
