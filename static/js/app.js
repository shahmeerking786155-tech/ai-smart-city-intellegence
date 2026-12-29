let trafficChart, aqiChart;
const $ = id => document.getElementById(id);
async function api(url, options={}) {
  const r = await fetch(url, options);
  if (!r.ok) { let e={}; try{e=await r.json()}catch(_){} throw new Error(e.error || `Request failed (${r.status})`); }
  return r;
}
function chartOptions(){return {responsive:true,maintainAspectRatio:false,plugins:{legend:{position:"bottom"}},scales:{y:{beginAtZero:true}}};}
async function loadDashboard(){
 const d=await (await api("/api/dashboard")).json();
 $("locations").textContent=d.locations.length;$("trafficAvg").textContent=d.overall_traffic_mean.toFixed(1);$("aqiAvg").textContent=d.overall_aqi_mean.toFixed(1);$("highAqi").textContent=d.high_aqi_count;
 $("mode").textContent=d.ai_mode;$("source").textContent=d.source;
 const colors=["#287653","#85b96d","#d6a84e","#4e8c9a"];
 const datasets=d.locations.map((name,i)=>({label:name,data:d.traffic[i],borderColor:colors[i%4],backgroundColor:colors[i%4],tension:.3}));
 if(trafficChart)trafficChart.destroy();
 trafficChart=new Chart($("trafficChart"),{type:"line",data:{labels:d.days,datasets},options:chartOptions()});
 const ad=d.locations.map((name,i)=>({label:name,data:d.aqi[i],backgroundColor:colors[i%4]}));
 if(aqiChart)aqiChart.destroy();
 aqiChart=new Chart($("aqiChart"),{type:"bar",data:{labels:d.days,datasets:ad},options:chartOptions()});
 $("predictionRows").innerHTML=d.locations.map((n,i)=>`<tr><td>${n}</td><td>${d.traffic_avg[i].toFixed(1)}</td><td><b>${d.predicted_traffic[i].toFixed(1)}</b></td><td>${d.traffic_slopes[i]>=0?"↗ Increasing":"↘ Decreasing"}</td></tr>`).join("");
}
async function post(url,body={}){return api(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});}
$("analyzeBtn").onclick=async()=>{const b=$("analyzeBtn");b.disabled=true;b.textContent="Analyzing…";try{const d=await(await post("/api/ai/analyze")).json();$("aiResult").textContent=(d.mode==="demo"?"[DEMO RESPONSE]\\n":"[LIVE AI RESPONSE]\\n")+d.text+(d.warning?"\\n"+d.warning:"");}catch(e){$("aiResult").textContent=e.message}finally{b.disabled=false;b.textContent="✦ Explain this analysis"}};
$("askBtn").onclick=async()=>{const q=$("question").value.trim();if(!q)return;$("chatAnswer").textContent="Thinking…";try{const d=await(await post("/api/ai/ask",{question:q})).json();$("chatAnswer").textContent=(d.mode==="demo"?"[DEMO MODE] ":"[LIVE AI] ")+d.text}catch(e){$("chatAnswer").textContent=e.message}};
$("question").addEventListener("keydown",e=>{if(e.key==="Enter")$("askBtn").click()});
$("reportBtn").onclick=async()=>{const b=$("reportBtn");b.disabled=true;b.textContent="Preparing PDF…";try{const r=await post("/api/ai/generate-report");const blob=await r.blob();const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="smart_city_weekly_report.pdf";a.click();URL.revokeObjectURL(a.href)}catch(e){$("status").textContent=e.message}finally{b.disabled=false;b.textContent="Download PDF report"}};
$("uploadForm").onsubmit=async e=>{e.preventDefault();const fd=new FormData();fd.append("file",$("csvFile").files[0]);$("status").textContent="Uploading…";try{const r=await fetch("/api/upload-dataset",{method:"POST",body:fd});const d=await r.json();if(!r.ok)throw new Error(d.error);$("status").textContent=d.message;await loadDashboard()}catch(err){$("status").textContent=err.message}};
$("resetBtn").onclick=async()=>{try{const d=await(await post("/api/reset")).json();$("status").textContent=d.message;await loadDashboard()}catch(e){$("status").textContent=e.message}};
loadDashboard().catch(e=>$("status").textContent=e.message);
