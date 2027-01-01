// Mecânica reaproveitável. Troque o desenho do shader e os quadros-chave, não a estrutura.
import gsap from 'gsap';import {SplitText} from 'gsap/SplitText';import Lenis from 'lenis';
gsap.registerPlugin(SplitText);
export {gsap,SplitText};
export const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
export const REC=!!window.__REC,reduzido=matchMedia('(prefers-reduced-motion:reduce)').matches,guarda=(k,v)=>{try{return v===undefined?localStorage.getItem(k):localStorage.setItem(k,v)}catch{return null}},calmo=reduzido&&guarda('anima')!='1',cel=()=>innerWidth<=760;
export const limita=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mistura=(a,b,t)=>a+(b-a)*t,suave=t=>.5-.5*Math.cos(Math.PI*t);
export const topoDe=e=>e.getBoundingClientRect().top+scrollY;

/* rolagem */
export let lenis=null;
export function rolagem(){history.scrollRestoration='manual';avisoMovimento();if(REC||calmo)return;lenis=new Lenis({lerp:.095});gsap.ticker.add(t=>lenis.raf(t*1000));gsap.ticker.lagSmoothing(0)}
export const vaiPara=y=>lenis?lenis.scrollTo(y,{duration:1.6}):scrollTo(0,typeof y=='number'?y:topoDe(y));

/* Aparelho com animações desligadas: a página abre parada, e um botão deixa a pessoa ligar (e desligar de novo). */
function avisoMovimento(){if(!reduzido||REC)return;const b=document.createElement('button');b.type='button';b.className='liga-movimento';b.textContent=calmo?'Ver com animações':'Parar animações';b.onclick=()=>{guarda('anima',calmo?'1':'0');location.reload()};document.body.append(b)}

/* mundo: três cores que mudam juntas no fundo e na interface (--fundo --meio --luz) */
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
export const mundo={fundo:null,meio:null,luz:null,x:.5,y:.55,forca:1,rajada:0,foco:1};let atual=null;
export function mudaMundo(m,d=1.6){if(m===atual)return;atual=m;for(const k of['fundo','meio','luz']){const a=rgb(m[k]);if(!mundo[k]){mundo[k]=a;tinge();continue}
 gsap.to(mundo[k],{0:a[0],1:a[1],2:a[2],duration:d,ease:'sine.inOut',overwrite:true,onUpdate:tinge})}}
function tinge(){for(const k of['fundo','meio','luz'])if(mundo[k])document.documentElement.style.setProperty('--'+k,'#'+mundo[k].map(v=>Math.round(limita(v)*255).toString(16).padStart(2,'0')).join(''))}
// Desenho padrão: névoa. Reescreva o corpo de cor() para água, linhas, grãos, papel, céu...
export const NEVOA=`float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(h(i),h(i+vec2(1,0)),q.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),q.x),q.y);}
float b(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return v;}
vec3 cor(vec2 u,vec2 p,float foco){vec2 q=p*1.35-vec2(0.,rola);float w=b(q+vec2(t*.035,-t*.05)),v=b(q+vec2(w*1.7-t*.02,w*1.3-t*.06)+3.);
 vec3 c=fundo*(.55+.5*u.y);c=mix(c,meio,clamp(smoothstep(.36,.86,v)*(.3+.85*foco)*forca+rajada*foco*.35,0.,1.));
 return c+luz*(pow(foco,3.)*.3*forca+smoothstep(.62,.95,v)*foco*.22+rajada*foco*foco*.22)+(h(gl_FragCoord.xy+fract(t))-.5)*.012;}`;
