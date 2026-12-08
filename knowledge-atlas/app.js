/* 设计知识蒸馏工作台 · 交互与渲染
 * 数据：window.GRAPH_DATA + window.SYSTEM_DATA
 * 纯原生 Canvas，无外部依赖，file:// 可直接打开。
 */
(() => {
'use strict';

const G = window.GRAPH_DATA, Y = window.SYSTEM_DATA;
if (!G || !Y) { document.body.innerHTML = '<p style="padding:40px;color:#fff">数据未加载：请先运行 python build_graph.py && python build_system.py</p>'; return; }

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const clamp = (v,a,b) => Math.max(a, Math.min(b,v));
const lerp = (a,b,t) => a + (b-a)*t;
const esc = s => String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

const TYPE_COLOR = {
  person:'#5db8ff', term:'#24e6b0', concept:'#c98bff', publication:'#ffb454',
  procedure:'#ff7db4', culture:'#7d9dff', place:'#6f97a8', work:'#ff8fbf',
  event:'#8fe6ff', institution:'#ffcf70', family:'#9ad8ff', political:'#ff9f7d',
  civilization:'#d0aaff', building:'#d6b48a', archive:'#a8c9d6'
};
const TYPE_CN = {
  person:'人物', term:'术语', concept:'观念', publication:'出版物', procedure:'工序',
  culture:'文化', place:'地点', work:'作品', event:'事件', institution:'机构',
  family:'家族', political:'政治主体', civilization:'文明', building:'建筑', archive:'档案'
};
// 领域配色与名称一律由数据派生，避免跨专题残留
const DOMAIN_PALETTE = ['#24e6b0','#c98bff','#5db8ff','#ffb454'];
const DOMAIN_COLOR = Object.fromEntries(G.domains.map((d,i)=>[d.id, DOMAIN_PALETTE[i%DOMAIN_PALETTE.length]]));
const DOMAIN_CN = Object.fromEntries(G.domains.map(d=>[d.id, d.name]));

/* ================= 总览 ================= */
function renderOverview() {
  const m = Y.meta;
  $('#ovSrc').textContent = m.source_count;
  $('#chipSrc').textContent = m.source_count;
  $('#chipKu').textContent = m.ku_count;
  $('#chipRel').textContent = m.rel_count;
  $('#chipYear').textContent = `${m.year_min}—${m.year_max}`;
  $('#hudKu').textContent = m.ku_count;
  $('#hudRel').textContent = m.rel_count;
  $('#helpSrc').textContent = m.source_count;
  $('#helpKu').textContent = m.ku_count;
  $('#helpRel').textContent = m.rel_count;

  const stats = [
    [m.ku_count, '知识元', '可追溯的知识卡', '#24e6b0'],
    [m.rel_count, '关系边', '学到的连接', '#5db8ff'],
    [m.source_count, '来源文献', `${m.source_count} 篇 PDF 转写`, '#c98bff'],
    [m.topic_count, '研究议题', 'TOPIC 层', '#ffb454'],
    [0, '质量门槛', '机械校验', '#ff7db4'],
  ];
  $('#statRow').innerHTML = stats.map(([v,n,s,c]) =>
    `<div class="stat" style="--c:${c}"><div class="v">${v}</div><div class="n">${n}</div><div class="s">${s}</div></div>`).join('');

  $('#pipeGrid').innerHTML = Y.pipeline.map(p => `
    <div class="pipe">
      <div class="pn">STEP ${String(p.step).padStart(2,'0')} · ${p.en}</div>
      <h4>${p.name}</h4>
      <p>${esc(p.desc)}</p>
      <span class="agent ${p.agent.includes('脚本')?'script':'agentic'}">${p.agent}</span>
      <div class="pf">${p.items.map(([k,v])=>`<span>${k} <b>${esc(v)}</b></span>`).join('')}</div>
    </div>`).join('');

  $('#domainGrid').innerHTML = G.domains.map(d => {
    const nodes = G.nodes.filter(n=>n.domain===d.id);
    const dims = G.dimensions.filter(x=>x.domain===d.id).length;
    const themes = G.themes.filter(t=>{
      const dim = G.dimensions.find(x=>x.id===t.dimension);
      return dim && dim.domain===d.id;
    }).length;
    return `<div class="dcard" style="--c:${DOMAIN_COLOR[d.id]}">
      <div class="dc-tag">DOMAIN ${d.id}</div>
      <h3>${esc(d.name)}</h3>
      <div class="dc-en">${esc(d.en)}</div>
      <p>${esc(d.note)}</p>
      <div class="dc-nums">
        <div><b>${nodes.length}</b>知识元</div>
        <div><b>${dims}</b>维度</div>
        <div><b>${themes}</b>主题</div>
        <div><b>${G.links.filter(l=>nodes.some(n=>n.id===l.source||n.id===l.target)).length}</b>关系</div>
      </div>
    </div>`;
  }).join('');

  $('#ovToFlow').onclick = () => setView('workflow');
}

/* ================= 图谱状态 ================= */
const S = {
  nodes: [], links: [], byId: new Map(),
  view:'overview', domain:'all', type:null, topic:null,
  selected:null, hovered:null,
  transform:{k:1,x:0,y:0}, drag:null, pan:null, box:null, moved:0, down:null,
  dust:[], time:0, dpr:1, W:0, H:0,
  evoYear:null, evoPlaying:false, evoTimer:null,
  reduced:matchMedia('(prefers-reduced-motion: reduce)').matches
};
const canvas = $('#graph'), ctx = canvas.getContext('2d'), tip = $('#tip'), stage = $('#stage');
const YEARS = [...new Set(G.nodes.map(n=>n.year))].sort((a,b)=>a-b);

function buildNodes() {
  const deg = new Map();
  G.links.forEach(l=>{deg.set(l.source,(deg.get(l.source)||0)+1);deg.set(l.target,(deg.get(l.target)||0)+1);});
  S.nodes = G.nodes.map((n,i)=>{
    const a=i*2.399963, r=60+Math.sqrt(i)*26, d=deg.get(n.id)||0;
    return {...n,i, x:Math.cos(a)*r+(Math.random()-.5)*30, y:Math.sin(a)*r+(Math.random()-.5)*30,
      vx:0,vy:0, r:clamp(5+Math.sqrt(d)*2,5.5,13), phase:Math.random()*Math.PI*2,
      deg:d, color:TYPE_COLOR[n.type]||'#8fd3ff', visible:true};
  });
  S.byId = new Map(S.nodes.map(n=>[n.id,n]));
  S.links = G.links.map(l=>({...l,a:S.byId.get(l.source),b:S.byId.get(l.target)})).filter(l=>l.a&&l.b);
}
function makeDust(){ S.dust=Array.from({length:70},()=>({x:Math.random()*S.W,y:Math.random()*S.H,r:Math.random()*1.1+.3,a:Math.random()*.32+.06,s:Math.random()*.16+.04})); }
function resize(){
  const r=stage.getBoundingClientRect();
  S.dpr=Math.min(window.devicePixelRatio||1,2);
  S.W=r.width; S.H=r.height;
  canvas.width=Math.floor(S.W*S.dpr); canvas.height=Math.floor(S.H*S.dpr);
  ctx.setTransform(S.dpr,0,0,S.dpr,0,0); makeDust();
}
new ResizeObserver(resize).observe(stage);

function topicKeys(id){
  // 关键词仅覆盖本专题（孟菲斯设计）的 5 个 TOPIC，与 G.topics 一一对应
  const m={
    T1:['孟菲斯','消费','1981','意大利','成立','解散','米兰','包豪斯','现代主义'],
    T2:['源流','美学','法兰克福','现象','解构','批判','后现代','波普','媚俗','视觉性'],
    T3:['索特萨斯','消费','精英','取向','取向研究'],
    T4:['撞色','几何','材料','装饰','纹样','戏谑','色彩','台灯','书架','高饱和'],
    T5:['海报','室内','陶瓷','H5','景观','应用','品牌','皮革','3D','动效','儿童',
        '幼儿园','市集','皮具','红色','宣传画','文创','包装','豫章','新媒体','空间']
  };
  return m[id]||[];
}
function nodeVisible(n){
  if (S.domain!=='all' && n.domain!==S.domain) return false;
  if (S.type && n.type!==S.type) return false;
  if (S.topic) { if(!(n.topic_memberships||[]).includes(S.topic)) return false; }
  if (S.evoYear!==null && n.year>S.evoYear) return false;
  if (S.search) { const q=S.search.toLowerCase(); if(!(n.title.toLowerCase().includes(q)||n.en.toLowerCase().includes(q)||n.brief.toLowerCase().includes(q))) return false; }
  return true;
}
S.search='';
function applyFilter(){
  S.nodes.forEach(n=>n.visible=nodeVisible(n));
  const vis=new Set(S.nodes.filter(n=>n.visible).map(n=>n.id));
  S.links.forEach(l=>l.visible=vis.has(l.a.id)&&vis.has(l.b.id));
  const nv=vis.size, ne=S.links.filter(l=>l.visible).length;
  $('#gNode').textContent=nv; $('#gRel').textContent=ne;
  $('#footCount').textContent=`${nv} KU · ${ne} EDGES`;
}
function stepPhys(){
  const vis=S.nodes.filter(n=>n.visible), n=vis.length;
  if(!n) return;
  for(let i=0;i<n;i++){
    const a=vis[i]; a.ax=0;a.ay=0;
    for(let j=i+1;j<n;j++){
      const b=vis[j]; let dx=b.x-a.x,dy=b.y-a.y,d2=dx*dx+dy*dy;
      if(d2<1){dx=Math.random()-.5;dy=Math.random()-.5;d2=1;}
      if(d2>90000) continue;
      const d=Math.sqrt(d2),f=2600/d2,fx=dx/d*f,fy=dy/d*f;
      a.ax-=fx;a.ay-=fy;b.ax+=fx;b.ay+=fy;
    }
  }
  for(const l of S.links){
    if(!l.visible) continue;
    const a=l.a,b=l.b,dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||1,f=(d-92)*0.012;
    const fx=dx/d*f,fy=dy/d*f;
    a.ax+=fx;a.ay+=fy;b.ax-=fx;b.ay-=fy;
  }
  vis.forEach(a=>{
    a.ax+=-a.x*.0016; a.ay+=-a.y*.0016;
    if(!S.reduced&&!S.drag){
      a.ax+=Math.cos(S.time*.00062+a.phase)*.024;
      a.ay+=Math.sin(S.time*.00051+a.phase*1.3)*.024;
    }
    if(S.drag&&S.drag.node===a){a.vx=0;a.vy=0;return;}
    a.vx=(a.vx+a.ax)*.86; a.vy=(a.vy+a.ay)*.86;
    const sp=Math.hypot(a.vx,a.vy);
    if(sp>7){a.vx=a.vx/sp*7;a.vy=a.vy/sp*7;}
    a.x+=a.vx; a.y+=a.vy;
  });
}
const toWorld=(px,py)=>({x:(px-S.transform.x)/S.transform.k,y:(py-S.transform.y)/S.transform.k});
const toScreen=(x,y)=>({x:x*S.transform.k+S.transform.x,y:y*S.transform.k+S.transform.y});
function hit(px,py){
  const p=toWorld(px,py); let best=null,bd=Infinity;
  for(const n of S.nodes){
    if(!n.visible) continue;
    const d=Math.hypot(n.x-p.x,n.y-p.y);
    if(d<Math.max(n.r+5,11/S.transform.k)&&d<bd){bd=d;best=n;}
  }
  return best;
}
function draw(){
  const {k,x,y}=S.transform;
  ctx.clearRect(0,0,S.W,S.H);
  S.dust.forEach(d=>{
    if(!S.reduced){d.y+=d.s;if(d.y>S.H){d.y=-2;d.x=Math.random()*S.W;}}
    ctx.globalAlpha=d.a; ctx.fillStyle='#69b6d8';
    ctx.beginPath(); ctx.arc(d.x,d.y,d.r,0,7); ctx.fill();
  });
  ctx.globalAlpha=1; ctx.save(); ctx.translate(x,y); ctx.scale(k,k);
  const focus=S.selected||S.hovered, neighbors=new Set();
  if(focus) S.links.forEach(l=>{if(!l.visible)return;if(l.a===focus)neighbors.add(l.b.id);if(l.b===focus)neighbors.add(l.a.id);});
  for(const l of S.links){
    if(!l.visible) continue;
    const hot=focus&&(l.a===focus||l.b===focus);
    const warm=focus&&(neighbors.has(l.a.id)&&neighbors.has(l.b.id));
    ctx.lineWidth=hot?1.6/k:.9/k;
    ctx.strokeStyle=hot?'rgba(36,230,176,.85)':warm?'rgba(36,230,176,.25)':'rgba(60,120,130,.18)';
    ctx.beginPath(); ctx.moveTo(l.a.x,l.a.y); ctx.lineTo(l.b.x,l.b.y); ctx.stroke();
    if(S.playing&&hot){
      const t=(S.time*.00045+l.a.i*.13)%1;
      const px=lerp(l.a.x,l.b.x,t),py=lerp(l.a.y,l.b.y,t);
      ctx.fillStyle='#a6ffea'; ctx.shadowColor='#24e6b0'; ctx.shadowBlur=10;
      ctx.beginPath(); ctx.arc(px,py,2.4/k,0,7); ctx.fill(); ctx.shadowBlur=0;
    }
  }
  if(S.box){
    ctx.strokeStyle='rgba(36,230,176,.7)'; ctx.setLineDash([5/k,4/k]); ctx.lineWidth=1/k;
    ctx.strokeRect(S.box.x0,S.box.y0,S.box.x1-S.box.x0,S.box.y1-S.box.y0);
    ctx.setLineDash([]); ctx.fillStyle='rgba(36,230,176,.06)';
    ctx.fillRect(S.box.x0,S.box.y0,S.box.x1-S.box.x0,S.box.y1-S.box.y0);
  }
  for(const n of S.nodes){
    if(!n.visible) continue;
    const isFocus=n===focus, nb=neighbors.has(n.id);
    const dim=focus&&!isFocus&&!nb, alpha=dim?.22:1;
    ctx.globalAlpha=alpha;
    const glow=ctx.createRadialGradient(n.x,n.y,0,n.x,n.y,n.r*3.2);
    glow.addColorStop(0,n.color+'66'); glow.addColorStop(.4,n.color+'22'); glow.addColorStop(1,n.color+'00');
    ctx.fillStyle=glow; ctx.beginPath(); ctx.arc(n.x,n.y,n.r*3.2,0,7); ctx.fill();
    ctx.fillStyle=n.color; ctx.shadowColor=n.color; ctx.shadowBlur=isFocus?18:8;
    ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,7); ctx.fill(); ctx.shadowBlur=0;
    ctx.fillStyle='#eaffff'; ctx.globalAlpha=alpha*.8;
    ctx.beginPath(); ctx.arc(n.x,n.y,Math.max(1.3,n.r*.32),0,7); ctx.fill();
    ctx.globalAlpha=alpha;
    if(n.type==='publication'){ctx.strokeStyle=n.color+'aa';ctx.lineWidth=1/k;ctx.beginPath();ctx.arc(n.x,n.y,n.r+3.5,0,7);ctx.stroke();}
    if(isFocus){const pr=n.r+7+Math.sin(S.time*.004)*3;ctx.strokeStyle='#a6ffea';ctx.lineWidth=1.6/k;ctx.beginPath();ctx.arc(n.x,n.y,pr,0,7);ctx.stroke();}
    const showLabel=isFocus||nb||k>1.25||n.r>10;
    if(showLabel){
      const fs=11/k; ctx.font=`${fs}px system-ui,"Microsoft YaHei",sans-serif`;
      ctx.textAlign='center'; ctx.textBaseline='top';
      const label=n.title.length>14?n.title.slice(0,13)+'…':n.title;
      const tw=ctx.measureText(label).width;
      ctx.fillStyle='rgba(3,12,20,.72)'; ctx.fillRect(n.x-tw/2-3/k,n.y+n.r+5/k,tw+6/k,fs+5/k);
      ctx.fillStyle=isFocus?'#eafff7':'#9cb9d0'; ctx.fillText(label,n.x,n.y+n.r+6/k);
    }
    ctx.globalAlpha=1;
  }
  ctx.restore();
}
function loop(t){S.time=t;if(S.view==='graph'){stepPhys();draw();}requestAnimationFrame(loop);}

/* ---------- 图谱交互 ---------- */
canvas.addEventListener('pointerdown',e=>{
  const r=canvas.getBoundingClientRect(),px=e.clientX-r.left,py=e.clientY-r.top,n=hit(px,py);
  S.down={px,py,n,shift:e.shiftKey}; S.moved=0; canvas.setPointerCapture(e.pointerId);
  if(n){S.drag={node:n};canvas.classList.add('dragging');select(n);}
  else if(e.shiftKey){S.box={x0:px,y0:py,x1:px,y1:py};}
  else{S.pan={px,py,tx:S.transform.x,ty:S.transform.y};canvas.classList.add('panning');}
});
canvas.addEventListener('pointermove',e=>{
  const r=canvas.getBoundingClientRect(),px=e.clientX-r.left,py=e.clientY-r.top;
  if(S.moved<6&&S.down) S.moved=Math.hypot(px-S.down.px,py-S.down.py);
  if(S.drag){const p=toWorld(px,py);S.drag.node.x=p.x;S.drag.node.y=p.y;S.drag.node.vx=0;S.drag.node.vy=0;return;}
  if(S.box){S.box.x1=px;S.box.y1=py;return;}
  if(S.pan){S.transform.x=S.pan.tx+(px-S.pan.px);S.transform.y=S.pan.ty+(py-S.pan.py);return;}
  const n=hit(px,py);
  if(n!==S.hovered){
    S.hovered=n;
    if(n){
      tip.innerHTML=`<span class="ty">${TYPE_CN[n.type]||n.type} · ${n.year}</span><b>${esc(n.title)}</b><span>${esc(n.brief.slice(0,90))}${n.brief.length>90?'…':''}</span>`;
      tip.classList.add('show');
    } else tip.classList.remove('show');
  }
  if(n){const tw=tip.offsetWidth||220,th=tip.offsetHeight||70;tip.style.left=Math.min(px+16,S.W-tw-8)+'px';tip.style.top=Math.min(py+16,S.H-th-8)+'px';}
});
canvas.addEventListener('pointerup',()=>{
  if(S.box){
    const b={x0:Math.min(S.box.x0,S.box.x1),x1:Math.max(S.box.x0,S.box.x1),y0:Math.min(S.box.y0,S.box.y1),y1:Math.max(S.box.y0,S.box.y1)};
    const a=toWorld(b.x0,b.y0),c=toWorld(b.x1,b.y1);
    const picked=S.nodes.filter(n=>n.visible&&n.x>=a.x&&n.x<=c.x&&n.y>=a.y&&n.y<=c.y);
    S.box=null; if(picked.length){select(picked[0]);centerOn(picked[0]);}
  }
  S.drag=null;S.pan=null;S.down=null;canvas.classList.remove('dragging','panning');
});
canvas.addEventListener('pointerleave',()=>{S.hovered=null;tip.classList.remove('show');});
canvas.addEventListener('wheel',e=>{
  e.preventDefault();const r=canvas.getBoundingClientRect(),px=e.clientX-r.left,py=e.clientY-r.top;
  const before=toWorld(px,py),k2=clamp(S.transform.k*Math.pow(.9988,e.deltaY),.3,4);
  S.transform.k=k2;S.transform.x=px-before.x*k2;S.transform.y=py-before.y*k2;
  $('#zoomInd').textContent=Math.round(k2*100)+'%';
},{passive:false});
canvas.addEventListener('dblclick',e=>{const r=canvas.getBoundingClientRect(),n=hit(e.clientX-r.left,e.clientY-r.top);if(n){select(n);centerOn(n);}});

function select(n){
  S.selected=n; renderAside(n);
}
function centerOn(n,anim=true){
  const p=toScreen(n.x,n.y),tx=S.W/2-p.x,ty=S.H/2-p.y;
  if(!anim){S.transform.x=tx;S.transform.y=ty;return;}
  const st={...S.transform},t0=performance.now();
  const f=t=>{const u=clamp((t-t0)/500,0,1),e=1-Math.pow(1-u,3);S.transform.x=lerp(st.x,tx,e);S.transform.y=lerp(st.y,ty,e);if(u<1)requestAnimationFrame(f);};
  requestAnimationFrame(f);
}
function fit(){
  const vis=S.nodes.filter(n=>n.visible); if(!vis.length)return;
  const minX=Math.min(...vis.map(n=>n.x)),maxX=Math.max(...vis.map(n=>n.x));
  const minY=Math.min(...vis.map(n=>n.y)),maxY=Math.max(...vis.map(n=>n.y)),pad=110;
  const k=clamp(Math.min((S.W-pad*2)/(maxX-minX||1),(S.H-pad*2)/(maxY-minY||1)),.35,2.4);
  S.transform.k=k;S.transform.x=S.W/2-(minX+maxX)/2*k;S.transform.y=S.H/2-(minY+maxY)/2*k;
  $('#zoomInd').textContent=Math.round(k*100)+'%';
}
function renderAside(n){
  const el=$('#aside');
  if(!n){el.innerHTML=`<div class="aside-empty"><svg width="42" height="42" viewBox="0 0 42 42" fill="none" stroke="currentColor" stroke-width="1.2"><circle cx="21" cy="21" r="3.5"/><circle cx="8" cy="10" r="2.5"/><circle cx="34" cy="11" r="2.5"/><circle cx="33" cy="33" r="2.5"/><circle cx="9" cy="32" r="2.5"/><path d="M21 21L8 10M21 21L34 11M21 21L33 33M21 21L9 32" stroke-dasharray="2 3"/></svg><h3>点击任一知识元</h3><p>查看类型、逐字原文、证据状态、所属议题<br>以及它与其它知识元的关系</p></div>`;return;}
  const rel=S.links.filter(l=>l.visible&&(l.a===n||l.b===n)).map(l=>({other:l.a===n?l.b:l.a,p:l.predicate,dir:l.a===n?'→':'←',st:l.review_status,inv:l.inverse}));
  const statusCn={source_backed:'来源支持',partially_verified:'部分核实',unverified:'未核实',externally_verified:'外部核实'};
  const confCn={high:'高',medium:'中',low:'低'};
  const qCn={exact:'精确匹配',contextual:'上下文命中',weak:'宽匹配',none:'无逐字原文'};
  const evList=(n.evidence||[]);
  const evHtml=evList.map(e=>`<div class="evrow">
      <div class="evmeta"><span>${esc(e.evidence_id)}</span><span>${esc(e.source_span)}</span><span>${qCn[e.match_quality]||esc(e.match_quality)}</span></div>
      <div class="evq">${e.original_quote?'“'+esc(e.original_quote.slice(0,150))+(e.original_quote.length>150?'…':'')+'”':'<i>无逐字原文，状态已诚实降级为 unverified</i>'}</div>
      <div class="evscope">${esc(e.claim_scope)} · ${esc(e.independence_group)} · ${esc(e.review_status)}</div>
    </div>`).join('');
  const tpHtml=(n.topic_memberships||[]).map(id=>{const t=G.topics.find(x=>x.id===id);return t?`<span class="tag">${esc(t.name)}</span>`:'';}).join('');
  el.innerHTML=`
    <div class="khead"><div class="kicker">KNOWLEDGE UNIT · ${n.id.toUpperCase()} · ${n.year}</div>
      <h2>${esc(n.title)}</h2><div class="en">${esc(n.en)}</div>
      <div class="tags"><span class="tag c">${TYPE_CN[n.type]||n.type}</span>
        <span class="tag">${esc(DOMAIN_CN[n.domain]||n.domain)}</span>
        <span class="tag ${n.evidence_status==='unverified'?'y':'g'}">${statusCn[n.evidence_status]||n.evidence_status}</span>
        <span class="tag">置信度 ${confCn[n.confidence]||n.confidence}</span></div></div>
    <div class="ksec"><h4>知识陈述 / CLAIM</h4><p>${esc(n.brief)}</p></div>
    <div class="ksec"><h4>所属议题 / TOPIC MEMBERSHIPS · ${(n.topic_memberships||[]).length}</h4><div class="tags">${tpHtml||'<span class="muted">（未挂载）</span>'}</div></div>
    <div class="ksec"><h4>来源证据 / EVIDENCE · ${evList.length}</h4>
      <div class="src-link" data-src="${esc(n.source)}"><small>可回访文献</small>${esc(n.source)}</div>
      <div class="evlist">${evHtml||'<span class="muted">（暂无证据记录）</span>'}</div></div>
    <div class="ksec"><h4>关系 / RELATIONS · ${rel.length}</h4>
      <div class="rel-list">${rel.map(r=>`<div class="rel" data-id="${r.other.id}"><span class="pv">${esc(r.p)}</span><span class="nm">${esc(r.other.title)}</span><span class="ar">${r.dir}</span>${r.st==='pending'?'<span class="pend">待核</span>':''}</div>`).join('')||'<span class="muted" style="font-size:11px">（暂无显式关系）</span>'}</div></div>`;
  el.querySelectorAll('.rel').forEach(r=>r.onclick=()=>{const t=S.byId.get(r.dataset.id);if(t){select(t);centerOn(t);}});
  el.querySelector('.src-link')?.addEventListener('click',function(){setView('sources');$('#srcSearch').value=this.dataset.src.split('/').pop().replace('.md','');renderSources();});
}
function renderRail(){
  const counts={}; S.nodes.forEach(n=>counts[n.type]=(counts[n.type]||0)+1);
  $('#typeList').innerHTML=Object.entries(TYPE_COLOR).filter(([t])=>counts[t]).sort((a,b)=>counts[b[1]]-counts[a[1]])
    .map(([t,c])=>`<button class="rail-item ${S.type===t?'on':''}" data-type="${t}"><span class="dot" style="color:${c}"></span>${TYPE_CN[t]||t}<span class="num">${counts[t]}</span></button>`).join('');
  $('#topicList').innerHTML=G.topics.map(t=>`<button class="rail-item ${S.topic===t.id?'on':''}" data-topic="${t.id}"><span class="dot" style="color:#7d9dff"></span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(t.name)}</span></button>`).join('');
  $$('#typeList .rail-item').forEach(b=>b.onclick=()=>{S.type=S.type===b.dataset.type?null:b.dataset.type;S.topic=null;renderRail();applyFilter();fit();});
  $$('#topicList .rail-item').forEach(b=>b.onclick=()=>{S.topic=S.topic===b.dataset.topic?null:b.dataset.topic;S.type=null;renderRail();applyFilter();fit();});
}

/* ---------- 年份演化 ---------- */
function setEvo(year,fromUser){
  S.evoYear=year;
  const vis=G.nodes.filter(n=>year===null||n.year<=year);
  const visIds=new Set(vis.map(n=>n.id));
  const rels=G.links.filter(l=>visIds.has(l.source)&&visIds.has(l.target)).length;
  const y=year===null?Y.meta.year_max:year;
  $('#tlYear').textContent=y;
  $('#evoBadge').innerHTML=`${y}<span>累计展现 ${vis.length} 个知识元，${rels} 条关系</span>`;
  $('#tlCount').textContent=`已展现 ${vis.length} / ${G.nodes.length} 个知识元`;
  const idx=year===null?YEARS.length-1:YEARS.indexOf(year);
  const pct=clamp(idx/(YEARS.length-1),0,1)*100;
  $('#tlFill').style.width=pct+'%'; $('#tlKnob').style.left=pct+'%';
  applyFilter();
  if(fromUser) fit();
}
function toggleEvo(){
  S.evoPlaying=!S.evoPlaying;
  $('#btnEvo').textContent=S.evoPlaying?'❚❚':'▶';
  if(S.evoPlaying){
    let i=YEARS.indexOf(S.evoYear);
    if(i>=YEARS.length-1) i=-1;
    clearInterval(S.evoTimer);
    S.evoTimer=setInterval(()=>{
      i++;
      if(i>=YEARS.length){clearInterval(S.evoTimer);S.evoPlaying=false;$('#btnEvo').textContent='▶';return;}
      setEvo(YEARS[i],false);
    },1300);
  } else clearInterval(S.evoTimer);
}
function setupTimeline(){
  $('#btnEvo').onclick=toggleEvo;
  $('#tlReset').onclick=()=>{clearInterval(S.evoTimer);S.evoPlaying=false;$('#btnEvo').textContent='▶';setEvo(Y.meta.year_max,false);};
  const track=$('#tlTrack');
  track.onclick=e=>{const r=track.getBoundingClientRect(),p=clamp((e.clientX-r.left)/r.width,0,1);setEvo(YEARS[Math.round(p*(YEARS.length-1))],true);};
}

/* ================= 运行工作流 ================= */
const wfCanvas=$('#wfCanvas'), wfCtx=wfCanvas.getContext('2d');
const W = { nodes: Y.workflow.nodes.map(n=>({...n, state:'idle', delay:Math.random()*6.28})), links:Y.workflow.links, k:.8, x:0, y:0, W:0, H:0, dpr:1, selected:null, stage:-1, timer:null, playing:false, t:0 };
const GCOL={ '01':'#5db8ff','02':'#ffb454','03':'#c98bff','04':'#24e6b0','05':'#ff7db4' };
function wfResize(){
  const r=$('#wfWrap').getBoundingClientRect();
  W.dpr=Math.min(window.devicePixelRatio||1,2); W.W=r.width; W.H=r.height;
  wfCanvas.width=Math.floor(W.W*W.dpr); wfCanvas.height=Math.floor(W.H*W.dpr);
  wfCtx.setTransform(W.dpr,0,0,W.dpr,0,0);
  wfLayout();
}
function wfLayout(){
  const groups=Y.workflow.groups;
  const cw=175, ch=66, gapX=48, gapY=18;
  const totalW=groups.length*cw+(groups.length-1)*gapX;
  const startX=Math.max(24,(W.W/W.k-totalW)/2);
  const startY=Math.max(30,(W.H/W.k-520)/2);
  groups.forEach((g,gi)=>{
    const ns=W.nodes.filter(n=>n.group===g);
    ns.forEach((n,i)=>{
      n.tx=startX+gi*(cw+gapX);
      n.ty=startY+(gi===1?180:0)+i*(ch+gapY);
    });
  });
}
function wfDraw(){
  wfCtx.clearRect(0,0,W.W,W.H);
  wfCtx.save();
  wfCtx.translate(W.x,W.y); wfCtx.scale(W.k,W.k);
  // 分组列标题
  Y.workflow.groups.forEach((g,i)=>{
    const ns=W.nodes.filter(n=>n.group===g);
    if(!ns.length) return;
    const x=ns[0].tx;
    wfCtx.font=`600 11px system-ui,"Microsoft YaHei",sans-serif`;
    wfCtx.fillStyle=GCOL[g.slice(0,2)]||'#7796a8';
    wfCtx.textAlign='left'; wfCtx.textBaseline='top';
    wfCtx.fillText(g,x,ns[0].ty-30);
    wfCtx.strokeStyle='#17313f'; wfCtx.lineWidth=1;
    wfCtx.beginPath(); wfCtx.moveTo(x,ns[0].ty-14); wfCtx.lineTo(x+175,ns[0].ty-14); wfCtx.stroke();
  });
  // 连线
  for(const l of W.links){
    const a=W.nodes.find(n=>n.id===l.source),b=W.nodes.find(n=>n.id===l.target);
    if(!a||!b) continue;
    const x1=a.tx+175,y1=a.ty+30,x2=b.tx,y2=b.ty+30;
    const hot=a.state==='done'&&b.state!=='idle';
    wfCtx.strokeStyle=hot?'rgba(36,230,176,.55)':'rgba(52,102,124,.28)';
    wfCtx.lineWidth=hot?1.4:1;
    wfCtx.beginPath(); wfCtx.moveTo(x1,y1);
    const mx=(x1+x2)/2;
    wfCtx.bezierCurveTo(mx,y1,mx,y2,x2,y2); wfCtx.stroke();
    if(hot){
      const t=(W.t*.0007+a.delay)%1;
      const u=1-t;
      const px=u*u*u*x1+3*u*u*t*mx+3*u*t*t*mx+t*t*t*x2;
      const py=u*u*u*y1+3*u*u*t*y1+3*u*t*t*y2+t*t*t*y2;
      wfCtx.fillStyle='#8effd8'; wfCtx.shadowColor='#24e6b0'; wfCtx.shadowBlur=8;
      wfCtx.beginPath(); wfCtx.arc(px,py,2.2,0,7); wfCtx.fill(); wfCtx.shadowBlur=0;
    }
  }
  // 节点
  for(const n of W.nodes){
    const x=n.tx,y=n.ty,c=GCOL[n.group.slice(0,2)]||'#5db8ff';
    const active=n.state==='active', done=n.state==='done';
    wfCtx.fillStyle=active?'#123528':'#0b1a26';
    wfCtx.strokeStyle=active?'#24e6b0':done?c+'99':'#1c3b4a';
    wfCtx.lineWidth=active?1.8:1;
    roundRect(wfCtx,x,y,175,60,5); wfCtx.fill(); wfCtx.stroke();
    if(active){wfCtx.shadowColor='#24e6b0';wfCtx.shadowBlur=18;wfCtx.stroke();wfCtx.shadowBlur=0;}
    // 顶条
    wfCtx.fillStyle=c+'cc'; wfCtx.fillRect(x,y,175,3);
    // 序号
    wfCtx.font='9px var(--mono),monospace'; wfCtx.fillStyle=c;
    wfCtx.textAlign='left'; wfCtx.textBaseline='top';
    wfCtx.fillText(n.en.slice(0,22).toUpperCase(),x+9,y+9);
    // 名称
    wfCtx.font='600 12px system-ui,"Microsoft YaHei",sans-serif'; wfCtx.fillStyle='#dcecf3';
    wfCtx.fillText(n.name,x+9,y+25);
    // 字段两行
    const fs=n.fields.slice(0,2);
    wfCtx.font='9px var(--mono),monospace'; wfCtx.fillStyle='#7796a8';
    fs.forEach((f,i)=>wfCtx.fillText(`${f[0]} ${f[1]}`,x+9,y+40+i*11));
    // 子进程数
    wfCtx.font='10px var(--mono),monospace'; wfCtx.fillStyle=c; wfCtx.textAlign='right';
    wfCtx.fillText(String(n.sub),x+166,y+9);
    // 状态点
    wfCtx.fillStyle=active?'#24e6b0':done?'#4fd89a':'#334e5c';
    wfCtx.beginPath(); wfCtx.arc(x+166,y+49,3,0,7); wfCtx.fill();
    if(W.selected===n.id){
      wfCtx.strokeStyle='#24e6b0'; wfCtx.lineWidth=1.4; wfCtx.setLineDash([4,3]);
      roundRect(wfCtx,x-4,y-4,183,68,6); wfCtx.stroke(); wfCtx.setLineDash([]);
    }
  }
  wfCtx.restore();
}
function roundRect(c,x,y,w,h,r){c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();}
function wfLoop(t){W.t=t;if(S.view==='workflow')wfDraw();requestAnimationFrame(wfLoop);}
function wfHit(px,py){
  const p={x:(px-W.x)/W.k,y:(py-W.y)/W.k};
  return W.nodes.find(n=>p.x>=n.tx&&p.x<=n.tx+175&&p.y>=n.ty&&p.y<=n.ty+60)||null;
}
function wfSelect(n){
  W.selected=n.id; renderWfDetail(n);
}
function renderWfDetail(n){
  const el=$('#wfDetail');
  if(!n){el.innerHTML=`<div class="wd-empty"><svg width="38" height="38" viewBox="0 0 38 38" fill="none" stroke="currentColor" stroke-width="1.1"><rect x="3" y="6" width="13" height="7" rx="1"/><rect x="22" y="6" width="13" height="7" rx="1"/><rect x="3" y="25" width="13" height="7" rx="1"/><rect x="22" y="25" width="13" height="7" rx="1"/><path d="M16 9.5h6M9.5 13v12h3M28.5 13v12h-3" stroke-dasharray="2 2"/></svg><h3>点击节点查看状态</h3><p>字段、取值与含义<br>状态机的当前数据</p></div>`;return;}
  const stage=Y.workflow.stages.find(s=>n.group.startsWith(s))||'IDLE';
  const desc={
    'CLASSIFY INTENT':'将当前读取判为知识元操作意图，并指向相关的知识元（按图中心度排序）。',
    'SELECT STRATEGY':'依据意图选择建卡策略与准入门槛，决定后续执行路径。',
    'GATHER EVIDENCE':'从来源文献中汇聚原文引文、定位与独立性组，形成证据链。',
    'PLAN EXECUTE':'按 9 层流水线规划执行步骤，分配机械工具与 Agent 语义任务。',
    'LINK·CONTEXT':'将知识元接入历史语境与受控谓词关系，形成可追溯网络。',
    'STATE BUS':'状态总线上流动着每个知识元的 key / value / origin / scope。',
  }[n.en]||`${n.name}节点：接收上游状态，处理后输出到下游节点。`;
  el.innerHTML=`
    <div class="wd-head"><div class="wd-kicker">NODE · ${stage} / ${esc(n.en)}</div>
      <h3>${esc(n.name)}</h3><div class="wd-desc">${esc(desc)}</div></div>
    <div class="wd-sec"><h4>FIELDS · 字段（${n.state==='idle'?'IDLE':'RUN'}）</h4>
      <table class="wd-table"><thead><tr><th>字段</th><th>值</th><th>含义</th></tr></thead><tbody>
      ${n.fields.map(f=>`<tr><td>${esc(f[0])}</td><td class="v ${n.state==='idle'?'':'run'}">${esc(f[1])}</td><td>${esc(f[2])}</td></tr>`).join('')}
      </tbody></table></div>
    <div class="wd-sec"><h4>STATE BUS · 当前状态</h4>
      <div class="wd-state">节点状态：<b style="color:${n.state==='done'?'#4fd89a':n.state==='active'?'#24e6b0':'#7796a8'}">${n.state.toUpperCase()}</b> · 子进程 ${n.sub}</div>
      <div class="wd-state">状态机阶段：${stage}</div></div>`;
}
function wfSetStage(idx){
  W.stage=idx;
  const stage=idx<0?'IDLE':(Y.workflow.stages[idx]||'DONE');
  $('#wfState').textContent=stage;
  W.nodes.forEach(n=>{
    const gi=Y.workflow.stages.findIndex(s=>n.group.startsWith(s));
    n.state = gi<idx?'done' : gi===idx?'active' : 'idle';
    if(idx>=Y.workflow.stages.length) n.state='done';
  });
  if(W.selected){const n=W.nodes.find(x=>x.id===W.selected);if(n)renderWfDetail(n);}
}
function wfStep(){
  if(W.stage>=Y.workflow.stages.length){
    W.nodes.forEach(n=>n.state='done'); $('#wfState').textContent='DONE';
    clearInterval(W.timer); W.playing=false; $('#wfPlay').textContent='▶ 播放'; return;
  }
  wfSetStage(W.stage+1);
}
function wfToggle(){
  W.playing=!W.playing;
  $('#wfPlay').textContent=W.playing?'❚❚ 暂停':'▶ 播放';
  if(W.playing){
    clearInterval(W.timer);
    if(W.stage>=Y.workflow.stages.length){W.nodes.forEach(n=>n.state='idle');W.stage=-1;}
    W.timer=setInterval(wfStep,1800);
    wfStep();
  } else clearInterval(W.timer);
}
function wfReset(){
  clearInterval(W.timer);W.playing=false;$('#wfPlay').textContent='▶ 播放';
  W.stage=-1;W.nodes.forEach(n=>n.state='idle');$('#wfState').textContent='IDLE';
  W.selected=null;renderWfDetail(null);
}
function setupWorkflow(){
  $('#wfMeta').textContent=`${Y.meta.source_count} SOURCES / ${Y.meta.ku_count} KU / ${Y.meta.rel_count} RELATIONS`;
  $('#wfLegend').innerHTML=`${Y.workflow.groups.map(g=>`<span><i style="background:${GCOL[g.slice(0,2)]}"></i>${g}</span>`).join('')}`;
  new ResizeObserver(wfResize).observe($('#wfWrap'));
  $('#wfPlay').onclick=wfToggle; $('#wfStep').onclick=wfStep; $('#wfReset').onclick=wfReset;
  $('#wfZoomIn').onclick=()=>{W.k=clamp(W.k*1.15,.35,1.4);$('#wfZoom').textContent=Math.round(W.k*100)+'%';wfLayout();};
  $('#wfZoomOut').onclick=()=>{W.k=clamp(W.k/1.15,.35,1.4);$('#wfZoom').textContent=Math.round(W.k*100)+'%';wfLayout();};
  wfCanvas.addEventListener('pointerdown',e=>{
    const r=wfCanvas.getBoundingClientRect();
    const n=wfHit(e.clientX-r.left,e.clientY-r.top);
    if(n) wfSelect(n);
  });
  wfSetStage(-1);
}

/* ================= 运行记录 ================= */
function renderArchive(lv){
  lv=lv||'all';
  const rows=Y.archive.filter(a=>lv==='all'||a.lv===lv);
  $('#archiveList').innerHTML=rows.map(a=>`<div class="arow"><span class="t">${a.ts}</span><span class="lv ${a.lv}">${a.lv}</span><span class="layer">${esc(a.layer)}</span><span class="msg">${esc(a.msg)}</span></div>`).join('');
  $('#arcCount').textContent=`${rows.length} 条记录`;
}
function renderArchiveSummary(){
  const m=Y.meta;
  const items=[[m.source_count,'来源文献'],[m.ku_count,'知识元'],[m.rel_count,'有效关系'],[0,'无效关系端点']];
  $('#arcSummary').innerHTML=items.map(([v,n])=>`<div class="asum"><div class="v">${v}</div><div class="n">${n}</div></div>`).join('');
}

/* ================= 知识结构 ================= */
function renderStructure(){
  const m=Y.meta;
  const chain=[['KU',m.ku_count],['TOPIC',m.topic_count],['THEME',m.theme_count],['DIMENSION',m.dimension_count],['DOMAIN',m.domain_count]];
  $('#layerChain').innerHTML=chain.map((c,i)=>`${i?'<span class="lc arr">→</span>':''}<div class="lc">${c[0]}<b>${c[1]}</b></div>`).join('');
  $('#structureBody').innerHTML=G.domains.map(d=>{
    const dims=G.dimensions.filter(x=>x.domain===d.id);
    const blocks=dims.map(dim=>{
      const themes=G.themes.filter(t=>t.dimension===dim.id);
      return themes.map(th=>{
        const topics=G.topics.filter(t=>t.theme===th.id);
        // 成员来自 rules/structure.json 的 topic_memberships 投影，不再用关键词猜测
        const ids=new Set();
        topics.forEach(tp=>{ (tp.members||[]).forEach(id=>ids.add(id)); });
        const ns=[...ids].map(id=>S.byId.get(id)).filter(Boolean);
        return `<div class="theme-block"><div class="tb-topic">${esc(th.name)}</div>
          <div class="tb-desc">${esc(dim.name)} · ${esc(dim.note)}</div>
          <div class="chip-row">${ns.map(n=>`<span class="kchip" data-id="${n.id}"><i style="color:${TYPE_COLOR[n.type]}"></i>${esc(n.title)}</span>`).join('')||'<span class="muted" style="font-size:10px">（该主题知识元见图谱）</span>'}</div>
          <div style="margin-top:9px;font:9px var(--mono);color:#4d6b7d">TOPICS · ${topics.map(t=>esc(t.name)).join(' / ')||'—'}</div>
        </div>`;
      }).join('');
    }).join('');
    return `<div class="domain-sec"><div class="ds-head"><h3>${esc(d.name)}</h3><span>DOMAIN ${d.id}</span></div>
      <div class="ds-note">${esc(d.note)}</div>${blocks}</div>`;
  }).join('');
  $$('.kchip').forEach(c=>c.onclick=()=>{
    const n=S.byId.get(c.dataset.id); if(!n)return;
    setView('graph');
    S.domain='all';S.type=null;S.topic=null;S.evoYear=null;S.search='';
    $$('#domainSeg button').forEach(b=>b.classList.toggle('on',b.dataset.domain==='all'));
    renderRail();applyFilter();fit();select(n);centerOn(n);
  });
}

/* ================= 来源登记 ================= */
function renderSources(){
  const files=[...new Map(G.nodes.map(n=>[n.source,n])).entries()];
  let rows=files.map(([f,n])=>({
    name:f.split('/').pop().replace('.md',''),
    domain:n.domain, year:n.year,
    ku:G.nodes.filter(x=>x.source===f).length
  }));
  const q=($('#srcSearch').value||'').trim().toLowerCase();
  if(q) rows=rows.filter(r=>r.name.toLowerCase().includes(q));
  if(S.srcDomain&&S.srcDomain!=='all') rows=rows.filter(r=>r.domain===S.srcDomain);
  rows.sort((a,b)=>b.year-a.year);
  $('#srcCount').textContent=`${rows.length} 篇`;
  $('#srcTable').innerHTML=`<div class="srow-head"><span>#</span><span>文献标题</span><span>发表年</span><span>领域</span><span>知识元</span></div>`+
    rows.map((r,i)=>`<div class="srow"><span class="idx">${String(i+1).padStart(2,'0')}</span>
      <span class="nm" title="${esc(r.name)}">${esc(r.name)}</span>
      <span class="yr">${r.year}</span>
      <span class="tag" style="color:${DOMAIN_COLOR[r.domain]}">${esc(DOMAIN_CN[r.domain])}</span>
      <span class="ku">${r.ku}</span></div>`).join('');
}

/* ================= 标准与门槛 ================= */
function renderMethod(){
  $('#mClass').innerHTML=Y.method.classification.map(x=>`<li>${esc(x)}</li>`).join('');
  $('#mEvidence').innerHTML=Y.method.evidence.map(x=>`<li>${esc(x)}</li>`).join('');
  $('#mRelation').innerHTML=Y.method.relation.map(x=>`<li>${esc(x)}</li>`).join('');
  const qs=Y.method.quality||[];
  $('#mQuality').innerHTML=qs.map(q=>`<div class="qrow ${q.passed?'':'qwarn'}"><span class="qn">${esc(q.name)}</span><span class="qbar"><i style="width:${q.passed?0:Math.min(100,Number(q.value)*8)}%;${q.passed?'':'background:#ff7db4'}"></i></span><span class="qv">${q.value}/${q.max}</span></div>`).join('');
  const pass=qs.filter(q=>q.passed).length, disclosed=qs.length-pass;
  const gp=$('#gatePass'); if(gp) gp.textContent=`✓ ${pass} 项机械校验通过 · ${disclosed} 项证据缺口如实披露`;
  const gn=$('#gateNote'); if(gn) gn.textContent=`注：机械检查只表示格式与形状合法，不代表语义真实。${disclosed} 项未达零值的项目按实测值保留，不删除、不抹平；单源支持一律标为 source_backed。`;
}

/* ================= 视图切换 ================= */
function setView(v){
  S.view=v;
  $$('.nav-tab').forEach(b=>b.classList.toggle('on',b.dataset.view===v));
  $$('.view').forEach(s=>s.classList.toggle('on',s.id==='view-'+v));
  if(v==='graph'){
    setTimeout(()=>{resize();if(!S.nodes.every(n=>n.x===0)){ }fit();},30);
  }
  if(v==='workflow') setTimeout(wfResize,30);
  if(v==='structure') renderStructure();
  if(v==='sources') renderSources();
}
function bindGlobal(){
  $$('.nav-tab').forEach(b=>b.onclick=()=>setView(b.dataset.view));
  $$('#domainSeg button').forEach(b=>b.onclick=()=>{
    S.domain=b.dataset.domain;
    $$('#domainSeg button').forEach(x=>x.classList.toggle('on',x===b));
    applyFilter();fit();
  });
  $('#btnZoomIn').onclick=()=>{S.transform.k=clamp(S.transform.k*1.25,.3,4);$('#zoomInd').textContent=Math.round(S.transform.k*100)+'%';};
  $('#btnZoomOut').onclick=()=>{S.transform.k=clamp(S.transform.k/1.25,.3,4);$('#zoomInd').textContent=Math.round(S.transform.k*100)+'%';};
  $('#btnFit').onclick=fit;
  $('#gSearch').oninput=e=>{S.search=e.target.value.trim();applyFilter();fit();};
  $('#btnHelp').onclick=()=>$('#overlay').classList.add('on');
  $('#modalClose').onclick=()=>$('#overlay').classList.remove('on');
  $('#overlay').onclick=e=>{if(e.target.id==='overlay')$('#overlay').classList.remove('on');};
  $$('#arcFilter button').forEach(b=>b.onclick=()=>{
    $$('#arcFilter button').forEach(x=>x.classList.toggle('on',x===b));
    renderArchive(b.dataset.lv);
  });
  $('#srcSearch').oninput=renderSources;
  S.srcDomain='all';
  $$('#srcDomain button').forEach(b=>b.onclick=()=>{
    S.srcDomain=b.dataset.domain;
    $$('#srcDomain button').forEach(x=>x.classList.toggle('on',x===b));
    renderSources();
  });
  document.addEventListener('keydown',e=>{
    if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){
      e.preventDefault();const q=prompt('输入知识元名称 / 关键词：');
      if(q){setView('graph');S.search=q.trim();applyFilter();fit();const f=S.nodes.find(n=>n.visible);if(f){select(f);centerOn(f);}}
      return;
    }
    if(e.key==='Escape'){$('#overlay').classList.remove('on');S.search='';$('#gSearch').value='';applyFilter();}
    if(e.key==='f'||e.key==='F'){if(S.view==='graph')fit();}
    if(e.code==='Space'&&!['INPUT','TEXTAREA'].includes(document.activeElement.tagName)){
      e.preventDefault();if(S.view==='graph')toggleEvo();else if(S.view==='workflow')wfToggle();
    }
  });
}

/* ================= 启动 ================= */
function boot(){
  buildNodes(); resize(); renderRail(); renderOverview(); renderArchive(); renderArchiveSummary();
  renderMethod(); renderSources(); setupTimeline(); bindGlobal(); setupWorkflow();
  setEvo(Y.meta.year_max,false); applyFilter();
  $('#footCount').textContent=`${G.nodes.length} KU · ${G.links.length} EDGES`;
  setTimeout(()=>{fit();},150);
  requestAnimationFrame(loop); requestAnimationFrame(wfLoop);
}
boot();
})();
