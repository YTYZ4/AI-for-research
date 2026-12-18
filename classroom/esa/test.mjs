import {strict as assert} from 'node:assert';
import worker from '../dist/esa.js';
const store=new Map();
globalThis.EdgeKV=class {
 constructor({namespace}){assert.equal(namespace,'yagsmm')}
 async get(key,{type}){assert.equal(type,'text');return store.get(key)}
 async put(key,value){store.set(key,value); return true}
};
const env={DEEPSEEK_API_KEY:'unit-test-only'};
const origin='https://class.example';
const run=(path,b,domain=origin)=>worker.fetch(new Request(origin+path,b?{method:'POST',headers:{Origin:domain,'Content-Type':'application/json'},body:JSON.stringify(b)}:{}),{},env);
for(const path of ['/','/app.js','/modeling.svg','/katex.js','/style.css']){
 const reply=await run(path);assert.equal(reply.status,200);assert.ok(!(await reply.text()).includes(env.DEEPSEEK_API_KEY));
}
const start=await (await run('/api/start')).json();
assert.equal(start.problems.length,18);
assert(!JSON.stringify(start).includes(env.DEEPSEEK_API_KEY));
for(const q of start.problems){
 const info=await (await run('/api/grade',{case:q.id})).json();
 assert.equal(info.replay.length,3);
}
for(const p of [start.base,{...start.base,cap:20},...Array.from({length:64},(_,n)=>({hours:20+(29*n)%161,raw:20+(17*n)%141,priceA:5+n,priceB:90-n,cap:n%3?n:null}))]){
 const r=await (await run('/api/solve',p)).json();
 let best=0;
 for(let a=0;a<=(p.cap??90);a++)for(let b=0;b<=80;b++)
 if(2*a+b<=p.hours&&a+2*b<=p.raw)best=Math.max(best,a*p.priceA+b*p.priceB);
 assert.equal(r.profit,best);
 assert.equal(r.A*p.priceA+r.B*p.priceB,best);
}
assert.equal((await run('/api/solve',{...start.base,cap:-1})).status,400);
const chat={mode:'guide',messages:[{role:'user',content:'测试'}]};
assert.equal((await run('/api/chat',chat,'https://invalid.example')).status,403);
assert.equal((await run('/api/chat',{mode:'bad',messages:chat.messages})).status,400);
let calls=0;
globalThis.fetch=async (url,options)=>{
 assert.equal(url,'https://api.deepseek.com/chat/completions');calls++;
 return new Response('data: {"choices":[{"delta":{"content":"测试"}}]}\n\ndata: {"choices":[{"finish_reason":"stop","delta":{}}]}\n\ndata: [DONE]\n');
};
const results=await Promise.all(Array.from({length:124},async(_,i)=>{
 const response=await run('/api/chat',{...chat,mode:['guide','full','lab','review'][i%4],params:start.base,case:'G1'});
 if(response.ok)assert.match(await response.text(),/"done":true/);
 return response.status;
}));
assert.equal(calls,120);assert.equal(results.filter(s=>s===429).length,4);
console.log('Passed: 18 lessons, 54 replies, 66 integer programs, access checks, mock quota and streaming');
const client=crypto.randomUUID();
for(let i=0;i<12;i++){
 const response=await run('/api/chat',{...chat,client});
 assert.match((await response.json()).error,/今日全站/);
}
assert.match((await (await run('/api/chat',{...chat,client})).json()).error,/本分钟/);
