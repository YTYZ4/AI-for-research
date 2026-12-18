import {readFileSync as read, writeFileSync as write} from 'node:fs';
import {dist} from '../web/bundle.mjs';
const get=f=>read(new URL('../'+f,import.meta.url),'utf8');
const bank=JSON.parse(get('web/lessons.json'));
delete bank.system;
const worker=get('web/entry.mjs');
const solver=worker.slice(worker.indexOf('function requireValue'),worker.indexOf('function prepare'));
let html=get('static/index.html')
 .replace(/<link .*?>/g,'').replace(/<script type="module".*?<\/script>/,'')
 .replace('<title>数学建模课堂</title>','<title>数学建模课堂 · 离线练习</title><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; connect-src \'none\'">')
 .replace('/modeling.svg','data:image/svg+xml;base64,'+Buffer.from(get('static/modeling.svg')).toString('base64'))
 .replace(/<h3>对话建模[\s\S]*?<h3>找错练习/,'<h3>离线练习</h3><p>本文件可以直接在浏览器中打开。18 道找错题、54 份归档答复和排产实验均可断网使用。离线版不提供实时 AI 对话。</p><h3>找错练习')
 .replace(/<h3>数据与费用[\s\S]*?<\/p>/,'<h3>学习记录</h3><p>学习记录保存在浏览器会话中。离线版不会访问网络，请在关闭前导出学习单。</p>')
 .replace('，向助教提问','，分析哪些资源已用完')
 .replace(/<button id="new".*?<\/button>/,'<button id="new" hidden></button>')
 .replace(/<button data-page="chat".*?<\/button>/g,'')
 .replace('最近对话','离线练习')
 .replace('<b id="title">对话建模</b>','<b id="title">找错练习</b>');
let app=get('static/app.js').replace(/^import .*;$/gm,'')
 .replace(/function format\(text\)[\s\S]*?const names=/,'const names=')
 .replace(/async function api\(path,body\)[\s\S]*?function current/, `async function api(path,body){
    if(path==='start')return lessons;
    if(path==='grade')return lessons.solutions[body.case];
    if(path==='solve')return solve(body);
    throw Error('离线版不连接模型');
  }
  function current`)
 .replace(/function messages\(c\)[\s\S]*?function choices/, 'function choices')
 .replace(/if\(\!g\)content\+=.*?;/,"if(!g)content+='<button class=\"primary\" id=\"checkOnly\">提交并核对答案</button>';")
 .replace("+'</section>'+\n    '<div class=\"follow\">'+messages(c)+composer(c,'继续讨论这道题…')+'</div>'","+'</section>'")
 .replace(/    '<div class="follow"><div class="row"><h2>实验讨论[\s\S]*?;/,"    '</div>';")
 .replace("$('submit').disabled=true;","")
 .replace("await send('我的判断是'+c.status+'，草稿'+c.verdict+'。我的依据是'+c.reason+'。请点评。');","")
 .replace(/function sendCurrent[\s\S]*?function exportWork/,'function exportWork')
 .replaceAll('math.classroom.v1','math.practice.offline.v1')
 .replace("state??={page:'chat'","state??={page:'review'")
 .replace("data.model?'DeepSeek · '+data.model:'DeepSeek 尚未配置'","'离线版 · 无需联网'")
 .replace('尚无对话记录','可独立作答、查看归档回复和导出学习单。')
 .replace('请检查网络并重试','请重新打开文件')
 .replace('请检查网络并刷新页面','请重新打开文件');
const css=get('static/style.css')+' #new{display:none} #checkOnly{width:100%}';
const script='const lessons='+JSON.stringify(bank)+';\n'+solver+get('static/plots.js').replaceAll('export function','function')+app;
html=html.replace('</head>',()=>'<style>'+css+'</style></head>').replace('</body>',()=>'<script type="module">'+script.replace(/<\/script/gi,'<\\/script')+'</script></body>');
if(/\bfetch\s*\(|sk-[a-z0-9]{24,}|chatgpt\.site|\bmessages\(c\)/i.test(html))throw Error('Offline verification failed');
write(new URL('offline.html',dist),html);
