import * as THREE from 'three';
import {LOGO} from './logo.js';
export const BH=6.85;
const lathe=(pts,mat,seg=72)=>new THREE.Mesh(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(p[0],p[1])),seg),mat);
// arredonda os cantos de um perfil
function round(pts,r=.05){const o=[];pts.forEach((p,i)=>{const a=pts[i-1],b=pts[i+1];if(!a||!b){o.push(p);return}
 const u=(q)=>{const d=Math.hypot(q[0]-p[0],q[1]-p[1]),k=Math.min(r,d/2)/d;return[p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k]};const A=u(a),B=u(b);
 for(let t=0;t<=5;t++){const s=t/5;o.push([(1-s)*(1-s)*A[0]+2*s*(1-s)*p[0]+s*s*B[0],(1-s)*(1-s)*A[1]+2*s*(1-s)*p[1]+s*s*B[1]])}});return o}
export function makeEnv(renderer){
 const s=new THREE.Scene();s.background=new THREE.Color(0x060403);
 const box=(w,h,x,y,z,c,i)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);s.add(m)};
 box(3.2,11,-7,1,3.5,'#fff1da',9);box(.9,11,6.5,0,3.6,'#ffe2b8',13);box(1.6,9,8,1,-4,'#ffb867',7);
 box(9,3,0,8,1,'#fff6e6',5);box(8,2,0,-7,2,'#c98a4a',1.2);box(3,8,-7,0,-5,'#ff9a50',4);box(2.4,2.4,1.5,3.5,8,'#fff',1.6);
 const pm=new THREE.PMREMGenerator(renderer);const t=pm.fromScene(s,.02).texture;pm.dispose();return t}
const W=2048,H=1312; // rótulo inteiro, 2πr x altura
function drawLabel(n,fam){
 const mk=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c};
 const c=mk(),o=mk(),x=c.getContext('2d'),y=o.getContext('2d');
 x.fillStyle='#0b0a0a';x.fillRect(0,0,W,H);y.fillStyle='rgb(0,112,0)';y.fillRect(0,0,W,H);
 const ink=(k,fill)=>{k.fillStyle=fill;k.textAlign='center';
  const cx=W/2;
  k.font='italic 700 236px "Bodoni Moda Variable"';k.fillText(n,cx-10,232);
  k.font='italic 700 104px "Bodoni Moda Variable"';k.fillText(fam,cx,fam.length>12?352:352,600);
  const sc=930/LOGO.w;k.save();k.translate(cx-465,480);k.scale(sc,sc);k.fill(new Path2D(LOGO.d),'evenodd');k.restore();
  k.font='400 82px "Outfit Variable"';k.letterSpacing='26px';k.fillText('PARFUM',cx+13,1010);k.letterSpacing='0px';
  k.font='400 82px "Outfit Variable"';k.fillText('15ml',cx,1180);
  // verso
  const s2=430/LOGO.w;[0,W].forEach(b=>{k.save();k.translate(b-215,H/2-80);k.scale(s2,s2);k.fill(new Path2D(LOGO.d),'evenodd');k.restore()});
  k.fillRect(0,26,W,4);k.fillRect(0,H-30,W,4)};
 ink(x,'#f0bf62');ink(y,'rgb(0,104,190)');
 return[c,o]}
export function createBottle(env,renderer){
 const g=new THREE.Group(),head=new THREE.Group();
 const gold=new THREE.MeshStandardMaterial({color:0xe6a93f,metalness:1,roughness:.17,envMap:env,envMapIntensity:1.25});
 const gold2=new THREE.MeshStandardMaterial({color:0xb87b22,metalness:1,roughness:.3,envMap:env});
 // reflexos do vidro (somados à luz da página)
 const shine=new THREE.MeshStandardMaterial({color:0xffffff,metalness:1,roughness:.04,envMap:env,envMapIntensity:.42,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false});
 const tint=new THREE.MeshBasicMaterial({color:0xfff0dc,transparent:true,opacity:.07,depthWrite:false,side:2});
 const edge=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{c:{value:new THREE.Color('#fff2dc')}},
  vertexShader:'varying float f;void main(){vec4 p=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);f=1.-abs(dot(n,normalize(-p.xyz)));gl_Position=projectionMatrix*p;}',
  fragmentShader:'uniform vec3 c;varying float f;void main(){float a=pow(f,3.5)*.75;gl_FragColor=vec4(c*a*.85,a);}'});edge.premultipliedAlpha=true;
 const prof=round([[0,0],[.93,0],[1,.09],[1,4.5],[.93,4.68],[.6,4.8],[.56,4.9],[.56,5.25]],.09);
 [tint,edge,shine].forEach((m,i)=>{const b=lathe(prof,m,96);b.renderOrder=3+i;g.add(b)});
 // fundo grosso de vidro e líquido
 const liquid=new THREE.MeshBasicMaterial({color:0xd9a45a,transparent:true,opacity:.34,depthWrite:false});
 const lq=lathe(round([[0,.3],[.86,.3],[.9,.4],[.9,4.44],[0,4.44]],.06),liquid);lq.renderOrder=1;g.add(lq);
 const base=lathe(round([[0,.05],[.86,.06],[.9,.18],[.62,.3],[0,.24]],.05),shine);base.renderOrder=6;g.add(base);
 const tube=new THREE.Mesh(new THREE.CylinderGeometry(.24,.24,.62,24),new THREE.MeshStandardMaterial({color:0xddd6cc,roughness:.4,envMap:env,envMapIntensity:.5}));tube.position.y=4.95;g.add(tube);
 const tex=new THREE.CanvasTexture(document.createElement('canvas')),orm=new THREE.CanvasTexture(document.createElement('canvas'));
 [tex,orm].forEach(t=>{t.anisotropy=renderer.capabilities.getMaxAnisotropy();t.wrapS=THREE.RepeatWrapping;t.offset.x=0});tex.colorSpace=THREE.SRGBColorSpace;
 const lm=new THREE.MeshStandardMaterial({map:tex,metalnessMap:orm,roughnessMap:orm,metalness:1,roughness:1,envMap:env,envMapIntensity:1.15});
 const label=new THREE.Mesh(new THREE.CylinderGeometry(1.004,1.004,3.98,120,1,true,-Math.PI),lm);label.position.y=.5+1.99;label.renderOrder=7;g.add(label);
 // válvula
 g.add(lathe(round([[.5,5.1],[.68,5.1],[.71,5.18],[.71,5.5],[.66,5.62],[.48,5.66],[.46,5.7]],.04),gold));
 g.add(lathe([[.46,5.6],[.46,6.0]],gold2));
 head.add(lathe(round([[.44,6.02],[.55,6.02],[.55,6.82],[.5,6.87],[0,6.87]],.045),gold));
 const noz=new THREE.Mesh(new THREE.CircleGeometry(.115,28),new THREE.MeshStandardMaterial({color:0xe9e4dc,roughness:.35,envMap:env}));noz.position.set(0,6.52,.556);head.add(noz);
 const hole=new THREE.Mesh(new THREE.CircleGeometry(.026,16),new THREE.MeshBasicMaterial({color:0x2a1c10}));hole.position.set(0,6.52,.56);head.add(hole);
 g.add(head);
 const cache={};
 return{group:g,head,setLabel(p){const k=p.n;const [a,b]=cache[k]||(cache[k]=drawLabel(p.n,p.fam));tex.image=a;orm.image=b;tex.needsUpdate=orm.needsUpdate=true}}}