export function criaMundo(cv,desenho=NEVOA){const g=cv.getContext('webgl',{alpha:false,antialias:false});if(!g)return{mede(){},desenha(){}};
 const p=g.createProgram(),sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(o));g.attachShader(p,o)};
 sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}');
 sh(g.FRAGMENT_SHADER,`precision highp float;uniform vec2 r,m;uniform float t,rola,forca,rajada,brilho;uniform vec3 fundo,meio,luz;${desenho}
 void main(){vec2 u=gl_FragCoord.xy/r,k=vec2(r.x/r.y,1.),p=(u-.5)*k;float d=length(p-(m-.5)*k);gl_FragColor=vec4(cor(u,p,exp(-d*d*2.6)*brilho),1.);}`);
 g.linkProgram(p);g.useProgram(p);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const l=g.getAttribLocation(p,'a');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
 const U=k=>g.getUniformLocation(p,k),u={};for(const k of['r','m','t','rola','forca','rajada','brilho','fundo','meio','luz'])u[k]=U(k);
 return{mede(){const k=cel()?2:3.2;cv.width=Math.ceil(innerWidth/k);cv.height=Math.ceil(innerHeight/k);g.viewport(0,0,cv.width,cv.height)},
 desenha(t){g.uniform2f(u.r,cv.width,cv.height);g.uniform2f(u.m,mundo.x,mundo.y);g.uniform1f(u.t,t+40);g.uniform1f(u.rola,scrollY/innerHeight*.32);g.uniform1f(u.forca,mundo.forca);g.uniform1f(u.rajada,mundo.rajada);g.uniform1f(u.brilho,mundo.foco);for(const k of['fundo','meio','luz'])g.uniform3fv(u[k],mundo[k]);g.drawArrays(g.TRIANGLES,0,3)}}}
export const rajada=()=>calmo||gsap.timeline().to(mundo,{rajada:1,duration:.35,ease:'power2.out'}).to(mundo,{rajada:0,duration:2.2,ease:'sine.inOut'});

/* quadros-chave: [{s,x,y,h,ry,rz}] em ordem de s (px de rolagem) */
export function estado(q,s){let i=0;while(i<q.length-1&&s>q[i+1].s)i++;const a=q[i],b=q[i+1]||a;if(a===b)return{...a};const t=suave(limita((s-a.s)/(b.s-a.s))),o={};for(const k in a)if(k!='s')o[k]=mistura(a[k],b[k]??a[k],t);return o}

/* protagonista em PNG/WebP com volume. imgs: lista de endereços; mostra(i) troca */
export function objetoPNG(el,imgs){el.innerHTML=`<div class="sombra"></div><div class="corpo"><img alt="" src="${imgs[0]}"><div class="brilho"></div></div>`;
 const es=esticador(),corpo=el.querySelector('.corpo'),im=el.querySelector('img'),br=el.querySelector('.brilho'),so=el.querySelector('.sombra');let i=-1,px=0,py=0,tx=0,ty=0;
 imgs.forEach(s=>{new Image().src=s});addEventListener('pointermove',e=>{tx=e.clientX/innerWidth*2-1;ty=e.clientY/innerHeight*2-1},{passive:true});
 const mostra=n=>{if(n==i||!imgs[n])return;i=n;im.src=imgs[n];br.style.maskImage=br.style.webkitMaskImage=`url("${imgs[n]}")`;br.style.maskSize=br.style.webkitMaskSize='100% 100%'};mostra(0);
 return{mostra,desenha(e,t,dt,extra={}){const s=Math.min(dt/1000,.05),k=1-Math.exp(-s*4);px+=(tx-px)*k;py+=(ty-py)*k;const V=innerHeight,h=e.h*V,y=e.y+(extra.y||0),vis=Math.abs(y)<1.2;el.style.visibility=vis?'visible':'hidden';
  mundo.x+=((vis?.5+e.x:.5)-mundo.x)*.08;mundo.y+=((vis?limita(.55+y,.2,.9):.5)-mundo.y)*.08;mundo.foco+=((vis?1:.5)-mundo.foco)*.05;if(!vis)return;
  const c=Math.cos(e.ry),largura=Math.max(.04,Math.abs(c)),b=calmo?0:Math.sin(t*1.1)*.006,[ex,ey]=es(-y*V,dt);
  el.style.transform=`translate(${e.x*innerWidth}px,${-(y+b)*V}px)`;corpo.style.height=h+'px';
  corpo.style.transform=`translate(-50%,-50%) perspective(1400px) rotateX(${-py*6}deg) rotateY(${px*8}deg) rotate(${e.rz*57.3}deg) scale(${largura*(extra.sx||1)*ex},${(extra.sy||1)*ey})`;
  const g=50+Math.sin(e.ry)*90+px*30;br.style.background=`linear-gradient(105deg,transparent ${g-22}%,#ffffff40 ${g}%,transparent ${g+16}%)`;
  so.style.cssText+=`;width:${h*.34*largura}px;height:${h*.06}px;transform:translate(-50%,${h*.5}px)`}}}

