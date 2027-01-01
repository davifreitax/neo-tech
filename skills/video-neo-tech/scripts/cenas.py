"""Cenas animadas em tela cheia: a tela se monta junto com a fala. Usado pelo editar.py."""
import base64
import subprocess

from acervo import AMBIENTES, CENARIOS, PESSOA, PROJETO
from comum import ATIVOS, FPS, H, W, dado, tx
from movimento import ANTES, DEPOIS

MODELOS = ("destaque", "colunas", "painel", "lista", "tabela", "frase", "fluxo", "conversa", "assistente", "vitrine", "acao", "chamada")
AZUIS = ("#0b4dff", "#3a5bd9", "#0839c4", "#1b2796")

CSS = """@font-face{font-family:Figtree;src:url(FONTE);font-weight:300 900}*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;overflow:hidden;font-family:Figtree,sans-serif;background:#04083a}.fundo{position:absolute;inset:0;overflow:hidden;background:radial-gradient(90% 55% at 50% 34%,#1230a8 0,#0a1560 45%,#04083a 100%)}.fundo.claro{background:#f5f8ff}
.fundo img,.fundo canvas{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.fundo .veu{position:absolute;inset:0;background:linear-gradient(rgba(4,8,58,.72),rgba(4,8,58,.52) 38%,rgba(4,8,58,.74) 60%,rgba(4,8,58,.86))}
.tinta{position:absolute;inset:0;background:linear-gradient(160deg,#5a8bff,#0b4dff 45%,#0839c4);display:none}section{position:absolute;inset:0;color:#fff;--fraco:#c3cff5;--cor:#8fb0ff;--vidro:rgba(255,255,255,.08);--linha:rgba(255,255,255,.2)}section.claro{color:#04083a;--fraco:#46527a;--cor:#0b4dff;--vidro:#fff;--linha:#cfdaf6}
main{position:absolute;left:70px;right:70px;top:240px;height:975px;display:flex;flex-direction:column;gap:26px}.m-chamada main{height:1300px;top:270px;justify-content:center;gap:40px}
.trilha{display:flex;justify-content:center;gap:10px}.trilha span{padding:10px 22px;border-radius:30px;font-size:28px;font-weight:600;color:var(--fraco);border:2px solid var(--linha);white-space:nowrap}.trilha .on{background:#0b4dff;border-color:#0b4dff;color:#fff}
.trilha.muitos{display:grid;grid-template-columns:repeat(3,1fr);gap:10px 14px}.trilha.muitos span{border:0;padding:8px 14px;font-size:27px;overflow:hidden;text-overflow:ellipsis}.trilha.muitos span:before{content:"";display:inline-block;width:20px;height:20px;border:3px solid var(--linha);border-radius:50%;margin-right:12px;vertical-align:-2px}.trilha.muitos .foi{color:inherit}.trilha.muitos .foi:before,.trilha.muitos .on:before{background:#0b4dff;border-color:#8fb0ff}
.n{font-size:84px;line-height:.9;font-weight:300;color:var(--cor)}h1{font-size:80px;line-height:1.04;font-weight:800;letter-spacing:-.03em;text-wrap:balance}h1 .traco{color:var(--cor)}.sub{font-size:38px;line-height:1.28;color:var(--fraco);text-wrap:balance}.meio h1,.meio .sub{text-align:center}
.corpo{flex:1;min-height:0;position:relative;display:flex;align-items:center;justify-content:center}.corpo>*{min-width:0}
.obj{max-width:760px;max-height:520px;object-fit:contain;filter:drop-shadow(0 30px 30px rgba(2,6,40,.4))}.foto{width:940px;height:560px;object-fit:cover;border-radius:44px}
.cols{display:flex;gap:18px;width:100%;height:100%;padding-top:30px}.cols>div{flex:1}.col{height:100%;border-radius:36px;padding:26px 14px 30px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;color:#fff;border:3px solid rgba(255,255,255,.22)}.col i{font-style:normal;font-size:28px;opacity:.8}.col img{width:88%;height:210px;object-fit:contain;filter:drop-shadow(0 16px 16px rgba(2,6,40,.4))}.col b{display:block;font-size:38px;line-height:1.08}.col p{font-size:27px;line-height:1.2;margin-top:8px;color:#dfe8ff}
.painel{width:100%;background:#fff;color:#04083a;border-radius:44px;padding:34px 40px 40px;border:2px solid #d5dff7}.painel header{display:flex;justify-content:space-between;align-items:center;font-size:32px;font-weight:700;padding-bottom:22px}.painel header em{font-style:normal;font-size:26px;color:#0839c4;background:#eaf0ff;border-radius:20px;padding:8px 20px}
.lin{display:flex;align-items:center;gap:24px;background:#f1f5ff;border-radius:26px;padding:20px 26px;margin-top:14px}.lin .ok{width:46px;height:46px;flex:none;border-radius:50%;background:#0b4dff;display:grid;place-items:center}.lin .ok svg{width:26px}.lin b{font-size:40px;line-height:1.1}.lin p{font-size:30px;line-height:1.2;color:#46527a;margin-top:4px}
.compainel{align-items:flex-start}.compainel .painel{width:82%}.compainel .obj{position:absolute;right:-20px;bottom:0;max-width:380px;max-height:400px}
.itens{width:100%;display:flex;flex-direction:column;gap:20px}.item{display:flex;align-items:center;gap:28px;background:var(--vidro);border:2px solid var(--linha);border-radius:32px;padding:20px 30px;min-height:150px}section:not(.claro) .item,section:not(.claro) .fluxo .bola,section:not(.claro) .tab .c:not(.r){background:rgba(12,26,112,.88)}.fundo.sala .veu{background:linear-gradient(rgba(4,8,58,.86),rgba(4,8,58,.74) 38%,rgba(4,8,58,.82) 60%,rgba(4,8,58,.9))}.fundo.viva .veu{background:linear-gradient(rgba(4,8,58,.5),rgba(4,8,58,0) 16%,rgba(4,8,58,0) 58%,rgba(4,8,58,.55))}.fundo.leve .veu{background:linear-gradient(rgba(4,8,58,.86),rgba(4,8,58,.55) 30%,rgba(4,8,58,.5) 55%,rgba(4,8,58,.82) 68%,rgba(4,8,58,.86))}.fundo.vitrine .veu{background:linear-gradient(rgba(4,8,58,.9),rgba(4,8,58,.74) 15%,rgba(4,8,58,.5) 23%,rgba(4,8,58,0) 36%,rgba(4,8,58,0) 58%,rgba(4,8,58,.72))}.voz{width:940px;height:760px}.credito{position:absolute;left:70px;right:150px;top:1640px;font-size:26px;line-height:1.25;color:#dfe8ff;text-shadow:0 1px 6px rgba(4,8,58,.9)}section.claro .credito{color:#46527a;text-shadow:none}.item img{width:130px;height:110px;object-fit:contain}.item .k{font-size:58px;font-weight:300;color:var(--cor);width:80px;flex:none}.item b{font-size:44px;line-height:1.08}.item p{font-size:32px;line-height:1.22;color:var(--fraco);margin-top:4px}
.tab{width:100%;display:flex;gap:10px}.tab .c{flex:1.15;border-radius:28px;border:2px solid var(--linha);background:var(--vidro);text-align:center}.tab .c.r{flex:.95;border-color:transparent;background:none;text-align:left}.tab .c div{height:138px;display:flex;align-items:center;justify-content:center;font-size:34px;line-height:1.1;padding:0 12px;border-top:2px solid var(--linha)}.tab .r div{justify-content:flex-start;padding:0;color:var(--fraco);border-color:transparent}.tab .c div:first-child{border:0;font-weight:800;font-size:36px}
.m-frase main,.m-conversa main{justify-content:center}.m-chamada.falada main{top:230px;height:985px;gap:30px}.m-chamada.falada .chip{height:210px}.palco{position:relative;width:100%;height:470px}.palco canvas{position:absolute;left:50%;top:0;height:470px;transform:translateX(-50%);opacity:0}.gira{width:900px;height:640px;object-fit:contain;filter:drop-shadow(0 30px 30px rgba(2,6,40,.4))}.gira.pessoa{height:760px;margin-top:-10px}.m-frase main{top:225px;height:1000px;gap:20px}.frases{display:flex;flex-direction:column;gap:18px}.frases div{font-size:100px;line-height:1;font-weight:800;letter-spacing:-.035em}.frases .traco{color:var(--cor)}
.fluxo{width:100%;position:relative;display:flex;flex-direction:column;gap:34px}.fluxo .no{display:flex;align-items:center;gap:36px;position:relative}.fluxo .bola{width:170px;height:170px;flex:none;border-radius:44px;background:var(--vidro);border:2px solid var(--linha);display:grid;place-items:center;font-size:64px;font-weight:300}.fluxo .bola img{width:136px;height:136px;object-fit:contain}.fluxo b{font-size:50px;line-height:1.06}.fluxo p{font-size:34px;line-height:1.22;color:var(--fraco);margin-top:6px}.fluxo .liga{position:absolute;left:82px;top:-34px;width:6px;height:34px;background:#3fe0b0;border-radius:3px}
.conv{display:flex;flex-direction:column;gap:22px;width:100%}.fala{max-width:80%;padding:26px 34px;border-radius:38px;font-size:42px;line-height:1.24;align-self:flex-start;background:#fff;color:#04083a;border-bottom-left-radius:10px}.fala.neo{align-self:flex-end;background:#0b4dff;color:#fff;border-radius:38px 38px 10px 38px}.fala small{display:block;font-size:26px;font-weight:700;opacity:.7;margin-bottom:4px}section.claro .fala{border:2px solid #cfdaf6}
.m-chamada h1{font-size:118px;line-height:1}.m-chamada .chip{height:250px;align-self:flex-start;margin-left:-14px}.bloco{align-self:flex-start;background:#0b4dff;color:#fff;font-size:96px;line-height:1;font-weight:800;letter-spacing:-.03em;padding:18px 34px 24px;border-radius:20px}.botao{align-self:flex-start;position:relative}.botao span{display:block;background:#3fe0b0;color:#04083a;font-weight:800;font-size:54px;padding:28px 56px;border-radius:60px}.botao svg{position:absolute;right:-34px;bottom:-62px;width:92px}.tel{font-size:54px;font-weight:700}"""

