import * as THREE from 'three';
import gsap from 'gsap';import {Flip} from 'gsap/Flip';import {SplitText} from 'gsap/SplitText';import {CustomEase} from 'gsap/CustomEase';import Lenis from 'lenis';
import {createBottle,makeEnv,BH} from './bottle.js';import {P,FAMILIES} from './data.js';
gsap.registerPlugin(Flip,SplitText,CustomEase);CustomEase.create('seda','.2,.8,.2,1');
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const REC=!!window.__REC,calm=matchMedia('(prefers-reduced-motion:reduce)').matches,mob=()=>innerWidth<=760;
const by=n=>P.find(p=>p.n==n),brl=v=>'R$ '+v.toFixed(2).replace('.',',');
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t,smooth=t=>t*t*(3-2*t),sine=t=>.5-.5*Math.cos(Math.PI*t);
history.scrollRestoration='manual';
const DQ=[11,13,12,18].map(by),HERO=by(19);

/* ---------- rolagem ---------- */
let lenis=null;if(!REC&&!calm){lenis=new Lenis({lerp:.095,anchors:false});gsap.ticker.add(t=>lenis.raf(t*1000));gsap.ticker.lagSmoothing(0)}
const goTo=y=>lenis?lenis.scrollTo(y,{duration:1.6}):scrollTo({top:typeof y=='number'?y:y.getBoundingClientRect().top+scrollY,behavior:calm||REC?'auto':'smooth'});
$$('a[href^="#"]').forEach(a=>a.addEventListener('click',e=>{const t=$(a.getAttribute('href'));if(t){e.preventDefault();goTo(t);t.tabIndex=-1;t.focus({preventScroll:true})}}));

/* ---------- atmosfera: fumaça que muda com a família ---------- */
const col=h=>new THREE.Color(h).convertLinearToSRGB();
const air={deep:col('#1f0d03'),smoke:col('#c8651a'),light:col('#ffc06a'),forca:0,foco:1,sx:.5,sy:.62,puff:0};
let famAtual='';
function clima(fam,d=1.6){if(fam==famAtual)return;famAtual=fam;const f=FAMILIES[fam];
 for(const k of['deep','smoke','light']){const c=col(f[k]);gsap.to(air[k],{r:c.r,g:c.g,b:c.b,duration:d,ease:'sine.inOut',overwrite:true,onUpdate:k=='smoke'?tinge:undefined})}}
function tinge(){const s=document.documentElement.style;for(const k of['deep','smoke','light'])s.setProperty('--'+k,'#'+[air[k].r,air[k].g,air[k].b].map(v=>Math.round(clamp(v)*255).toString(16).padStart(2,'0')).join(''))}
const ar=$('#ar');let agl=ar.getContext('webgl',{alpha:false,antialias:false}),au={};
if(agl){const g=agl,sh=(t,s)=>{const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);return o},p=g.createProgram();
 g.attachShader(p,sh(g.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));
 g.attachShader(p,sh(g.FRAGMENT_SHADER,`precision highp float;uniform vec2 r,m;uniform float t,sc,f,puff,k;uniform vec3 deep,smoke,light;
 float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float n(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(h(i),h(i+vec2(1,0)),q.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),q.x),q.y);}
 float b(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return v;}
 void main(){vec2 u=gl_FragCoord.xy/r,p=(u-.5)*vec2(r.x/r.y,1.);vec2 q=p*1.35+vec2(0.,-sc);
 float w=b(q+vec2(t*.035,-t*.05)),v=b(q+vec2(w*1.7-t*.02,w*1.3-t*.06)+3.);
 float d=length(p-(m-.5)*vec2(r.x/r.y,1.)*vec2(1.));
 float glow=exp(-d*d*2.6)*k;
 vec3 c=deep*(.55+.5*u.y);
 c=mix(c,smoke,clamp(smoothstep(.36,.86,v)*(.3+.85*glow)*f+puff*glow*.35,0.,1.));
 c+=light*(pow(glow,3.)*.30*f+smoothstep(.62,.95,v)*glow*.22*f+puff*pow(glow,2.)*.22);
 c+=(h(gl_FragCoord.xy+fract(t))-.5)*.012;
 gl_FragColor=vec4(c,1.);}`));
 g.linkProgram(p);g.useProgram(p);const bf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,bf);g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.bindAttribLocation(p,0,'a');const loc=g.getAttribLocation(p,'a');g.enableVertexAttribArray(loc);g.vertexAttribPointer(loc,2,g.FLOAT,false,0,0);
 for(const k of['r','m','t','sc','f','puff','k','deep','smoke','light'])au[k]=g.getUniformLocation(p,k)}
