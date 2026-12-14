import {marked} from '/marked.js';
import purify from '/purify.js';
import katex from '/katex.js';
import {plot, surface, thumbnail} from '/plots.js';

const $=id=>document.getElementById(id);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const icons={
  plus:'M5 12h14M12 5v14', x:'M6 6l12 12M6 18L18 6',
  chat:'M20 14a4 4 0 0 1-4 4H9l-6 4V6a3 3 0 0 1 3-3h11a3 3 0 0 1 3 3zM8 9h8M8 13h5',
  book:'M5 3h14v18H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M3 19a2 2 0 0 1 2-2h14M8 10l2 2 5-5',
  sliders:'M3 7h4m4 0h10M3 17h10m4 0h4M7 4h4v6H7zM13 14h4v6h-4z',
  help:'M22 12A10 10 0 1 1 2 12a10 10 0 1 1 20 0M9 9a3 3 0 1 1 5 2c-1 1-2 1-2 3M12 17h.01',
  download:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',menu:'M3 6h18M3 12h18M3 18h18',
  send:'M21 3L9 15M21 3l-6 18-5-7-7-5z',stop:'M6 6h12v12H6z',
  spark:'M10 3Q10 11 2 12Q10 13 10 21Q11 13 19 12Q11 11 10 3ZM19 2v6m-3-3h6',
  check:'M4 12l5 5L20 6',copy:'M8 8h12v13H8zM4 16V3h12',
};
function icon(name){return '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[name]+'"/></svg>'}
document.querySelectorAll('[data-icon]').forEach(n=>n.outerHTML=icon(n.dataset.icon));

function format(text){
  const formulas=[];
  const md=text.replace(/\$\$([\s\S]*?)\$\$|\\\[([\s\S]*?)\\\]|\\\((.+?)\\\)|\$([^$\n]+?)\$/g,
    (_,a,b,c,d)=>{ formulas.push([a??b??c??d,a!=null||b!=null]);return 'MATHPLACE'+(formulas.length-1)+'END' });
  const div=document.createElement('div');
  div.innerHTML=purify.sanitize(marked.parse(md,{breaks:true}),{ALLOWED_TAGS:['p','strong','em','h1','h2','h3','h4','ul','li','ol','pre','code','blockquote','table','thead','tbody','td','th','tr','hr','br','sup','sub','del'],ALLOWED_ATTR:[]});
  const walker=document.createTreeWalker(div,NodeFilter.SHOW_TEXT);
  const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
  for(const node of nodes){
    const parts=node.data.split(/MATHPLACE(\d+)END/g);
    if(parts.length<2)continue;
    node.replaceWith(...parts.map((s,n)=>{
      if(n%2===0||!formulas[s])return s;
      const span=document.createElement('span'),[tex,displayMode]=formulas[s];
      try{katex.render(tex,span,{displayMode,throwOnError:false,trust:false,maxSize:10,maxExpand:600})}
      catch{span.textContent=tex}
      return span;
    }));
  }
  return div.innerHTML;
}
const examples=[
  ['生产计划','整数规划','一家工厂生产 A、B 两种产品，产量均为非负整数。每件 A 的利润为 40 元，耗费 2 小时和 1 千克原料；每件 B 的利润为 30 元，耗费 1 小时和 2 千克原料。总工时不超过 100 小时，原料不超过 80 千克。如何安排产量使利润最大？'],
  ['校园导航','最短路径','校园道路均为双向，距离单位为米。宿舍到食堂 300，宿舍到图书馆 700，食堂到图书馆 200，食堂到教学楼 600，图书馆到教学楼 250。如何求宿舍到教学楼的最短路径？'],
  ['咖啡冷却','微分方程','一杯 90°C 的咖啡置于 22°C 室内，冷却系数为每分钟 0.08。用牛顿冷却定律建立模型，预测 15 分钟后的温度，并解释假设。'],
];
const names={chat:'对话建模',review:'找错练习',lab:'参数实验'};
const statuses=['条件充分','缺少必要条件','原题记录冲突'],verdicts=['需要修改','可以保留'];
const fresh=()=>({messages:[],input:'',mode:'guide'});
let data,state,active=null,timer,solveId=0,deleteIndex,debounce;
function save(){
  try{sessionStorage.setItem('math.classroom.v1',JSON.stringify(state))}
  catch{notice('浏览器无法保存会话，请及时导出。')}
}
function notice(t){
  clearTimeout(timer);$('toast').textContent=t;$('toast').hidden=false;
  timer=setTimeout(()=>$('toast').hidden=true,3300);
}
async function api(path,body){
  const resp=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
  const obj=await resp.json();
  if(!resp.ok)throw Error(obj.error||'请求失败，请重试。');
  return obj;
}
function current(){
  if(state.page==='chat')return state.index<0?state.blank:state.chats[state.index];
  if(state.page==='lab')return state.lab;
  return state.reviews[state.key]??={...fresh(),reason:'',status:'',verdict:''};
}
function sidebar(){
  $('title').textContent=names[state.page];
  document.querySelectorAll('[data-page]').forEach(b=>b.classList.toggle('selected',b.dataset.page===state.page));
  $('history').innerHTML=state.chats.map((chat,n)=>'<div class="historyItem '+(state.page==='chat'&&state.index===n?'selected':'')+'"><button data-history="'+n+'">'+esc(chat.messages[0]?.content||chat.input||'新对话')+'</button><button class="icon" data-delete="'+n+'" aria-label="删除这条对话">'+icon('x')+'</button></div>').join('')||'<small>尚无对话记录</small>';
}
function navigate(page){
  state.page=page;document.body.classList.remove('open');render();window.scrollTo(0,0);
  if(page==='chat'&&current().messages.length)bottom();
}
function render(){
  const c=current();
  sidebar();
  $('work').innerHTML=state.page==='chat'?chatPage(c):state.page==='lab'?labPage(c):reviewPage(c);
  if(state.page==='lab')solveLab();
  if($('input'))resize();
  save();
}
function bottom(){requestAnimationFrame(()=>window.scrollTo(0,document.body.scrollHeight))}
function resize(){
  const f=$('input');f.style.height='auto';f.style.height=Math.min(195,f.scrollHeight)+'px';
}
function messages(c){
  return '<div id="messages">'+c.messages.map((m,n)=>m.role==='user'?
    '<div class="userText">'+esc(m.content)+'</div>':
    '<div class="assistant"><div class="by">'+icon('spark')+'DeepSeek 助教<button class="icon" aria-label="复制回复" data-copy="'+n+'">'+icon('copy')+'</button></div><div class="answer">'+format(m.content)+'</div></div>').join('')+
    (active?.c===c?'<div class="assistant"><div class="by">'+icon('spark')+'DeepSeek 正在回答…</div><div class="answer" id="stream">'+format(active.text)+'</div></div>':'')+
    (c.error?'<div class="error">'+esc(c.error)+' <button id="retry">重新发送</button></div>':'')+'</div>';
}
function composer(c,placeholder){
  const sending=active?.c===c;
  return '<div class="dock"><div class="composer"><textarea id="input" aria-label="输入问题" rows="2" maxlength="6000" placeholder="'+placeholder+'">'+esc(c.input)+'</textarea><div class="row">'+
  (state.page==='chat'?'<div class="toggle"><button data-mode="guide" class="'+(c.mode==='guide'?'chosen':'')+'">分步引导</button><button data-mode="full" class="'+(c.mode==='full'?'chosen':'')+'">完整解答</button></div>':'<span class="sub">结合当前'+(state.page==='review'?'练习':'参数')+'回答</span>')+
  '<button class="primary send" id="send" aria-label="'+(sending?'停止生成':'发送消息')+'">'+icon(sending?'stop':'send')+(sending?'停止':'发送')+'</button></div></div>'+
  '<div class="meta">消息将发给 DeepSeek，请勿输入隐私信息 · AI 回复需核验</div></div>';
}
function chatPage(c){
  if(c.messages.length||c.error)return '<div class="chatColumn">'+messages(c)+composer(c,'补充条件，或继续追问…')+'</div>';
  return '<div class="landing">'+surface()+'<h1>今天想解决什么建模问题？</h1><p class="muted">从一道题开始，和助教一起定义变量、建立模型、检验结果。</p>'+
    composer(c,'输入题目或粘贴你的建模思路…')+
    '<div class="examples">'+examples.map(([name,topic],n)=>'<button data-example="'+n+'">'+thumbnail(n)+'<div><b>'+name+'</b><span>'+topic+'</span></div></button>').join('')+'</div></div>';
}
async function send(text){
  if(active)return notice('请等待上一条回复，或回到原对话停止生成。');
  const c=current(),page=state.page;
  text=text.trim();if(!text)return $('input')?.focus();
  if(text.length>6000)return notice('单条消息请控制在 6000 字以内。');
  if(page==='lab'&&!c.result)return notice('请等待求解完成。');
  if(page==='lab'){
    if(text===c.retry)text=text.slice(text.indexOf('\n')+1);
    text=labText(c)+'\n'+text;
    if(text.length>6000)return notice('请缩短实验问题，为参数留出空间。');
  }
  if(page==='chat'&&state.index===-1){
    state.chats.unshift(c);state.index=0;state.blank=fresh();
  }
  c.messages.push({role:'user',content:text});c.input='';delete c.error;
  // Preserve the original problem and most recent complete pairs.
  let history=c.messages.slice();
  while(history.length>25||history.reduce((n,m)=>n+m.content.length,0)>18000){
    if(history.length<=3){history=history.slice(-1);break}
    history.splice(2,2);
  }
  const body={mode:page==='chat'?c.mode:page,messages:history,case:state.key,params:state.lab.params};
  const run=active={c,controller:new AbortController(),text:''};
  render();bottom();
  let complete=false;
  try{
    const response=await fetch('/api/chat',{method:'POST',body:JSON.stringify(body),
      headers:{'Content-Type':'application/json'},signal:run.controller.signal});
    if(!response.ok)throw Error((await response.json()).error||'请求未成功。');
    const reader=response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer='',last=0;
    while(true){
      const {done,value}=await reader.read();if(done)break;
      const rows=(buffer+value).split('\n');buffer=rows.pop();
      for(const line of rows){
        if(!line)continue;
        const event=JSON.parse(line);
        if(event.error)throw Error(event.error);
        if(event.done)complete=true;
        if(event.text)run.text+=event.text;
      }
      if(current()===c&&$('stream')&&Date.now()-last>90){
        const stick=window.innerHeight+window.scrollY>document.body.scrollHeight-135;
        $('stream').innerHTML=format(run.text);last=Date.now();if(stick)bottom();
      }
    }
    if(!complete||!run.text)throw Error('连接中断，请重试。');
    c.messages.push({role:'assistant',content:run.text});
  }catch(e){
    c.messages.pop();
    c.error=e.name==='AbortError'?'已停止生成。':e.message==='Failed to fetch'?'网络连接失败，请检查网络后重试。':e.message;
    c.retry=text;
    if(!c.input && page!=='lab')c.input=text;
  }finally{
    active=null;
    if(current()===c){
      const stick=window.innerHeight+window.scrollY>document.body.scrollHeight-150;
      const focused=document.activeElement===$('input');
      render();if(stick)bottom();if(focused)$('input')?.focus({preventScroll:true});
    }else{sidebar();save()}
  }
}

function choices(key,items,c){
  return '<div class="choices">'+items.map(v=>'<button data-choice="'+key+'" class="'+(v===c[key]?'picked':'')+'" '+(c.grade?'disabled':'')+'>'+v+'</button>').join('')+'</div>';
}
function reviewPage(c){
  const q=data.problems.find(v=>v.id===state.key),g=c.grade;
  let count=Object.values(state.reviews).filter(s=>s.grade).length;
  let content='<div class="sectionHead"><div><h1>审阅建模草稿</h1><span class="sub">六类题型 · 已提交 '+count+' / '+data.problems.length+'</span></div><select aria-label="切换练习" id="case">'+data.problems.map(v=>'<option value="'+v.id+'" '+(state.key===v.id?'selected':'')+'>'+(state.reviews[v.id]?.grade?'✓ ':'')+v.id+' · '+v.family+' / '+v.title+'</option>').join('')+'</select></div>';
  content+='<div class="grid"><section class="card"><div class="eyebrow">原题 · '+q.family+'</div><h2>'+q.title+'</h2><p class="pre">'+esc(q.problem)+'</p><div class="draft"><b>待审草稿 · 人工编写</b><p>'+esc(q.draft)+'</p></div></section>';
  content+='<section class="card"><b>原题的条件是否充分？</b>'+choices('status',statuses,c)+'<b>你会怎样处理这份草稿？</b>'+choices('verdict',verdicts,c)+
    '<label for="reason"><b>判断依据</b></label><textarea maxlength="3000" rows="4" id="reason" placeholder="引用原题条件，写下你的推理或修正方案…" '+(g?'readonly':'')+'>'+esc(c.reason)+'</textarea>';
  if(!g)content+='<button class="primary" id="submit">提交并请 AI 点评</button><button id="checkOnly">只核对答案，不发给 AI</button>';
  else content+='<p class="feedback">两项判断答对 '+(Number(g.status===c.status)+Number(g.verdict===c.verdict))+' / 2　·　文字依据待教师评阅</p><button id="next">下一题</button>';
  content+='</section></div>';
  if(g)content+='<section class="card" id="feedback"><div class="eyebrow">参考解法 · '+g.status+'，草稿'+g.verdict+'</div><p>'+esc(g.reference)+'</p>'+
    (g.replay.length?'<details><summary>对照三组 DeepSeek 实验回复</summary><p class="sub">以下为已归档的原始解法或追问。条件表含题面数据及预标作答状态，模型回复可能有误。</p>'+g.replay.map(r=>'<h3>'+r.label+' · '+r.number+'</h3><p class="pre">'+esc(r.text)+'</p>').join('')+'</details>':'')+'</section>'+
    '<div class="follow">'+messages(c)+composer(c,'继续讨论这道题…')+'</div>';
  return '<div class="module">'+content+'</div>';
}
async function submit(withAI){
  const c=current(),key=state.key;
  if(active)return notice('请等待当前回复结束。');
  if(!c.status||!c.verdict||!c.reason.trim())return notice('请完成两项判断并写出依据。');
  $('submit').disabled=true;$('checkOnly').disabled=true;
  try{
    c.grade=await api('grade',{case:key});
    if(current()!==c){save();return}
    render();
    if(!withAI){$('feedback').scrollIntoView({block:'nearest'});return}
    await send('我的判断是'+c.status+'，草稿'+c.verdict+'。我的依据是'+c.reason+'。请点评。');
  }catch{notice('未能获取参考解法，请检查网络并重试。');render()}
}
const sliders={hours:['工时上限','小时'],raw:['原料上限','千克'],priceA:['A 单件利润','元'],priceB:['B 单件利润','元'],cap:['A 产量上限','件']};
function labPage(c){
  const p=c.params;
  return '<div class="module"><div class="sectionHead"><div><h1>工厂生产计划</h1><span class="sub">调整资源和定价，观察最优整数方案。</span></div><div class="row"><button id="preset">A 最多 20 件</button><button id="reset">恢复原题</button></div></div>'+
    '<div class="grid lab"><section class="card"><div class="eyebrow">实验参数</div>'+
    Object.entries(sliders).map(([key,[label,unit]])=>{
      const [lo,hi]=data.limits[key];
      return '<div class="slider"><div class="row">'+(key==='cap'?'<input aria-label="启用 A 产量上限" id="enable" type="checkbox" '+(p.cap!==null?'checked':'')+'>':'')+'<label for="'+key+'">'+label+'</label><output id="out'+key+'">'+(p[key]===null?'不限':p[key]+' '+unit)+'</output></div><input type="range" id="'+key+'" min="'+lo+'" max="'+hi+'" value="'+(p[key]??20)+'" '+(p[key]===null?'disabled':'')+'></div>';
    }).join('')+'<div class="formula" id="formula"></div></section><section class="card"><div id="result"></div></section></div>'+
    '<div class="follow"><div class="row"><h2>实验讨论</h2><button id="explain">'+icon('spark')+'解释当前结果</button></div>'+messages(c)+composer(c,'例如，为什么工时有剩余，利润却不能提高？')+'</div></div>';
}
async function solveLab(wait=0){
  const id=++solveId,p=state.lab.params;
  clearTimeout(debounce);
  state.lab.result=null;
  $('formula').innerHTML='最大化　'+p.priceA+'A + '+p.priceB+'B<br>2A + B ≤ '+p.hours+'　　A + 2B ≤ '+p.raw+'<br>A、B 为非负整数'+(p.cap===null?'':'，A ≤ '+p.cap);
  $('result').classList.add('pending');
  debounce=setTimeout(async()=>{
    try{
      const r=await api('solve',p);
      if(id!==solveId||state.page!=='lab')return;
      state.lab.result=r;save();
      const d=r.profit-2200;
      $('result').innerHTML='<div class="row"><b>最优生产方案</b><span class="verified">'+icon('check')+'整数枚举已核验</span></div>'+
        '<div class="metrics"><div><small>最优利润（元）</small><strong>'+r.profit+'</strong></div><div><small>A 产量（件）</small><strong>'+r.A+'</strong></div><div><small>B 产量（件）</small><strong>'+r.B+'</strong></div></div>'+
        '<div class="feedback">与原题相比，利润'+(d===0?'不变':(d>0?'增加':'减少')+Math.abs(d)+' 元')+'。剩余工时 '+(p.hours-r.hours)+' 小时，原料 '+(p.raw-r.raw)+' 千克。</div>'+
        plot(p,r)+'<div class="legend"><span>可行域</span><span>工时</span><span>原料</span>'+(p.cap===null?'':'<span>A 上限</span>')+'</div><div class="sub">阴影表示连续可行域，标出的点是一组最优整数解。</div>';
    }catch{if($('result')&&id===solveId)$('result').textContent='计算失败，请检查网络并重试。'}
    finally{if($('result')&&id===solveId)$('result').classList.remove('pending')}
  },wait);
}
function labText(c){
  const p=c.params,r=c.result;
  return '工时上限 '+p.hours+' 小时，原料上限 '+p.raw+' 千克，A、B 单件利润分别为 '+p.priceA+'、'+p.priceB+' 元，A 产量'+(p.cap===null?'不限':'上限 '+p.cap+' 件')+'。'+
    (r?'整数最优解 A = '+r.A+'，B = '+r.B+'，利润 '+r.profit+' 元。实际使用工时 '+r.hours+' 小时、原料 '+r.raw+' 千克。':'');
}
function sendCurrent(text){
  const c=current();
  if(active?.c===c){active.controller.abort();return}

  send(text);
}
function exportWork(){
  let lines=['数学建模课堂 · '+names[state.page],new Date().toLocaleString('zh-CN')];
  function transcript(c){
    for(const m of c.messages)lines.push((m.role==='user'?'我':'DeepSeek 助教')+'\n'+m.content);
  }
  const c=current();
  if(state.page==='review'){
    let n=0;
    for(const q of data.problems){
      const v=state.reviews[q.id]; if(!v?.grade)continue;
      n++;lines.push(q.id+' '+q.title,q.problem,'人工草稿　'+q.draft,'我的判断　'+v.status+'，'+v.verdict,v.reason,
        '参考　'+v.grade.status+'，'+v.grade.verdict+'。'+v.grade.reference,'教师评分　条件 __/1　草稿 __/1　依据 __/1');
      transcript(v);
    }
    if(!n)return notice('提交练习后即可导出。');
  }else{
    if(state.page==='lab'){
      if(!c.result)return notice('请等待求解完成。');
      lines.push('2A+B ≤ 工时上限，A+2B ≤ 原料上限，A、B 为非负整数，目标为总利润最大。',labText(c),'原题 A = 40，B = 20，利润 2200 元。');
    }else if(!c.messages.length)return notice('有对话记录后即可导出。');
    transcript(c);
  }
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob(['\uFEFF'+lines.join('\n\n')],{type:'text/plain;charset=utf-8'}));
  link.download='学习单-'+names[state.page]+'.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1200);
}


