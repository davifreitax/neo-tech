// RASCUNHO de cena com um PNG por item. Reescreva para o conceito do negócio.
import {gsap,$,$$,calmo,cel,limita,topoDe,rolagem,mundo,mudaMundo,criaMundo,rajada,estado,objetoPNG,textos,sequencia,aperta,passagem,botaoSom,toca} from './motor.js';
import {ITENS,MUNDOS} from './dados.js';
const T=Math.PI*2,fundo=criaMundo($('#mundo')),imgs=ITENS.map(i=>i.img).filter(Boolean),obj=imgs.length?objetoPNG($('#objeto'),imgs):null;
const intro={y:calmo?0:-1.4,sx:1,sy:1};let q=[],M={},ativo=-1,virada=null;
$('#fichas').innerHTML=ITENS.map(i=>`<article class="ficha"><h3>${i.nome}</h3><p>${i.texto}</p></article>`).join('');
function mede(){fundo.mede();virada?.mede();const v=innerHeight,d=$('#destaques'),c=cel(),N=ITENS.length;M={v,a:topoDe(d),l:d.offsetHeight-v,c:topoDe($('#convite'))};M.p=M.l/N;
 const A=c?{x:0,y:-.02,h:.42,rz:.08}:{x:.2,y:-.02,h:.72,rz:.06},B=c?{x:0,y:.14,h:.46,rz:0}:{x:.16,y:0,h:.78,rz:0};
 q=[{s:0,...A,ry:0},{s:M.a,...B,ry:0}];for(let i=1;i<N;i++)q.push({s:M.a+M.p*(i-.22),...B,ry:Math.PI*(i-1)},{s:M.a+M.p*(i+.22),...B,ry:Math.PI*i});
 q.push({s:M.a+M.l,...B,ry:Math.PI*(N-1)},{s:M.c-v*.35,x:B.x,y:1.3,h:B.h,rz:-.3,ry:Math.PI*(N-1)})}
function mostra(i){if(i==ativo)return;const f=$$('.ficha');if(f[ativo])gsap.to(f[ativo],{autoAlpha:0,y:-30,duration:.35,overwrite:true});ativo=i;if(f[i]){gsap.set(f[i],{autoAlpha:1,y:0,overwrite:true});sequencia(f[i].children,{passo:.09,atraso:.08});toca('empurra')}}
function quadro(t,dt){const y=scrollY,e=estado(q,y),i=limita(Math.round(e.ry/Math.PI),0,ITENS.length-1);obj?.mostra(i);mostra(y>M.a-M.v*.3&&y<M.a+M.l+M.v*.2?i:-1);mudaMundo(MUNDOS[ITENS[i].mundo]);
 virada?.desenha();obj?.desenha(e,t,dt,intro);if(!window.__SKIP)fundo.desenha(t)}
botaoSom($('#som'));aperta($('#gesto'));
$('#gesto').addEventListener('click',()=>{rajada();toca('pop');if(!calmo)gsap.timeline().to(intro,{sy:.94,sx:1.04,duration:.1}).to(intro,{sy:1,sx:1,duration:.7,ease:'elastic.out(1,.5)'})});
window.__pronto=(async()=>{await document.fonts.ready;rolagem();mudaMundo(MUNDOS[ITENS[0].mundo]);virada=passagem($('#convite'),{cor:'#3a5a80',x:.5,y:.6});mede();new ResizeObserver(mede).observe($('main'));addEventListener('resize',mede);textos();gsap.ticker.add((t,d)=>quadro(t,d));
 if(!calmo){mundo.forca=0;gsap.to(mundo,{forca:1,duration:2});gsap.to(intro,{y:0,duration:1.9,ease:'entra',delay:.4});gsap.delayedCall(1.7,rajada)}})();