function drawAir(t){if(!agl)return;const g=agl;g.viewport(0,0,ar.width,ar.height);g.uniform2f(au.r,ar.width,ar.height);g.uniform2f(au.m,air.sx,air.sy);g.uniform1f(au.t,t);g.uniform1f(au.sc,scrollY/innerHeight*.32);g.uniform1f(au.f,air.forca);g.uniform1f(au.puff,air.puff);g.uniform1f(au.k,air.foco);
 for(const k of['deep','smoke','light'])g.uniform3f(au[k],air[k].r,air[k].g,air[k].b);g.drawArrays(g.TRIANGLES,0,3)}

/* ---------- frasco 3D ---------- */
let R=null,S,C,B,rot,env;const cv=$('#cena');
try{R=new THREE.WebGLRenderer({canvas:cv,alpha:true,antialias:true,powerPreference:'high-performance'})}catch(e){document.body.classList.add('sem3d')}
const intro={y:-1.5,ry:-2.6,pump:0},ptr={x:0,y:0,tx:0,ty:0};const sprays=[];
if(R){R.toneMapping=THREE.ACESFilmicToneMapping;S=new THREE.Scene();C=new THREE.PerspectiveCamera(24,1,.1,200);C.position.z=30;env=makeEnv(R);
 B=createBottle(env,R);rot=new THREE.Group();B.group.position.y=-BH/2;rot.add(B.group);S.add(rot);
 for(let k=0;k<3;k++){const N=900,g=new THREE.BufferGeometry(),d=new Float32Array(N*3),s=new Float32Array(N*4);
  let seed=k*77+5;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
  for(let i=0;i<N;i++){const a=(rnd()-.5+rnd()-.5)*.55,b=(rnd()-.5+rnd()-.5)*.5;d[i*3]=Math.cos(a);d[i*3+1]=Math.sin(b);d[i*3+2]=Math.sin(a);s[i*4]=2+rnd()*rnd()*9;s[i*4+1]=rnd();s[i*4+2]=rnd()<.16?1:0;s[i*4+3]=rnd()*.28}
  g.setAttribute('position',new THREE.BufferAttribute(d,3));g.setAttribute('s',new THREE.BufferAttribute(s,4));
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{o:{value:new THREE.Vector3()},q:{value:1},t:{value:9},px:{value:1},c:{value:new THREE.Color()}},
  vertexShader:`attribute vec4 s;uniform vec3 o;uniform float q,t,px;varying float a,b;
  void main(){float T=max(0.,t-s.w),k=1.-exp(-T*2.1);vec3 p=o+q*(position*s.x*k*.62+vec3(sin(T*1.7+s.y*9.)*.16*T,-T*T*.16*(1.-s.z)+T*.12*s.z,0.));
  float life=smoothstep(0.,.05,T)*(1.-smoothstep(.55+s.y*.7,1.5+s.y*1.6,T));b=s.z;a=life*mix(.95,.1,s.z);
  vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=px*q*mix(3.2+3.*s.y,60.+150.*k,s.z);}`,
  fragmentShader:`uniform vec3 c;varying float a,b;void main(){float d=length(gl_PointCoord-.5)*2.;float v=mix(smoothstep(1.,.2,d),pow(max(0.,1.-d),2.),b)*a;gl_FragColor=vec4(c*v,v);}`});
  const p=new THREE.Points(g,m);p.frustumCulled=false;p.visible=false;p.renderOrder=20;S.add(p);sprays.push({p,m,T:9})}}
