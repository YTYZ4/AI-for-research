// EdgeKV is eventually consistent. Serialize locally to reduce collisions.
// This is a usage guard, not an atomic global spending cap.
let pendingQuota=Promise.resolve();
function reserve(){
  const task=pendingQuota.then(async()=>{
    const kv=new EdgeKV({namespace:'yagsmm'});
    const key='calls-'+new Date(Date.now()+8*3600*1000).toISOString().slice(0,10);
    const current=await kv.get(key,{type:'text'});
    const count=current==null?0:Number(current);
    if(!Number.isSafeInteger(count)||count<0)throw Error('Invalid counter');
    if(count>=MAX_DAILY)return false;
    const saved=await kv.put(key,String(count+1));
    if(saved===false)throw Error('Counter unavailable');
    return true;
  });
  pendingQuota=task.then(()=>{},()=>{});
  return task;
}
