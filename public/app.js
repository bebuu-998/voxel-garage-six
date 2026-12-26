import {renderer} from './render.js';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)], fmt=n=>n.toLocaleString('en-US');
const paths={
  info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.4"/>',
  download:'<path d="M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4"/>',
  arrow:'<path d="M6 18 18 6M6 6h12v12"/>',
  link:'<path d="m9 15 6-6m-5-2 2-2a5 5 0 1 1 7 7l-2 2M7 10l-2 2a5 5 0 0 0 7 7l2-2"/>',
  unlink:'<path d="m2 2 20 20M10 7l2-2a5 5 0 1 1 7 7l-2 2M7 10l-2 2a5 5 0 0 0 7 7l2-2"/>',
  play:'<path d="m6 4 13 8-13 8Z" fill="currentColor"/>',pause:'<path d="M8 5v14m8-14v14" stroke-width="4"/>',
  cube:'<path d="m12 2 9 5v10l-9 5-9-5V7Zm0 20V12L3 7m9 5 9-5"/>',
  plus:'<path d="M5 12h14M12 5v14"/>',minus:'<path d="M5 12h14"/>',reset:'<path d="M4 4v6h6M4 10a8.5 8.5 0 1 1 1 7"/>',
  drag:'<path d="M4 4h9l-3 3m3-3-3-3M4 4v9l3-3m-3 3-3-3M10 10l4 11 2-5 5-2Z"/>',
  chart:'<path d="M4 4v16h16M9 15v-3m5 3V6m5 9V9"/>',chevron:'<path d="m5 9 7 7 7-7"/>',
  x:'<path d="m5 5 14 14m0-14L5 19"/>',code:'<path d="m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16"/>',
  expand:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5"/>',
  copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>'
};
const ico=key=>'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+paths[key]+'</svg>';
all('[data-icon]').forEach(el=>el.insertAdjacentHTML('afterbegin',ico(el.dataset.icon)));
const modal=$('#popup'),inside=$('#inside');
let dataset,linked=true,spinning=false,cards=[],active=0,focus=null,queued=false,last=0;
const views={hero:[.692,.346],front:[Math.PI/2,.001],side:[0,.001],rear:[-Math.PI/2,.001],top:[0,Math.PI/2-.0001]};
function defaults(){return {yaw:views.hero[0],pitch:views.hero[1],zoom:1,view:'hero'}}
function repaint(){
  if(queued)return;
  queued=true;
  requestAnimationFrame(()=>{
    queued=false;
    for(const card of cards)if(card.draw && (focus===null||focus===card.i))card.draw(card.camera);
    const current=cards[active]?.camera;if(!current)return;
    $('#scale').textContent=Math.round(current.zoom*100)+'%';
    all('[data-angle]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.angle===current.view)));
  })
}
function alter(i,fn){
  active=i;const cam=cards[i].camera;fn(cam);
  if(linked)cards.forEach(c=>Object.assign(c.camera,cam));repaint();
}
const bound=(n,min,max)=>Math.max(min,Math.min(max,n));
function zoom(factor,i=active){alter(i,s=>s.zoom=bound(s.zoom*factor,.6,3.5))}
function step(t){
  if(!spinning)return;
  if(!document.hidden&&!modal.open){
    const dr=Math.min(80,t-last)*.00038;
    cards.forEach(c=>{c.camera.yaw+=dr;c.camera.view='orbit'});repaint();
  }
  last=t;requestAnimationFrame(step);
}
function spin(val){
  if(val===spinning)return;
  spinning=val;
  $('#spin').setAttribute('aria-pressed',String(val));$('#spin').innerHTML=ico(val?'pause':'play')+(val?'Pause spin':'Auto-rotate');
  if(val){
    cards.forEach(c=>{if(c.camera.pitch>1.5)c.camera.pitch=views.hero[1]});
    last=performance.now();requestAnimationFrame(step);
  }
}
function preset(view){
  spin(false);
  const [yaw,pitch]=views[view];
  cards.forEach(c=>{if(focus===null||linked||focus===c.i)Object.assign(c.camera,{yaw,pitch,view})});
  repaint();
}
function expand(i){
  spin(false);
  const enabled=focus===null;
  if(enabled){active=i;focus=i;}else focus=null;
  document.body.classList.toggle('focusMode',enabled);
  for(const c of cards){
    const show=focus===c.i;
    c.el.classList.toggle('active',show);
    c.el.querySelector('.expand').innerHTML=ico(show?'x':'expand');
    c.el.querySelector('.expand').setAttribute('aria-label',show?'Close enlarged model':'Expand '+c.build.name);
    c.el.querySelector('.expand').title=show?'Close (Esc)':'Expand model';
    c.el.querySelector('.actions').inert=enabled;
  }
  if(enabled)cards[i].el.querySelector('.expand').focus({preventScroll:true});
  repaint();
}
function bindControls(c){
  const cv=c.el.querySelector('canvas'), i=c.i;
  let start=null;
  cv.addEventListener('pointerdown',e=>{
    if(e.button!==0)return;
    spin(false);active=i;
    cv.setPointerCapture(e.pointerId);start={x:e.clientX,y:e.clientY,yaw:c.camera.yaw,pitch:c.camera.pitch,id:e.pointerId};
  });
  cv.addEventListener('pointermove',e=>{
    if(start?.id!==e.pointerId)return;
    alter(i,s=>{
      s.yaw=start.yaw+(e.clientX-start.x)*.009;
      s.pitch=bound(start.pitch+(e.clientY-start.y)*.008,-1.54,1.57068);
      s.view='orbit'
    });
  });
  cv.addEventListener('lostpointercapture',()=>start=null);
  cv.addEventListener('wheel',e=>{
    if(e.ctrlKey)return;e.preventDefault();
    zoom(Math.exp(-bound(e.deltaY,-150,150)*.00145),i);
  },{passive:false});
  cv.addEventListener('dblclick',()=>expand(i));
  cv.addEventListener('keydown',e=>{
    if(e.key==='Enter')return expand(i);
    if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;
    e.preventDefault();spin(false);
    alter(i,s=>{s.yaw+=.1*(Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft'));s.pitch=bound(s.pitch+.1*(Number(e.key==='ArrowUp')-Number(e.key==='ArrowDown')),-1.54,1.57068);s.view='orbit'});
  });
  c.el.querySelector('.expand').onclick=()=>expand(i);
  c.el.querySelector('.codeLink').onclick=()=>showCode(c.build);
  new ResizeObserver(repaint).observe(cv);
}
function dialog(title,html,wide=false){
  $('#popupTitle').textContent=title;inside.innerHTML=html;
  modal.classList.toggle('wide',wide);modal.showModal();modal.scrollTop=0;
  document.body.classList.add('locked');
}
function paragraph(txt){const p=document.createElement('p');p.textContent=txt;inside.appendChild(p)}
async function showCode(b){
  const text=await fetch('models/'+b.id+'.txt').then(r=>r.text());
  dialog(b.name+' · car.'+b.ext,'<p>'+fmt(b.code_tokens)+' code tokens · '+b.lines+' code lines · '+b.file_lines+' total lines</p><pre></pre><div class="codeFoot"><span>Model logic by the agent</span><div class="tools"><button id="copy" class="btn">'+ico('copy')+'Copy code</button><a href="models/'+b.id+'.'+b.ext+'" class="dark btn" download="main.'+b.ext+'">'+ico('download')+'Full source</a></div></div>',true);
  $('pre').textContent=text;
  $('#copy').onclick=async()=>{
    try{await navigator.clipboard.writeText(text);$('#copy').textContent='Copied'}
    catch{const sel=getSelection(),range=document.createRange();range.selectNodeContents($('pre'));sel.removeAllRanges();sel.addRange(range);$('#copy').textContent='Selected'}
  }
}
$('#about').onclick=()=>{
  dialog('Test setup','<h3>One independent agent per language</h3><p>All six agents ran GPT-6.3 Astra at the xhigh reasoning setting in fresh contexts. Each received the same design brief and a short guide to its assigned language. Each started from a blank grid in one of two groups of three. They could inspect their own previews and make up to three successful builds, with two additional attempts for errors.</p><h3>What each agent built</h3><p>The agent wrote the shape and color of every voxel on a 112 × 38 × 52 grid. A shared loop visits the cells and writes the output. A common renderer displays the exposed faces with identical lighting, camera and ground shadows. The GLB downloads preserve the original colors.</p><h3>What the numbers mean</h3><p>AI output counts the entire agent session, including reasoning and revisions. Code tokens count the final model logic with o200k_base, including comments. Lines of code skip blanks and full-line comments. The shared loop, I/O and dashboard are excluded from those two code measures.</p><h3>Compilers</h3><p>Rattle 3237c14 community build with proofs off, Rust 1.100.1, Blood 0.0.22, Zig 0.15.2, Clang 21 in C++20 mode and Go 1.27.5. All six run on Linux x86-64. The speed test excludes compilation, preview rendering and model export. This is a single creative task with different designs, so the costs do not establish a general ranking.</p>')
};
$('#brief').onclick=()=>{dialog('Shared design brief','');dataset.brief.split('\n\n').forEach(paragraph)};
$('#close').onclick=()=>modal.close();
modal.onclose=()=>document.body.classList.remove('locked');
modal.onclick=e=>{const r=modal.getBoundingClientRect();if(e.target===modal&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))modal.close()};
$('#toggleDetails').onclick=e=>{
  const closed=$('#dataTable').hidden;
  $('#dataTable').hidden=!closed;e.currentTarget.setAttribute('aria-expanded',String(closed));
  if(closed)$('#dataTable').scrollIntoView({block:'nearest',behavior:'smooth'});
};
$('#sync').onclick=()=>{
  linked=!linked;
  $('#sync').setAttribute('aria-pressed',String(linked));
  $('#sync').innerHTML=ico(linked?'link':'unlink')+(linked?'Cameras linked':'Independent');
  if(linked)alter(active,()=>{});
};
$('#spin').onclick=()=>spin(!spinning);
$('#in').onclick=()=>zoom(1.15);$('#out').onclick=()=>zoom(1/1.15);
$('#reset').onclick=()=>{spin(false);cards.forEach(c=>c.camera=defaults());repaint()};
all('[data-angle]').forEach(el=>el.onclick=()=>preset(el.dataset.angle));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&focus!==null&&!modal.open)expand(focus)});
function model(b,i){
  const el=document.createElement('article');
  el.className='panel';
  const best=key=>Math.min(...dataset.builds.map(v=>v[key]))===b[key];
  const stat=(label,key,shown=fmt(b[key]))=>'<div class="stat'+(best(key)?' best':'')+'"><small>'+label+'</small><b>'+shown+'</b></div>';
  el.innerHTML='<div class="stage"><canvas tabindex="0" aria-label="'+b.name+' 3D car. Drag or use arrows to rotate. Enter to expand."></canvas><div class="panelTop"><div class="panelName"><h2>'+b.name+'</h2><span class="file">.'+b.ext+'</span></div><button class="square expand" aria-label="Expand '+b.name+'" title="Expand model">'+ico('expand')+'</button></div></div><div class="stats">'+stat('Output tokens','output_tokens')+stat('Code lines','lines')+stat('Own car','creative_ms',b.creative_ms.toFixed(2)+' ms')+'</div><div class="actions"><button class="codeLink">'+ico('code')+'View code</button><a class="btn" href="models/'+b.id+'.glb" download="'+b.id+'-coupe.glb">'+ico('download')+'Save GLB</a></div>';
  $('#panels').append(el);
  const row=document.createElement('tr');
  for(const val of [b.name,b.input_tokens,b.cached_input_tokens,b.output_tokens,b.reasoning_output_tokens,b.total_tokens,b.success+'/'+b.checks,b.voxels]){
    const td=document.createElement('td');td.textContent=fmt(val);row.append(td);
  }
  $('#dataRows').append(row);
  const line=document.createElement('tr');
  for(const [key,value] of [['name',b.name],['agent_s',Math.floor(Math.round(b.agent_s)/60)+'m '+String(Math.round(b.agent_s)%60).padStart(2,'0')+'s'],['creative_ms',b.creative_ms.toFixed(3)+' ms'],['control_ms',b.control_ms.toFixed(3)+' ms'],['range',b.control_q1.toFixed(2)+' – '+b.control_q3.toFixed(2)+' ms'],['code_tokens',fmt(b.code_tokens)]]){
    const td=document.createElement('td');td.textContent=value;
    if(best(key))td.className='quick';line.appendChild(td)
  }
  $('#timings').append(line);
  return {el,i,build:b,camera:defaults()};
}
async function start(){
  dataset=await fetch('./data.json',{cache:'no-store'}).then(r=>r.json());
  cards=dataset.builds.map(model);
  $('#proc').textContent=dataset.processor+' · Ubuntu on WSL2';
  await Promise.all(cards.map(async c=>{
    c.draw=await renderer(c.el.querySelector('canvas'),c.build.id);
    bindControls(c);repaint();
  }));
  $('#loader').hidden=true;
  document.body.dataset.ready='yes';repaint();
}
start().catch(err=>{$('#loader').textContent='Model load failed. Refresh the local dashboard.';console.error(err)});