let rotuloN=0,sprayI=0;const rotulo=p=>{if(B&&p.n!=rotuloN){rotuloN=p.n;B.setLabel(p)}};
function borrifa(){if(calm)return;gsap.timeline().to(intro,{pump:1,duration:.1,ease:'power2.in'}).add(()=>{
  gsap.timeline().to(air,{puff:1,duration:.35,ease:'power2.out'}).to(air,{puff:0,duration:2.2,ease:'sine.inOut'});
  if(!B)return;const s=sprays[sprayI++%3],v=new THREE.Vector3(0,6.52,.6);B.head.localToWorld(v);s.m.uniforms.o.value.copy(v);s.m.uniforms.q.value=rot.scale.x;s.m.uniforms.c.value.set(FAMILIES[famAtual].light).lerp(new THREE.Color('#fff'),.45);s.T=0;s.p.visible=true})
 .to(intro,{pump:0,duration:.55,ease:'elastic.out(1,.6)'},'+=.09')}
$('#borrifar').addEventListener('click',borrifa);
addEventListener('pointermove',e=>{ptr.tx=e.clientX/innerWidth*2-1;ptr.ty=e.clientY/innerHeight*2-1},{passive:true});

/* ---------- roteiro do frasco ao longo da página ---------- */
let keys=[],M={};
const top=e=>e.getBoundingClientRect().top+scrollY;
function mede(){const v=innerHeight,m=mob(),T=Math.PI*2;
 M={v,d0:top($('#destaques')),dl:$('#destaques').offsetHeight-v,m0:top($('#motivos')),ml:$('#motivos').offsetHeight-v,cat:top($('#catalogo')),conv:top($('#convite')),hist:top($('#historia')),cont:top($('#contato'))};
 M.passo=M.dl/DQ.length;
 const hero=m?{x:0,y:-.005,h:.4,rz:.1}:{x:0,y:.0,h:.8,rz:.05},pal=m?{x:0,y:.095,h:.42,rz:0}:{x:0,y:-.01,h:.84,rz:0};
 keys=[{s:0,...hero,ry:0,rx:0},{s:M.d0*.12,...hero,ry:0,rx:0},{s:M.d0+M.passo*.06,...pal,ry:T,rx:0}];
 DQ.forEach((_,i)=>{if(i){const a=M.d0+M.passo*(i-.26),b=M.d0+M.passo*(i+.22);keys.push({s:a,...pal,ry:T*i,rx:0},{s:b,...pal,ry:T*(i+1),rx:0})}});
 const z=T*DQ.length;keys.push({s:M.d0+M.dl*.985,...pal,ry:z,rx:0},{s:M.m0+v*.05,x:m?0:-.1,y:1.25,h:pal.h*1.1,rz:-.35,ry:z+2.4,rx:.3},{s:M.m0+v*.05+2,x:.1,y:-1.4,h:.9,rz:.5,ry:z+2.4,rx:-.2});
 keys.push({s:M.conv-v*1.05,x:m?0:.1,y:-1.4,h:.9,rz:.5,ry:z+T*.55,rx:-.2},{s:M.conv+v*.02,x:0,y:m?-.1:0,h:m?.46:.88,rz:m?.12:.16,ry:z+T,rx:0},{s:M.conv+v*(m?.14:.3),x:0,y:m?-.1:0,h:m?.46:.88,rz:m?.12:.16,ry:z+T,rx:0},{s:M.conv+v*(m?.8:1.3),x:m?0:-.06,y:1.35,h:.88,rz:-.2,ry:z+T*1.35,rx:.2})}
function estado(s){let i=0;while(i<keys.length-1&&s>keys[i+1].s)i++;const a=keys[i],b=keys[i+1]||a;if(a===b)return{...a};const t=sine(clamp((s-a.s)/(b.s-a.s))),o={};for(const k of['x','y','h','rz','ry','rx'])o[k]=mix(a[k],b[k],t);return o}
function mede3d(){const w=innerWidth,h=cv.clientHeight||innerHeight,dpr=Math.min(devicePixelRatio||1,REC?3:1.75);if(R){R.setPixelRatio(dpr);R.setSize(w,h,false);C.aspect=w/h;C.updateProjectionMatrix();sprays.forEach(s=>s.m.uniforms.px.value=h*dpr/900)}
 const k=mob()?2:3.2;ar.width=Math.ceil(w/k);ar.height=Math.ceil(h/k)}

