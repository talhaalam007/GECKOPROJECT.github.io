// Phone control page served by the robot at http://192.168.4.1
#pragma once
const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>GeckoBot</title>
<style>
body{font-family:system-ui,Arial;margin:0;background:#10161a;color:#e8eef2}
header{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;background:#18232a}
h1{font-size:18px;margin:0}.tabs button{background:#24343e;color:#cfe;border:0;padding:8px 10px;margin-left:4px;border-radius:6px}
.tabs button.on{background:#3aa67a;color:#fff}section{display:none;padding:10px}section.on{display:block}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.card{background:#1c2a32;border-radius:8px;padding:6px 8px}
.card b{display:block;font-size:20px}.card span{font-size:11px;color:#9ab}
.row{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}button.big{flex:1;min-width:30%;padding:14px 4px;font-size:15px;border:0;border-radius:8px;background:#2d4552;color:#fff}
button.go{background:#2f8f62}button.stop{background:#c0392b;font-weight:bold}button.warn{background:#a0702a}
#joy{width:100%;max-width:340px;aspect-ratio:1;background:#1c2a32;border-radius:50%;display:block;margin:8px auto;touch-action:none}
#msg{background:#24343e;padding:8px;border-radius:6px;font-size:13px;margin:6px 0}
select,input[type=range]{width:100%}label{font-size:13px;color:#9ab}
table{width:100%;border-collapse:collapse;font-size:12px}td{padding:3px;border-bottom:1px solid #24343e}
.small{font-size:11px;color:#9ab}a{color:#7fd}
</style></head><body>
<header><h1>GeckoBot</h1><div class="tabs"><button id="t0" class="on" onclick="tab(0)">Drive</button><button id="t1" onclick="tab(1)">Trials</button><button id="t2" onclick="tab(2)">Calibrate</button></div></header>
<div style="padding:0 10px"><div id="msg">connecting...</div></div>
<section id="s0" class="on">
<div class="grid">
<div class="card"><span>mode</span><b id="mode">-</b></div><div class="card"><span>slope (pitch)</span><b id="pitch">-</b></div><div class="card"><span>roll</span><b id="roll">-</b></div>
<div class="card"><span>distance mm</span><b id="dist">-</b></div><div class="card"><span>speed mm/s</span><b id="speed">-</b></div><div class="card"><span>slip %</span><b id="slip">-</b></div>
<div class="card"><span>battery volts</span><b id="V">-</b></div><div class="card"><span>battery amps</span><b id="I">-</b></div><div class="card"><span>energy J</span><b id="E">-</b></div>
<div class="card"><span>gait</span><b id="gaitTxt">-</b></div><div class="card"><span>stride mm</span><b id="stride">-</b></div><div class="card"><span>climb mode</span><b id="climb">-</b></div>
</div>
<div class="row"><button class="big go" onclick="act('power')" id="pw">POWER</button><button class="big" onclick="act('stand')">STAND</button><button class="big" onclick="act('sit')">SIT</button></div>
<div class="row"><button class="big warn" onclick="act('freeze')">FREEZE</button><button class="big stop" onclick="act('estop')">E-STOP</button></div>
<canvas id="joy" width="300" height="300"></canvas>
<p class="small" style="text-align:center">Drag up = forward, sideways = turn. Let go = stop.</p>
<label>Speed <span id="spv">100%</span></label><input type="range" min="30" max="130" value="100" oninput="spv.innerText=this.value+'%';act('speed',this.value/100)">
<div class="row"><button class="big" onclick="act('auto')" id="autoB">Auto traction</button><button class="big" onclick="act('tail')" id="tailB">Tail</button></div>
<label>Gait</label><select id="gaitSel" onchange="act('gait',this.value)"><option value="-1">Automatic (slope decides)</option><option value="0">Trot (flat, fast)</option><option value="1">Crawl (3 feet down, steep)</option></select>
</section>
<section id="s1">
<label>Pad on the feet (written into the data)</label><select id="padSel" onchange="act('pad',this.value)"><option value="0">P0 - hard plastic (no silicone)</option><option value="1">P1 - flat silicone</option><option value="2">P2 - gecko lamellae silicone</option><option value="3">P2-R - lamellae mounted backwards</option></select>
<div class="row"><button class="big" onclick="act('peel')" id="peelB">Release move</button></div>
<p class="small">A trial walks straight at a fixed speed until 0.5 m is covered (measured by the HC-SR04 against a board at the top of the ramp) or 60 s pass. Point the robot at the board first.</p>
<div class="row"><button class="big go" onclick="act('trial')" id="trB">START TRIAL</button></div>
<div id="sum" class="card small">no trial yet</div>
<div class="row"><a class="big" href="/log.csv">Download this trial's 20 Hz log</a></div>
<div class="row"><a class="big" href="/trials.csv">Download all trial summaries</a></div>
<div class="row"><button class="big warn" onclick="if(confirm('Delete all trial summaries on the robot?'))act('clearlog')">Clear summaries</button></div>
</section>
<section id="s2">
<p class="small">1) POWER on. 2) Press ENTER CALIBRATE. 3) For each joint press TEST: the leg must move the way the hint says - if not, press FLIP. 4) Move TRIM until the joint looks straight at 0. 5) SAVE.</p>
<div class="row"><button class="big go" onclick="act('cal')">ENTER CALIBRATE</button><button class="big" onclick="fetch('/save')">SAVE</button><button class="big" onclick="act('zero')">ZERO TILT (on flat floor)</button></div>
<p class="small"><b>Quick direction check</b> (feet in the air): press the button and watch ALL legs at once. Every foot must move the way the button says. Any leg doing the opposite: press FLIP on that joint below, try again, then SAVE.</p>
<div class="row"><button class="big" onclick="allJ([0,2,4,6],25)">ALL FEET SWING TO HEAD</button><button class="big" onclick="allJ([1,3,5,7],30)">ALL FEET LIFT UP</button></div>
<table id="calT"></table>
</section>
<script>
const N=['FL shoulder','FL elbow','FR shoulder','FR elbow','RL shoulder','RL elbow','RR shoulder','RR elbow','Tail'];
const HINT=['foot swings FORWARD','foot lifts OUTWARD','foot swings FORWARD','foot lifts OUTWARD','foot swings FORWARD','foot lifts OUTWARD','foot swings FORWARD','foot lifts OUTWARD','tail swings LEFT'];
let st={},tabN=0;function tab(n){tabN=n;for(let i=0;i<3;i++){document.getElementById('s'+i).className=i==n?'on':'';document.getElementById('t'+i).className=i==n?'on':''}}
function act(a,v){fetch('/act?a='+a+(v!==undefined?'&v='+v:''))}
function cal(ch,k,v){return fetch('/cal?ch='+ch+'&'+k+'='+v)}
async function allJ(chs,a){for(const c of chs)await cal(c,'ang',a);setTimeout(async()=>{for(const c of chs)await cal(c,'ang',0)},1500)}
let ct='';for(let i=0;i<9;i++){ct+=`<tr><td><b>${N[i]}</b><br><span class=small>${HINT[i]}</span></td><td>angle<input type=range min=-40 max=60 value=0 oninput="cal(${i},'ang',this.value)"></td>
<td>trim <span id=tv${i}>0</span><input type=range min=-30 max=30 step=0.5 value=0 id=tr${i} oninput="tv${i}.innerText=this.value;cal(${i},'trim',this.value)"></td>
<td><button onclick="cal(${i},'ang',20);setTimeout(()=>cal(${i},'ang',0),900)">TEST</button><button onclick="cal(${i},'dir',-(st.dir?st.dir[${i}]:1))">FLIP</button></td></tr>`}
calT.innerHTML=ct;let trimsLoaded=false;
function poll(){fetch('/state').then(r=>r.json()).then(s=>{st=s;
mode.innerText=s.mode;pitch.innerText=s.pitch+'°';roll.innerText=s.roll+'°';dist.innerText=s.dist;speed.innerText=s.speed;slip.innerText=s.slip;
V.innerText=s.V;I.innerText=s.I;E.innerText=s.E;stride.innerText=s.stride;climb.innerText=s.climb?'ON':'off';
gaitTxt.innerText=s.blend>0.5?'crawl':'trot';msg.innerText=s.msg;pw.innerText=s.power?'POWER OFF':'POWER ON';
autoB.className='big'+(s.auto?' go':'');autoB.innerText='Auto traction '+(s.auto?'ON':'OFF');tailB.className='big'+(s.tail?' go':'');tailB.innerText='Tail '+(s.tail?'ON':'OFF');
trB.innerText=s.trial?'STOP TRIAL ('+s.rows+' rows)':'START TRIAL #'+(s.trialNo+1);trB.className='big '+(s.trial?'stop':'go');
if(s.summary)sum.innerText='trial,pad,peel,auto,tail,gait,pitch,time_s,dist_mm,speed,slip,E_J,E_per_m,maxA,stalls,ok,reason\n'+s.summary;
padSel.value=['P0','P1','P2','P2R'].indexOf(s.pad);peelB.className='big'+(s.peel?' go':'');peelB.innerText='Release move '+(s.peel?'ON':'OFF');
if(!trimsLoaded&&s.trim){for(let i=0;i<9;i++){document.getElementById('tr'+i).value=s.trim[i];document.getElementById('tv'+i).innerText=s.trim[i]}trimsLoaded=true}
}).catch(e=>{msg.innerText='no connection - join WiFi GeckoBot'})}
setInterval(poll,300);
const cv=joy,cx=cv.getContext('2d');let jx=0,jy=0,down=false;
function draw(){cx.clearRect(0,0,300,300);cx.strokeStyle='#3aa67a';cx.lineWidth=2;cx.beginPath();cx.arc(150,150,140,0,7);cx.stroke();cx.fillStyle='#3aa67a';cx.beginPath();cx.arc(150+jx*120,150-jy*120,30,0,7);cx.fill()}
function pos(e){const r=cv.getBoundingClientRect();let x=((e.clientX-r.left)/r.width*300-150)/120,y=-((e.clientY-r.top)/r.height*300-150)/120;const m=Math.hypot(x,y);if(m>1){x/=m;y/=m}jx=x;jy=y;draw()}
cv.onpointerdown=e=>{down=true;cv.setPointerCapture(e.pointerId);pos(e)};cv.onpointermove=e=>{if(down)pos(e)};let rel=0;cv.onpointerup=cv.onpointercancel=e=>{down=false;rel=Date.now();jx=jy=0;draw();send()};
function send(){fetch('/cmd?v='+jy.toFixed(2)+'&t='+jx.toFixed(2))}
setInterval(()=>{if(down)send()},120);setInterval(()=>{if(!down&&Date.now()-rel<1500)send()},300);draw();
</script></body></html>)HTML";