JS = r"""const c1=x=>Math.min(1,Math.max(0,x)),es=[...document.querySelectorAll('section')].map(s=>({s,a:+s.dataset.a,b:+s.dataset.b,fim:s.dataset.fim==1,claro:s.classList.contains('claro'),es:[...s.querySelectorAll('[data-e]')].map(e=>({e,a:+e.dataset.e,m:e.dataset.m||'sobe'})),ls:[...s.querySelectorAll('[data-l]')].map(e=>({e,w:e.dataset.l.split(',').map(Number)}))}));
const mz=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// fundos animados: g já vem em 540 x 960; k é o acaso do vídeo; a(x) devolve a tinta com transparência x; m é o detalhe em menta
const DES={
 ondas(g,k,t,a,m){const n=16+k()*12|0,f=.004+k()*.006,h=40+k()*60,y0=960*(.25+k()*.4),p=k()*9;for(let i=0;i<n;i++){g.strokeStyle=i==(n>>1)?m(.55):a(.05+.13*i/n);g.lineWidth=1.4;g.beginPath();for(let x=-10;x<=550;x+=10)g.lineTo(x,y0+i*17+Math.sin(x*f+t*.7+i*.16+p)*h+Math.sin(x*f*2.3-t*.5+i*.1)*h*.3);g.stroke()}},
 conexoes(g,k,t,a,m){const n=46,ps=[];for(let i=0;i<n;i++){const x=k()*620,y=k()*1040,vx=(k()-.5)*26,vy=(k()-.5)*26;ps.push([((x+vx*t)%620+620)%620-40,((y+vy*t)%1040+1040)%1040-40,k()<.12])}for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){const d=Math.hypot(ps[i][0]-ps[j][0],ps[i][1]-ps[j][1]);if(d<130){g.strokeStyle=a(.26*(1-d/130));g.lineWidth=1.2;g.beginPath();g.moveTo(ps[i][0],ps[i][1]);g.lineTo(ps[j][0],ps[j][1]);g.stroke()}}for(const[x,y,q]of ps){g.fillStyle=q?m(.8):a(.45);g.beginPath();g.arc(x,y,q?4:2.6,0,7);g.fill()}},
 piso(g,k,t,a,m){const h=960*(.5+k()*.14),v=26+k()*20,cx=270+(k()-.5)*160;g.lineWidth=1.4;for(let i=-14;i<15;i++){g.strokeStyle=a(.13);g.beginPath();g.moveTo(cx+i*14,h);g.lineTo(cx+i*150,970);g.stroke()}for(let i=0;i<15;i++){const z=(i+(t*v/60)%1)/15,y=h+(960-h)*z*z;g.strokeStyle=a(.26*z);g.beginPath();g.moveTo(0,y);g.lineTo(540,y);g.stroke()}g.fillStyle=m(.6);g.fillRect(0,h-1,540,2)},
 circuito(g,k,t,a,m){for(let i=0;i<24;i++){let x=Math.round(k()*18)*30,y=Math.round(k()*32)*30;const p=[[x,y]];for(let j=0;j<4;j++){const d=k()*4|0,c=(1+(k()*3|0))*30;const e=[[1,0],[0,1],[1,1],[-1,1]][d];x+=e[0]*c;y+=e[1]*c;p.push([x,y])}g.strokeStyle=a(.17);g.lineWidth=2;g.beginPath();p.forEach(q=>g.lineTo(...q));g.stroke();for(const q of[p[0],p[4]]){g.fillStyle=a(.34);g.beginPath();g.arc(...q,4.5,0,7);g.fill()}const u=(t*(.25+k()*.3)+k())%1*4,j=Math.min(3,u|0),f=u-j;g.fillStyle=k()<.35?m(.95):a(.8);g.beginPath();g.arc(p[j][0]+(p[j+1][0]-p[j][0])*f,p[j][1]+(p[j+1][1]-p[j][1])*f,3.4,0,7);g.fill()}},
 pontos(g,k,t,a,m){const e=24+k()*8,cx=k()*540,cy=k()*960,f=.016+k()*.012;for(let y=e/2;y<960;y+=e)for(let x=e/2;x<540;x+=e){const s=(1+Math.sin(Math.hypot(x-cx,y-cy)*f-t*1.8))/2;g.fillStyle=s>.985?m(.7):a(.07+.26*s*s);g.beginPath();g.arc(x,y,1.2+2.8*s*s,0,7);g.fill()}},
 hexagonos(g,k,t,a,m){const R=34+k()*22,w=R*1.732;for(let j=-1;j<960/(R*1.5)+1;j++)for(let i=-1;i<540/w+1;i++){const x=i*w+(j&1?w/2:0),y=j*R*1.5,p=k()*6.3,b=Math.max(0,Math.sin(t*.9+p)),q=k();g.beginPath();for(let c=0;c<6;c++)g.lineTo(x+(R-3)*Math.sin(c*Math.PI/3),y+(R-3)*Math.cos(c*Math.PI/3));g.closePath();g.strokeStyle=a(.09);g.lineWidth=1.3;g.stroke();if(q<.22){g.fillStyle=q<.03?m(.3*b):a(.13*b);g.fill()}}},
 chuva(g,k,t,a,m){for(let i=0;i<54;i++){const x=(i+.5)*10,v=50+k()*130,l=50+k()*150,y=(k()*1200+v*t)%1200-120,c=k()<.09?m:a,q=g.createLinearGradient(0,y-l,0,y);q.addColorStop(0,c(0));q.addColorStop(1,c(.42));g.fillStyle=q;g.fillRect(x,y-l,1.8+k()*1.4,l)}},
 relevo(g,k,t,a,m){const cx=k()*540,cy=960*(.2+k()*.6),p=k()*9;for(let i=1;i<22;i++){g.strokeStyle=i%7?a(.13):m(.32);g.lineWidth=1.4;g.beginPath();for(let q=0;q<=72;q++){const w=q/72*6.283,r=i*31*(1+.16*Math.sin(3*w+p+t*.25+i*.1)+.1*Math.sin(5*w-p-t*.2+i*.17));g.lineTo(cx+r*Math.cos(w),cy+r*Math.sin(w))}g.stroke()}},
 feixes(g,k,t,a,m){const w=-.5-k()*.5;g.translate(270,480);g.rotate(w);for(let i=0;i<13;i++){const y=(k()-.5)*1300,h=16+k()*90,v=(k()-.5)*40,s=(1+Math.sin(t*.6+k()*6))/2,c=k()<.12?m:a,q=g.createLinearGradient(-700,0,700,0);q.addColorStop(0,c(0));q.addColorStop(.3+k()*.4,c(.05+.13*s));q.addColorStop(1,c(0));g.fillStyle=q;g.fillRect(-700,y+v*t*.4,1400,h)}},
 orbitas(g,k,t,a,m){const cx=270+(k()-.5)*200,cy=960*(.3+k()*.3),e=.35+k()*.5;g.translate(cx,cy);g.rotate(k()*3);for(let i=1;i<11;i++){const r=i*54;g.strokeStyle=a(.17-.008*i);g.lineWidth=1.4;g.beginPath();g.ellipse(0,0,r,r*e,0,0,7);g.stroke();for(let j=0;j<2;j++){const w=k()*6.3+t*(.5-.03*i)*(i&1?1:-1);g.fillStyle=k()<.3?m(.95):a(.6);g.beginPath();g.arc(r*Math.cos(w),r*e*Math.sin(w),3+k()*3,0,7);g.fill()}}}};
const fs=[...document.querySelectorAll('.fundo')].map(f=>({f,c:f.querySelector('canvas'),i:f.querySelector('img'),claro:f.classList.contains('claro')}));
function fundo(n,t,p,d){const o=fs[n];o.f.style.display='';o.f.style.opacity=p;if(o.i){const z=o.f.dataset.s%2?1.02+.08*t/d:1.1-.08*t/d;o.i.style.transform=`scale(${z})`;return}const g=o.c.getContext('2d');if(o.f.dataset.q){const q=qd[o.f.dataset.q],u=Math.min(q.length-1.001,Math.max(0,t/d*(q.length-1))),i=u|0;const j=Math.round(u);if(o.j!==j){o.j=j;esp.push(createImageBitmap(q[j]).then(b=>{g.drawImage(b,0,0,1080,1920);b.close()}))}return}g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,o.c.width,o.c.height);g.setTransform(o.c.width/540,0,0,o.c.height/960,0,0);DES[o.f.dataset.f](g,mz(+o.f.dataset.s),t+2,o.claro?x=>`rgba(30,80,210,${x*.8})`:x=>`rgba(130,170,255,${x*1.25})`,o.claro?x=>`rgba(0,170,125,${x*.7})`:x=>`rgba(63,224,176,${x})`)}
// quadros prontos: objeto que gira em ida e volta e cenário filmado
// o fundo filmado fica comprimido e só o quadro da vez é aberto: vídeo inteiro aberto não cabe na memória
const qd={};let esp=[];async function carrega(o){for(const k in o)qd[k]=document.querySelector(`.fundo[data-q="${k}"]`)?await Promise.all(o[k].map(u=>fetch(u).then(r=>r.blob()))):await Promise.all(o[k].map(async u=>{const i=new Image();i.src=u;await i.decode();return createImageBitmap(i)}))}
const gz=[...document.querySelectorAll('canvas[data-g]')].map(c=>({c,k:c.dataset.g,a:+c.dataset.a,b:+(c.dataset.b||1e9),s:c.closest('section')}));
function gira(t){for(const{c,k,a,b,s}of gz){if(s.style.display=='none')continue;if(c.dataset.b){const p=c1((t-a)/.3),f=c1((t-b+.18)/.18),z=p<1?.7+.3*(1+2.4*Math.pow(p-1,3)+1.4*Math.pow(p-1,2)):1;c.style.opacity=p*(1-f);c.style.transform=`translateX(-50%) scale(${z})`}const q=qd[k],u=(1-Math.cos(Math.max(0,t-a)*1.5+1.1))/2*(q.length-1),i=k[0]=='p'?Math.floor(Math.max(0,t-a)*15)%q.length:Math.round(u),g=c.getContext('2d');g.clearRect(0,0,c.width,c.height);const m=q[i],e=Math.min(c.width/m.width,c.height/m.height);g.drawImage(m,(c.width-m.width*e)/2,(c.height-m.height*e)/2,m.width*e,m.height*e)}}
// assistente original: esfera de pontos que ondula como voz
const vz=[...document.querySelectorAll('.voz')];
function esfera(c,t){const g=c.getContext('2d'),s=c.closest('section'),cl=s.classList.contains('claro'),n=900,R=235;g.clearRect(0,0,940,760);const h=g.createRadialGradient(470,380,20,470,380,370);h.addColorStop(0,cl?'rgba(11,77,255,.16)':'rgba(58,110,255,.5)');h.addColorStop(1,'rgba(11,77,255,0)');g.fillStyle=h;g.fillRect(0,0,940,760);const f=.55+.45*Math.abs(Math.sin(t*4.1)*Math.sin(t*2.3+1));for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,q=Math.sqrt(1-y*y),a=i*2.39996+t*.5,x=q*Math.cos(a),z=q*Math.sin(a),o=1+f*(.13*Math.sin(5*y+t*5)+.1*Math.sin(4*x-t*4)+.07*Math.sin(7*z+t*3)),e=1.25/(1.9-z*.55),p=(z+1)/2;g.fillStyle=o>1.13?`rgba(${cl?'0,170,125':'63,224,176'},${.25+.75*p})`:`rgba(${cl?'11,77,255':'150,185,255'},${.12+.8*p*p})`;g.beginPath();g.arc(470+x*R*o*e*1.25,380+y*R*o*e*1.25,1.2+3.2*p,0,7);g.fill()}}
async function pinta(t){esp=[];pintaTudo(t);await Promise.all(esp);gira(t);for(const c of vz)if(c.closest('section').style.display!='none')esfera(c,t)}
// ---------- movimento: tudo entra rápido e freia, com desfoque na direção da velocidade ----------
const Q=1/30,sai=x=>x<=0?0:x>=1?1:(1-Math.pow(2,-9*x))/(1-1/512),passa=x=>{x=c1(x);return x<.42?.5*Math.pow(x/.42,3):1-.5*Math.pow((1-x)/.58,3.4)};
const dfs=document.createElementNS('http://www.w3.org/2000/svg','svg');dfs.style.cssText='position:absolute;width:0;height:0';document.body.append(dfs);const feitos={};
// desfoque direcional: metade do caminho de um quadro, como obturador de 180 graus
function rastro(vx,vy,g=0){const r=v=>Math.round(Math.min(48,Math.abs(v)*.24)),x=Math.max(r(vx),Math.round(g)),y=Math.max(r(vy),Math.round(g));if(x+y<2)return'';const k=x+'_'+y;if(!feitos[k]){feitos[k]=1;dfs.insertAdjacentHTML('beforeend',`<filter id="r${k}" x="-${x>20?20:10}%" y="-${y>20?20:10}%" width="${x>20?140:120}%" height="${y>20?140:120}%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${x} ${y}"/></filter>`)}return`url(#r${k})`}
// letras do título entram uma por uma, cada uma antes de a outra parar
for(const s of es)for(const o of s.es)if(o.e.tagName=='H1'){const ls=[];const w=document.createTreeWalker(o.e,4),ns=[];while(w.nextNode())ns.push(w.currentNode);for(const n of ns){const f=document.createDocumentFragment();for(const p of n.textContent.split(/(\s+)/)){if(!p)continue;if(/^\s+$/.test(p)){f.append(p);continue}const b=document.createElement('span');b.style.cssText='display:inline-block;white-space:nowrap';for(const c of p){const l=document.createElement('span');l.style.display='inline-block';l.textContent=c;b.append(l);ls.push(l)}f.append(b)}n.replaceWith(f)}o.ls=ls;o.d=Math.min(.022,.42/ls.length)}
// mola com volume constante: o que ganha de largura perde de altura
const mola=(u,f,q)=>u<0?0:Math.exp(-u*q)*Math.cos(u*f);
function pose(m,u){if(u<0)return[0,0,1,1,0];let k,z;switch(m){
 case'salta':{const T=.22;if(u<T){k=u/T;z=.16*k;return[0,-560*(1-k*k),1-z*.6,1+z,c1(k*4)]}const w=u-T;z=-.24*mola(w,19,8);const pulo=-46*Math.abs(Math.sin(w*9.5))*Math.exp(-w*6.5);return[0,pulo+Math.sin(w*1.7)*9*(1-Math.exp(-w*1.5)),1-z*.7,1+z,1]}
 case'pop':{k=1-mola(u,15,9);z=.12*mola(u,15,9)*Math.min(1,u*20);return[0,(1-sai(u/.4))*40,Math.max(.01,.35+.65*k)+z,Math.max(.01,.35+.65*k)-z,c1(u*12)]}
 case'lado':k=sai(u/.5);return[(1-k)*-260,0,1,1,c1(u*7)];
 case'cursor':k=passa(u/.6);z=1-.18*Math.max(0,1-Math.abs(u-.62)/.12);return[(1-k)*300,(1-k)*380,z,z,c1(u*8)];
 default:k=sai(u/.5);return[0,(1-k)*110,1,1,c1(u*7)]}}
const BASE={salta:'50% 100%',pop:'0 100%',cursor:'20% 10%'};
const poe=(e,p,b,g=0)=>{e.style.opacity=p[4];e.style.transform=`translate(${p[0]}px,${p[1]}px) scale(${p[2]},${p[3]})`;e.style.filter=p[4]?rastro(p[0]-b[0],p[1]-b[1],g):''};
function conteudo(n,t){const s=es[n],u=es[n+1],q=s.fim||u?0:c1((t-s.b+.2)/.2);
 for(const o of s.es){const m=o.m,p=pose(m,t-o.a),b=pose(m,t-o.a-Q);if(o.ls){o.e.style.opacity=1-q;o.ls.forEach((l,i)=>{const w=t-o.a-i*o.d,k=sai(w/.45),j=sai((w-Q)/.45);poe(l,[(1-k)*46,(1-k)*16,1,1,c1(w*9)],[(1-j)*46,(1-j)*16],(1-k)*9)});continue}
  if(q){p[1]-=q*q*60;p[4]*=1-q}if(BASE[m])o.e.style.transformOrigin=o.e.classList.contains('neo')?'100% 100%':m=='pop'&&!o.e.classList.contains('fala')?'50% 60%':BASE[m];poe(o.e,p,b,q*8)}
 for(const {e,w} of s.ls){const k=sai((t-w[0])/.3)*(1-sai((t-w[1])/.3)),z=t>w[0]&&t<w[1]?.035*mola(t-w[0],18,8):0;e.style.transform=`translateY(${-24*k}px) scale(${1+z},${1-z})`;e.style.boxShadow=`0 0 0 ${5*k}px #3fe0b0`;e.style.filter=k>.01?`brightness(${1+.16*k})`:''}
 for(const e of s.s.querySelectorAll('[data-p]')){const w=t-+e.dataset.p,z=w<0?0:-.13*mola(w,17,7)*Math.min(1,w*25+.4);e.style.transform=`scale(${1-z*.5},${1+z})`;e.style.boxShadow=w>0&&w<.7?`0 0 0 ${60*sai(w/.7)}px rgba(63,224,176,${.5*(1-w/.7)})`:''}
 // a tela nunca para: nos cartões, a câmera segue chegando perto devagar
 if(!/m-(acao|vitrine)/.test(s.s.className)){const m=s.s.querySelector('main');m.style.transform=`scale(${1+.022*(t-s.a)/(s.b-s.a)})`}}
const tinta=document.querySelector('.tinta');
function camada(n,t,z,o){const s=es[n],f=fs[n].f;s.s.style.display='';fundo(n,Math.max(0,t-s.a),1,s.b-s.a);conteudo(n,t);for(const e of[f,s.s]){e.style.zIndex=z+(e==f?0:1);e.style.transform=o.tr||'';e.style.filter=o.fi||'';e.style.webkitMaskImage=o.ma||'none';e.style.borderRadius=o.ra||'';e.style.opacity=o.op??1;e.style.transformOrigin=o.or||'50% 50%'}}
function mostraTinta(ma,z){tinta.style.display=ma?'block':'none';tinta.style.zIndex=z;tinta.style.webkitMaskImage=ma||'none'}
const roda=(cx,cy,r,d)=>`radial-gradient(circle at ${cx}px ${cy}px,#000 ${Math.max(0,r-d)}px,transparent ${Math.max(1,r+d)}px)`;
function pintaTudo(t){for(const o of fs)o.f.style.display='none';for(const s of es)s.s.style.display='none';mostraTinta('');
 let n=es.findIndex(s=>t>=s.a-1e-6&&t<s.b-1e-6);if(n<0)n=t<es[0].a?0:es.length-1;
 if(es[n+1]&&es[n+1].s.dataset.x!='corte'&&t>=es[n+1].a-ANTES)n++;const s=es[n],x=s.s.dataset.x,L=+s.s.dataset.y;
 if(n&&x=='corte'){const u=t-s.a,k=sai(u/.4);return camada(n,t,3,{tr:`scale(${1.13-.13*k})`,fi:rastro(0,0,(1-k)*9)})}
 const p=(t-s.a+ANTES)/(ANTES+DEPOIS);if(!n||p>=1)return camada(n,t,3,{});
 const e=passa(p),d=e-passa(p-Q/(ANTES+DEPOIS)),v=n-1;
 if(x=='empurra'||x=='sobe'){const h=x=='empurra',T=h?1080:1920,D=h?L:1,g=(q)=>h?`translateX(${q}px)`:`translateY(${q}px)`,r=h?rastro(d*T,0):rastro(0,d*T);camada(v,t,0,{tr:g(-e*T*D),fi:r});return camada(n,t,3,{tr:g((1-e)*T*D),fi:r})}
 if(x=='circulo'){const cx=540+L*250,cy=760,R=1560;camada(v,t,0,{tr:`scale(${1+.08*e})`,fi:rastro(0,0,e*10)});mostraTinta(roda(cx,cy,R*passa(p+.13),8+d*150),2);return camada(n,t,3,{ma:roda(cx,cy,R*e,6+d*150)})}
 if(x=='cortina'){const y=q=>1920-(1920+260)*q+3000,R=3000;camada(v,t,0,{tr:`translateY(${-190*e}px)`,fi:rastro(0,190*d)});mostraTinta(roda(540+L*300,y(passa(p+.13)),R,4+d*110),2);return camada(n,t,3,{ma:roda(540+L*300,y(e),R,4+d*110)})}
 if(x=='mergulho'){const z=1+1.5*e;camada(n,t,0,{tr:`scale(${1.12-.12*e})`,fi:rastro(0,0,(1-e)*16)});return camada(v,t,3,{tr:`scale(${z})`,fi:rastro(0,0,Math.min(22,d*110)),op:1-c1((e-.3)/.5),or:'50% 42%'})}
 // encolhe: a cena anterior vira um cartão, amassa e some
 const z=Math.max(.001,1-e),q=.1*Math.sin(Math.PI*c1((p-.35)/.65));camada(n,t,0,{tr:`scale(${1.1-.1*e})`,fi:rastro(0,0,(1-e)*8)});camada(v,t,3,{tr:`scale(${z*(1-q)},${z*(1+q)})`,ra:'90px',fi:rastro(0,0,Math.min(14,d*70)),op:p>.97?0:1,or:`${50+L*6}% 40%`})}"""