/* ---------- destaques ---------- */
const dig=[0,1,2,3,4,5,6,7,8,9].map(d=>`<span>${d}</span>`).join('');$('#r1').innerHTML=$('#r2').innerHTML=dig;
$('#fichas').innerHTML=DQ.map(p=>`<article class="ficha"><h3><span>${p.fam}</span></h3><p>${p.d}</p></article>`).join('');
$('#passos').innerHTML=DQ.map((p,i)=>`<button type="button" data-i="${i}">${p.n} ${p.fam}</button>`).join('');
const fichas=$$('.ficha').map(el=>({el,h:new SplitText(el.querySelector('h3 span'),{type:'chars'}),p:new SplitText(el.querySelector('p'),{type:'lines',mask:'lines'})}));
$$('#passos button').forEach(b=>b.addEventListener('click',()=>goTo(M.d0+M.passo*(+b.dataset.i+.45))));
let dqI=-1;gsap.set('.dig',{yPercent:0,opacity:0});gsap.set(['.compra','.dq-t','.passos'],{autoAlpha:0});
function destaque(i){if(i==dqI)return;const ant=dqI;dqI=i;const f=fichas[i],o=fichas[ant];
 if(o){gsap.killTweensOf([...o.h.chars,...o.p.lines]);gsap.to(o.h.chars,{yPercent:-110,duration:.45,ease:'power3.in',stagger:.012});gsap.to(o.p.lines,{yPercent:-110,duration:.4,ease:'power3.in',stagger:.03,onComplete:()=>{if(dqI!=ant)gsap.set(o.el,{autoAlpha:0})}})}
 if(i<0){gsap.to('.dig',{opacity:0,duration:.5});gsap.to(['.compra','.dq-t','.passos'],{autoAlpha:0,duration:.4});return}
 gsap.set(f.el,{autoAlpha:1});gsap.killTweensOf([...f.h.chars,...f.p.lines]);
 gsap.fromTo(f.h.chars,{yPercent:115},{yPercent:0,duration:1,ease:'seda',stagger:.025,delay:o?.3:.15});gsap.fromTo(f.p.lines,{yPercent:115},{yPercent:0,duration:.95,ease:'seda',stagger:.06,delay:o?.4:.3});
 const[a,b]=String(DQ[i].n).split('').map(Number);
 if(ant<0){gsap.set('#r1',{yPercent:-(a+2)*10%100});gsap.set('#r2',{yPercent:-((b+4)%10)*10});gsap.to('.dig',{opacity:1,duration:.7});gsap.to(['.compra','.dq-t','.passos'],{autoAlpha:1,duration:.7,delay:.25})}
 gsap.to('#r1',{yPercent:-a*10,duration:1.3,ease:'expo.inOut'});gsap.to('#r2',{yPercent:-b*10,duration:1.5,ease:'expo.inOut'});
 $$('#passos button').forEach((x,j)=>x.setAttribute('aria-current',j==i))}
$('#addDestaque').addEventListener('click',()=>soma(DQ[Math.max(0,dqI)].n));

/* ---------- motivos ---------- */
const arts=$$('.mt-lista article');
function motivos(y){const v=M.v,e=clamp((y-(M.m0-v*.55))/(v*.75)),p=clamp((y-M.m0)/M.ml),foto=$('#foto');
 if(y<M.m0-v||y>M.m0+M.ml+v)return;
 const r=sine(e)*150;foto.style.clipPath=mob()?`circle(${r}% at 24% 56%)`:`circle(${r}% at 22% 56%)`;
 const a=clamp((p-.36)/.22),w=sine(a);$('#foto2').style.clipPath=`inset(${(1-w)*100}% 0 0 0)`;
 foto.children[0].style.transform=`scale(${1.16-.12*p}) translateY(${-w*7}%)`;foto.children[1].style.transform=`scale(${1.2-.16*p})`;
 const at=p*2.9-.25;arts.forEach((x,i)=>{const d=clamp(1-Math.abs(clamp(at,0,2)-i)*1.35),k=smooth(d);x.style.opacity=(.3+.7*k)*clamp(e*3-1);x.style.transform=`translateX(${(1-smooth(clamp(e*1.5-.2*i)))*-60}px)`;const q=x.children[1];q.style.opacity=k;q.style.maxHeight=k*5.2+'em'})}

