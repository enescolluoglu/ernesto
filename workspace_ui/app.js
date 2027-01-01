"use strict";
const $=id=>document.getElementById(id);
const state={key:null,lastSegment:null,analysis:null,file:null,review:null,research:null,busy:false};
const titles={analyze:"Segment QA",files:"File QA",review:"Human review",research:"Research"};
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined&&text!==null)n.textContent=String(text);if(cls)n.className=cls;return n;};
function clear(n){n.replaceChildren();}
function notice(message,kind=""){const n=$("notice");n.textContent=message;n.className="notice"+(kind?" "+kind:"");n.hidden=!message;}
function connection(connected,msg){if(!connected)$("domain-label").hidden=true;const n=$("connection");n.className="connection"+(connected?" online":"");n.replaceChildren(el("i"),document.createTextNode(msg));$("connect-panel").hidden=connected;$("disconnect").hidden=!connected;}
function readable(value){return String(value??"Unknown").replaceAll("_"," ");}
async function api(path,{method="GET",body}={}){
  if(!state.key)throw new Error("Connect to the local API first.");
  const local=state.key==="local";
  const headers=local?{"X-Ernesto-Local":"1"}:{"X-API-Key":state.key};
  if(local)path="/workspace/local"+path;
  let payload=body;
  if(body!==undefined && !(body instanceof FormData)){headers["Content-Type"]="application/json";payload=JSON.stringify(body);}
  const response=await fetch(path,{method,headers,body:payload,cache:"no-store",credentials:"same-origin"});
  let data;try{data=await response.json();}catch{throw new Error("The local API returned an unexpected response.");}
  if(!response.ok){
    if(response.status===401){state.key=null;connection(false,"Not connected");}
    const detail=typeof data.detail==="string"?data.detail:Array.isArray(data.detail)?data.detail.map(x=>x.msg).join("; "):"Request failed";
    const err=new Error(response.status+" · "+detail);err.status=response.status;throw err;
  }
  return data;
}
async function busy(button,fn){
  if(state.busy){notice("Wait for the current request to finish.");return;}
  state.busy=true;if(button)button.disabled=true;
  notice("Working… The first neural analysis may take a few seconds.");
  try{await fn();if($("notice").textContent.startsWith("Working"))notice("");}
  catch(err){notice(err.message||"Request failed.","error");}
  finally{state.busy=false;if(button)button.disabled=false;}
}
function show(name){
  if(!titles[name])return;
  document.querySelectorAll("[data-page]").forEach(p=>p.hidden=p.dataset.page!==name);
  document.querySelectorAll(".nav").forEach(b=>{const selected=b.dataset.view===name;b.classList.toggle("active",selected);if(selected)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");});
  $("crumb").textContent=titles[name];
  if(name==="research"&&state.key&&!state.research)busy(null,loadResearch);
}
document.querySelectorAll(".nav").forEach(b=>b.addEventListener("click",()=>show(b.dataset.view)));
$("connect-form").addEventListener("submit",e=>{
  e.preventDefault();busy(e.submitter,async()=>{
    const key=$("api-key").value.trim();
    if(!/^[0-9a-fA-F]{64}$/.test(key))throw new Error("Paste the complete 64-character hexadecimal local API key.");
    state.key=key;
    try{const caps=await api("/v1/capabilities");$("domain-label").textContent="Domain: "+readable(caps.domain);$("domain-label").hidden=!caps.domain;}
    catch(err){state.key=null;connection(false,"Not connected");throw err;}
    $("api-key").value="";connection(true,"API connected");notice("Connected to the local QA engine.","success");
    if(!$("research-data").closest("[data-page]").hidden){await loadResearch();}
  });
});
$("disconnect").addEventListener("click",()=>{
  if(state.busy){notice("Wait for the current request to finish.");return;}
  state.key=null;state.lastSegment=null;state.analysis=null;state.file=null;state.review=null;state.research=null;
  for(const id of ["analysis-results","file-results","review-results","repair-result"])$(id).hidden=true;
  for(const id of ["analysis-issues","analysis-summary","file-rows","file-summary","review-summary","review-findings","history","repair-result","research-data","file-more"])clear($(id));
  $("segment-form").reset();$("file-form").reset();$("review-load").reset();$("reviewer").value="";
  $("langtag").textContent=$("lang").value.toUpperCase();formatChanged();
  $("research-data").append(el("p","Connect to see the aggregate research checkpoint.","subtle"));
  connection(false,"Not connected");notice("Disconnected. The API key and current view data were cleared.");
});
async function connectLocal(){
  state.key="local";
  try{
    const caps=await api("/v1/capabilities");
    $("domain-label").textContent="Domain: "+readable(caps.domain);
    $("domain-label").hidden=!caps.domain;
    connection(true,"Local workspace ready");
    notice("");
  }catch(err){
    state.key=null;
    connection(false,"Local connection unavailable");
    notice(err.message,"error");
  }
}
connectLocal();
$("lang").addEventListener("change",()=>$("langtag").textContent=$("lang").value.toUpperCase());
$("sample").addEventListener("click",()=>{
  $("lang").value="tr";$("langtag").textContent="TR";
  $("source").value="Welcome, {username}!";$("target").value="Hoş geldiniz!";
  notice("Example loaded. Run a quality check to see real engine findings.");
});
function stats(container,items){
  clear(container);
  for(const [title,value] of items){const d=el("div",null,"stat");d.append(el("span",title),el("strong",value??"—"));container.append(d);}
}
function issueCard(issue){
  const d=el("article",null,"issue");
  const title=el("h3",issue.original_signal||[issue.category,issue.subcategory].filter(Boolean).join(" / ")||"Review candidate");
  title.append(el("span",readable(issue.detector||"finding"),"status-pill"));d.append(title);
  d.append(el("small",[issue.category,issue.subcategory,issue.segment_id].filter(Boolean).join(" · ")));
  if(issue.evidence)d.append(el("p",issue.evidence));
  if(issue.source!==undefined||issue.target!==undefined){
    const pair=el("div",null,"issue-pair");
    for(const [label,value] of [["Source",issue.source],["Target",issue.target]]){const item=el("div");item.append(el("small",label),el("p",value||"—"));pair.append(item);}
    d.append(pair);
  }
  return d;
}
function download(value,name){
  if(!value){notice("No report loaded.","error");return;}
  const object=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:"application/json"}));
  const a=el("a");a.href=object;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(object),1000);
}
$("segment-form").addEventListener("submit",e=>{
  e.preventDefault();busy(e.submitter,async()=>{
    const segment={segment_id:"UI-"+Date.now(),source:$("source").value,target:$("target").value,language:$("lang").value};
    if(!segment.source.trim()||!segment.target.trim())throw new Error("Both source and target are required.");
    const result=await api("/v1/analyze",{method:"POST",body:segment});
    state.lastSegment=segment;state.analysis=result;
    const issues=Array.isArray(result.issues)?result.issues:[];
    $("analysis-results").hidden=false;$("repair-result").hidden=true;
    let p=$("analysis-status");p.textContent=issues.length?"Review recommended":"No flags";p.className="status-pill"+(issues.length?"":" clean");
    stats($("analysis-summary"),[["Candidates",result.issue_candidates??issues.length],["Confirmed errors","Unreviewed"],["Target language",segment.language.toUpperCase()]]);
    clear($("analysis-issues"));
    if(!issues.length)$("analysis-issues").append(el("p","No detector flags. This does not guarantee translation correctness.","subtle"));
    else for(const issue of issues)$("analysis-issues").append(issueCard(issue));
    notice("Analysis complete.","success");
  });
});
$("export-analysis").addEventListener("click",()=>download(state.analysis,"ernesto-segment-report.json"));
$("start-review").addEventListener("click",e=>busy(e.currentTarget,async()=>{
  if(!state.lastSegment)throw new Error("Run quality check first.");
  const r=await api("/v1/reviews",{method:"POST",body:{segments:[state.lastSegment]}});
  renderReview(r);show("review");notice("Review session created.","success");
}));
$("repair").addEventListener("click",e=>busy(e.currentTarget,async()=>{
  if(!state.lastSegment)throw new Error("Run quality check first.");
  const r=await api("/v1/repair",{method:"POST",body:state.lastSegment});
  const box=$("repair-result");clear(box);box.hidden=false;
  box.append(el("h3","Repair proposal"),el("p","Status: "+readable(r.status||"unknown")));
  box.append(el("p",r.proposal??"No supported proposal returned."));
  if(Array.isArray(r.validation))for(const item of r.validation)box.append(el("p",typeof item==="string"?item:JSON.stringify(item),"subtle"));
  box.append(el("p","Your original target has not been changed. Review the proposal yourself.","subtle"));
}));
function formatChanged(){
  const format=$("format").value;
  $("file-lang-wrap").hidden=!(format==="json"||format==="po");
  $("source-file-wrap").hidden=format!=="json";
  $("source-file").required=format==="json";
}
$("format").addEventListener("change",formatChanged);formatChanged();
$("file-form").addEventListener("submit",e=>{
  e.preventDefault();busy(e.submitter,async()=>{
    const format=$("format").value, file=$("upload").files[0], source=$("source-file").files[0], glossary=$("glossary").files[0];
    if(!file)throw new Error("Select a file.");
    const chosen=[file,format==="json"?source:null,glossary].filter(Boolean);
    if(chosen.some(f=>f.size>2*1024*1024)||chosen.reduce((a,f)=>a+f.size,0)>3*1024*1024)throw new Error("File limit: 2 MiB each, 3 MiB combined.");
    const data=new FormData();data.append("format",format);data.append("file",file);
    if(format==="json"){if(!source)throw new Error("Source JSON is required.");data.append("source_file",source);}
    if(format==="json"||format==="po")data.append("language",$("file-lang").value);
    if(glossary)data.append("glossary",glossary);
    data.append("create_review",String($("create-review").checked));
    state.file=await api("/v1/files/analyze",{method:"POST",body:data});
    renderFile(state.file);notice("File analysis complete. Original files remain unchanged.","success");
  });
});
function renderFile(r){
  $("file-results").hidden=false;
  stats($("file-summary"),[["Records",r.records??0],["Review required",r.counts?.review_required??0],["No flags",r.counts?.no_flags??0],["Missing target",r.counts?.missing_target??0]]);
  const more=$("file-more");clear(more);more.append(el("p",Object.entries(r.counts||{}).map(([k,v])=>readable(k)+": "+v).join(" · ")));
  if(r.duplicate_groups||r.consistency_candidates?.length)more.append(el("p","Duplicate groups: "+(r.duplicate_groups??0)+" · Consistency candidates: "+(r.consistency_candidates?.length??0)));
  const body=$("file-rows");clear(body);
  for(const item of r.results||[]){
    const row=el("tr"),id=el("td",item.segment_id||"—"),content=el("td"),status=el("td");
    content.append(el("small","Source"),el("p",item.source||"—"),el("small","Target"),el("p",item.target||"—"));
    for(const issue of item.issues||[])content.append(el("p",(issue.original_signal||issue.category||"Finding")+": "+(issue.evidence||""),"subtle"));
    status.append(el("span",readable(item.status),"status-pill"+(item.status==="no_flags"?" clean":"")));
    row.append(id,content,status);body.append(row);
  }
  $("file-review").hidden=!r.review?.review_id;
}
$("export-file").addEventListener("click",()=>download(state.file,"ernesto-file-report.json"));
$("file-review").addEventListener("click",e=>busy(e.currentTarget,async()=>{
  if(!state.file?.review?.review_id)throw new Error("No session created.");
  await loadReview(state.file.review.review_id);show("review");notice("Review session opened.","success");
}));
async function loadReview(id){
  if(!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id))throw new Error("Enter a valid review session UUID.");
  renderReview(await api("/v1/reviews/"+encodeURIComponent(id)));
}
$("review-load").addEventListener("submit",e=>{e.preventDefault();busy(e.submitter,()=>loadReview($("review-id").value.trim()));});
function option(value,text){const o=el("option",text);o.value=value;return o;}
function renderReview(r){
  state.review=r;$("review-id").value=r.review_id;$("review-results").hidden=false;
  const s=r.summary||{};
  stats($("review-summary"),[["Total findings",s.total_findings??0],["Pending",s.pending??0],["Confirmed",s.confirmed??0],["Rejected",s.rejected??0],["Deferred",s.deferred??0]]);
  const list=$("review-findings");clear(list);
  const reviewId=r.review_id;
  for(const [id,finding] of Object.entries(r.findings||{})){
    const d=issueCard(finding),current=r.decisions?.[id];
    d.append(el("small","Decision: "+readable(current?.decision||"pending")+(current?.severity?" · "+current.severity:"")));
    if(current)d.append(el("p",current.reason||""));
    const form=el("form",null,"review-form");
    const decision=el("select");decision.setAttribute("aria-label","Review decision");
    decision.required=true;decision.append(option("","Choose decision"));
    for(const [x,label] of [["confirmed","Confirm error"],["rejected","Dismiss finding"],["deferred","Defer for review"]])decision.append(option(x,label));
    decision.value=current?.decision||"";
    const severity=el("select");severity.setAttribute("aria-label","Severity");severity.append(option("","Choose severity"));
    for(const x of ["minor","major","critical"])severity.append(option(x,readable(x)));
    severity.value=current?.severity||"";
    const reason=el("textarea",null,"reason");reason.setAttribute("aria-label","Decision reason");reason.placeholder="Reason for this decision";reason.required=true;reason.maxLength=2000;reason.value=current?.reason||"";
    const submit=el("button","Save decision","button primary");submit.type="submit";
    function update(){severity.disabled=decision.value!=="confirmed";severity.required=!severity.disabled;if(severity.disabled)severity.value="";}
    decision.addEventListener("change",update);update();
    const selectField=(label,control)=>{const f=el("label",null,"review-control");f.append(el("span",label),control);return f;};
    form.append(selectField("Decision",decision),selectField("Severity",severity),selectField("Reason",reason),submit);
    reason.parentElement.classList.add("reason");d.append(form);list.append(d);
    form.addEventListener("submit",e=>{
      e.preventDefault();busy(submit,async()=>{
        const reviewer=$("reviewer").value.trim();
        if(!reviewer)throw new Error("Enter your reviewer name.");
        if(!reason.value.trim())throw new Error("Enter a reason.");
        if(state.review?.review_id!==reviewId)throw new Error("Open this review session again.");
        const body={finding_id:id,expected_revision:state.review.revision,reviewer,decision:decision.value,severity:decision.value==="confirmed"?severity.value:null,reason:reason.value.trim()};
        try{await api("/v1/reviews/"+encodeURIComponent(reviewId)+"/decisions",{method:"POST",body});}
        catch(err){if(err.status===409){await loadReview(reviewId);throw new Error("Review changed. Latest revision loaded; confirm your decision again.");}throw err;}
        await loadReview(reviewId);notice("Decision recorded in the audit history.","success");
      });
    });
  }
  if(!Object.keys(r.findings||{}).length)list.append(el("p","No findings in this review session. No flags does not mean guaranteed correctness.","subtle"));
  const h=$("history");clear(h);
  for(const event of [...(r.history||[])].reverse()){
    const item=el("article",null,"issue");item.append(el("h3",readable(event.decision)+" · "+event.reviewer),el("small",event.timestamp||""),el("p",event.reason||""));h.append(item);
  }
  if(!(r.history||[]).length)h.append(el("p","No review decisions yet.","subtle"));
}
$("export-review").addEventListener("click",()=>download(state.review,"ernesto-review-audit.json"));
async function loadResearch(){
  state.research=await api("/v1/workspace/research");
  const box=$("research-data");clear(box);
  if(!state.research.results?.length){box.append(el("p","No completed aggregate checkpoint found.","subtle"));return;}
  const table=el("table",null,"research-table"),thead=el("thead"),tr=el("tr");
  for(const label of ["Cohort","n","Precision","Recall","F1"])tr.append(el("th",label));
  thead.append(tr);table.append(thead);
  const body=el("tbody");
  const fmt=v=>typeof v==="number"?(100*v).toFixed(1)+"%":"—";
  for(const row of state.research.results){
    const tr=el("tr");
    for(const v of [row.cohort,row.n,fmt(row.precision),fmt(row.recall)])tr.append(el("td",v));
    const f1=el("td",null,"metric-cell");
    f1.append(el("strong",fmt(row.f1)));
    if(typeof row.f1==="number"&&Number.isFinite(row.f1)&&row.f1>=0&&row.f1<=1){const m=el("meter");m.min=0;m.max=1;m.value=row.f1;m.setAttribute("aria-label","F1 for "+row.cohort);f1.append(m);}
    tr.append(f1);body.append(tr);
  }
  table.append(body);const scroll=el("div",null,"table-wrap");scroll.append(table);box.append(scroll);
  box.append(el("p","Synthetic labels are provisional. The external sample is EN–DE only and deliberately class-balanced. These values do not establish broad translation accuracy.","subtle"));
  box.append(el("p","Experimental detectors were not promoted to the original release.","subtle"));
}
$("refresh-research").addEventListener("click",e=>busy(e.currentTarget,loadResearch));
