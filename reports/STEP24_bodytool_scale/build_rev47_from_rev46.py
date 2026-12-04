src='/home/claude/coart/tools/body_tool_head_rev46.html'
s=open(src,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:80],s.count(a));s=s.replace(a,b)
# 1) UI: 몸통 전체 크기 행을 숨기고 같은 자리에 전체 크기 행
old='<div class="row"><label>몸통 전체 크기</label>'
new=('<div class="row"><label>전체 크기<br><span class="m">(바닥 기준)</span></label><input type="range" id="gs" min="0.5" max="1.5" step="0.01" value="1"><input type="number" class="nv" id="gsN" min="0.5" max="1.5" step="0.01" value="1"></div>\n'
 '<p class="m">전체 크기는 메시·뼈대·얼굴 모프·소품을 바닥(높이 0)과 몸 중심 기준으로 같은 비율로 키우거나 줄입니다. 아래 비율 값들을 먼저 원하는 대로 맞춘 뒤 마지막에 이 값만 바꿔 가며 게임에서 비교하세요. 골반 루트 관절 고정이 켜져 있으면 루트 관절은 원래 높이를 유지합니다. 아래 "전체 크기 보정 참고"는 추정 값입니다.</p>\n'
 '<div class="row" style="display:none"><label>몸통 전체 크기</label>')
rep(old,new)
# 2) 제목
rep('몸 비율 조절 · Rev32 (큰 미리보기 · 몸통 세로/앞뒤)','몸 비율 조절 · Rev32 (큰 미리보기 · 몸통 세로/앞뒤) · 전체 크기(rev47)')
# 3) 값 목록/프리셋
rep("'tv','pl','ts','pz','lc'","'tv','pl','ts','gs','pz','lc'")
rep("pl:1,ts:1,pz:1","pl:1,ts:1,gs:1,pz:1",2)
# 4) 메시: 정점
rep("smoothLimbs(out,k.ms);","smoothLimbs(out,k.ms);\nif(k.gs&&k.gs!==1){const g=k.gs;for(const s of SH)for(let i=0;i<s.c;i++){const o=s.off+i*12;for(let a=0;a<3;a++)dv.setFloat32(o+a*4,dv.getFloat32(o+a*4,true)*g,true)}}")
# 5) 얼굴 모프(변위)도 같은 비율
rep("return{out,st,morphOut,k}}","if(morphOut&&MS&&k.gs&&k.gs!==1){const mdv=new DataView(morphOut.buffer);for(let i=0;i<573*3;i++){const o=MS.payload+i*4;mdv.setFloat32(o,mdv.getFloat32(o,true)*k.gs,true)}}\nreturn{out,st,morphOut,k}}")
# 6) 뼈대: 마지막 단계에서 모든 관절 위치를 같은 비율로 (루트 고정이 켜져 있으면 Hips는 제외)
a=" for(let i=0;i<N;i++){const m=MOFFN[names[i]];if(m&&d[i]){d[i][0]+=m[0];d[i][1]+=m[1];d[i][2]+=m[2]}}\n"
rep(a,a+" if(k.gs&&k.gs!==1){const hfx=$('hf')&&$('hf').checked;for(let i=0;i<N;i++){if(hfx&&names[i]==='Hips')continue;const bp=mv(Rw[i],B[i].inv).map(v=>-v);d[i]=[0,1,2].map(q=>k.gs*(bp[q]+d[i][q])-bp[q])}}\n")
# 7) 소품
rep("function accHead(p,k){const h=","function accHead(p,k){const g=k.gs||1,h0=accHead0(p,k);return[h0[0]*g,h0[1]*g,h0[2]*g]}\nfunction accHead0(p,k){const h=")
# 8) 보정 참고 표
rep("$('rep').innerHTML=h;draw(o0,o1)}","h+=gsInfo(k);$('rep').innerHTML=h;draw(o0,o1)}")
rep("function parseTris(){","""function gsInfo(k){
  const g=k.gs||1;
  let h='<p class="m"><b>전체 크기 보정 참고 (추정)</b></p><table><tr><th>항목</th><th>값</th></tr><tr><td>전체 크기 비율</td><td>'+(g*100).toFixed(0)+'% (×'+g.toFixed(2)+')</td></tr>';
  try{
    const S0=SKD?skPos(SKD):null;
    if(S0){
      const nm=S0.names,id=n=>Object.keys(nm).find(q=>nm[q]===n),iA=id('LArm'),iH=id('LHand'),iP=id('Hips');
      if(iA!==undefined&&iH!==undefined&&iP!==undefined){
        const A=S0.P[iA],Hd=S0.P[iH],P=S0.P[iP],al=Math.hypot(A[0]-Hd[0],A[1]-Hd[1],A[2]-Hd[2]),up=A[1]+al-P[1],hf=$('hf')&&$('hf').checked;
        h+='<tr><td>골반(루트) 관절 높이</td><td>'+P[1].toFixed(3)+(hf?' → 고정(루트 관절 고정 켜짐)':' → '+(P[1]*g).toFixed(3))+'</td></tr>'
         +'<tr><td>위로 뻗은 손 높이(골반 기준, 원본 뼈대)</td><td>'+up.toFixed(2)+' → '+(up*g).toFixed(2)+'</td></tr>'
         +'<tr><td>같은 높이에 닿으려면 부족한 높이 (1−비율)×손 높이</td><td>'+((1-g)*up).toFixed(2)+'</td></tr>'
         +'<tr><td>모션 높이 도구 참고(추정)</td><td>덩크·리바운드·블락·슛 모션에 약 '+(((1-g)*up)>=0?'+':'')+((1-g)*up).toFixed(2)+'</td></tr>';
      }
    }
  }catch(e){}
  return h+'</table><p class="m">위 값은 "몸이 줄어든 만큼 손이 닿는 높이도 줄어든다"는 계산으로 낸 참고 값입니다. 게임에서 맞는지는 확인되지 않았습니다. 덩크 판정의 림 도달 값은 모션을 올린 만큼 같이 올려야 할 것으로 추정합니다. 앞뒤·좌우 보폭은 모션 파일에서 바꾸지 않아 크기를 많이 줄이면 발이 미끄러져 보일 수 있습니다.</p>';
}
function parseTris(){""")
open('/tmp/claude-0/b/body_tool_head_rev47.html','w',encoding='utf-8').write(s)
print('ok')
