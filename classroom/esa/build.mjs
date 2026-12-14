// Build a single-file Aliyun ESA edge function from the classroom source.
// Keep the existing deployment and credentials completely separate.
import {readFileSync,writeFileSync} from 'node:fs';
import {bundle,dist} from '../web/bundle.mjs';
const read=path=>readFileSync(new URL(path,import.meta.url),'utf8');
const entry=read('../web/entry.mjs');
const code=entry.replace(/async function reserve\(db\)[\s\S]*?(?=function streaming)/,read('quota.js')+'\n')
  .replace('reserve(env.DB)','reserve()')
  .replace('async fetch(request,env){','async fetch(request,context,env={}){')
  .replace('Response.json(value,{status,headers})',`new Response(JSON.stringify(value),{status,headers:{...headers,'Content-Type':'application/json; charset=utf-8'}})`);
const output=bundle(code);
if(/sk-[a-zA-Z0-9]{24,}|chatgpt\.site|env\.DB|\.prepare\(/.test(output)||Buffer.byteLength(output)>4000000)throw Error('Unexpected bundle');
writeFileSync(new URL('esa.js',dist),output);
console.log(Buffer.byteLength(output),'bytes');
