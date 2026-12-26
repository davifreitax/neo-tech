// NEO TECH: comportamento da página inicial. Textos de planos, guias e chat ficam nas listas abaixo.
{
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ic = n => `<svg class="i" aria-hidden="true"><use href="#${n}"/></svg>`;

/* ---------- conteúdo ---------- */
const planos = {
  emp: [
    {n:'Pontual',d:'Para resolver um problema ou fazer uma instalação',v:'Sob orçamento',t:'O que pode entrar',l:['Visita técnica e diagnóstico','Instalação de rede ou Wi-Fi','Configuração de backup','Manutenção de computadores']},
    {n:'Gestão mensal',tag:'Para o dia a dia',d:'Para ter alguém cuidando da tecnologia todo mês',v:'Por mensalidade',t:'O que pode entrar',l:['Monitoramento da rede','Suporte remoto e presencial','Backup acompanhado','Manutenção preventiva','Relatório mensal'],alvo:1},
    {n:'Projeto',d:'Para criar algo novo, do desenho à entrega',v:'Por projeto',t:'O que pode entrar',l:['Sistema, site ou aplicativo','Automação de processos','Assistente de IA','Infraestrutura completa','Treinamento da equipe']}],
  casa: [
    {n:'Computador',d:'Para consertar, limpar ou deixar mais rápido',v:'Sob orçamento',t:'O que pode entrar',l:['Diagnóstico de defeitos','Limpeza e troca de peças','Troca para SSD e memória','Formatação com seus arquivos salvos']},
    {n:'Rede da casa',tag:'Wi-Fi em todo cômodo',d:'Para o sinal chegar onde você usa',v:'Por instalação',t:'O que pode entrar',l:['Medição do sinal','Roteadores e repetidores','Cabeamento organizado','Câmeras e casa conectada'],alvo:1},
    {n:'Compra orientada',d:'Para comprar o computador certo sem pagar a mais',v:'Sob orçamento',t:'O que pode entrar',l:['Lista de peças para o seu uso','Comparação de modelos','Montagem e testes','Passagem dos seus dados']}]};

const guias = [
  {c:'Redes',t:'Por que o Wi-Fi da empresa cai, e o que olhar primeiro',r:'Antes de trocar de operadora, confira quatro pontos que costumam explicar a queda.',
   a:'<path d="M20 60a120 120 0 01170 0M48 88a80 80 0 01114 0M76 115a40 40 0 0158 0M105 138h.1"/>',
   x:[['Separe internet de Wi-Fi','Ligue um computador direto no roteador com cabo. Se no cabo a internet funciona bem, o problema está no Wi-Fi, e trocar de operadora não resolve.'],['Veja onde está o roteador','Paredes grossas, espelhos e metal enfraquecem o sinal. O ideal é um ponto alto e central, longe de micro-ondas.'],['Conte os aparelhos','Celulares, câmeras e TVs dividem o mesmo equipamento. Roteadores domésticos sofrem com muitos aparelhos ao mesmo tempo.'],['Quando chamar alguém','Se o sinal some em áreas fixas, um projeto com mais de um ponto de acesso ligado por cabo costuma ser melhor que repetidores.']]},
  {c:'Automação',t:'Como escolher a primeira tarefa para automatizar',r:'A melhor candidata é repetida, segue regras claras e acontece toda semana.',
   a:'<circle cx="40" cy="75" r="22"/><circle cx="105" cy="75" r="22"/><circle cx="170" cy="75" r="22"/><path d="M62 75h21M127 75h21M96 75l7 7 12-14M31 75h18M161 75h18M170 66v18"/>',
   x:[['Anote por uma semana','Peça que cada pessoa registre o que faz mais de uma vez por dia e quanto tempo leva. A lista quase sempre surpreende.'],['Procure regras claras','Se você consegue explicar a tarefa em frases do tipo "quando chegar isto, faça aquilo", ela é uma boa candidata.'],['Comece pequeno','Automatize uma etapa, use por alguns dias e só então avance. Erros aparecem cedo e são baratos de corrigir.'],['Mantenha uma saída','Toda automação precisa avisar quando falha e ter um jeito manual de concluir o trabalho.']]},
  {c:'Informática',t:'Consertar ou trocar o computador?',r:'Idade, preço do reparo e uso contam mais que a marca na hora da decisão.',
   a:'<rect x="35" y="15" width="140" height="90" rx="8"/><path d="M80 135h50M105 105v30M75 62l20 18 38-42"/>',
   x:[['Descubra o que está lento','Computador que demora a ligar e abrir programas muitas vezes ainda usa HD. A troca por um SSD costuma ser o ganho mais perceptível.'],['Compare o custo','Se o reparo passar de metade do preço de um equipamento equivalente, vale cotar um novo.'],['Confira o sistema','Um computador que não recebe mais atualizações de segurança é um risco, mesmo funcionando.'],['Salve os arquivos antes','Faça uma cópia dos seus dados antes de qualquer conserto, inclusive dos mais simples.']]}];

const chat = [
  ['Qual unidade teve mais quedas este mês?','A Filial Norte: 4 quedas e 52 minutos fora do ar. Três foram no link principal, sempre entre 7h e 9h. Ativar o link reserva automático reduziria esse tempo para cerca de 3 minutos.','Histórico do NEO Agente, chamado 48213'],
  ['O backup de ontem rodou?','Rodou às 22h00 e terminou às 23h12, sem erros: 1,4 TB copiados para o NAS-BACKUP. A restauração de teste das 8h também passou.','Painel de automações, execução 90417'],
  ['Quais máquinas precisam de atenção?','Três. SRV-BD-02 está com 82% de memória, CAM-PATIO-04 está sem energia na porta 14 e IMP-FISCAL-02 tem 8% de toner. Posso abrir as tarefas agora.','Inventário de ativos, 218 itens']];

/* ---------- NEO Central ---------- */
NEO.liga($('#painel')); $('#mapa').innerHTML = NEO.topo();

/* ---------- abas de infraestrutura ---------- */
const abas = $$('.aba');
const aba = (n, foco) => abas.forEach((b, i) => { const v = i === n; b.setAttribute('aria-selected', v); b.tabIndex = v ? 0 : -1; $('#' + b.getAttribute('aria-controls')).hidden = !v; if (v && foco) b.focus(); });
abas.forEach((b, i) => {
  b.addEventListener('click', () => aba(i));
  b.addEventListener('keydown', e => { const d = {ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1}[e.key]; if (d) { e.preventDefault(); aba((i + d + 3) % 3, true); } });
});

/* ---------- conversa ---------- */
const log = $('#log');
const bal = (t, eu) => { const d = document.createElement('div'); d.className = 'bal' + (eu ? ' eu' : ''); d.style.whiteSpace = 'pre-line'; d.textContent = t; log.append(d); };
const pergunta = i => { log.textContent = ''; bal(chat[i][0], true); bal(chat[i][1]); const f = document.createElement('small'); f.className = 'fonte'; f.textContent = 'Fonte: ' + chat[i][2]; log.append(f); $('#ops').innerHTML = chat.map((c, j) => j === i ? '' : `<button data-i="${j}">${c[0]}</button>`).join(''); };
$('#ops').addEventListener('click', e => e.target.dataset.i && pergunta(+e.target.dataset.i)); pergunta(0);

/* ---------- planos ---------- */
const plano = k => { $('#cards').innerHTML = planos[k].map(p => `<div class="cd plano${p.alvo ? ' alvo' : ''}">${p.tag ? `<span class="pill">${p.tag}</span>` : ''}<h3>${p.n}</h3><p>${p.d}</p><div class="val">${p.v}</div><a class="bt ${p.alvo ? 'cheio' : 'vaz'}" href="#contato" data-plano="${p.n}">Pedir proposta</a><h4>${p.t}</h4><ul class="ck">${p.l.map(x => `<li>${ic('ok')}${x}</li>`).join('')}</ul></div>`).join(''); };
$('.troca').addEventListener('click', e => { const k = e.target.dataset.pl; if (!k) return; $$('.troca button').forEach(b => b.setAttribute('aria-pressed', b === e.target)); plano(k); }); plano('emp');

/* ---------- guias ---------- */
$('#posts').innerHTML = guias.map((g, i) => `<article class="cd post"><div class="cap"><svg viewBox="0 0 210 150" aria-hidden="true">${g.a}</svg></div><div><span class="et">${g.c}</span><h3>${g.t}</h3><p>${g.r}</p><button class="lk" data-g="${i}">Ler guia</button></div></article>`).join('');
const dlg = $('#guia');
$('#posts').addEventListener('click', e => { const g = guias[e.target.dataset.g]; if (!g) return; $('#gt').textContent = g.t; $('#gc').innerHTML = `<p>${g.r}</p>` + g.x.map(([h, p]) => `<h3>${h}</h3><p>${p}</p>`).join(''); dlg.showModal(); dlg.scrollTop = 0; });
dlg.addEventListener('click', e => (e.target === dlg || e.target.closest('.fecha')) && dlg.close());

}
