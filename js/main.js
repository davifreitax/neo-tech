// NEO TECH: abas, calculadora e números do painel de exemplo.
{
const $ = s => document.querySelector(s), abas = [...document.querySelectorAll('.aba')];
const aba = (n, foco) => abas.forEach((b, i) => { const v = i === n; b.setAttribute('aria-selected', v); b.tabIndex = v ? 0 : -1; $('#' + b.getAttribute('aria-controls')).hidden = !v; if (v && foco) b.focus(); });
abas.forEach((b, i) => {
  b.addEventListener('click', () => aba(i));
  b.addEventListener('keydown', e => { const d = {ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); aba((i + d + 3) % 3, true); } });
});

/* calculadora: gasto atual com tarefa repetida, em 52 semanas */
const r = [1, 2, 3].map(n => $('#r' + n)), nf = n => Math.round(n).toLocaleString('pt-BR'); let visto = 0, alvo = 0, anda = 0;
const passo = () => { visto += (alvo - visto) * .16; if (Math.abs(alvo - visto) < 1) visto = alvo; $('#gasto').textContent = 'R$ ' + nf(visto); anda = visto === alvo ? 0 : requestAnimationFrame(passo); };
const conta = () => {
  const [p, h, c] = r.map(e => +e.value); $('#o1').textContent = p; $('#o2').textContent = h + ' h'; $('#o3').textContent = 'R$ ' + c; r.forEach(e => e.style.setProperty('--v', (e.value - e.min) / (e.max - e.min) * 100 + '%'));
  alvo = p * h * 52 * c; $('#horas').textContent = nf(p * h * 52); if (!anda) anda = requestAnimationFrame(passo);
};
r.forEach(e => e.addEventListener('input', conta)); conta();
let conta1 = ''; $('#querer').addEventListener('click', () => { const m = $('#msg'); if (!m.value || m.value === conta1) { conta1 = `Pela calculadora do site, gasto cerca de R$ ${nf(alvo)} por ano em tarefa repetida. Quero reduzir. `; m.value = conta1; m.dispatchEvent(new Event('input', {bubbles: true})); } });

/* painel de exemplo: os números andam enquanto ele está na tela */
const num = { tarefas: 1286, conversas: 214 }; setInterval(() => { if (document.hidden || scrollY > innerHeight) return; num.tarefas += 1 + Math.floor(Math.random() * 3); if (Math.random() < .5) num.conversas++; for (const k in num) $(`[data-n=${k}]`).textContent = nf(num[k]); }, 1800);
}
