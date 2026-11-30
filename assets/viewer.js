const viewer=document.querySelector('model-viewer');
const poster=document.querySelector('.model-fallback');
const help=document.querySelector('#model-help');
const canvas=document.createElement('canvas');
let supported=false;
try { supported=!!canvas.getContext('webgl2'); } catch (_) {}
if(supported){
  viewer.addEventListener('load',()=>{poster.hidden=true;help.textContent='Drag to rotate · Scroll or pinch to zoom';});
  viewer.addEventListener('error',()=>{poster.hidden=false;help.textContent='CAD preview shown · 3D view unavailable in this browser';});
  import('./vendor/model-viewer.min.js').catch(()=>{poster.hidden=false;help.textContent='CAD preview shown · download the GLB to inspect the assembly';});
}else{help.textContent='CAD preview shown · interactive view requires WebGL';}