/* textos */
export function textos(){if(calmo)return;const o=new IntersectionObserver(l=>l.forEach(e=>{if(e.isIntersecting){o.unobserve(e.target);gsap.to(e.target._c,{yPercent:0,rotate:0,duration:1.2,ease:'power4.out',stagger:.022})}}),{rootMargin:'0px 0px -14% 0px'});
 $$('.sobe').forEach(e=>{e._c=new SplitText(e,{type:'words,chars'}).chars;gsap.set(e._c,{yPercent:120,rotate:8});o.observe(e)})}

/* ---------- as cinco regras: freio, rastro, sobreposição, peso e som ---------- */
// 1. freio: 'entra' chega rápido e pousa; 'passa' serve para troca de cena; 'sai' é a metade do tempo da entrada
gsap.registerEase('entra',x=>x>=1?1:(1-Math.pow(2,-9*x))/(1-1/512));
gsap.registerEase('passa',x=>x<.42?.5*Math.pow(x/.42,3):1-.5*Math.pow((1-x)/.58,3.4));
// 4. peso: estica na direção em que corre e amassa ao parar, sempre com a mesma área. Devolve [largura, altura].
export function esticador(max=.13){let a=null,e=0,ve=0;return(y,dt)=>{const s=Math.min(dt/1000,.05);if(a===null||calmo||!s){a=y;return[1,1]}const v=(y-a)/s/innerHeight;a=y;const alvo=limita(Math.abs(v)*.05,0,max);
 for(let i=0;i<4;i++){ve+=((alvo-e)*260-ve*17)*s/4;e+=ve*s/4}e=limita(e,-max,max);return[1/(1+e),1+e]}}
// cai de cima, amassa no chão e assenta
export function quica(el,{altura=innerHeight*.5,atraso=0,som=true}={}){if(calmo)return;return gsap.timeline({delay:atraso}).set(el,{transformOrigin:'50% 100%'}).fromTo(el,{y:-altura,scaleX:.92,scaleY:1.09,autoAlpha:0},{y:0,duration:.34,ease:'power2.in'}).to(el,{autoAlpha:1,duration:.08},0)
 .add(()=>{if(som)toca('cai')}).to(el,{scaleX:1.13,scaleY:.8,duration:.07,ease:'power2.out'}).to(el,{scaleX:1,scaleY:1,duration:.8,ease:'elastic.out(1,.42)'})}
// botão que afunda no toque e volta
export function aperta(el,som='toque'){el.addEventListener('pointerdown',()=>{toca(som);if(!calmo)gsap.timeline({overwrite:true}).to(el,{scaleX:1.03,scaleY:.92,duration:.08}).to(el,{scaleX:1,scaleY:1,duration:.6,ease:'elastic.out(1,.45)'})})}
// 2 e 3. sobreposição com rastro: cada peça começa com a anterior ainda andando. O desfoque só dura a parte rápida e só em peça pequena.
export function sequencia(els,{de='baixo',passo=.07,dur=.8,atraso=0,rastro=true,som=''}={}){const l=typeof els=='string'?$$(els):[...els];if(calmo||!l.length)return;const d={baixo:{y:90},esquerda:{x:-160},direita:{x:160},perto:{scale:.6}}[de],t=gsap.timeline({delay:atraso});
 l.forEach((e,i)=>{const o=i*passo,leve=rastro&&!cel()&&e.offsetWidth*e.offsetHeight<260000;t.fromTo(e,{...d},{x:0,y:0,scale:1,duration:dur,ease:'entra'},o).fromTo(e,{autoAlpha:0},{autoAlpha:1,duration:dur*.25,ease:'none'},o);if(leve)t.fromTo(e,{filter:'blur(8px)'},{filter:'blur(0px)',duration:dur*.35,ease:'power2.out',clearProps:'filter'},o);if(som)t.add(()=>toca(som,l.length>1?i/(l.length-1)*.8-.4:0),o)});return t}
