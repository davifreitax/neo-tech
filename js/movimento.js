// NEO TECH: movimento ao rolar, em todas as páginas. A rolagem é a normal do navegador; aqui só se lê a posição.
// Palco = trecho que fica parado na tela enquanto uma cena dá lugar à outra na mesma posição.
(() => {
if (!CSS.supports('overflow', 'clip')) return;
// Muito Windows vem com os efeitos de animação desligados só por desempenho. Nesses aparelhos o movimento roda, com um botão para parar.
if (matchMedia('(prefers-reduced-motion:reduce)').matches) {
  let parado = false; try { parado = localStorage.getItem('neotech-animacoes') === 'nao'; } catch {}
  const b = document.createElement('button'); b.className = 'anima'; b.type = 'button'; b.textContent = parado ? 'Ativar animações' : 'Parar animações';
  b.onclick = () => { try { localStorage.setItem('neotech-animacoes', parado ? 'sim' : 'nao'); } catch {} location.reload(); }; document.body.append(b); if (parado) return;
}
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const lim = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t, faixa = (v, a, b) => lim((v - a) / (b - a)), macio = t => t * t * (3 - 2 * t), solta = t => 1 - (1 - t) ** 3;
const TOPO = 84, raiz = document.documentElement; raiz.classList.add('mv');
const pinta = (el, t, o = 1) => { el.style.transform = t; el.style.opacity = o >= .999 ? '' : o.toFixed(3); };
const limpa = el => { el.style.transform = el.style.opacity = ''; };
const topoDe = el => { let y = 0; for (; el; el = el.offsetParent) y += el.offsetTop; return y; };
const regua = document.createElement('div'); regua.style.cssText = 'position:fixed;top:0;height:100svh;width:0;visibility:hidden'; document.body.append(regua);

/* ---------- palcos ---------- */
const palcos = [];
class Palco {
  constructor({ classe, cenas, passos, ancoras, compasso, pausa, mede, desenha }) {
    Object.assign(this, { cenas, passos, ancoras, compasso, pausa, medeCenas: mede, desenha }); this.pai = cenas[0].parentNode; this.marco = document.createComment('palco'); cenas[0].before(this.marco);
    this.trilho = document.createElement('div'); this.trilho.className = 'trilho ' + classe; this.fixo = document.createElement('div'); this.fixo.className = 'fixo'; this.trilho.append(this.fixo); this.ligado = false; palcos.push(this);
  }
  liga(v) {
    if (v === this.ligado) return; this.ligado = v;
    if (v) { this.marco.after(this.trilho); this.fixo.append(...this.cenas); } else { this.marco.after(...this.cenas); this.trilho.remove(); }
    this.cenas.forEach(c => { c.classList.toggle('cena', v); c.classList.remove('viva'); }); this.troca?.(v);
  }
  mede(vista) {
    this.liga(vista >= 430); if (!this.ligado) return this.desmonta();
    this.desmonta(); this.cenas.forEach(c => { c.style.height = ''; c.style.visibility = ''; }); const alturas = this.cenas.map(c => { const m = c.matches('section') ? $('.w', c) : c; m.style.zoom = ''; c.style.height = 'auto'; const h = m.offsetHeight; return h; });
    const livre = this.primeiraAlta ? 1 : 0; for (let i = livre; i < alturas.length; i++) { const z = (vista - 16) / alturas[i]; if (z < .8) { this.liga(false); return this.desmonta(); } if (z < 1) { const m = this.cenas[i].matches('section') ? $('.w', this.cenas[i]) : this.cenas[i]; if (m !== this.cenas[i]) m.style.zoom = z.toFixed(3); else [...m.children].forEach(f => f.style.zoom = z.toFixed(3)); } }
    this.h = livre ? Math.max(vista, alturas[0]) : vista; this.cenas.forEach((c, i) => c.style.height = (i === 0 && livre ? this.h : vista) + 'px');
    this.passo = Math.max(380, vista * this.compasso); const st = TOPO + vista - this.h; this.fixo.style.height = this.h + 'px'; this.fixo.style.top = st + 'px'; this.trilho.style.height = this.h + this.passo * (this.passos - 1 + .3) + 'px'; this.st = st; this.medeCenas?.(this);
  }
  posiciona() { if (this.ligado) this.ini = topoDe(this.trilho) - this.st; }
  desmonta() { this.cenas.forEach(c => { limpa(c); c.style.height = ''; $$('[style]', c).forEach(e => { if (e._some !== undefined) { e._some = undefined; e.style.visibility = ''; } if (e.style.transform || e.style.opacity || e.style.zoom) { limpa(e); e.style.zoom = ''; } });  }); }
  vai(i, modo) { irPara(this.ini + this.passo * i + (i ? 4 : 0), modo === 'instant'); }
  quadro(y) { if (!this.ligado) return; const perto = y > this.ini - tela * 1.5 && y < this.ini + this.passo * this.passos + tela; if (perto !== this.perto) { this.perto = perto; this.trilho.classList.toggle('perto', perto); } const ad = this.primeiraAlta ? Math.min(this.ini, 160) : 0, f0 = (y - this.ini + ad) / (this.passo + ad), p = lim(f0 < 1 ? f0 : (y - this.ini) / this.passo, 0, this.passos - 1), i = Math.min(this.passos - 2, Math.floor(p)), [a, b] = this.pausa(i), t = macio(faixa(p - i, a, b)); if (this.ult === i + t) return; this.ult = i + t; this.desenha(i, t, this); }
}
/** Texto que sobe e some, ou que chega de baixo, uma linha depois da outra. t: 0 fora, 1 no lugar. */
const linhas = (els, t, dy) => els.forEach((e, k) => { const q = solta(faixa(t, k * .12, .55 + k * .12)); pinta(e, q > .999 ? '' : `translate3d(0,${(dy * (1 - q)).toFixed(1)}px,0)`, q); });
const cubo = (el, ang, tam, eixo, longe = 0) => { const some = Math.abs(ang) > 89.5; if (el._some !== some) { el._some = some; el.style.visibility = some ? 'hidden' : 'visible'; } if (some) return; pinta(el, Math.abs(ang) < .01 ? '' : `perspective(1700px) translateZ(${(-tam / 2 - longe).toFixed(1)}px) rotate${eixo}(${ang.toFixed(2)}deg) translateZ(${tam / 2}px)`); };

const hero = $('.hero'), redes = $('#trabalho');
if (hero && redes) {
  const quadro = $('.quadro', redes), apps = $$('.app', quadro), faces = document.createElement('div'), abas = $$('.aba', redes), textoH = [...$('.w>div', hero).children], cartao = $('.solto', hero); faces.className = 'faces'; let A, B, el, atual = -1, hF = 0, foto = null, fotoOk = false; const malha = document.createElement('div'); malha.className = 'malha'; hero.prepend(malha);
  if (innerWidth > 760) { foto = new Image(); foto.className = 'foto'; foto.alt = ''; foto.src = 'assets/equipe-ia.webp'; foto.decode().then(() => { fotoOk = true; pl.ult = null; }, () => {}); $('.janela', hero).append(foto); }
  const vivo = $('.janela .pn', hero); let naFoto = false;
  const textoR = [$('h2', redes), $('[role=tablist]', redes), $('.mais', redes)];
  const escolhe = n => { if (n === atual) return; atual = n; abas.forEach((b, i) => { b.setAttribute('aria-selected', i === n); b.tabIndex = i === n ? 0 : -1; apps[i].hidden = i !== n; }); };
  const pl = new Palco({ classe: 'abertura', cenas: [hero, redes], passos: 4, compasso: .95, ancoras: { trabalho: 1 }, pausa: i => i ? [.22, .82] : [.02, .86],
    mede(s) { const f = s.fixo.getBoundingClientRect(), r = e => { const q = e.getBoundingClientRect(); return { x: q.left - f.left + q.width / 2, y: q.top - f.top + q.height / 2, w: q.width, h: q.height }; }; el = innerWidth > 1120 ? $('.janela', hero) : $('.vit', hero); A = r(el); B = r(quadro); hF = faces.offsetHeight; atual = -1; s.ult = null; },
    desenha(i, t) {
      const g = i ? 1 : t, x = mix(A.x, B.x, g), y = mix(A.y, B.y, g), alt = mix(A.h, B.h, g), funda = Math.sin(g * Math.PI);
      linhas(textoH, 1 - faixa(g, 0, .55), -70); { const m = 1 - faixa(g, .25, .85); pinta(malha, `translate3d(${((1 - m) * 30).toFixed(2)}%,0,0)`, m); if (m < .002) malha.style.visibility = 'hidden'; else malha.style.visibility = ''; }
      if (fotoOk && naFoto !== g > 0) { naFoto = g > 0; foto.style.visibility = naFoto ? 'visible' : ''; vivo.style.visibility = naFoto ? 'hidden' : ''; }
      if (cartao) pinta(cartao, g ? `perspective(1200px) translate3d(${-90 * g}px,${-140 * g}px,${260 * g}px) rotateY(${50 * g}deg)` : '', innerWidth > 1120 ? 1 - faixa(g, .08, .4) : 1 - faixa(g, .02, .16));
      const gira = (e, R, ang) => pinta(e, ang === 0 && Math.abs(x - R.x) < .5 ? '' : `translate3d(${(x - R.x).toFixed(1)}px,${(y - R.y).toFixed(1)}px,0) perspective(${Math.round(R.h * 3)}px) scale(${(alt / R.h * (1 - .1 * funda)).toFixed(4)}) rotateY(${ang.toFixed(2)}deg) rotateX(${(7 * funda).toFixed(2)}deg)`, Math.abs(ang) >= 89.9 ? 0 : 1);
      gira(el, A, g < .5 ? -180 * g : -90); gira(quadro, B, g > .5 ? 180 * (1 - g) : 90); linhas(textoR, faixa(g, .55, 1), 70);
      const n = i ? i - 1 + t : 0; apps.forEach((a, k) => cubo(a, lim((n - k) * 90, -90, 90), hF, 'X', 60 * Math.sin((n % 1) * Math.PI))); escolhe(Math.round(n));
      el.style.visibility = g > .5 ? 'hidden' : ''; quadro.style.visibility = g < .5 ? 'hidden' : ''; hero.classList.toggle('viva', g < .5); redes.classList.toggle('viva', g >= .5);
    } });
  pl.primeiraAlta = true; pl.troca = v => { if (v) { quadro.append(faces); faces.append(...apps); } else { quadro.append(...apps); faces.remove(); atual = -1; escolhe(0); } };
  abas.forEach((b, i) => { b.addEventListener('click', () => pl.ligado && pl.vai(i + 1)); b.addEventListener('keydown', e => { const d = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key]; if (d && pl.ligado) pl.vai((i + d + 3) % 3 + 1); }); });
}

for (const s of $$('#servicos')) {
  const ps = $$('.prod', s); if (ps.length < 2) continue; let L = 0; const imgs = ps.map(p => $('.palco', p)), textos = ps.map(p => [...$(':scope>div', p).children]);
  new Palco({ classe: 'produtos', cenas: ps, passos: ps.length, compasso: .95, ancoras: Object.fromEntries(ps.map((p, i) => [p.id, i]).filter(x => x[0])), pausa: () => [.24, .84], mede: s => { s.ult = null; L = imgs[0].offsetWidth; },
    desenha(i, t) { ps.forEach((p, k) => { const n = i + t - k, perto = Math.abs(n) < 1; p.classList.toggle('viva', Math.abs(n) < .5); cubo(imgs[k], lim(-n * 90, -90, 90), L, 'Y', 160 * Math.sin(t * Math.PI)); linhas(textos[k], perto ? (n > 0 ? 1 - faixa(n, 0, .5) : faixa(n, -.5, 0)) : 0, n > 0 ? -50 : 50); }); } });
}

/* ---------- entradas e saídas das outras partes: k é a posição do item na fila ---------- */
const P = 'perspective(1100px) ';
const ESTILOS = {
  leque: { e: (q, k, n) => P + `translate3d(${(1 - q) * (((n - 1) / 2 - k) * 78)}%,${(1 - q) * 90}px,0) rotateZ(${(1 - q) * (k - (n - 1) / 2) * 9}deg) rotateY(${(1 - q) * 28}deg)`, s: q => P + `translateY(${-30 * q}px) rotateX(${38 * q}deg) scale(${1 - .1 * q})` },
  moeda: { e: q => P + `rotateY(${(1 - q) * -100}deg) scale(${mix(.7, 1, q)})`, s: q => P + `rotateY(${80 * q}deg)` },
  dobra: { o: '50% 0', e: q => P + `rotateX(${(1 - q) * -78}deg)`, s: q => P + `rotateX(${46 * q}deg)` },
  vira: { e: (q, k) => P + `translateX(${(1 - q) * 60}px) rotateY(${(1 - q) * 84}deg)`, s: q => P + `rotateY(${-60 * q}deg) scale(${1 - .12 * q})` },
  porta: { o: '100% 50%', e: q => P + `rotateY(${(1 - q) * 62}deg)`, s: q => P + `rotateY(${-34 * q}deg)` },
  levanta: { o: '50% 100%', e: q => P + `translateY(${(1 - q) * 110}px) rotateX(${(1 - q) * 48}deg) scale(${mix(.86, 1, q)})`, s: q => P + `translateY(${-24 * q}px) rotateX(${34 * q}deg)` },
  sobe: { e: q => `translate3d(0,${(1 - q) * 56}px,0)`, s: q => `translate3d(0,${-36 * q}px,0) scale(${1 - .04 * q})` },
  recua: { s: q => P + `translateY(${40 * q}px) rotateX(${30 * q}deg) scale(${1 - .16 * q})` },
};
const FILA = [['.sec .centro>h2,.sec h2.centro,.sec.centro .w>h2,.sec .w>.lead,.cont h2,.casos h2', 'sobe'], ['.sec .centro>.lead', 'sobe'], ['.quatro .serv', 'leque'], ['.nums>div', 'moeda'], ['#como .cd', 'dobra'], ['#cards .cd', 'vira'], ['#posts .cd', 'levanta'], ['.rs', 'porta'], ['.noite .w>div:first-child', 'sobe'], ['.troca', 'sobe'], ['.abre img', 'recua'], ['.casos dl>div', 'sobe'], ['.etapas>li', 'moeda'], ['.linha>div', 'levanta'], ['.sec:not(#contato) dl>div', 'sobe'], ['.prod .palco', 'vira'], ['.hero .janela', 'recua']];
let itens = [], extras = [];
const junta = () => { itens.forEach(i => { limpa(i.el); i.el.style.willChange = ''; }); const vistos = new Set(); itens = FILA.flatMap(([s, tipo]) => $$(s).filter(el => !vistos.has(el) && !el.closest('.trilho') && !el.closest('.cont form') && vistos.add(el)).map(el => ({ el, tipo, est: ESTILOS[tipo] }))); itens.forEach(i => { if (i.est.o) i.el.style.transformOrigin = i.est.o; }); };
const menta = $('.menta'); let palavras = []; if (menta && $('p', menta) && !$('p', menta).children.length) { const p = $('p', menta); const ts = p.textContent.split(' '); p.textContent = ''; ts.forEach((w, i) => { const s = document.createElement('span'); s.textContent = w; p.append(s, i < ts.length - 1 ? ' ' : ''); palavras.push(s); }); }
const linha = $('.linha');

let vista, tela, fim, y = scrollY, alvo = y, antes = 0, largura = 0, altura = 0;
const mede = () => {
  largura = innerWidth; altura = regua.offsetHeight; tela = altura; vista = tela - TOPO; palcos.forEach(p => p.mede(vista)); palcos.forEach(p => p.posiciona()); junta(); fim = raiz.scrollHeight - innerHeight;
  for (const i of itens) { i.top = topoDe(i.el); i.h = i.el.offsetHeight; } for (const i of itens) { const fila = itens.filter(j => j.tipo === i.tipo && Math.abs(j.top - i.top) < 6); i.k = fila.indexOf(i); i.n = fila.length; const a = tela * (.05 * i.k); i.a = i.top - tela * .97 + a; i.b = i.top - tela * .56 + a; if (i.b > fim - 8) { const d = i.b - fim + 8; i.a -= d; i.b -= d; } i.c = i.top + i.h - TOPO - vista * .3; i.d = i.top + i.h - TOPO - vista * .04; if (i.c < i.b) i.c = Math.min(i.d - 1, i.b); }
  extras = []; if (menta) { const t = topoDe(menta), h = menta.offsetHeight; extras.push(v => { const q = faixa(v, t - tela * .82, t + h / 2 - tela * .5) * (palavras.length + 6); palavras.forEach((s, k) => { const o = mix(.22, 1, Math.round(lim((q - k) / 6) * 8) / 8); if (s._o !== o) { s._o = o; s.style.opacity = o; } }); }); }
  if (linha) { const t = topoDe(linha); extras.push(v => linha.style.setProperty('--ln', faixa(v, t - tela * .85, t - tela * .4).toFixed(3))); }
  desliza?.resize(); desenha(y);
};
const desenha = v => {
  palcos.forEach(p => p.quadro(v));
  for (const i of itens) { const e = i.est.e ? solta(faixa(v, i.a, i.b)) : 1, s = macio(faixa(v, i.c, i.d)), chave = e + s * 2; if (chave === i.u) continue; i.u = chave; const mexe = s > 0 && s < 1 || e > 0 && e < 1; if (mexe !== i.m) { i.m = mexe; i.el.style.willChange = mexe ? 'transform,opacity' : ''; } if (s > 0) pinta(i.el, i.est.s(s, i.k, i.n), 1 - s); else if (e < 1) pinta(i.el, i.est.e(e, i.k, i.n), lim(e * 1.6)); else limpa(i.el); }
  extras.forEach(f => f(v));
};
/* ---------- rolagem: a rodinha do mouse desliza (Lenis); toque, teclado e barra seguem o navegador ---------- */
const desliza = window.Lenis && matchMedia('(hover:hover) and (pointer:fine)').matches ? new Lenis({ lerp: .105, wheelMultiplier: 1, smoothWheel: true, prevent: n => !!n.closest?.('dialog,textarea,select') }) : null;
const roda = agora => {
  const dt = Math.min(50, agora - antes); antes = agora; desliza?.raf(agora); alvo = scrollY;
  if (alvo !== y) { const d = alvo - y, direto = desliza?.isScrolling === 'smooth' || Math.abs(d) < .5 || Math.abs(d) > tela * 3; y = direto ? alvo : y + d * (1 - Math.exp(-dt / 55)); desenha(y); }
  requestAnimationFrame(roda);
};
requestAnimationFrame(t => { antes = t; roda(t); });
const irPara = (y, ja) => ja ? (desliza ? desliza.scrollTo(y, { immediate: true, force: true }) : scrollTo({ top: y, behavior: 'instant' })) : desliza ? desliza.scrollTo(y, { duration: 1.1 }) : scrollTo({ top: y, behavior: 'smooth' });

/* ---------- links internos, teclado e medidas ---------- */
const acha = id => { for (const p of palcos) if (p.ligado && id in p.ancoras) return [p, p.ancoras[id]]; };
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'), id = a?.hash.slice(1), r = a && acha(id), d = a && document.getElementById(id); if (!r && !d || a.classList.contains('pula') || e.ctrlKey || e.metaKey) return; e.preventDefault(); history.pushState(null, '', a.hash); if (id === 'topo') irPara(0); else if (r) r[0].vai(r[1]); else irPara(topoDe(d) - 96); });
const daHash = () => { const id = location.hash.slice(1), r = id && acha(id); if (r) r[0].vai(r[1], 'instant'); else if (id && document.getElementById(id)) irPara(topoDe(document.getElementById(id)) - 96, true); };
addEventListener('popstate', daHash);
document.addEventListener('focusin', e => { if (!e.target.matches(':focus-visible')) return; for (const p of palcos) { if (!p.ligado) continue; const i = p.cenas.findIndex(c => c.contains(e.target)); if (i >= 0 && !p.cenas[i].classList.contains('viva')) p.vai(i); } });
const cartoes = $('#cards'); if (cartoes) new MutationObserver(() => { mede(); [...cartoes.children].forEach((c, k) => c.animate([{ transform: P + 'rotateY(-88deg)', opacity: 0 }, { transform: P + 'rotateY(0)', opacity: 1 }], { duration: 520, delay: k * 90, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' })); }).observe(cartoes, { childList: true });
let espera; const refaz = () => { clearTimeout(espera); espera = setTimeout(() => { if (innerWidth !== largura || regua.offsetHeight !== altura) mede(); }, 120); }; addEventListener('resize', refaz);
mede(); setTimeout(() => location.hash && daHash()); document.fonts.ready.then(() => { mede(); if (location.hash && !performance.getEntriesByType('navigation')[0]?.type.includes('back')) daHash(); }); addEventListener('load', mede);
window.NEOMovimento = { palcos, mede, desliza, desenha: v => { y = alvo = v; desenha(v); } };
})();
