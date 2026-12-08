/* 设计知识元工作台 · 交互与渲染
 * 数据来自 window.GRAPH_DATA（由 build_graph.py 从文献知识库蒸馏）
 * 纯原生 Canvas + 自实现力导向，无外部依赖，file:// 可直接打开。
 */
(() => {
'use strict';

const G = window.GRAPH_DATA;
if (!G) { document.body.innerHTML = '<p style="padding:40px;color:#fff">数据未加载：请先运行 python build_graph.py</p>'; return; }

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const clamp = (v,a,b) => Math.max(a, Math.min(b,v));
const lerp = (a,b,t) => a + (b-a)*t;
const fmt = n => String(n).padStart(2,'0');

/* -------------------- 常量 -------------------- */
const TYPE_COLOR = {
  person:'#35d9ff', term:'#9570ff', concept:'#e56ed8', publication:'#32e3bc',
  procedure:'#f4c768', culture:'#497cff', place:'#7b98af', work:'#ff7d96',
  event:'#a6ecff', institution:'#f4c768', family:'#8fd3ff', political:'#ff9f7d',
  civilization:'#c9a6ff', building:'#d6b48a', archive:'#a8c9d6'
};
const TYPE_CN = {
  person:'人物', term:'术语', concept:'观念', publication:'出版物', procedure:'工序',
  culture:'文化', place:'地点', work:'作品', event:'事件', institution:'机构',
  family:'家族', political:'政治主体', civilization:'文明', building:'建筑', archive:'档案'
};
const DOMAIN_COLOR = { D1:'#35d9ff', D2:'#e56ed8' };
const DOMAIN_CN = { D1:'孟菲斯设计', D2:'宠物服饰设计' };

/* -------------------- 状态 -------------------- */
const S = {
  nodes: [], links: [], byId: new Map(),
  view: 'graph', layer: 0, domain: 'all', type: null, topic: null,
  selected: null, hovered: null, locked: null,
  transform: { k:1, x:0, y:0 },
  drag: null, pan: null, box: null, moved: 0,
  playing: false, playTimer: null, playIdx: 0,
  reduced: matchMedia('(prefers-reduced-motion: reduce)').matches,
  dust: [], time: 0, dpr: 1, W: 0, H: 0,
  clusterMode: false, search: ''
};

const canvas = $('#graph');
const ctx = canvas.getContext('2d');
const tip = $('#tip');
const stage = $('#stage');

/* -------------------- 初始化节点 -------------------- */
function buildNodes() {
  const deg = new Map();
  G.links.forEach(l => { deg.set(l.source,(deg.get(l.source)||0)+1); deg.set(l.target,(deg.get(l.target)||0)+1); });
  S.nodes = G.nodes.map((n,i) => {
    const a = i * 2.399963; // 黄金角散布
    const r = 60 + Math.sqrt(i) * 26;
    const d = deg.get(n.id) || 0;
    return {
      ...n, i,
      x: Math.cos(a)*r + (Math.random()-.5)*30,
      y: Math.sin(a)*r + (Math.random()-.5)*30,
      vx:0, vy:0,
      r: clamp(5 + Math.sqrt(d)*2.0, 5.5, 13),
      phase: Math.random()*Math.PI*2,
      deg: d,
      color: TYPE_COLOR[n.type] || '#8fd3ff',
      visible: true, ax:0, ay:0
    };
  });
  S.byId = new Map(S.nodes.map(n => [n.id,n]));
  S.links = G.links.map(l => ({ ...l, a:S.byId.get(l.source), b:S.byId.get(l.target) })).filter(l => l.a && l.b);
}

function makeDust() {
  S.dust = Array.from({length:70}, () => ({
    x: Math.random()*S.W, y: Math.random()*S.H,
    r: Math.random()*1.1+.3, a: Math.random()*.32+.06,
    s: Math.random()*.16+.04
  }));
}

/* -------------------- 尺寸 -------------------- */
function resize() {
  const rect = stage.getBoundingClientRect();
  S.dpr = Math.min(window.devicePixelRatio||1, 2);
  S.W = rect.width; S.H = rect.height;
  canvas.width = Math.floor(S.W*S.dpr);
  canvas.height = Math.floor(S.H*S.dpr);
  ctx.setTransform(S.dpr,0,0,S.dpr,0,0);
  makeDust();
}
new ResizeObserver(resize).observe(stage);

/* -------------------- 过滤 -------------------- */
function nodeVisible(n) {
  if (S.domain !== 'all' && n.domain !== S.domain) return false;
  if (S.type && n.type !== S.type) return false;
  if (S.topic) {
    const t = G.topics.find(t => t.id === S.topic);
    if (!t) return false;
    // 主题成员：按主题名关键词与领域推断
    const keys = topicKeys(t.id);
    if (!keys.some(k => (n.title+n.brief+n.en).includes(k))) return false;
  }
  if (S.search) {
    const q = S.search.toLowerCase();
    if (!(n.title.toLowerCase().includes(q) || n.en.toLowerCase().includes(q) || n.brief.toLowerCase().includes(q))) return false;
  }
  return true;
}
function topicKeys(id) {
  const m = {
    T1:['孟菲斯','消费','1981','意大利'], T2:['源流','美学','法兰克福','现象','解构','批判'],
    T3:['索特萨斯','消费','精英'], T4:['撞色','几何','材料','装饰','纹样','戏谑'],
    T5:['海报','室内','陶瓷','H5','景观','应用','品牌'], T6:['情感','亲宠','诺曼'],
    T7:['共生','协同','宠物犬'], T8:['中国风','浮世绘','国风','纹饰'],
    T9:['物联网','智能','交互','数据'], T10:['植物染','材料','工艺','功能性'],
    T11:['宠物经济','善因','微专业','市场']
  };
  return m[id] || [];
}
function applyFilter() {
  S.nodes.forEach(n => n.visible = nodeVisible(n));
  const vis = new Set(S.nodes.filter(n=>n.visible).map(n=>n.id));
  S.links.forEach(l => l.visible = vis.has(l.a.id) && vis.has(l.b.id));
  $('#footCount').textContent = `${vis.size} KU · ${S.links.filter(l=>l.visible).length} EDGES`;
  $('#stageKicker').textContent = `EXPLORE CANVAS · ${vis.size} NODES · ${S.links.filter(l=>l.visible).length} EDGES`;
  renderLog();
}

/* -------------------- 物理 -------------------- */
function targets() {
  if (S.layer === 0) return null;
  if (S.layer === 1) {
    const groups = {};
    G.topics.forEach(t => groups[t.id] = topicKeys(t.id));
    const map = new Map();
    S.nodes.forEach(n => {
      if (!n.visible) return;
      let best = null, score = 0;
      for (const [tid,keys] of Object.entries(groups)) {
        const s = keys.reduce((acc,k) => acc + ((n.title+n.brief+n.en).includes(k)?1:0), 0);
        if (s > score) { score = s; best = tid; }
      }
      map.set(n.id, best || 'OTHER');
    });
    return { key: n => map.get(n.id) || 'OTHER', groups:[...new Set(map.values())] };
  }
  return { key: n => n.domain, groups:['D1','D2'] };
}

function clusterCenters() {
  const t = targets();
  if (!t) return null;
  const R = Math.min(S.W,S.H)*.28;
  const out = new Map();
  t.groups.forEach((g,i) => {
    const a = (i/t.groups.length)*Math.PI*2 - Math.PI/2;
    out.set(g, { x: Math.cos(a)*R, y: Math.sin(a)*R });
  });
  return out;
}

function stepPhys() {
  const vis = S.nodes.filter(n=>n.visible);
  const n = vis.length;
  if (!n) return;
  const centers = clusterCenters();
  // 斥力
  for (let i=0;i<n;i++) {
    const a = vis[i]; a.ax=0; a.ay=0;
    for (let j=i+1;j<n;j++) {
      const b = vis[j];
      let dx = b.x-a.x, dy = b.y-a.y;
      let d2 = dx*dx+dy*dy;
      if (d2 < 1) { dx = Math.random()-.5; dy = Math.random()-.5; d2=1; }
      if (d2 > 90000) continue;
      const d = Math.sqrt(d2);
      const f = 2600 / d2;
      const fx = dx/d*f, fy = dy/d*f;
      a.ax -= fx; a.ay -= fy; b.ax += fx; b.ay += fy;
    }
  }
  // 弹簧
  for (const l of S.links) {
    if (!l.visible) continue;
    const a=l.a,b=l.b;
    const dx=b.x-a.x, dy=b.y-a.y, d=Math.hypot(dx,dy)||1;
    const rest = centers ? 44 : 92;
    const f = (d-rest)*0.012;
    const fx=dx/d*f, fy=dy/d*f;
    a.ax+=fx; a.ay+=fy; b.ax-=fx; b.ay-=fy;
  }
  // 向心 / 聚合 / 漂浮
  vis.forEach(a => {
    let tx=0, ty=0;
    if (centers) {
      const c = centers.get(targets().key(a)) || {x:0,y:0};
      tx = c.x - a.x; ty = c.y - a.y;
      a.ax += tx*0.014; a.ay += ty*0.014;
    } else {
      a.ax += -a.x*0.0016; a.ay += -a.y*0.0016;
    }
    if (!S.reduced && !S.drag) {
      a.ax += Math.cos(S.time*.00062 + a.phase)*0.024;
      a.ay += Math.sin(S.time*.00051 + a.phase*1.3)*0.024;
    }
    if (S.drag && S.drag.node === a) { a.vx=0; a.vy=0; return; }
    a.vx = (a.vx + a.ax)*0.86;
    a.vy = (a.vy + a.ay)*0.86;
    const sp = Math.hypot(a.vx,a.vy);
    if (sp>7) { a.vx=a.vx/sp*7; a.vy=a.vy/sp*7; }
    a.x += a.vx; a.y += a.vy;
  });
}

/* -------------------- 坐标 -------------------- */
const toWorld = (px,py) => ({ x:(px-S.transform.x)/S.transform.k, y:(py-S.transform.y)/S.transform.k });
const toScreen = (x,y) => ({ x:x*S.transform.k+S.transform.x, y:y*S.transform.k+S.transform.y });
function hit(px,py) {
  const p = toWorld(px,py);
  let best=null, bd=Infinity;
  for (const n of S.nodes) {
    if (!n.visible) continue;
    const d = Math.hypot(n.x-p.x, n.y-p.y);
    if (d < Math.max(n.r+5, 11/S.transform.k) && d<bd) { bd=d; best=n; }
  }
  return best;
}

/* -------------------- 渲染 -------------------- */
function draw() {
  const {k,x,y} = S.transform;
  ctx.clearRect(0,0,S.W,S.H);
  // 星尘
  S.dust.forEach(d => {
    if (!S.reduced) { d.y += d.s; if (d.y>S.H) { d.y=-2; d.x=Math.random()*S.W; } }
    ctx.globalAlpha=d.a; ctx.fillStyle='#69b6d8';
    ctx.beginPath(); ctx.arc(d.x,d.y,d.r,0,7); ctx.fill();
  });
  ctx.globalAlpha=1;
  ctx.save();
  ctx.translate(x,y); ctx.scale(k,k);

  const focus = S.selected || S.hovered;
  const neighbors = new Set();
  if (focus) S.links.forEach(l => {
    if (!l.visible) return;
    if (l.a===focus) neighbors.add(l.b.id);
    if (l.b===focus) neighbors.add(l.a.id);
  });

  // 关系线
  for (const l of S.links) {
    if (!l.visible) continue;
    const hot = focus && (l.a===focus || l.b===focus);
    const warm = focus && (neighbors.has(l.a.id) && neighbors.has(l.b.id));
    ctx.lineWidth = hot ? 1.6/k : .9/k;
    ctx.strokeStyle = hot ? 'rgba(53,217,255,.82)' : warm ? 'rgba(53,217,255,.22)' : 'rgba(72,131,163,.20)';
    ctx.beginPath(); ctx.moveTo(l.a.x,l.a.y); ctx.lineTo(l.b.x,l.b.y); ctx.stroke();
    // 巡游时沿线流动的光点
    if (S.playing && hot) {
      const t = (S.time*.00045 + l.a.i*.13) % 1;
      const px = lerp(l.a.x,l.b.x,t), py = lerp(l.a.y,l.b.y,t);
      ctx.fillStyle='#a6ecff'; ctx.shadowColor='#35d9ff'; ctx.shadowBlur=10;
      ctx.beginPath(); ctx.arc(px,py,2.4/k,0,7); ctx.fill(); ctx.shadowBlur=0;
    }
  }

  // 框选
  if (S.box) {
    ctx.strokeStyle='rgba(53,217,255,.7)'; ctx.setLineDash([5/k,4/k]); ctx.lineWidth=1/k;
    ctx.strokeRect(S.box.x0,S.box.y0,S.box.x1-S.box.x0,S.box.y1-S.box.y0);
    ctx.setLineDash([]); ctx.fillStyle='rgba(53,217,255,.06)';
    ctx.fillRect(S.box.x0,S.box.y0,S.box.x1-S.box.x0,S.box.y1-S.box.y0);
  }

  // 节点
  for (const n of S.nodes) {
    if (!n.visible) continue;
    const isFocus = n===focus, nb = neighbors.has(n.id);
    const dim = focus && !isFocus && !nb;
    const alpha = dim ? .22 : 1;
    ctx.globalAlpha = alpha;
    // 光晕
    const glow = ctx.createRadialGradient(n.x,n.y,0,n.x,n.y,n.r*3.2);
    glow.addColorStop(0, n.color+'66');
    glow.addColorStop(.4, n.color+'22');
    glow.addColorStop(1, n.color+'00');
    ctx.fillStyle=glow; ctx.beginPath(); ctx.arc(n.x,n.y,n.r*3.2,0,7); ctx.fill();
    // 主体
    ctx.fillStyle = n.color;
    ctx.shadowColor = n.color; ctx.shadowBlur = isFocus?18:8;
    ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,7); ctx.fill();
    ctx.shadowBlur=0;
    // 内芯
    ctx.fillStyle='#eaffff'; ctx.globalAlpha=alpha*.8;
    ctx.beginPath(); ctx.arc(n.x,n.y,Math.max(1.3,n.r*.32),0,7); ctx.fill();
    ctx.globalAlpha=alpha;
    // 出版物用外环
    if (n.type==='publication') {
      ctx.strokeStyle=n.color+'aa'; ctx.lineWidth=1/k;
      ctx.beginPath(); ctx.arc(n.x,n.y,n.r+3.5,0,7); ctx.stroke();
    }
    // 选中脉冲
    if (isFocus) {
      const pr = n.r + 7 + Math.sin(S.time*.004)*3;
      ctx.strokeStyle='#a6ecff'; ctx.lineWidth=1.6/k;
      ctx.beginPath(); ctx.arc(n.x,n.y,pr,0,7); ctx.stroke();
    }
    // 标签
    const showLabel = isFocus || nb || k>1.25 || n.r>10 || (S.playing && isFocus);
    if (showLabel) {
      const fs = 11/k;
      ctx.font = `${fs}px system-ui,"Microsoft YaHei",sans-serif`;
      ctx.textAlign='center'; ctx.textBaseline='top';
      const label = n.title.length>14 ? n.title.slice(0,13)+'…' : n.title;
      const tw = ctx.measureText(label).width;
      ctx.fillStyle='rgba(3,13,25,.72)';
      ctx.fillRect(n.x-tw/2-3/k, n.y+n.r+5/k, tw+6/k, fs+5/k);
      ctx.fillStyle = isFocus?'#e7f4ff':'#9cb9d0';
      ctx.fillText(label, n.x, n.y+n.r+6/k);
    }
    ctx.globalAlpha=1;
  }
  ctx.restore();
}

function loop(t) {
  S.time = t;
  stepPhys();
  draw();
  requestAnimationFrame(loop);
}

/* -------------------- 侧栏卡片 -------------------- */
function renderAside(n) {
  const el = $('#aside');
  if (!n) {
    el.innerHTML = `<div class="aside-empty">
      <svg width="42" height="42" viewBox="0 0 42 42" fill="none" stroke="currentColor" stroke-width="1.2"><circle cx="21" cy="21" r="3.5"/><circle cx="8" cy="10" r="2.5"/><circle cx="34" cy="11" r="2.5"/><circle cx="33" cy="33" r="2.5"/><circle cx="9" cy="32" r="2.5"/><path d="M21 21L8 10M21 21L34 11M21 21L33 33M21 21L9 32" stroke-dasharray="2 3"/></svg>
      <h3>点击任一知识元</h3><p>查看它的类型、来源文献、证据状态<br>以及它与其它知识元的关系</p></div>`;
    return;
  }
  const rel = S.links.filter(l => l.visible && (l.a===n || l.b===n))
    .map(l => ({ other: l.a===n?l.b:l.a, p:l.predicate, note:l.note, dir:l.a===n?'→':'←' }));
  const domain = G.domains.find(d=>d.id===n.domain);
  const statusCn = { source_backed:'来源支持', partially_verified:'部分核实', unverified:'未核实', externally_verified:'外部核实' };
  const confCn = { high:'高', medium:'中', low:'低' };
  el.innerHTML = `
    <div class="khead">
      <div class="kicker">KNOWLEDGE UNIT · ${n.id.toUpperCase()}</div>
      <h2>${esc(n.title)}</h2>
      <div class="en">${esc(n.en)}</div>
      <div class="tags">
        <span class="tag c">${TYPE_CN[n.type]||n.type}</span>
        <span class="tag">${esc(DOMAIN_CN[n.domain]||n.domain)}</span>
        <span class="tag ${n.evidence_status==='unverified'?'y':'g'}">${statusCn[n.evidence_status]||n.evidence_status}</span>
        <span class="tag">置信度 ${confCn[n.confidence]||n.confidence}</span>
      </div>
    </div>
    <div class="ksec"><h4>知识陈述 / CLAIM</h4><p>${esc(n.brief)}</p></div>
    <div class="ksec"><h4>来源证据 / EVIDENCE</h4>
      <div class="src-link" data-src="${esc(n.source)}"><small>可回访文献</small>${esc(n.source)}</div>
      <p class="muted" style="font-size:10px;margin-top:7px">领域：${esc(domain?domain.note:'')}</p>
    </div>
    <div class="ksec"><h4>关系 / RELATIONS · ${rel.length}</h4>
      <div class="rel-list">${rel.map(r=>`<div class="rel" data-id="${r.other.id}">
        <span class="pv">${esc(r.p)}</span><span class="nm">${esc(r.other.title)}</span><span class="ar">${r.dir}</span>
      </div>`).join('') || '<span class="muted" style="font-size:11px">（暂无显式关系）</span>'}</div>
    </div>`;
  el.querySelectorAll('.rel').forEach(r => r.addEventListener('click', () => {
    const t = S.byId.get(r.dataset.id); if (t) select(t, true);
  }));
}
function esc(s) { return String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

function select(n, lock=false) {
  S.selected = n;
  if (lock) S.locked = n;
  renderAside(n);
  log(n ? `选中知识元 ${n.id} · ${n.title}` : '清除选择', 'info');
}
function centerOn(n, anim=true) {
  const p = toScreen(n.x,n.y);
  const tx = S.W/2 - p.x, ty = S.H/2 - p.y;
  if (!anim) { S.transform.x=tx; S.transform.y=ty; return; }
  const st = {...S.transform}, t0=performance.now();
  function anim2(t) {
    const u=clamp((t-t0)/500,0,1), e=1-Math.pow(1-u,3);
    S.transform.x=lerp(st.x,tx,e); S.transform.y=lerp(st.y,ty,e);
    if (u<1) requestAnimationFrame(anim2);
  }
  requestAnimationFrame(anim2);
}
function fit() {
  const vis = S.nodes.filter(n=>n.visible);
  if (!vis.length) return;
  const minX=Math.min(...vis.map(n=>n.x)), maxX=Math.max(...vis.map(n=>n.x));
  const minY=Math.min(...vis.map(n=>n.y)), maxY=Math.max(...vis.map(n=>n.y));
  const pad=110;
  const k=clamp(Math.min((S.W-pad*2)/(maxX-minX||1),(S.H-pad*2)/(maxY-minY||1)),.35,2.4);
  S.transform.k=k;
  S.transform.x=S.W/2-(minX+maxX)/2*k;
  S.transform.y=S.H/2-(minY+maxY)/2*k;
  $('#zoomInd').textContent=Math.round(k*100)+'%';
  log('视图已适配全图','info');
}

/* -------------------- 交互 -------------------- */
let down=null;
canvas.addEventListener('pointerdown', e => {
  const r=canvas.getBoundingClientRect();
  const px=e.clientX-r.left, py=e.clientY-r.top;
  const n=hit(px,py);
  down={px,py,n,shift:e.shiftKey,time:performance.now()};
  S.moved=0;
  canvas.setPointerCapture(e.pointerId);
  if (n) { S.drag={node:n}; canvas.classList.add('dragging'); select(n); }
  else if (e.shiftKey) { S.box={x0:px,y0:py,x1:px,y1:py}; }
  else { S.pan={px,py,tx:S.transform.x,ty:S.transform.y}; canvas.classList.add('panning'); }
});
canvas.addEventListener('pointermove', e => {
  const r=canvas.getBoundingClientRect();
  const px=e.clientX-r.left, py=e.clientY-r.top;
  if (S.moved < 6 && down) S.moved = Math.hypot(px-down.px,py-down.py);
  if (S.drag) {
    const p=toWorld(px,py); S.drag.node.x=p.x; S.drag.node.y=p.y;
    S.drag.node.vx=0; S.drag.node.vy=0;
    return;
  }
  if (S.box) { S.box.x1=px; S.box.y1=py; return; }
  if (S.pan) {
    S.transform.x=S.pan.tx+(px-S.pan.px);
    S.transform.y=S.pan.ty+(py-S.pan.py);
    return;
  }
  const n=hit(px,py);
  if (n!==S.hovered) {
    S.hovered=n;
    if (n) {
      tip.innerHTML=`<span class="ty">${TYPE_CN[n.type]||n.type} · ${n.id.toUpperCase()}</span><b>${esc(n.title)}</b><span>${esc(n.brief.slice(0,90))}${n.brief.length>90?'…':''}</span>`;
      tip.classList.add('show');
      const tw=tip.offsetWidth||220, th=tip.offsetHeight||70;
      tip.style.left=Math.min(px+16,S.W-tw-8)+'px';
      tip.style.top=Math.min(py+16,S.H-th-8)+'px';
    } else tip.classList.remove('show');
  } else if (n) {
    const tw=tip.offsetWidth||220, th=tip.offsetHeight||70;
    tip.style.left=Math.min(px+16,S.W-tw-8)+'px';
    tip.style.top=Math.min(py+16,S.H-th-8)+'px';
  }
});
canvas.addEventListener('pointerup', e => {
  if (S.box) {
    const b={x0:Math.min(S.box.x0,S.box.x1),x1:Math.max(S.box.x0,S.box.x1),y0:Math.min(S.box.y0,S.box.y1),y1:Math.max(S.box.y0,S.box.y1)};
    const a=toWorld(b.x0,b.y0), c=toWorld(b.x1,b.y1);
    const picked=S.nodes.filter(n=>n.visible&&n.x>=a.x&&n.x<=c.x&&n.y>=a.y&&n.y<=c.y);
    S.box=null;
    log(`框选 ${picked.length} 个知识元`,'info');
    if (picked.length) { select(picked[0]); centerOn(picked[0]); }
  } else if (S.drag && S.moved<6) { /* 已单击选中 */ }
  else if (!S.pan && S.moved<6 && down && !down.n) { select(null); }
  S.drag=null; S.pan=null; down=null;
  canvas.classList.remove('dragging','panning');
});
canvas.addEventListener('pointerleave', () => { S.hovered=null; tip.classList.remove('show'); });
canvas.addEventListener('wheel', e => {
  e.preventDefault();
  const r=canvas.getBoundingClientRect();
  const px=e.clientX-r.left, py=e.clientY-r.top;
  const before=toWorld(px,py);
  const k2=clamp(S.transform.k*Math.pow(.9988,e.deltaY),.3,4);
  S.transform.k=k2;
  S.transform.x=px-before.x*k2; S.transform.y=py-before.y*k2;
  $('#zoomInd').textContent=Math.round(k2*100)+'%';
},{passive:false});
canvas.addEventListener('dblclick', e => {
  const r=canvas.getBoundingClientRect();
  const n=hit(e.clientX-r.left,e.clientY-r.top);
  if (n) { select(n,true); centerOn(n); }
});

/* -------------------- 侧栏/过滤 UI -------------------- */
function renderRail() {
  const counts={};
  S.nodes.forEach(n=>counts[n.type]=(counts[n.type]||0)+1);
  $('#typeList').innerHTML = Object.entries(TYPE_COLOR)
    .filter(([t])=>counts[t])
    .sort((a,b)=>counts[b[1]]-counts[a[1]])
    .map(([t,c])=>`<button class="rail-item ${S.type===t?'on':''}" data-type="${t}"><span class="dot" style="color:${c}"></span>${TYPE_CN[t]||t}<span class="num">${counts[t]}</span></button>`).join('');
  $('#topicList').innerHTML = G.topics.map(t=>`<button class="rail-item ${S.topic===t.id?'on':''}" data-topic="${t.id}"><span class="dot" style="color:#497cff"></span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(t.name)}</span></button>`).join('');
  $('#railStat').innerHTML = `
    <div><span>知识元</span><b>${G.nodes.length}</b></div>
    <div><span>关系边</span><b>${G.links.length}</b></div>
    <div><span>主题</span><b>${G.topics.length}</b></div>
    <div><span>文献</span><b>${G.meta.source_count}</b></div>`;
  $$('#typeList .rail-item').forEach(b=>b.addEventListener('click',()=>{
    S.type = S.type===b.dataset.type?null:b.dataset.type;
    S.topic=null; renderRail(); applyFilter(); fit();
  }));
  $$('#topicList .rail-item').forEach(b=>b.addEventListener('click',()=>{
    S.topic = S.topic===b.dataset.topic?null:b.dataset.topic;
    S.type=null; renderRail(); applyFilter(); fit();
  }));
}

function renderLegend() {
  const items=[['D1','孟菲斯'],['D2','宠物服饰']];
  $('#legend').innerHTML = items.map(([d,n])=>`<span class="lg"><i style="background:${DOMAIN_COLOR[d]};color:${DOMAIN_COLOR[d]}"></i>${n}<span>${S.nodes.filter(x=>x.domain===d).length}</span></span>`).join('')
    + `<span class="lg" style="color:#7b98af">○ 出版物</span><span class="lg" style="color:#7b98af">● 知识元</span>`;
}

/* -------------------- Dock -------------------- */
const logs=[];
function log(msg,lv='ok') {
  const d=new Date();
  const t=`${fmt(d.getHours())}:${fmt(d.getMinutes())}:${fmt(d.getSeconds())}`;
  logs.unshift({t,lv,msg});
  if (logs.length>80) logs.pop();
  renderLog();
}
function renderLog() {
  const el=$('#dock-log');
  el.innerHTML=logs.map(l=>`<div class="logrow ${l.lv}"><span class="t">${l.t}</span><span class="lv">${l.lv.toUpperCase()}</span><span class="ms">${esc(l.msg)}</span></div>`).join('');
}
function renderSources() {
  const files=[...new Set(G.nodes.map(n=>n.source))].sort();
  $('#srcCount').textContent=files.length;
  $('#dock-sources').innerHTML=`<div class="paper-grid">${files.map(f=>{
    const ns=G.nodes.filter(n=>n.source===f);
    return `<div class="paper" data-src="${esc(f)}"><b>${esc(f.split('/').pop().replace('.md',''))}</b><small>${ns.length} 个知识元 · ${esc(f.split('/')[0])}</small></div>`;
  }).join('')}</div>`;
  $$('#dock-sources .paper').forEach(p=>p.addEventListener('click',()=>{
    const ns=G.nodes.filter(n=>n.source===p.dataset.src);
    if (ns.length) { select(ns[0]); centerOn(ns[0]); }
  }));
}
function renderStats() {
  const byType={}; S.nodes.forEach(n=>byType[n.type]=(byType[n.type]||0)+1);
  const max=Math.max(...Object.values(byType));
  const byDomain={D1:0,D2:0}; S.nodes.forEach(n=>byDomain[n.domain]++);
  const status={}; S.nodes.forEach(n=>status[n.evidence_status]=(status[n.evidence_status]||0)+1);
  $('#dock-stats').innerHTML=`
    <div class="stat-grid">
      ${Object.entries(byType).sort((a,b)=>b[1]-a[1]).map(([t,c])=>`<div class="stat"><div class="v">${c}</div><div class="l">${TYPE_CN[t]||t}</div><div class="bar"><i style="width:${c/max*100}%"></i></div></div>`).join('')}
      <div class="stat"><div class="v">${byDomain.D1}</div><div class="l">孟菲斯域</div></div>
      <div class="stat"><div class="v">${byDomain.D2}</div><div class="l">宠物服饰域</div></div>
      <div class="stat"><div class="v">${status.source_backed||0}</div><div class="l">来源支持</div></div>
      <div class="stat"><div class="v">${status.partially_verified||0}</div><div class="l">部分核实</div></div>
      <div class="stat"><div class="v">${status.unverified||0}</div><div class="l">未核实</div></div>
    </div>`;
}

/* -------------------- 巡游 -------------------- */
function togglePlay() {
  S.playing=!S.playing;
  const b=$('#btnPlay');
  b.querySelector('span').textContent=S.playing?'暂停巡游':'巡游演示';
  b.classList.toggle('primary',!S.playing);
  if (S.playing) {
    log('巡游开始：沿关系网络依次点亮知识元','info');
    const order=[...S.nodes].filter(n=>n.visible).sort((a,b)=>b.deg-a.deg);
    let i=0;
    S.playTimer=setInterval(()=>{
      if (!S.playing || !order.length) return;
      const n=order[i%order.length]; i++;
      select(n); centerOn(n);
    },1400);
  } else {
    clearInterval(S.playTimer);
    log('巡游暂停','info');
  }
}

/* -------------------- 视图切换 -------------------- */
const VIEWS={
  graph:{num:'01 /',title:'设计知识元图谱',en:'KNOWLEDGE UNIT ATLAS · QINGYUAN330/DESIGN',desc:'从 46 篇设计研究文献中蒸馏出的知识元，按证据与关系连成一张可探索的网。',kicker:'EXPLORE CANVAS'},
  units:{num:'02 /',title:'知识元清单',en:'KNOWLEDGE UNITS · 15 TYPES CONTRACT',desc:'按类型浏览全部知识元。左侧筛选类型或主题，画布同步高亮。',kicker:'UNIT BROWSER'},
  structure:{num:'03 /',title:'五层知识结构',en:'KU → TOPIC → THEME → DIMENSION → DOMAIN',desc:'结构从知识元涌现，不预设。切换「主题／领域」层级观察聚合。',kicker:'EMERGENT STRUCTURE'},
  sources:{num:'04 /',title:'文献来源',en:'SOURCE REGISTRY · TRACEABLE EVIDENCE',desc:'每个知识元都附带可回访的文献，证据状态由来源派生而非手填。',kicker:'SOURCE REGISTRY'}
};
function setView(v) {
  S.view=v;
  $$('.nav-tab').forEach(b=>b.classList.toggle('on',b.dataset.view===v));
  const m=VIEWS[v];
  $('#hNum').textContent=m.num; $('#hTitle').textContent=m.title;
  $('#hEn').textContent=m.en; $('#hDesc').textContent=m.desc;
  $('#stageKicker').textContent=`${m.kicker} · ${S.nodes.filter(n=>n.visible).length} NODES`;
  if (v==='structure') { setLayer(1); }
  if (v==='sources') { setDock('sources'); $('#dock').classList.remove('hide'); }
  log(`切换视图：${m.title}`,'info');
}
function setLayer(l) {
  S.layer=l;
  $$('#layerSeg button').forEach(b=>b.classList.toggle('on',+b.dataset.layer===l));
  $('#stageHint').textContent = l===0?'拖动节点 · 滚轮缩放 · 单击查看详情 · 空格键暂停巡游':l===1?'按主题聚合：节点向所属主题的中心收拢':'按领域聚合：孟菲斯与宠物服饰两大问题域';
  log(`层级切换：${['散点','主题','领域'][l]}`,'info');
}
function setDock(d) {
  $$('.dock-tab').forEach(b=>b.classList.toggle('on',b.dataset.dock===d));
  $$('.dock-panel').forEach(p=>p.classList.toggle('on',p.id==='dock-'+d));
}

/* -------------------- 事件绑定 -------------------- */
$$('.nav-tab').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
$$('#domainSeg button').forEach(b=>b.addEventListener('click',()=>{
  S.domain=b.dataset.domain;
  $$('#domainSeg button').forEach(x=>x.classList.toggle('on',x===b));
  applyFilter(); fit(); log(`领域筛选：${b.textContent}`,'info');
}));
$$('#layerSeg button').forEach(b=>b.addEventListener('click',()=>setLayer(+b.dataset.layer)));
$$('.dock-tab').forEach(b=>b.addEventListener('click',()=>setDock(b.dataset.dock)));
$('#dockToggle').addEventListener('click',()=>{
  const d=$('#dock'); d.classList.toggle('hide');
  $('#dockToggle').textContent=d.classList.contains('hide')?'展开 ▴':'收起 ▾';
});
$('#btnHelp').addEventListener('click',()=>$('#overlay').classList.add('on'));
$('#modalClose').addEventListener('click',()=>$('#overlay').classList.remove('on'));
$('#overlay').addEventListener('click',e=>{ if(e.target.id==='overlay') $('#overlay').classList.remove('on'); });
$('#btnPlay').addEventListener('click',togglePlay);
$('#btnFit').addEventListener('click',fit);
$('#btnReset').addEventListener('click',()=>{ S.transform={k:1,x:0,y:0}; $('#zoomInd').textContent='100%'; });
$('#btnZoomIn').addEventListener('click',()=>{S.transform.k=clamp(S.transform.k*1.25,.3,4);$('#zoomInd').textContent=Math.round(S.transform.k*100)+'%';});
$('#btnZoomOut').addEventListener('click',()=>{S.transform.k=clamp(S.transform.k/1.25,.3,4);$('#zoomInd').textContent=Math.round(S.transform.k*100)+'%';});
document.addEventListener('keydown',e=>{
  if ((e.metaKey||e.ctrlKey) && e.key.toLowerCase()==='k') {
    e.preventDefault();
    const q=prompt('输入知识元名称 / 关键词：');
    if (q) { S.search=q.trim(); applyFilter(); fit(); const f=S.nodes.find(n=>n.visible); if(f) select(f); }
    return;
  }
  if (e.key==='Escape') { $('#overlay').classList.remove('on'); select(null); S.search=''; applyFilter(); }
  if (e.key==='f' || e.key==='F') fit();
  if (e.code==='Space' && !['INPUT','TEXTAREA'].includes(document.activeElement.tagName)) { e.preventDefault(); togglePlay(); }
});

/* -------------------- 启动 -------------------- */
function boot() {
  buildNodes(); resize(); renderRail(); renderLegend(); renderSources(); renderStats(); applyFilter();
  $('#helpSrc').textContent=G.meta.source_count;
  $('#helpKu').textContent=G.nodes.length;
  $('#footCount').textContent=`${G.nodes.length} KU · ${G.links.length} EDGES`;
  log(`知识图谱已加载：${G.nodes.length} 个知识元、${G.links.length} 条关系`,'ok');
  log(`来源：Qingyuan330/design · ${G.meta.source_count} 篇文献`,'info');
  log('按《知识蒸馏系统搭建手册》语义契约构建：类型 15 类 / 证据可追溯 / 关系受控','info');
  log('状态派生已完成，未做独立核实（source_backed 单源封顶）','warn');
  setTimeout(fit, 120);
  requestAnimationFrame(loop);
}
boot();
})();
