// NEO Central: desenha o painel (.nc) e o aplicativo (.na). Os dados ficam nas listas abaixo.
window.NEO = (() => {
const P = {casa:'M3 11l9-8 9 8v10H3zM9 21v-7h6v7',rede:'M9 3h6v5H9zM2 16h6v5H2zM16 16h6v5h-6zM12 8v4M5 16v-4h14v4',srv:'M3 3h18v7H3zM3 14h18v7H3zM7 6.500h.01M7 17.500h.01M12 6.500h5M12 17.500h5',graf:'M3 3v18h18M7 15l4-5 3 3 6-8',sino:'M6 10a6 6 0 0112 0c0 6 2.500 7 2.500 7h-17S6 16 6 10M10 21h4',raio:'M13 2L4 14h7l-1 8 9-12h-7z',sens:'M12 14a2 2 0 100-4 2 2 0 000 4M7 17a7 7 0 010-10M17 7a7 7 0 010 10M4 20A11 11 0 014 4M20 4a11 11 0 010 16',lista:'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01',esc:'M12 2l8 3v6c0 5-3.400 9-8 11-4.600-2-8-6-8-11V5zM8.500 12l2.500 2.500 4.500-5',chave:'M8 15a4 4 0 110-.01M11 12l9-9M16 7l3 3',disco:'M4 6c0-4 16-4 16 0v12c0 4-16 4-16 0zM4 6c0 4 16 4 16 0M4 12c0 4 16 4 16 0',ia:'M12 3l2.200 6.800L21 12l-6.800 2.200L12 21l-2.200-6.800L3 12l6.800-2.200z',doc:'M6 2h9l5 5v15H6zM14 2v6h6M9 13h7M9 17h7',lupa:'M10 17a7 7 0 100-14 7 7 0 000 14M15.500 15.500L21 21',baixo:'M5 9l7 7 7-7',wifi:'M2 9a15 15 0 0120 0M5.500 13a10 10 0 0113 0M9 16.700a5 5 0 016 0M12 20h.01',cam:'M2 6h14v12H2zM16 11l6-3v8l-6-3z',imp:'M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6z',pc:'M2 4h20v13H2zM8 21h8M12 17v4',plc:'M4 4h16v16H4zM8 8h3v3H8zM14 8h2M14 11h2M8 15h8M9 1v3M15 1v3M9 20v3M15 20v3'};
const k = n => `<svg class="k" viewBox="0 0 24 24" aria-hidden="true"><path d="${P[n]}"/></svg>`;
let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
const base = (document.currentScript?.src || '').replace(/js\/central\.js.*/, '');
const logo = `<img src="${base}assets/logo.png" alt="">`;

/* 24 h de tráfego em Mb/s, um ponto a cada 10 min, terminando às 14h20 */
const N = 145, fim = 14 * 60 + 20;
const hora = i => { const m = (fim - (N - 1 - i) * 10 + 2880) % 1440; return String(m / 60 | 0).padStart(2, 0) + 'h' + String(m % 60).padStart(2, 0); };
const carga = h => 90 + 560 * Math.exp(-((h - 10.5) ** 2) / 7) + 520 * Math.exp(-((h - 15) ** 2) / 8) + (h > 21.9 && h < 23.2 ? 60 : 0);
const des = [], sub = [];
for (let i = 0; i < N; i++) { const h = ((fim - (N - 1 - i) * 10 + 2880) % 1440) / 60, c = carga(h); des.push(c * (.86 + rnd() * .26)); sub.push(c * .36 * (.8 + rnd() * .35) + (h > 21.9 && h < 23.2 ? 430 * (.9 + rnd() * .15) : 0)); }

des[N - 1] = 612; sub[N - 1] = 226; const pico = des.indexOf(Math.max(...des));
const linha = (d, w, h, max, y0 = 0, x0 = 0) => d.map((v, i) => `${i ? 'L' : 'M'}${(x0 + i * w / (d.length - 1)).toFixed(1)} ${(y0 + h - v / max * h).toFixed(1)}`).join('');
const grafico = (W, H, cel) => {
  const x0 = 40, y0 = 8, w = W - x0 - 8, h = H - 32, mx = 800, L = linha(des, w, h, mx, y0, x0), S = linha(sub, w, h, mx, y0, x0), fecha = `L${x0 + w} ${y0 + h}L${x0} ${y0 + h}Z`;
  const px = i => x0 + i * w / (N - 1), py = v => y0 + h - v / mx * h, q = 46;
  return `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="display:block">
  ${[0, 200, 400, 600, 800].map(v => `<path d="M${x0} ${py(v)}h${w}" stroke="${v ? '#e9edf3' : '#c5cddb'}"/><text x="${x0 - 7}" y="${py(v) + 4}" text-anchor="end" font-size="10.5" fill="#5b6579">${v}</text>`).join('')}
  ${(cel ? [10, 58, 106, 142] : [10, 34, 58, 82, 106, 130]).map(i => `<text x="${px(i)}" y="${H - 5}" text-anchor="middle" font-size="10.5" fill="#5b6579">${cel && i === 142 ? 'agora' : hora(i)}</text>`).join('')}
  <path d="${L}${fecha}" fill="#0b4dff" opacity=".1"/><path d="${S}${fecha}" fill="#12a37a" opacity=".1"/>
  <path d="${L}" fill="none" stroke="#0b4dff" stroke-width="2" stroke-linejoin="round"/><path d="${S}" fill="none" stroke="#12a37a" stroke-width="2" stroke-linejoin="round"/>
  ${cel ? '' : `<path d="M${px(q)} ${y0}V${y0 + h}" stroke="#5b6579" stroke-width="1.500" stroke-dasharray="6 4"/><text x="${px(q) + 7}" y="${y0 + 12}" font-size="11" font-weight="600" fill="#27304a">Janela de backup</text>`}
  <circle cx="${px(N - 1)}" cy="${py(des[N - 1])}" r="4.500" fill="#0b4dff" stroke="#fff" stroke-width="2"/><circle cx="${px(N - 1)}" cy="${py(sub[N - 1])}" r="4.500" fill="#12a37a" stroke="#fff" stroke-width="2"/>
  <path class="mira" stroke="#27304a" d=""/></svg>`;
};
const mini = (cor, f) => { const d = Array.from({length: 22}, (_, i) => f(i) + rnd() * 9); return `<svg class="sp" viewBox="0 0 74 30" aria-hidden="true"><path d="${linha(d, 70, 24, Math.max(...d), 3, 2)}" fill="none" stroke="${cor}" stroke-width="1.800" stroke-linejoin="round"/></svg>`; };

const kpis = [
  ['Disponibilidade', '99,97', '%', '<span class="up">+0,02</span> em 30 dias', '#12a37a', i => 40 + i / 3], ['Tráfego agora', '612', 'Mb/s', `Pico de ${Math.round(des[pico])} às ${hora(pico)}`, '#0b4dff', i => 12 + 26 * Math.sin(i / 7)],
  ['Ativos no ar', '214', 'de 218', '4 fora, 1 em manutenção', '#0b4dff', i => 40 - (i > 15 ? 7 : 0)], ['Automações hoje', '1.286', '', '<span class="up">99,4%</span> sem falha', '#7a4de0', i => 5 + i * 2],
  ['Alertas abertos', '4', '', '1 crítico, 3 de atenção', '#e5484d', i => 14 + 14 * Math.cos(i / 3)], ['Latência média', '3,8', 'ms', '<span class="up">-0,6 ms</span> desde ontem', '#0b4dff', i => 40 - i]];
const ativos = [
  ['srv','SRV-ARQ-01','10.10.1.11','Rack A, U12',34,61,'0,4 ms','212 d','','No ar'],['srv','SRV-BD-02','10.10.1.14','Rack A, U14',71,82,'0,5 ms','212 d','wa','Memória alta'],
  ['srv','SRV-APP-03','10.10.1.17','Rack A, U16',46,58,'0,4 ms','87 d','','No ar'],['esc','FW-BORDA-01','10.10.0.1','Rack A, U02',28,44,'0,2 ms','341 d','','Ativo (HA)'],
  ['rede','SW-CORE-01','10.10.0.2','Rack A, U04',19,37,'0,2 ms','341 d','','No ar'],['rede','SW-ACESSO-07','10.10.0.27','2º andar',22,41,'0,9 ms','63 d','','No ar'],
  ['wifi','AP-RECEPCAO','10.20.4.31','Térreo',41,55,'2,1 ms','63 d','','37 clientes'],['cam','CAM-PATIO-04','10.30.2.44','Pátio',0,0,'sem resposta','0','e','Fora do ar'],
  ['plc','CLP-LINHA-2','10.40.1.12','Galpão 2',38,29,'1,3 ms','118 d','','Produzindo'],['plc','GW-SENSORES','10.40.1.20','Galpão 2',17,33,'1,6 ms','118 d','','64 sensores'],
  ['disco','NAS-BACKUP','10.10.1.30','Rack B, U06',12,48,'0,6 ms','154 d','n','72% usado'],['imp','IMP-FISCAL-02','10.20.6.18','Fiscal',4,22,'3,4 ms','9 d','wa','Toner em 8%']];
const exec = [
  ['Notas fiscais para o ERP','42 notas lançadas','1,8 s','','14h20'],['Sensores do Galpão 2','64 pontos, 0 fora da faixa','0,4 s','','14h19'],['Conciliação bancária','318 de 321 conferidos','12 s','wa','14h15'],
  ['Atendimento no WhatsApp','9 conversas resolvidas','2,1 s','','14h12'],['Cópia incremental do banco','4,2 GB copiados','3 min','','14h00'],['Relatório diário da gestão','Enviado a 6 pessoas','8 s','','13h30']];
const evs = [
  ['e','CAM-PATIO-04 sem resposta','SW-ACESSO-03, porta 14 sem energia','14h17'],['wa','SRV-BD-02: memória em 82%','Limite de 80% passou há 11 min','14h09'],['n','VPN: acesso de m.rocha','Duas etapas, Niterói','13h58'],
  ['e','Firewall: 14 tentativas negadas','Origem 185.220.x.x, regra 031','13h41'],['','Fibra principal voltou','Reserva assumiu por 2 min 14 s','12h26'],['n','SW-ACESSO-07 atualizado','Firmware 16.12.8, sem interrupção','11h50']];
const nomeSt = {'':'Resolvido', wa:'Atenção', e:'Crítico', n:'Registro'};
const unid = [['Matriz','99,99%'],['Galpão 2','99,95%'],['Filial Norte','99,71%'],['Filial Serra','99,98%'],['Loja Centro','100%']];

const topo = () => {
  const no = (x, y, w, t, sb, c = '#fff', f = '#04083a', b = '#b9c5dc') => `<rect x="${x - w / 2}" y="${y - 17}" width="${w}" height="34" rx="6" fill="${c}" stroke="${b}"/><text x="${x}" y="${y - 2}" text-anchor="middle" font-size="11" font-weight="700" fill="${f}">${t}</text><text x="${x}" y="${y + 11}" text-anchor="middle" font-size="9.500" fill="${f}" opacity=".8">${sb}</text>`;
  const li = (d, e, c = '#0b4dff', x = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${e}" ${x}/>`, r = (x, y, t) => `<rect x="${x - 25}" y="${y - 8}" width="50" height="15" rx="4" fill="#fff"/><text x="${x}" y="${y + 3.5}" text-anchor="middle" font-size="9.500" font-weight="600" fill="#46516b">${t}</text>`;
  const xs = [50, 148, 246, 344, 442, 540];
  return `<svg viewBox="0 0 590 278" width="100%" height="278" style="display:block;margin-top:4px" aria-hidden="true">
  ${li('M150 24V62H250', 4)}${li('M440 24V62H340', 1.500, '#8c99b5', 'stroke-dasharray="5 4"')}${li('M295 66V122', 5)}${li('M295 122H175V180M295 122H415V180M295 122V180', 3)}
  ${xs.map((x, i) => li(`M${[175, 295, 415][i >> 1]} 180V212H${x}V248`, i === 2 ? 1.5 : 2, i === 2 ? '#e5484d' : '#0b4dff', i === 2 ? 'stroke-dasharray="4 3"' : '')).join('')}
  ${r(190, 62, '612 Mb/s')}${r(398, 62, 'reserva')}${r(295, 96, '588 Mb/s')}${r(175, 151, '241 Mb/s')}${r(295, 151, '196 Mb/s')}${r(415, 151, '151 Mb/s')}
  ${no(150, 20, 132, 'Fibra principal', '1 Gb/s, 3,1 ms')}${no(440, 20, 132, 'Link reserva', '500 Mb/s, em espera')}${no(295, 62, 120, 'FW-BORDA-01/02', 'Par ativo', '#04083a', '#fff', '#04083a')}${no(295, 122, 130, 'SW-CORE-01', '48 portas, 41 em uso', '#0b4dff', '#fff', '#0b4dff')}
  ${no(175, 180, 104, 'SW-ACESSO-02', '22 de 24 portas')}${no(295, 180, 104, 'SW-ACESSO-03', '19 de 24 portas')}${no(415, 180, 104, 'SW-INDUSTRIAL', '14 de 16 portas')}
  ${no(50, 256, 90, 'Servidores', '12 no ar', '#e9f0ff')}${no(148, 256, 90, 'Escritório', '86 no ar', '#e9f0ff')}${no(246, 256, 90, 'Câmeras', '1 fora de 32', '#fde4e2', '#8e1c16', '#eea5a0')}${no(344, 256, 90, 'Wi-Fi', '18 pontos', '#e9f0ff')}${no(442, 256, 90, 'Máquinas', '6 CLPs', '#e9f0ff')}${no(540, 256, 90, 'Sensores', '64 no ar', '#e9f0ff')}</svg>`;
};
const calor = () => `<div class="hm">${unid.map(([n, p], u) => `<span>${n}</span>${Array.from({length: 24}, (_, h) => { const q = (u === 2 && (h === 7 || h === 8)) ? 2 : (u === 1 && h === 15) || (u === 0 && h === 22) || (u === 2 && h === 9) ? 1 : 0; return `<i style="background:${['#34c79a', '#f2b84b', '#e5484d'][q]}"></i>`; }).join('')}<b>${p}</b>`).join('')}</div>`;
const ev = l => l.map(([c, t, d, h]) => `<div class="nc-x e"><span class="st ${c}">${nomeSt[c]}</span><b>${t}</b><time>${h}</time><small>${d}</small></div>`).join('');

const menu = [['Operação', [['casa','Visão geral','',1],['rede','Topologia'],['srv','Ativos','218'],['graf','Tráfego'],['sino','Alertas','4',0,1]]],['Automação', [['raio','Fluxos','36'],['lista','Execuções'],['sens','Sensores','64']]],['Segurança', [['esc','Firewall'],['chave','Acessos'],['disco','Backup']]],['Inteligência', [['ia','Assistente'],['doc','Relatórios']]]];
const painel = () => `<div class="nc"><div class="nc-l"><div class="nc-m">${logo}NEO Central</div><div class="nc-u"><span>Matriz<small>5 unidades, 218 ativos</small></span>${k('baixo')}</div>${menu.map(([t, l]) => `<h5>${t}</h5><ul>${l.map(([i, n, q, on, r]) => `<li class="${on ? 'on' : ''}">${k(i)}${n}${q ? `<i class="${r ? 'r' : ''}">${q}</i>` : ''}</li>`).join('')}</ul>`).join('')}<h5>Unidades</h5><ul>${[['Matriz','86'],['Galpão 2','74'],['Filial Norte','23'],['Filial Serra','21'],['Loja Centro','14']].map(([n, q]) => `<li><span class="pt"></span>${n}<em>${q} ativos</em></li>`).join('')}</ul><div class="nc-p"><b>Centro de operações</b>Turno da tarde, 3 em linha</div></div>
<div class="nc-r"><div class="nc-t"><h4>Visão geral<small>Matriz, quinta-feira, 24 de dezembro</small></h4><div class="nc-b">${k('lupa')}Buscar ativo, IP, fluxo ou alerta<kbd>Ctrl K</kbd></div><div class="nc-g"><span>1 h</span><span class="on">24 h</span><span>7 dias</span><span>30 dias</span></div><span class="nc-v">Ao vivo</span>${k('sino')}<span class="nc-a">CO</span></div>
<div class="nc-c">${kpis.map(([t, v, u, d, c, f], i) => `<div class="cx nc-k"><p>${t}</p><b data-k="${i}">${v}<small>${u}</small></b><em>${d}</em>${mini(c, f)}</div>`).join('')}
<div class="cx tr" style="grid-column:span 7"><div class="ti">Tráfego da rede <small>Mb/s, últimas 24 horas</small><span class="d"><span class="lg" style="--c:#0b4dff">Entrada</span><span class="lg" style="--c:#12a37a">Saída</span></span></div><div class="gr">${grafico(772, 284)}</div><div class="dica"></div></div>
<div class="cx" style="grid-column:span 5"><div class="ti">Topologia <small>218 ativos, 3 camadas</small><span class="d">Atualizada há 8 s</span></div>${topo()}</div>
<div class="cx" style="grid-column:span 7"><div class="ti">Ativos monitorados <small>12 de 218, por prioridade</small><span class="d">Todos os tipos</span></div><table><thead><tr><th>Ativo</th><th>Endereço</th><th>Local</th><th>CPU</th><th>Memória</th><th>Latência</th><th>Sem parar há</th><th>Situação</th></tr></thead><tbody>${ativos.map(a => `<tr><td>${k(a[0])}${a[1]}</td><td class="mo">${a[2]}</td><td>${a[3]}</td>${[a[4], a[5]].map(v => `<td><span class="br ${v > 69 ? 'q' : ''}"><i style="width:${v}%"></i></span>${v ? v + '%' : '-'}</td>`).join('')}<td>${a[6]}</td><td>${a[7]}</td><td><span class="st ${a[8]}">${a[9]}</span></td></tr>`).join('')}</tbody></table></div>
<div style="grid-column:span 5;display:grid;grid-template:1fr 138px/1fr 1.4fr;gap:9px;min-height:0"><div class="cx"><div class="ti">Execuções <small>1.286 hoje</small></div><div style="margin-top:3px">${exec.map(([t, d, q, c, h]) => `<div class="nc-x"><i class="pt" style="${c ? 'background:#e09112' : ''}"></i><b>${t}</b><time>${h}</time><small>${d}, em ${q}</small></div>`).join('')}</div></div><div class="cx"><div class="ti">Eventos <small>27 nas últimas 24 h</small></div><div style="margin-top:3px">${ev(evs)}</div></div>
<div class="cx" style="grid-column:span 2"><div class="ti">Disponibilidade por unidade <small>hoje, hora a hora, e média de 30 dias</small><span class="d"><span class="lg" style="--c:#34c79a">Normal</span><span class="lg" style="--c:#f2b84b">Oscilou</span><span class="lg" style="--c:#e5484d">Caiu</span></span></div>${calor()}</div></div>
</div></div></div>`;

const app = () => `<div class="nc na"><div class="to"><div class="hr"><span>14:20</span><span>5G</span></div><div class="m">${logo}<span>NEO Central<small>Matriz, 218 ativos</small></span>${k('sino')}</div></div><div class="co">
<div class="cx q"><div><p>Disponível</p><b>99,97<small>%</small></b><em class="up">+0,02</em></div><div><p>No ar</p><b>214<small>/218</small></b><em>4 fora</em></div><div><p>Automações</p><b>1.286</b><em class="up">99,4% ok</em></div></div>
<div class="cx al"><div class="ti">CAM-PATIO-04 fora do ar<span class="d"><span class="st e">Crítico</span></span></div><p style="color:#5b6579;font-size:12.5px;margin-top:3px">Porta 14 do SW-ACESSO-03 sem energia, há 3 min</p><div class="ac"><span>Religar porta</span><span>Ver no mapa</span><span>Assumir</span></div></div>
<div class="cx"><div class="ti">Tráfego <small>Mb/s, 24 h</small><span class="d"><span class="lg" style="--c:#0b4dff">Entrada</span><span class="lg" style="--c:#12a37a">Saída</span></span></div><div style="margin:6px -6px 0">${grafico(384, 158, 1)}</div></div>
<div class="cx" style="padding-bottom:4px"><div class="ti">Eventos <small>27 em 24 h</small></div>${ev(evs.slice(1, 6))}</div></div>
<div class="nv"><span class="on">${k('casa')}Início</span><span>${k('rede')}Rede</span><span>${k('raio')}Fluxos</span><span>${k('sino')}Alertas</span><span>${k('ia')}Assistente</span></div></div>`;

/* liga o painel vivo: leitura no gráfico e números que se atualizam */
const liga = el => {
  el.innerHTML = painel();
  const tr = el.querySelector('.tr'), sv = tr.querySelector('.gr svg'), di = tr.querySelector('.dica'), mi = sv.querySelector('.mira');
  sv.addEventListener('pointermove', e => { const b = sv.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 772, i = Math.max(0, Math.min(N - 1, Math.round((x - 40) / 724 * (N - 1)))), px = 40 + i * 724 / (N - 1); mi.setAttribute('d', `M${px} 8V260`); di.style.display = 'block'; di.style.top = '70px'; di.style.left = (px > 560 ? px - 130 : px + 26) + 'px'; di.innerHTML = `<b style="color:#fff">${hora(i)}</b><br>Entrada: ${Math.round(des[i])} Mb/s<br>Saída: ${Math.round(sub[i])} Mb/s`; });
  sv.addEventListener('pointerleave', () => { di.style.display = 'none'; mi.setAttribute('d', ''); });
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  let a = 1286; const t = n => el.querySelector(`[data-k="${n}"]`).firstChild;
  setInterval(() => { if (document.hidden) return; t(1).data = 596 + Math.round(Math.random() * 34); if (Math.random() < .4) t(3).data = (++a).toLocaleString('pt-BR'); t(5).data = (3.6 + Math.random() * .4).toFixed(1).replace('.', ','); }, 2600);
};
return {painel, app, liga, topo};
})();