CERTO = '<div class="ok"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13l5 5L20 6"/></svg></div>'
SETA = '<svg data-e="{}" data-m="cursor" viewBox="0 0 24 24" fill="#fff" stroke="#04083a" stroke-width="1.6" stroke-linejoin="round"><path d="M5 2l14 12-7 .8 4 7-3 1.5-4-7L5 21z"/></svg>'


def _cena(c, ac, trilha, t0, ultima):
    """c: modelo, tom, titulo, texto, objeto, foto, numero, itens (cada um com t), o e f em segundos."""
    a, b = c["o"] - t0, c["f"] - t0
    m = c.get("modelo", "destaque")
    if m not in MODELOS:
        raise SystemExit(f"Modelo de cena desconhecido: {m}. Existem: {', '.join(MODELOS)}.")
    its = c.get("itens") or []
    lim = {"colunas": (2, 4), "painel": (1, 5), "lista": (2, 5), "tabela": (2, 3), "frase": (1, 5), "fluxo": (2, 4), "conversa": (2, 5)}.get(m)
    if lim and not lim[0] <= len(its) <= lim[1]:
        raise SystemExit(f'Cena "{m}" pede de {lim[0]} a {lim[1]} itens; recebeu {len(its)}.')
    img = lambda n, k="obj": f'<img class="{k}" src="{ac.imagem(n)}">'
    e = lambda t, mov="sobe": f'data-e="{t:.3f}" data-m="{mov}"'
    ts = [i["t"] - t0 for i in its]
    ate = ts[1:] + [b + 9]
    solto = [x for x in [c.get("objeto"), *(i.get("objeto") for i in its)] if x and PESSOA.match(x)]
    if solto:
        raise SystemExit(f'{solto[0]} está solto na tela. Pessoa entra dentro do ambiente: modelo "acao", com "quem" e "fundo".')
    h = ""
    if trilha and c.get("passo"):
        k = c["passo"]
        h += f'<div class="trilha{" muitos" if len(trilha) > 4 else ""}">' + "".join(f'<span class="{"on" if j == k else "foi" if j < k else ""}">{tx(x)}</span>' for j, x in enumerate(trilha, 1)) + "</div>"
    if m == "chamada":
        h += f'<img class="chip" {e(a, "salta")} src="{dado(ATIVOS / "logo.png")}">'
    if c.get("numero"):
        h += f'<div class="n" {e(a)}>{tx(c["numero"])}</div>'
    if c.get("titulo"):
        h += f'<h1 {e(a + .04)}>{tx(c["titulo"])}</h1>'
    if c.get("texto"):
        h += f'<p class="sub" {e(a + .16)}>{tx(c["texto"])}</p>'
    if m == "destaque":
        v = f'<img class="foto" {e(a + .2)} src="{ac.foto(c["foto"])}">' if c.get("foto") else f'<div {e(a + .2, "salta")}><canvas class="gira{" pessoa" if PESSOA.match(c["objeto"]) else ""}" width="900" height="{760 if PESSOA.match(c["objeto"]) else 640}" data-a="{a:.3f}" data-g="{ac.quadros(c["objeto"])}"></canvas></div>' if c.get("objeto") else ""
        if not v:
            raise SystemExit('Cena "destaque" precisa de objeto ou foto.')
        h += f'<div class="corpo">{v}</div>'
    elif m == "colunas":
        h += '<div class="corpo"><div class="cols">' + "".join(f'<div {e(a + .06 + .07 * k, "pop")}><div class="col" style="background:linear-gradient({AZUIS[k]},#04083a 135%)" data-l="{ts[k]:.3f},{ate[k]:.3f}"><i>{k + 1:02d}</i>{img(i["objeto"], "") if i.get("objeto") else ""}<div><b>{tx(i["titulo"])}</b>{"<p>" + tx(i["texto"]) + "</p>" if i.get("texto") else ""}</div></div></div>' for k, i in enumerate(its)) + "</div></div>"
    elif m == "painel":
        cab = f'<header><span>{tx(c.get("cabecalho", "NEO TECH"))}</span>{"<em>" + tx(c["selo"]) + "</em>" if c.get("selo") else ""}</header>'
        h += f'<div class="corpo{" compainel" if c.get("objeto") else ""}"><div class="painel" {e(a + .15)}>{cab}' + "".join(f'<div class="lin" {e(ts[k], "lado")}>{CERTO}<div><b>{tx(i["titulo"])}</b>{"<p>" + tx(i["texto"]) + "</p>" if i.get("texto") else ""}</div></div>' for k, i in enumerate(its)) + "</div>" + (f'<div class="obj" {e(a + .3, "salta")} style="filter:none">{img(c["objeto"], "obj2")}</div>' if c.get("objeto") else "") + "</div>"
    elif m == "lista":
        h += '<div class="corpo"><div class="itens">' + "".join(f'<div class="item" {e(ts[k], "lado")}>' + (img(i["objeto"], "") if i.get("objeto") else f'<span class="k">{k + 1:02d}</span>') + f'<div><b>{tx(i["titulo"])}</b>{"<p>" + tx(i["texto"]) + "</p>" if i.get("texto") else ""}</div></div>' for k, i in enumerate(its)) + "</div></div>"
    elif m == "acao":
        pass
    elif m == "vitrine":
        if (c.get("fundo") or "").split(":")[0] not in CENARIOS and not (c.get("fundo") or "").split(":")[0].endswith(PROJETO):
            raise SystemExit('Cena "vitrine" mostra o cenário inteiro: escolha um cenário em "fundo".')
    elif m == "assistente":
        h += f'<div class="corpo"><canvas class="voz" width="940" height="760" {e(a + .15, "pop")}></canvas></div>'
    elif m == "frase":
        ob = [(k, i["objeto"]) for k, i in enumerate(its) if i.get("objeto")]
        if not ob:
            raise SystemExit(f'Cena "frase" ({its[0]["titulo"]}) está só com texto: ponha "objeto" em pelo menos uma linha.')
        fim = [ts[k] for k, _ in ob[1:]] + [b]
        h += '<div class="palco">' + "".join(f'<canvas width="700" height="470" data-g="{ac.quadros(n, True)}" data-a="{ts[k]:.3f}" data-b="{fim[j]:.3f}"></canvas>' for j, (k, n) in enumerate(ob)) + '</div><div class="frases">' + "".join(f'<div {e(ts[k], "sobe" if k % 2 else "lado")}>{tx(i["titulo"])}</div>' for k, i in enumerate(its)) + "</div>"
    elif m == "fluxo":
        h += '<div class="corpo"><div class="fluxo">' + "".join(f'<div class="no">{f"""<i class="liga" {e(ts[k])}></i>""" if k else ""}<div class="bola" {e(ts[k], "pop")}>{img(i["objeto"], "") if i.get("objeto") else k + 1}</div><div {e(ts[k] + .1, "lado")}><b>{tx(i["titulo"])}</b>{"<p>" + tx(i["texto"]) + "</p>" if i.get("texto") else ""}</div></div>' for k, i in enumerate(its)) + "</div></div>"
    elif m == "conversa":
        h += '<div class="conv">' + "".join(f'<div class="fala{" neo" if i.get("quem") == "neo" else ""}" {e(ts[k], "pop")}><small>{"NEO TECH" if i.get("quem") == "neo" else tx(i.get("quem", "Cliente"))}</small>{tx(i["titulo"])}</div>' for k, i in enumerate(its)) + "</div>"
    elif m == "tabela":
        ls = c.get("linhas") or []
        if not 2 <= len(ls) <= 5 or any(len(i.get("valores", [])) != len(ls) for i in its):
            raise SystemExit('Cena "tabela" pede "linhas" (2 a 5) e, em cada item, "valores" na mesma quantidade.')
        h += f'<div class="corpo"><div class="tab"><div class="c r" {e(a + .12)}><div></div>' + "".join(f"<div>{tx(x)}</div>" for x in ls) + "</div>" + "".join(f'<div style="flex:1.15" {e(a + .2 + .07 * k)}><div class="c" data-l="{ts[k]:.3f},{ate[k]:.3f}"><div>{tx(i["titulo"])}</div>' + "".join(f"<div>{tx(x)}</div>" for x in i["valores"]) + "</div></div>" for k, i in enumerate(its)) + "</div></div>"
    else:
        if c.get("bloco"):
            h += f'<div class="bloco" {e(a + .4, "lado")}>{tx(c["bloco"])}</div>'
        h += f'<div class="botao"><span data-p="{a + 1.42:.3f}" {e(a + .55, "pop")}>{tx(c.get("acao", "Chame no WhatsApp"))}</span>{SETA.format(f"{a + .8:.3f}")}</div><div class="tel" {e(a + .65)}>(22) 98159-5324</div>'
    cred = f'<div class="credito" {e(a + .3)}>Imagem: {tx(c["credito"])}</div>' if c.get("credito") else ""
    meio = "" if c.get("numero") or m in ("chamada", "painel", "frase") else " meio"
    return f'<section class="m-{m}{" falada" if c.get("de") is not None else ""}{meio}{" claro" if c.get("tom") == "claro" else ""}" data-a="{a:.4f}" data-b="{b:.4f}" data-fim="{int(ultima)}" data-x="{c.get("_passa", "corte")}" data-y="{c.get("_lado", 1)}"><main>{h}</main>{cred}</section>'


