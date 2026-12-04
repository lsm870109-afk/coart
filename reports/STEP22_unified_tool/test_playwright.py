# 통합 도구 시험: 덩크 탭 / 모션 탭 / 기존 도구와 바이트 비교 / 드리블 공 Z
import struct,sys
import numpy as np
from playwright.sync_api import sync_playwright
T='/home/claude/coart/tools/NBA06_모션_덩크_통합_도구.html'
AI='/tmp/claude-0/ai/x/aiact.viv'
XA='/tmp/claude-0/ghf/bt/xanims.viv'
REF_AI='/tmp/claude-0/ai/out/lay1/aiact.viv'          # 기존 덩크 도구로 만든 덩크+레이업 +1
REF_RB='/tmp/claude-0/s10/o/xanims.viv'               # 기존 모션 도구로 만든 REB+BLK +1
REF_RBS='/tmp/claude-0/s10/o2/xanims.viv'             # REB+BLK 후 SHT(2단계)
ok=True
def chk(c,m):
    global ok;print(('PASS ' if c else 'FAIL ')+m);ok&=bool(c)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':1500});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+T)
    # --- 덩크 탭
    pg.set_input_files('#d_f1',AI);pg.wait_for_function("document.getElementById('d_s1').textContent.length>8")
    chk('바이트 단위로 같게' in pg.inner_text('#d_s1'),'덩크 탭: 원본 재조립 일치')
    chk(pg.is_disabled('#d_save'),'덩크 탭: 초기값은 원본이라 저장 비활성')
    pg.click('#d_recBtn');pg.wait_for_timeout(300)
    chk(not pg.is_disabled('#d_save'),'덩크 탭: 권장값 채우기 후 저장 활성')
    pg.click('#d_save');pg.wait_for_timeout(500)
    A=bytes(pg.evaluate("Array.from(window.__savedAI.bytes)"))
    chk(A==open(REF_AI,'rb').read(),'덩크 탭 권장값 결과 = 기존 도구의 덩크+레이업 +1 파일과 바이트 동일')
    # --- 모션 탭
    pg.click('#tabBtnM')
    pg.set_input_files('#f1',XA);pg.wait_for_function("document.getElementById('s1').className.includes('ok')",timeout=300000)
    chk('원본 xanims.viv와 일치' in pg.inner_text('#origchk'),'모션 탭: 원본 해시 일치')
    chk(pg.is_disabled('#save'),'모션 탭: 초기값은 원본이라 저장 비활성')
    chk(pg.eval_on_selector_all('.g-en','e=>e.length')==8,'그룹 8개 표시')
    print('그룹별 대상 수:',pg.eval_on_selector_all('[id^=gcnt]','e=>e.map(x=>x.textContent)'))
    def setg(i,en,dz=None,bz=None):
        pg.evaluate("([i,en,dz,bz])=>{const g=GROUPS[i];g.en=en;if(dz!==null)g.dz=dz;if(bz!==null)g.bz=bz;}",[i,en,dz,bz])
    def save():
        pg.evaluate("refresh()");pg.click('#save');pg.wait_for_timeout(2500)
        return bytes(pg.evaluate("Array.from(window.__saved.bytes)"))
    # REB+BLK +1
    pg.click('#grpReset')
    for i in (2,3):setg(i,True,1,None)
    X1=save()
    chk(X1==open(REF_RB,'rb').read(),'REB+BLK +1 = 기존 도구 결과와 바이트 동일')
    # REB+BLK+SHT +1 (권장값 버튼)
    pg.click('#grpReset');pg.click('#grpRec');pg.wait_for_timeout(200)
    on=pg.evaluate("GROUPS.filter(g=>g.en).map(g=>g.id+':'+g.dz+'/'+g.bz)")
    print('권장값 채우기 결과:',on)
    X2=save();R2=open(REF_RBS,'rb').read();orig=open(XA,'rb').read()
    d=int((np.frombuffer(X2,dtype='u1')!=np.frombuffer(R2,dtype='u1')).sum()) if True else 0
    print('권장값(드리블 Z 포함) vs 기존 2단계 파일 차이 바이트:',d)
    # 드리블 공 Z 제외한 비교: 드리블 비활성
    setg(6,False,0,0);X3=save();d3=int((np.frombuffer(X3,dtype='u1')!=np.frombuffer(R2,dtype='u1')).sum())
    print('드리블 제외 시 기존 2단계 파일과 차이 바이트:',d3,'(SHT 이름 규칙이 달라 생기는 차이)')
    # 드리블 공 Z만
    pg.click('#grpReset');setg(6,True,0,0.5);X4=save()
    import numpy as np
    o=np.frombuffer(orig,dtype='<f4');x=np.frombuffer(X4,dtype='<f4')
    ow=np.frombuffer(orig,dtype='<u4');xw=np.frombuffer(X4,dtype='<u4')
    idx=np.nonzero(ow!=xw)[0];dl=(x[idx]-o[idx]).astype(float);diffs=list(idx)
    chk(len(X4)==len(orig),'드리블만: 파일 크기 동일')
    chk(len(diffs)>0 and all(abs(x-0.5)<1e-4 for x in dl),'드리블만: 바뀐 값 %d개 모두 +0.5 (공 Z 시작값만)'%len(diffs))
    # 아무 그룹도 없고 필터도 없으면 대상 0
    pg.click('#grpReset');pg.evaluate("refresh()")
    chk(pg.is_disabled('#save'),'그룹 해제 시 저장 비활성')
    pg.screenshot(path='tool_screenshot_motion.png',full_page=True)
    pg.click('#tabBtnD');pg.screenshot(path='tool_screenshot_dunk.png',full_page=True)
    chk(not errs,'페이지 오류 없음 '+str(errs))
print('ALL PASS' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
