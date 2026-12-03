/* Geometria: the First Light v0.1 sacred form generator, carried over unchanged.
   Defaults stay 9 vertices, 36 pairwise connections, 40.00 degrees. */
(function () {
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
/* ================= GEOMETRIA ================= */
const ORDERS=[3,6,9,12,27,81]; let order=9;
const ordersEl=document.getElementById("orders");
ordersEl.innerHTML=ORDERS.map(o=>`<button data-o="${o}" aria-pressed="${o===order}">${o}</button>`).join("");
ordersEl.onclick=e=>{const b=e.target.closest("[data-o]");if(!b)return;order=+b.dataset.o;ordersEl.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b));drawGeo();};
["rot","rings","allc"].forEach(id=>document.getElementById(id).addEventListener("input",drawGeo));
const NOTES={3:"The triangle: the first closed figure. Euclid I.1 builds it from the vesica piscis.",
  6:"The hexagon's side equals its circumradius, which is why six circles pack around a seventh.",
  9:"Nine vertices: the angelic orders in CHOIR, and the enneagon that frames the Cathedral's ninth ring.",
  12:"Twelve vertices: the Twelve Threads. 66 chords, and 30° between neighbours.",
  27:"27 = 3³. 351 chords; the full web becomes a dense rosette.",
  81:"81 = 3⁴ = 9². 3,240 chords; the web resolves into a field of nested caustic circles."};
function drawGeo(){
  const cv=document.getElementById("geoCanvas"), x=cv.getContext("2d"), W=cv.width, c=W/2, R=W*0.42;
  const rot=+document.getElementById("rot").value, rings=+document.getElementById("rings").value, all=document.getElementById("allc").checked;
  document.getElementById("rotV").textContent=rot+"°"; document.getElementById("ringsV").textContent=rings;
  x.fillStyle=css("--lapis"); x.fillRect(0,0,W,W);
  x.strokeStyle=css("--lapis-3"); x.lineWidth=2;
  for(let i=1;i<=rings;i++){x.beginPath();x.arc(c,c,R*i/rings,0,Math.PI*2);x.stroke();}
  const P=[...Array(order)].map((_,i)=>{const a=(rot-90+i*360/order)*Math.PI/180;return [c+R*Math.cos(a),c+R*Math.sin(a)];});
  if(all){
    x.strokeStyle=css("--gilt"); x.globalAlpha=Math.max(.08,Math.min(.7,6/order)); x.lineWidth=order>27?1:1.6;
    x.beginPath(); for(let i=0;i<order;i++)for(let j=i+1;j<order;j++){x.moveTo(...P[i]);x.lineTo(...P[j]);} x.stroke(); x.globalAlpha=1;
  }
  x.strokeStyle=css("--gilt"); x.lineWidth=3; x.beginPath(); P.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p)); x.closePath(); x.stroke();
  x.fillStyle=css("--vellum"); const r=order>27?4:8; P.forEach(p=>{x.beginPath();x.arc(...p,r,0,Math.PI*2);x.fill();});
  x.fillStyle=css("--gilt"); x.beginPath(); x.arc(c,c,9,0,Math.PI*2); x.fill();
  document.getElementById("oV").textContent=order;
  document.getElementById("oC").textContent=(order*(order-1)/2).toLocaleString("en");
  document.getElementById("oA").textContent=(360/order).toFixed(2)+"°";
  document.getElementById("geoNote").textContent=NOTES[order];
}

LUX.views.geometria = { show: drawGeo };
})();
