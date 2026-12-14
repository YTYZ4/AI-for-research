// assets and lessons are injected by bundle.mjs. Never bundle secrets.
const MODEL='deepseek-flash', MAX_DAILY=120;
const headers={
  'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
  'X-Robots-Tag':'noindex, nofollow','Referrer-Policy':'no-referrer',
  'Content-Security-Policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
};
const json=(value,status=200)=>Response.json(value,{status,headers});
const fail=(error,status=400)=>json({error},status);
function requireValue(test){if(!test)throw new TypeError('Invalid classroom input')}
function solve(p){
  requireValue(p && Object.keys(p).length===5);
  for(const [k,[lo,hi]] of Object.entries(lessons.limits)){
    const v=p[k];
    if(k==='cap'&&v===null)continue;
    requireValue(Number.isInteger(v)&&lo<=v&&v<=hi);
  }
  const {hours,raw,cap,priceA,priceB}=p;
  let best=null;
  // For each A the maximum feasible B is optimal because priceB > 0.
  for(let A=0; A<=Math.min(cap??Infinity,hours/2,raw); A++){
    const B=Math.min(hours-2*A,Math.floor((raw-A)/2));
    const profit=priceA*A+priceB*B;
    if(!best||profit>best.profit)best={A,B,profit,hours:2*A+B,raw:A+2*B,verified:true};
  }
  return best;
}

function prepare(body){
  const {mode,messages,params}=body;
  requireValue(Array.isArray(messages)&&messages.length>=1&&messages.length<=25&&messages.length%2);
  const clean=messages.map((m,i)=>{
    const role=i%2?'assistant':'user';
    requireValue(m?.role===role && typeof m.content==='string' && m.content.trim() &&
      m.content.length<=(i%2?14000:6000));
    return {role,content:m.content};
  });
  requireValue(clean.reduce((s,m)=>s+m.content.length,0)<=18000);
  let task;
  if(mode==='guide')task='引导学生从变量、目标、约束走向求解和核验。每轮推进一步，只问一个具体问题，学生要求完整解答时可以直接作答。';
  else if(mode==='full')task='给出完整建模解答，陈述假设、变量、目标、约束、求解及核验。后续直接回答具体问题。';
  else if(mode==='review'){
    const q=lessons.problems.find(v=>v.id===body.case);
    requireValue(q);
    const {reference,status,verdict}=lessons.solutions[q.id];
    task='对照下列题目和参考解法，点评学生判断的依据和改进空间，不要为了找错而改坏正确答案。'+JSON.stringify({q,reference,status,verdict});
  }else if(mode==='lab'){
    const result=solve(params);
    task='解释生产实验，A、B为非负整数，目标为最大化 priceA×A+priceB×B。2A+B≤hours，A+2B≤raw，cap非空时A≤cap。结果由整数枚举算出，其中hours和raw是实际用量。比较原题并解释哪些资源用尽。'+JSON.stringify({params,result,original:lessons.base,baseline:solve(lessons.base)});
  }else throw new TypeError();
  return [{role:'system',content:lessons.system+task},...clean];
}

async function reserve(db){
  // One atomic statement for the site, including concurrent classroom requests.
  const day=new Date(Date.now()+8*3600*1000).toISOString().slice(0,10);
  const row=await db.prepare('INSERT INTO daily_requests(day,calls) VALUES (?,1) ON CONFLICT(day) DO UPDATE SET calls=calls+1 WHERE calls<? RETURNING calls').bind(day,MAX_DAILY).first();
  return !!row;
}