document.addEventListener('click',async e=>{
  const b=e.target.closest('button');if(!b||!state)return;
  const d=b.dataset,c=current();
  if(d.page)navigate(d.page);
  if(d.history!=null){state.index=+d.history;navigate('chat')}
  if(d.delete!=null){
    deleteIndex=+d.delete;
    if(state.chats[deleteIndex]===active?.c)return notice('请先停止生成。');
    $('confirm').showModal();
  }
  if(d.mode){c.mode=d.mode;document.querySelectorAll('[data-mode]').forEach(v=>v.classList.toggle('chosen',v===b));save()}
  if(d.example!=null){c.input=$('input').value=examples[d.example][2];resize();$('input').focus();save()}
  if(d.choice){c[d.choice]=b.textContent;render()}
  if(d.copy!=null){
    try{await navigator.clipboard.writeText(c.messages[d.copy].content);notice('回复已复制。')}catch{notice('请选中需要的内容进行复制。')}
  }
  if(b.classList.contains('close'))b.closest('dialog').close();
  switch(b.id){
    case 'new':state.index=-1;state.blank=fresh();navigate('chat');$('input').focus();break;
    case 'menu':case 'shade':document.body.classList.toggle('open');break;
    case 'help':$('guide').showModal();break;
    case 'send':sendCurrent($('input').value);break;
    case 'retry':send(c.input.trim()||c.retry);break;
    case 'export':exportWork();break;
    case 'remove':
      state.chats.splice(deleteIndex,1);
      if(state.index===deleteIndex)state.index=-1;
      else if(state.index>deleteIndex)state.index--;
      $('confirm').close();render();break;
    case 'submit':submit(true);break;
    case 'checkOnly':submit(false);break;
    case 'next':{
      const pos=data.problems.findIndex(q=>q.id===state.key);
      state.key=data.problems[(pos+1)%data.problems.length].id;navigate('review');break;
    }
    case 'preset':case 'reset':
      c.params={...data.base,cap:b.id==='preset'?20:null};render();break;
    case 'explain':sendCurrent('请解释当前最优解，对比原题说明利润和资源利用的变化。');break;
  }
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape')document.body.classList.remove('open');
  if(e.target.id==='input'&&e.key==='Enter'&&!e.isComposing&&!e.shiftKey){
    e.preventDefault();if(!active)sendCurrent(e.target.value);
  }
});
document.addEventListener('input',e=>{
  const el=e.target,id=el.id,c=current();
  if(id==='input'){c.input=el.value;resize()}
  if(id==='reason')c.reason=el.value;
  if(id==='case'){state.key=el.value;navigate('review')}
  if(id==='enable'){c.params.cap=el.checked?+$('cap').value:null;render()}
  if(el.type==='range'){
    c.params[id]=+el.value;$('out'+id).textContent=el.value+' '+sliders[id][1];solveLab(90);
  }
  save();
});
try{
  data=await api('start');
  $('model').textContent=data.model?'DeepSeek · '+data.model:'DeepSeek 尚未配置';
  try{state=JSON.parse(sessionStorage.getItem('math.classroom.v1'))}catch{}
  state??={page:'chat',chats:[],index:-1,blank:fresh(),reviews:{},key:'G1',lab:{...fresh(),params:{...data.base}}};
  for(const c of [...state.chats,...Object.values(state.reviews),state.lab]){
    if(c.messages.at(-1)?.role==='user'){
      c.retry=c.messages.pop().content;c.error='上次生成被中断。';
    }
  }
  render();
}catch(e){$('work').textContent='无法加载课堂，请检查网络并刷新页面。';console.error(e)}
