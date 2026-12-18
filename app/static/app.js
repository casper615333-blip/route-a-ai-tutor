const el=id=>document.getElementById(id);
const create=(tag,txt,cls)=>{const node=document.createElement(tag);if(txt!==undefined)node.textContent=txt;if(cls)node.className=cls;return node};
let current=null,busy=false;
function setBusy(val){busy=val;["run","yes","no","load"].forEach(id=>el(id).disabled=val)}
async function req(path,body){const resp=await fetch(path,body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});const data=await resp.json();if(!resp.ok)throw new Error(data.error||"操作失敗");return data}
const phase={created:"已建立",running:"執行中",awaiting_confirmation:"等待人工確認",completed:"任務完成"};
const pretty={search_rubric:"檢索評分規則",calculate:"安全算術工具",export_report:"匯出報告"};
function render(s){
 current=s;el("status").textContent=phase[s.status]||s.status;el("status").className="phase "+(s.status==="completed"?"active":s.status==="awaiting_confirmation"?"pending":"");
 el("task-id").value=s.id;localStorage.setItem("routeA:lastTask",s.id);el("task-meta").textContent="任務 ID："+s.id+" ｜ "+s.index+" / "+s.max_steps+" 步";el("steps").replaceChildren();el("answers").replaceChildren();el("download").hidden=true;
 s.steps.forEach((step,i)=>{
 const row=create("div",undefined,"step"),index=create("div",step.result?"✓":String(i+1),"step-index"+(step.result?" done":"")),info=create("div");
 info.append(create("div",pretty[step.tool]||step.tool,"step-name"),create("div",step.worker+" · "+step.skill,"step-info"));
 const tag=create("span",step.result?"已執行":s.index===i&&s.status==="awaiting_confirmation"?"待確認":"等待中","step-tag"+(step.result?" done":""));row.append(index,info,tag);el("steps").append(row);
 if(step.result){const answer=create("div",step.result.text,"answer");(step.result.citations||[]).forEach(c=>answer.append(create("span","["+c.id+"] "+c.source+" · 相似度 "+c.score.toFixed(3),"citation")));el("answers").append(answer);if(step.result.filename){el("download").href="/api/exports/"+s.id;el("download").hidden=false}}
 });
 if(!el("answers").children.length)el("answers").append(create("p","尚無回答。","muted"));
 el("approval").hidden=s.status!=="awaiting_confirmation";
}
async function perform(fn){if(busy)return;setBusy(true);el("error").textContent="";try{render(await fn())}catch(e){el("error").textContent=e.message}finally{setBusy(false)}}
el("run").addEventListener("click",()=>perform(()=>req("/api/tasks",{query:el("query").value,version:el("version").value})));
el("yes").addEventListener("click",()=>perform(()=>req("/api/tasks/"+current.id+"/resume",{decision:true})));
el("no").addEventListener("click",()=>perform(()=>req("/api/tasks/"+current.id+"/resume",{decision:false})));
el("load").addEventListener("click",()=>perform(async()=>{const id=el("task-id").value.trim();const s=await req("/api/tasks/"+encodeURIComponent(id));if(s.status==="running"||s.status==="created")return await req("/api/tasks/"+id+"/resume",{});return s}));
document.querySelectorAll("[data-example]").forEach(btn=>btn.addEventListener("click",()=>{el("query").value=btn.dataset.example}));
el("task-id").value=localStorage.getItem("routeA:lastTask")||"";
req("/api/eval").then(res=>{const {baseline,improved}=res.versions;el("eval-value").replaceChildren(document.createTextNode(Math.round(improved.accuracy*100)+"%"),create("small"," 正確率"));el("base-bar").style.width=(baseline.accuracy*100)+"%";el("new-bar").style.width=(improved.accuracy*100)+"%";el("base-n").textContent=baseline.correct+"/"+baseline.count;el("new-n").textContent=improved.correct+"/"+improved.count}).catch(()=>{el("eval-value").textContent="待評估"});
