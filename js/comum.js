// NEO TECH: menu e formulário de contato, usados em todas as páginas.
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const FONE = '5522981595324';

/* ---------- menu ---------- */
const menu = $('#menu'), burg = $('.burg'), grupos = $$('.menu>div');
const fecha = (menos) => grupos.forEach(g => g !== menos && (g.classList.remove('aberto'), $('button', g).setAttribute('aria-expanded', false)));
const abre = (g, v) => { fecha(g); g.classList.toggle('aberto', v); $('button', g).setAttribute('aria-expanded', v); };
const fechaMenu = () => { menu.classList.remove('on'); burg.setAttribute('aria-expanded', false); fecha(); };
const largo = matchMedia('(min-width:1121px) and (hover:hover)');
grupos.forEach(g => {
  g.addEventListener('pointerenter', e => largo.matches && e.pointerType === 'mouse' && abre(g, true));
  g.addEventListener('pointerleave', e => largo.matches && e.pointerType === 'mouse' && abre(g, false));
  $('button', g).addEventListener('click', e => abre(g, largo.matches && e.detail ? true : !g.classList.contains('aberto')));
});
burg.addEventListener('click', () => burg.setAttribute('aria-expanded', menu.classList.toggle('on')));
menu.addEventListener('click', e => e.target.closest('a') && fechaMenu());
document.addEventListener('click', e => e.target.closest('.topo') || fechaMenu());
document.addEventListener('keydown', e => e.key === 'Escape' && fechaMenu());

/* ---------- contato: monta a mensagem do WhatsApp ---------- */
const campos = ['nome', 'empresa', 'servico', 'msg'].map(i => $('#' + i)), env = $('#enviar'), falta = $('#falta');
const monta = () => {
  const [n, e, s, m] = campos.map(c => c.value.trim());
  env.href = `https://wa.me/${FONE}?text=` + encodeURIComponent(`Olá, NEO TECH! Meu nome é ${n}${e ? `, da empresa ${e}` : ''}.\nAssunto: ${s}\n\n${m}`);
  try { sessionStorage.setItem('neotech-contato', JSON.stringify(campos.map(c => c.value))); } catch {}
};
try { (JSON.parse(sessionStorage.getItem('neotech-contato')) || []).forEach((v, i) => v && (campos[i].value = v)); } catch {}
const srv = $('#form').dataset.servico; if (srv) campos[2].value = srv;
$('#form').addEventListener('input', () => { falta.textContent = ''; monta(); });
$('#form').addEventListener('submit', e => { e.preventDefault(); env.click(); });
env.addEventListener('click', e => {
  const v = [campos[0], campos[3]].find(c => !c.value.trim());
  if (v) { e.preventDefault(); falta.textContent = v.id === 'nome' ? 'Escreva seu nome para continuar.' : 'Conte em uma frase o que você precisa.'; v.focus(); } else monta();
});
document.addEventListener('click', e => {
  const a = e.target.closest('[data-serv],[data-plano]'); if (!a) return;
  if (a.dataset.serv) campos[2].value = a.dataset.serv;
  if (a.dataset.plano && !campos[3].value) campos[3].value = `Tenho interesse no formato "${a.dataset.plano}". `;
  monta();
});
monta();
}
