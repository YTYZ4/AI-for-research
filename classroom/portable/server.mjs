// Node 24+, no npm dependencies. The web assets, lessons and solver live in classroom.mjs.
import {createServer} from 'node:http';
import {Readable} from 'node:stream';
import {pipeline} from 'node:stream/promises';
import {DatabaseSync} from 'node:sqlite';
import {mkdirSync} from 'node:fs';
import {join} from 'node:path';
import classroom from './classroom.mjs';

const port=Number(process.env.PORT||7860);
const host=process.env.HOST_BIND||'127.0.0.1';
const dir=process.env.DATA_DIR||'./data';
mkdirSync(dir,{recursive:true,mode:0o700});
const db=new DatabaseSync(join(dir,'quota.sqlite'));
db.exec('CREATE TABLE IF NOT EXISTS daily_requests(day TEXT PRIMARY KEY NOT NULL, calls INTEGER NOT NULL CHECK(calls>=0))');
const env={
  DEEPSEEK_API_KEY:process.env.DEEPSEEK_API_KEY?.trim(),
  DB:{prepare:sql=>({bind:(...args)=>({first:()=>db.prepare(sql).get(...args)})})}
};
const publicOrigin=process.env.PUBLIC_ORIGIN?new URL(process.env.PUBLIC_ORIGIN).origin:null;
const server=createServer(async (req,res)=>{
  try{
    const hostname=req.headers.host;
    if(!hostname || !/^[a-z0-9.-]+(:[0-9]+)?$/i.test(hostname) || !/^\/(?!\/)/.test(req.url))throw Error();
    const declared=req.headers.origin;
    const local=host==='127.0.0.1'&&hostname==='127.0.0.1:'+port;
    const origin=publicOrigin || (local?'http://':'https://')+hostname;
    if(req.method==='POST' && declared!==origin){
      res.writeHead(403,{'Content-Type':'application/json; charset=utf-8'});res.end(JSON.stringify({error:'请从课堂页面提交。'}));return;
    }
    if(!['GET','HEAD','POST'].includes(req.method)){res.writeHead(405);res.end();return}
    const request=new Request(origin+req.url,{method:req.method,headers:{'Content-Type':req.headers['content-type']||'',Origin:declared||'','Content-Length':req.headers['content-length']||'0'},
      ...(req.method==='POST'?{body:Readable.toWeb(req),duplex:'half'}:{})});
    const reply=await classroom.fetch(request,env);
    const headers=new Headers(reply.headers);
    // Studio renders the web app in an iframe on the ModelScope site.
    headers.set('Content-Security-Policy',headers.get('Content-Security-Policy').replace("frame-ancestors 'none'","frame-ancestors 'self' https://modelscope.cn https://*.modelscope.cn"));
    headers.set('X-Accel-Buffering','no');
    res.writeHead(reply.status,Object.fromEntries(headers));
    if(req.method==='HEAD'||!reply.body){res.end();return}
    await pipeline(Readable.fromWeb(reply.body),res);
  }catch{
    if(!res.headersSent)res.writeHead(400,{'Content-Type':'application/json; charset=utf-8'});
    res.end(JSON.stringify({error:'请检查输入或稍后重试。'}));
  }
});
server.requestTimeout=90000;
server.listen(port,host,()=>console.log('课堂服务已启动，端口',port,env.DEEPSEEK_API_KEY?'已配置助教':'未配置助教'));