def filma(nav, cenas, ac, trilha, saida, previa):
    """Grava uma sequência de cenas coladas em um só arquivo, quadro a quadro."""
    t0, dur = cenas[0]["o"], cenas[-1]["f"] - cenas[0]["o"]
    fps = FPS // 2 if previa else FPS
    pg = nav.new_page(viewport={"width": W, "height": H}, device_scale_factor=.5 if previa else 1)
    css = CSS.replace("FONTE", dado(ATIVOS / "figtree.woff2")) + ".compainel div.obj{max-width:none;max-height:none}.obj2{display:block;max-width:380px;max-height:400px;object-fit:contain;filter:drop-shadow(0 24px 22px rgba(2,6,40,.35))}"
    corpo = "".join(_cena(c, ac, trilha, t0, c is cenas[-1]) for c in cenas)
    fundos = ""
    for c in cenas:
        claro = c.get("tom") == "claro"
        t, v = ac.fundo(c.get("fundo"), claro, c["f"] - c["o"], c.get("modelo") in ("vitrine", "acao"), previa, {k: c[k] for k in ("quem", "tela", "aparelho", "plano") if c.get(k)} if c.get("modelo") == "acao" else None)
        fundos += f'<div class="fundo{" claro" if claro else ""}{" vitrine" if c.get("modelo") in ("vitrine", "acao") and c.get("titulo") else " viva" if c.get("modelo") in ("vitrine", "acao") else f' sala{" leve" if c.get("modelo") in ("destaque", "colunas", "painel", "lista") else ""}' if (c.get("fundo") or "").split(":")[0] in AMBIENTES or (c.get("fundo") or "").split(":")[0].endswith(PROJETO) else ""}" data-f="{v if t == "animado" else ""}" data-q="{ac.junta(v) if t == "filme" else ""}" data-s="{int(ac.semente, 16) % 99991 + ac.vez * 7}">' + ('<canvas width="1080" height="1920"></canvas>' if t == "animado" else '<canvas width="1080" height="1920"></canvas><div class="veu"></div>' if t == "filme" else f'<img src="{v}"><div class="veu"></div>') + "</div>"
    pg.set_content(f'<meta charset="utf-8"><style>{css}</style>{fundos}<div class="tinta"></div>{corpo}')
    pg.evaluate("Promise.all([document.fonts.load('800 40px Figtree'),...[...document.images].map(i=>i.decode())])")
    ruim = pg.evaluate("""[...document.querySelectorAll('section')].map((s,k)=>{const m=s.querySelector('main'),c=s.querySelector('.corpo'),x=c&&c.firstElementChild;return m.scrollHeight>m.clientHeight+4||m.scrollWidth>m.clientWidth+30||(c&&[...c.children].some(f=>f.offsetHeight>c.clientHeight+4))||[...s.querySelectorAll('.col,.tab .c div,.trilha')].some(f=>f.scrollHeight>f.clientHeight+4||f.scrollWidth>f.clientWidth+4)?k+1:0}).filter(Boolean)""")
    if ruim:
        raise SystemExit("O texto não coube na cena " + ", ".join(f'"{cenas[k - 1].get("titulo", k)}"' for k in ruim) + ". Corte palavras ou itens.")
    pg.add_script_tag(content=f"const ANTES={ANTES},DEPOIS={DEPOIS};" + JS)
    for k, q in ac.lotes.items():
        pg.evaluate('([k, q]) => carrega({[k]: q})', [k, q])
    ac.lotes.clear()
    cdp = pg.context.new_cdp_session(pg)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(fps), "-i", "-", "-vf", f"scale={W}:{H}:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,fps={FPS},format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", str(saida)], stdin=subprocess.PIPE)
    for k in range(round(dur * fps)):
        pg.evaluate(f"pinta({k / fps:.5f})")
        p.stdin.write(base64.b64decode(cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93, "optimizeForSpeed": True})["data"]))
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg não gravou as cenas.")
    pg.close()