function streaming(response){
  const encoder=new TextEncoder(),decoder=new TextDecoder(),reader=response.body.getReader();
  let pending='',hasText=false;
  function packet(value){return encoder.encode(JSON.stringify(value)+'\n')}
  const stream=new ReadableStream({
    async pull(controller){
      try{
        while(true){
          const {value,done}=await reader.read();
          if(done)throw Error();
          pending+=decoder.decode(value,{stream:true});
          const lines=pending.split('\n');pending=lines.pop();
          let content='',finish='';
          for(const line of lines){
            if(!line.startsWith('data:'))continue;
            const raw=line.slice(5).trim();
            if(!raw||raw==='[DONE]')continue;
            const c=JSON.parse(raw).choices?.[0];
            if(c?.delta?.content)content+=c.delta.content;
            if(c?.finish_reason)finish=c.finish_reason;
          }
          if(content){hasText=true;controller.enqueue(packet({text:content}))}
          if(finish){
            if(finish!=='stop'||!hasText)throw Error();
            controller.enqueue(packet({done:true}));controller.close();
            reader.cancel().catch(()=>{});return;
          }
          if(content)return;
        }
      }catch{
        controller.enqueue(packet({error:'回复未完成，请缩短问题后再试。'}));controller.close();
        reader.cancel().catch(()=>{});
      }
    },
    cancel(){return reader.cancel()}
  });
  return new Response(stream,{headers:{...headers,'Content-Type':'application/x-ndjson; charset=utf-8'}});
}
async function chat(env,messages){
  if(!env.DEEPSEEK_API_KEY)return fail('助教尚未连接，其他练习仍可使用。',503);
  try{
    if(!await reserve(env.DB))return fail('今日全站 AI 额度已用完，北京时间零点恢复。可继续查看参考解法或做参数实验。',429);
  }catch{return fail('课堂请求计数暂时不可用，请稍后再试。',503)}
  let phase='request';
  try{
    const result=await fetch('https://api.deepseek.com/chat/completions',{
      method:'POST',redirect:'manual',headers:{'Content-Type':'application/json',Authorization:'Bearer '+env.DEEPSEEK_API_KEY},
      body:JSON.stringify({model:MODEL,messages,stream:true,thinking:{type:'disabled'},max_tokens:2200,temperature:0.3})
    });
    if(!result.ok||!result.body)return fail('助教暂时无法回复，请稍后再试（'+result.status+'）。',502);
    phase='stream';
    return streaming(result);
  }catch(error){
    const hint=String(error?.message||'').replaceAll(env.DEEPSEEK_API_KEY,'[redacted]').slice(0,180);
    console.error('DeepSeek',phase,error.name,hint);
    return fail('无法连接 DeepSeek，请稍后再试。',502);
  }
}

export default {
  async fetch(request,env){
    const url=new URL(request.url), path=url.pathname;
    if(request.method==='GET'||request.method==='HEAD'){
      if(path==='/api/start')return json({model:env.DEEPSEEK_API_KEY?MODEL:null,problems:lessons.problems,base:lessons.base,limits:lessons.limits});
      if(!Object.hasOwn(assets,path))return fail('页面不存在。',404);
      const [mime,binary,raw]=assets[path];
      const data=binary?Uint8Array.from(atob(raw),ch=>ch.charCodeAt(0)):raw;
      return new Response(request.method==='HEAD'?null:data,{headers:{...headers,'Content-Type':binary?mime:mime+'; charset=utf-8'}});
    }
    if(request.method!=='POST'||!['/api/solve','/api/grade','/api/chat'].includes(path))return fail('请求无效。',405);
    if(request.headers.get('Origin')!==url.origin||request.headers.get('Content-Type')?.split(';')[0]!=='application/json')return fail('请从课堂网页内提交。',403);
    try{
      const max=path==='/api/chat'?100000:1024;
      if(Number(request.headers.get('Content-Length'))>max)return fail('内容过长。',413);
      const reader=request.body.getReader(),decoder=new TextDecoder();
      let size=0,raw='';
      for(;;){
        const {value,done}=await reader.read();if(done)break;
        if((size+=value.byteLength)>max){await reader.cancel();return fail('内容过长。',413)}
        raw+=decoder.decode(value,{stream:true});
      }
      const body=JSON.parse(raw+decoder.decode());
      if(path==='/api/solve')return json(solve(body));
      if(path==='/api/grade'){
        requireValue(typeof body.case==='string'&&Object.hasOwn(lessons.solutions,body.case));
        return json(lessons.solutions[body.case]);
      }
      return chat(env,prepare(body));
    }catch{return fail('输入无效或对话过长，请缩短题目再试。')}
  }
};