// chama f uma vez quando o elemento aparece
export function aoVer(el,f,margem='-18%'){const o=new IntersectionObserver(l=>l.forEach(e=>{if(e.isIntersecting){o.unobserve(e.target);f(e.target)}}),{rootMargin:`0px 0px ${margem} 0px`});(typeof el=='string'?$$(el):[el]).forEach(e=>o.observe(e))}
// troca de cena: um círculo de cor nasce de um ponto do objeto e vira o fundo da seção. Só transform: não pesa.
// Chame passagem(...) uma vez e desenha() a cada quadro; mede() quando a tela mudar.
export function passagem(sec,{cor,x=.5,y=.5,som='circulo'}){const c=document.createElement('div');c.className='tinta';c.setAttribute('aria-hidden','true');c.style.background=cor;$('#mundo').after(c);let a=0,f=0,R=0,u=0;
 const mede=()=>{const V=innerHeight;a=topoDe(sec);f=a+sec.offsetHeight;R=Math.hypot(Math.max(x,1-x)*innerWidth,Math.max(y,1-y)*V)*1.06;c.style.cssText+=`;width:${R}px;height:${R}px;left:${x*innerWidth-R/2}px;top:${y*V-R/2}px`};mede();
 return{mede,desenha(){const V=innerHeight,s=scrollY,ent=limita((s-a+V*.8)/(V*.6)),sai=limita((s-f+V*.8)/(V*.6)),k=(calmo?+(ent>.5):suave(ent))*(1-(calmo?+(sai>.5):suave(sai)));c.style.visibility=k>.001?'visible':'hidden';c.style.transform=`scale(${k*2})`;if(som&&u<.5&&k>=.5&&!sai)toca(som);u=k;return k}}}

// 5. som: desligado até a pessoa ligar. Feito na hora, sem arquivo. Na gravação, só anota o instante para o filmar.py montar a trilha.
let au=null,ligado=false;const S0=()=>Math.pow(2,(Math.random()*3-1.5)/12);
export function botaoSom(el){if(REC){el.hidden=true;return}const ve=()=>{el.setAttribute('aria-pressed',ligado);el.textContent=ligado?'Som ligado':'Som desligado'};el.onclick=()=>{ligado=!ligado;if(ligado){au??=new AudioContext();au.resume();ve();toca('marca')}else ve()};ve()}
export function toca(tipo,lado=0){if(REC){(window.__sons??=[]).push([performance.now()/1000,tipo,lado]);return}if(!ligado||!au||document.hidden)return;const t=au.currentTime+.005,v=S0(),p=au.createStereoPanner();p.pan.value=lado;p.connect(au.destination);
 const g=(pico,sobe,cai,o=0)=>{const n=au.createGain();n.gain.setValueAtTime(.0001,t+o);n.gain.exponentialRampToValueAtTime(pico,t+o+sobe);n.gain.exponentialRampToValueAtTime(.0001,t+o+sobe+cai);n.connect(p);return n};
 const nota=(f0,f1,pico,cai,o=0)=>{const w=au.createOscillator();w.frequency.setValueAtTime(f0*v,t+o);w.frequency.exponentialRampToValueAtTime(f1*v,t+o+cai);w.connect(g(pico,.003,cai,o));w.start(t+o);w.stop(t+o+cai+.05)};
 const ar=(f0,f1,pico,sobe,cai)=>{const d=sobe+cai+.05,b=au.createBuffer(1,au.sampleRate*d,au.sampleRate),x=b.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=Math.random()*2-1;const r=au.createBufferSource(),q=au.createBiquadFilter();r.buffer=b;q.type='bandpass';q.Q.value=.9;q.frequency.setValueAtTime(f0*v,t);q.frequency.exponentialRampToValueAtTime(f1*v,t+d);r.connect(q);q.connect(g(pico,sobe,cai));r.start(t)};
 ({circulo:()=>ar(260,2600,.16,.2,.26),empurra:()=>ar(500,2400,.15,.14,.22),desliza:()=>ar(1500,3600,.07,.07,.14),cai:()=>{nota(130,48,.3,.22);ar(1800,900,.05,.003,.04)},pop:()=>nota(360,720,.14,.09),toque:()=>nota(1150,1000,.07,.06),marca:()=>{nota(880,880,.08,.09);nota(1320,1320,.08,.16,.06)},brilho:()=>[0,4,7,12].forEach((s,i)=>nota(1047*2**(s/12),1047*2**(s/12),.06,.35,i*.055))}[tipo]||(()=>{}))()}