/* ---------- catálogo ---------- */
const grade=$('#grade');
grade.innerHTML=P.map(p=>`<article class="item" data-n="${p.n}" data-flip-id="p${p.n}" style="--c:${FAMILIES[p.fam].smoke}"><button class="vidro" type="button" aria-label="Ver detalhes do MARCA ${p.n} ${p.fam}"><img src="${THUMBS[p.n]}" alt="" width="230" height="690"></button><h3><i>${p.n}</i>${p.fam}</h3><p>${brl(p.price)}</p><button class="add" type="button" aria-label="Adicionar MARCA ${p.n} ao pedido">Adicionar</button></article>`).join('');
$('#fam').innerHTML=['',...Object.keys(FAMILIES)].map(f=>`<button data-f="${f}" aria-pressed="${!f}">${f||'Todas'}</button>`).join('');
const itens=$$('.item'),fl={g:'',f:'',q:''},norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function filtra(){const st=Flip.getState(itens),ok=p=>(!fl.g||p.g==fl.g)&&(!fl.f||p.fam==fl.f)&&(!fl.q||norm(`marca ${p.n} #${p.n} ${p.fam}`).includes(norm(fl.q)));let n=0;
 itens.forEach(e=>{const v=ok(by(e.dataset.n));e.style.display=v?'':'none';n+=v});$('#vazio').hidden=!!n;
 $$('#gen button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.g==fl.g));$$('#fam button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.f==fl.f));
 $$('#fam button').forEach(b=>b.style.display=!b.dataset.f||P.some(p=>p.fam==b.dataset.f&&(!fl.g||p.g==fl.g))?'':'none');
 if(calm){mede();return}
 Flip.from(st,{duration:.9,ease:'expo.inOut',stagger:.012,absoluteOnLeave:true,onEnter:e=>gsap.fromTo(e,{opacity:0,y:60},{opacity:1,y:0,duration:.8,ease:'seda',stagger:.03,delay:.25}),onLeave:e=>gsap.to(e,{opacity:0,y:40,duration:.4,ease:'power2.in'}),onComplete:()=>{gsap.set(itens,{clearProps:'opacity,transform'});mede()}});mede()}
$('#gen').addEventListener('click',e=>{const b=e.target.closest('button');if(b){fl.g=b.dataset.g;if(fl.f&&!P.some(p=>p.fam==fl.f&&(!fl.g||p.g==fl.g)))fl.f='';filtra()}});
$('#fam').addEventListener('click',e=>{const b=e.target.closest('button');if(b){fl.f=b.dataset.f;filtra()}});
$('#busca').addEventListener('input',e=>{fl.q=e.target.value.trim();filtra()});$('#limpar').addEventListener('click',()=>{fl.g=fl.f=fl.q='';$('#busca').value='';filtra()});
const dt=$('#detalhe');let dtN=0;
grade.addEventListener('click',e=>{const it=e.target.closest('.item');if(!it)return;const p=by(it.dataset.n);if(e.target.closest('.add'))return soma(p.n);if(!e.target.closest('.vidro'))return;
 dtN=p.n;$('#dtImg').src=THUMBS[p.n];$('#dtNum').textContent=p.n;$('#dtNome').textContent=p.fam;$('#dtDesc').textContent=p.d;const f=FAMILIES[p.fam];dt.style.cssText=`--light:${f.light};background:radial-gradient(70% 80% at 25% 60%,${f.smoke},${f.deep} 75%)`;dt.showModal();lenis?.stop();
 if(!calm){gsap.fromTo(dt,{clipPath:'inset(50% 0% 50% 0%)'},{clipPath:'inset(0% 0% 0% 0%)',duration:.7,ease:'expo.out'});gsap.fromTo('#dtImg',{y:160,rotate:14},{y:0,rotate:0,duration:1.2,ease:'seda'});gsap.fromTo('#detalhe>div>*',{y:40,opacity:0},{y:0,opacity:1,duration:.8,ease:'seda',stagger:.08,delay:.12})}});
dt.addEventListener('click',e=>{if(e.target==dt||e.target.closest('[data-fecha]'))dt.close()});dt.addEventListener('close',()=>lenis?.start());$('#dtAdd').addEventListener('click',()=>{soma(dtN);dt.close()});

/* ---------- pedido ---------- */
let ped={};try{if(!REC)ped=JSON.parse(localStorage.getItem('pedido')||'{}')}catch(e){}for(const k in ped)if(!by(k)||!(ped[k]>0))delete ped[k];
let avT;function soma(n,d=1){ped[n]=(ped[n]||0)+d;if(ped[n]<1)delete ped[n];pinta();if(d>0&&!$('#gaveta').classList.contains('on')){const a=$('#aviso');a.textContent=`MARCA ${n} ${by(n).fam} no seu pedido`;a.classList.add('on');clearTimeout(avT);avT=setTimeout(()=>a.classList.remove('on'),2200);gsap.fromTo('#qtd',{scale:1.7},{scale:1,duration:.8,ease:'elastic.out(1,.45)'})}}
function pinta(){try{localStorage.setItem('pedido',JSON.stringify(ped))}catch(e){}const L=Object.entries(ped).map(([n,q])=>({...by(n),q})),t=L.reduce((s,p)=>s+p.q*p.price,0),q=L.reduce((s,p)=>s+p.q,0);$('#qtd').textContent=q;
 $('#itens').innerHTML=L.map(p=>`<li><img src="${THUMBS[p.n]}" alt=""><div><strong>${p.n} ${p.fam}</strong>15ml, ${brl(p.price)}</div><div class="qt"><button type="button" data-n="${p.n}" data-d="-1" aria-label="Tirar um">−</button><span>${p.q}</span><button type="button" data-n="${p.n}" data-d="1" aria-label="Somar um">+</button></div></li>`).join('')||'<li style="display:block">Seu pedido está vazio. Escolha uma fragrância no catálogo.</li>';
 const msg='Olá MARCA! Gostaria de fazer este pedido:\n\n'+L.map(p=>`${p.q}x MARCA ${p.n} ${p.fam} (15ml) - ${brl(p.q*p.price)}`).join('\n')+`\n\nTotal: ${brl(t)}`;
 $('#gvPe').innerHTML=q?`<p class="total">Total <b>${brl(t)}</b></p><a class="bt cheio" target="_blank" rel="noopener" href="https://wa.me/55DDDNUMERO?text=${encodeURIComponent(msg)}">Finalizar pelo WhatsApp</a>`:''}
$('#itens').addEventListener('click',e=>{const b=e.target.closest('[data-d]');if(b)soma(+b.dataset.n,+b.dataset.d)});
const gav=v=>{$('#aviso').classList.remove('on');$('#gaveta').classList.toggle('on',v);$('#veu').classList.toggle('on',v);$('#gaveta').inert=!v;v?lenis?.stop():lenis?.start();(v?$('#fechaSacola'):$('#abreSacola')).focus({preventScroll:true})};
$('#abreSacola').addEventListener('click',()=>gav(true));$('#fechaSacola').addEventListener('click',()=>gav(false));$('#veu').addEventListener('click',()=>gav(false));addEventListener('keydown',e=>{if(e.key=='Escape'&&$('#gaveta').classList.contains('on'))gav(false)});pinta();

/* ---------- textos que entram ---------- */
let palavras=[];
function textos(){
 $$('.ler').forEach(p=>{const s=new SplitText(p,{type:'words',tag:'span'});palavras.push({p,w:s.words})});
 if(calm){$$('.ler span').forEach(e=>e.style.opacity=1);return}
 const ob=(els,fn,m='0px 0px -14% 0px')=>{const o=new IntersectionObserver(a=>a.forEach(e=>{if(e.isIntersecting){o.unobserve(e.target);fn(e.target)}}),{rootMargin:m});els.forEach(e=>o.observe(e))};
 const sob=$$('.sobe').map(e=>{const s=new SplitText(e,{type:'words,chars'});gsap.set(s.chars,{yPercent:120,rotate:8});e._c=s.chars;return e});ob(sob,e=>gsap.to(e._c,{yPercent:0,rotate:0,duration:1.2,ease:'seda',stagger:.022}));
 gsap.set(itens.map(i=>i.querySelector('img')),{y:-70,opacity:0});ob(itens,e=>{const j=itens.indexOf(e)%(mob()?2:5);gsap.to(e.querySelector('img'),{y:0,opacity:1,duration:1,ease:'bounce.out',delay:j*.07,clearProps:'transform,opacity'})},'0px 0px -8% 0px');
 gsap.set('.retrato',{clipPath:'inset(100% 0% 0% 0%)'});ob([$('figure')],()=>gsap.to('.retrato',{clipPath:'inset(0% 0% 0% 0%)',duration:1.6,ease:'expo.inOut'}));
 gsap.set('.pe-logo',{yPercent:60});ob([$('footer')],()=>gsap.to('.pe-logo',{yPercent:0,duration:1.6,ease:'seda'}))}

/* ---------- quadro a quadro ---------- */
let ultY=-1,convSpray=false;
function quadro(t,dtms){const dtS=Math.min(dtms/1000,.05),y=scrollY,v=M.v||innerHeight;
 ptr.x+=(ptr.tx-ptr.x)*(1-Math.exp(-dtS*4));ptr.y+=(ptr.ty-ptr.y)*(1-Math.exp(-dtS*4));
 const T=Math.PI*2,e=estado(y);
 // rótulo troca quando o verso está virado para a câmera
 const volta=Math.round(e.ry/T);rotulo(volta<=0?HERO:DQ[Math.min(volta,DQ.length)-1]);
 const noDq=y>M.d0-v*.32&&y<M.d0+M.dl+v*.12;destaque(noDq?clamp(volta-1,0,DQ.length-1):-1);
 let fam=HERO.fam;if(noDq||y>M.d0)fam=DQ[clamp(volta-1,0,3)].fam;if(y>M.m0-v*.4)fam='Oriental';
 if(y>M.cat-v*.5&&y<M.hist-v*.6)fam=fl.f||(fl.g=='m'?'Aromático':fl.g=='f'?'Floral Intenso':'Amadeirado');if(y>=M.hist-v*.6)fam='Floral';if(y>=M.conv-v*.6)fam='Oriental';if(y>M.cont-v*.5)fam='Amadeirado';clima(fam);
 if(y!=ultY){ultY=y;motivos(y);$('.topo').classList.toggle('desceu',y>v*.3);$('.zap').classList.toggle('on',y>M.cat-v*.5);
  const hp=clamp(y/(v*.75));if(pronto){$('.h-a').style.transform=`translateX(${-hp*46}vw)`;$('.h-b').style.transform=`translateX(${hp*52}vw)`;for(const k of['.hero-txt','.hero-acao','.toque'])$(k).style.opacity=1-clamp(hp*2.4)}
  if(!calm)palavras.forEach(({p,w})=>{const b=p.getBoundingClientRect();if(b.bottom<-50||b.top>v)return;const q=clamp((v*.86-b.top)/(v*.42+b.height*.6))*(w.length+6);w.forEach((x,i)=>x.style.opacity=.22+.78*clamp((q-i)/6))});
  const rt=$('.retrato'),rb=rt.getBoundingClientRect();if(rb.bottom>0&&rb.top<v)rt.firstElementChild.style.transform=`translateY(${-10*clamp(1-(rb.top+rb.height)/(v+rb.height))}%)`}
 if(y>M.conv-v*.03&&y<M.conv+v*.4){if(!convSpray){convSpray=true;borrifa()}}else if(y<M.conv-v*.8)convSpray=false;
 if(R){const H=2*C.position.z*Math.tan(C.fov*Math.PI/360),W=H*C.aspect,k=e.h*H/BH;const vis=Math.abs(e.y+intro.y)<1.15;rot.visible=vis;
  rot.scale.setScalar(k);const bob=calm?0:Math.sin(t*1.1)*.006;rot.position.set(e.x*W,(e.y+intro.y+bob)*H,0);
  rot.rotation.set(e.rx+ptr.y*.07,0,-e.rz+(calm?0:Math.sin(t*.7)*.012));B.group.rotation.y=e.ry+intro.ry+ptr.x*.32+(calm?0:Math.sin(t*.5)*.05);
  B.head.rotation.y=.75;B.head.position.y=-intro.pump*.3;
  air.sx+=((vis?.5+e.x:.5)-air.sx)*.08;air.sy+=((vis?clamp(.55+e.y,.2,.9):.5)-air.sy)*.08;
  air.foco+=((vis?1:.5)-air.foco)*.05;let viva=false;sprays.forEach(s=>{if(s.p.visible){s.T+=dtS;s.m.uniforms.t.value=s.T;if(s.T>3.6)s.p.visible=false;else viva=true}});
  if(!window.__SKIP&&(vis||viva||limpo)){R.render(S,C);limpo=vis||viva}}
 if(!window.__SKIP)drawAir(t+40)}
let limpo=true,pronto=false;

/* ---------- início ---------- */
async function inicia(){
 await Promise.all(['italic 700 40px "Bodoni Moda Variable"','400 40px "Bodoni Moda Variable"','400 40px "Outfit Variable"'].map(f=>document.fonts.load(f,'MARCAá')));
 mede3d();mede();clima('Oriental',.01);textos();
 let L=innerWidth;addEventListener('resize',()=>{mede3d();if(innerWidth!=L||!mob()){L=innerWidth;mede()}ultY=-1});new ResizeObserver(()=>mede()).observe($('main'));
 const la=new SplitText('.h-a',{type:'chars'}).chars,lb=new SplitText('.h-b',{type:'chars'}).chars;
 gsap.ticker.add((t,d)=>quadro(t,d));
 const tr=$('.traco'),n=tr.getTotalLength();
 if(calm){intro.y=intro.ry=0;air.forca=1;$('#abre').remove();pronto=true;return}
 document.body.classList.add('preso');lenis?.stop();
 gsap.set([...la,...lb],{yPercent:130});gsap.set(['.topo','.hero-txt','.hero-acao','.toque span'],{autoAlpha:0});
 gsap.set('.zap',{opacity:0});gsap.to('.zap',{opacity:1,duration:1,delay:4,clearProps:'opacity'});gsap.set(tr,{strokeDasharray:n/6,strokeDashoffset:n/6});
 gsap.timeline()
 .to(tr,{strokeDashoffset:0,duration:1.5,ease:'power2.inOut'},.15)
 .to(tr,{fillOpacity:1,duration:.7},1.05)
 .to('.abre svg',{scale:1.12,opacity:0,duration:.7,ease:'power2.in'},2)
 .to('.abre',{opacity:0,duration:.9,ease:'sine.inOut'},2.25)
 .to(air,{forca:1,duration:2.2,ease:'sine.out'},2.2)
 .to(intro,{y:0,duration:1.9,ease:'expo.out'},2.3)
 .to(intro,{ry:0,duration:2.5,ease:'expo.out'},2.3)
 .to(la,{yPercent:0,duration:1.3,ease:'seda',stagger:.035},2.9)
 .to(lb,{yPercent:0,duration:1.3,ease:'seda',stagger:.03},3.05)
 .add(borrifa,3.75)
 .to(['.topo','.hero-txt','.hero-acao','.toque span'],{autoAlpha:1,duration:1,stagger:.08},3.7)
 .add(()=>{$('#abre').remove();document.body.classList.remove('preso');lenis?.start();pronto=true;ultY=-1;gsap.set(['.hero-txt','.hero-acao'],{clearProps:'all'})},4.75)}
window.__pronto=inicia();
