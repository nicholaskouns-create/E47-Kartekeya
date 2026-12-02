/* E47 canonical crystal OBJ + spherical radial map; additive geometric companion. */
(()=>{'use strict';const $=id=>document.getElementById(id);
const canvas=$('e47bridgecanvas'), plot=$('e47bridgeplot'), t=$('e47bridget'), tv=$('e47bridgetvalue');
if(!canvas||!plot)return;let mesh=null,angle=.53,drag=null;
const W=960,H=380;canvas.width=W;canvas.height=H;plot.width=960;plot.height=185;
const pctx=plot.getContext('2d'), ctx=canvas.getContext('2d');
const rank=47/125, initial=47/125;
const occupancy=time=>initial/(initial+(1-initial)*Math.exp(-2*time));
const manuscript=time=>rank+(initial-rank)*Math.exp(-time/2);
function drawPlot(){const w=plot.width,h=plot.height;pctx.clearRect(0,0,w,h);pctx.fillStyle='#0a1928';pctx.fillRect(0,0,w,h);
pctx.strokeStyle='#314d5f';pctx.lineWidth=1;for(let i=0;i<6;i++){let y=12+i*(h-30)/5;pctx.beginPath();pctx.moveTo(36,y);pctx.lineTo(w-15,y);pctx.stroke()}
function curve(fn,color){pctx.beginPath();pctx.strokeStyle=color;pctx.lineWidth=3;for(let i=0;i<=300;i++){const tt=12*i/300;let x=36+(w-55)*i/300,y=(h-18)-(h-33)*fn(tt);i?pctx.lineTo(x,y):pctx.moveTo(x,y)}pctx.stroke()}
curve(occupancy,'#4ddc82');curve(manuscript,'#ee4fa7');const time=Number(t.value),x=36+(w-55)*time/12;pctx.strokeStyle='#e4b46c';pctx.beginPath();pctx.moveTo(x,8);pctx.lineTo(x,h-18);pctx.stroke();tv.textContent=time.toFixed(1)+' · normalized occupancy '+occupancy(time).toFixed(6)+' · rank fraction '+rank.toFixed(3)}
function project(v,cx){let [x,y,z]=v,ca=Math.cos(angle),sa=Math.sin(angle),xx=ca*x-sa*y,yy=sa*x+ca*y;let tilt=.35,py=Math.cos(tilt)*z-Math.sin(tilt)*yy,zz=Math.sin(tilt)*z+Math.cos(tilt)*yy,mag=111/(3.3-zz);return [cx+xx*mag,195-py*mag,zz]}
function draw(){ctx.clearRect(0,0,W,H);ctx.fillStyle='#07121e';ctx.fillRect(0,0,W,H);ctx.strokeStyle='#274253';ctx.beginPath();ctx.moveTo(W/2,22);ctx.lineTo(W/2,H-30);ctx.stroke();
if(!mesh){ctx.fillStyle='#b8cbd5';ctx.font='19px Georgia';ctx.fillText('Loading canonical 47-face OBJ…',W/2-140,H/2);return;}
for(let side=0;side<2;side++){let cx=side?725:240, verts=side?mesh.sphere:mesh.vertices;
let polygons=mesh.faces.map((f,i)=>({f,i,z:f.reduce((acc,j)=>acc+project(verts[j],cx)[2],0)/f.length})).sort((a,b)=>a.z-b.z);
for(const {f,i} of polygons){const points=[];for(let k=0;k<f.length;k++){const a=mesh.vertices[f[k]], b=mesh.vertices[f[(k+1)%f.length]];for(let s=0;s<8;s++){let q=a.map((x,j)=>x+(b[j]-x)*s/8);if(side){let norm=Math.hypot(...q);q=q.map(x=>x/norm)}points.push(project(side?q:verts[f[k]],cx)) ;if(!side)break}}
ctx.beginPath();points.forEach(([x,y],j)=>j?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=i<25?'#3b8d64':'#a44578';ctx.globalAlpha=.88;ctx.fill();ctx.globalAlpha=1;ctx.strokeStyle='#14232d';ctx.lineWidth=.8;ctx.stroke();}}
ctx.fillStyle='#eddfbd';ctx.font='bold 17px Georgia';ctx.fillText('CRYSTAL / 47 FACETS',126,345);ctx.fillText('SPHERE / RADIAL MAP',612,345)}
function parseOBJ(s){let vs=[],fs=[];for(const l of s.split(/\r?\n/)){let p=l.trim().split(/\s+/);if(p[0]==='v'&&p.length>3)vs.push(p.slice(1,4).map(Number));if(p[0]==='f')fs.push(p.slice(1).map(x=>parseInt(x.split('/')[0],10)-1))}
if(vs.length!==90||fs.length!==47)throw Error('Unexpected canonical OBJ counts: '+vs.length+' vertices, '+fs.length+' facets');return {vertices:vs,faces:fs,sphere:vs.map(v=>{let n=Math.hypot(...v);return v.map(x=>x/n)})}}
canvas.addEventListener('pointerdown',e=>{drag=e.clientX;canvas.setPointerCapture(e.pointerId)});
canvas.addEventListener('pointermove',e=>{if(drag===null)return;angle+=(e.clientX-drag)*.009;drag=e.clientX;draw()});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(ev,()=>drag=null);
t.addEventListener('input',drawPlot);draw();drawPlot();
fetch('../../data/e47_47facet_crystal.obj').then(r=>{if(!r.ok)throw Error('canonical mesh '+r.status);return r.text()}).then(s=>{mesh=parseOBJ(s);draw();$('e47bridgestatus').textContent='Canonical OBJ loaded: 90 vertices · 47 facets · radial homeomorphism to S²'}).catch(e=>{$('e47bridgestatus').textContent='Mesh load failed: '+e.message;ctx.fillStyle='#f1c8c8';ctx.fillText('Canonical OBJ unavailable',W/2-155,H/2)});
})();