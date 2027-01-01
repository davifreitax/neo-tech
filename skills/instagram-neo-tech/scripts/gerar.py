#!/usr/bin/env python3
"""Gera um carrossel ou post da NEO TECH (PNG, 1080 x 1350), no estilo cartaz com o Neo.

    python gerar.py peca.json pasta_de_saida

Desenha todas as imagens em uma tira só, para os pinos e os objetos atravessarem de uma para a outra, e corta no fim.
Confere sozinho: texto que não coube, texto longo demais, cena que não existe, Neo cobrindo o título.
"""
import base64
import html
import json
import mimetypes
import pathlib
import re
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent.parent
W, H, MUNDOS = 1080, 1350, ("cobalto", "noite", "gelo", "menta")
erros = []


def dado(p):
    return f"data:{mimetypes.guess_type(p.name)[0] or 'font/woff2'};base64," + base64.b64encode(p.read_bytes()).decode()


def tx(s):
    """Texto seguro. *assim* ganha a cor de destaque e **assim** fica forte."""
    s = html.escape(str(s or "")).replace("\n", "<br>")
    return re.sub(r"\*(.+?)\*", r'<span class="g">\1</span>', re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s))


def img(n, base, cena=False):
    """Objeto 3D, cena do Neo ou arquivo ao lado do peca.json."""
    pastas = ("neo", "objetos3d") if cena else ("objetos3d", "neo")
    for p in (base / n, *(AQUI / f"assets/{d}/{n}.webp" for d in pastas), AQUI / f"assets/fotos/{n}"):
        if p.is_file():
            return dado(p)
    cs, ob = (", ".join(sorted(q.stem for q in (AQUI / "assets" / d).glob("*.webp"))) for d in ("neo", "objetos3d"))
    raise SystemExit(f"Não existe a imagem {n!r}.\nCenas do Neo: {cs}\nObjetos: {ob}\nPara criar outra, veja references/neo3d.md")


def titulo(s):
    """Uma linha por quebra; cada linha estica até a largura. Linha entre *asteriscos* ganha a cor."""
    ls = [l.strip() for l in str(s).split("\n") if l.strip()]
    if len(ls) > 3:
        erros.append(f"título com {len(ls)} linhas: use até 3")
    return '<div class="tit">' + "".join(f"<div>{tx(l)}</div>" for l in ls) + "</div>"


TRILHAS = '<svg viewBox="0 0 1008 1278" preserveAspectRatio="none"><path d="M0 210H120l60 60v170l-50 50v220M1008 300H890l-70 70v130M0 900H90l70 70v180l60 60v68M1008 820H930l-60 60v210l-70 70v118M330 0v90l60 60h120M700 0v60l-50 50"/><circle cx="130" cy="710" r="11"/><circle cx="820" cy="500" r="11"/><circle cx="510" cy="150" r="11"/><circle cx="650" cy="110" r="11"/></svg>'
GRAO = "data:image/svg+xml;base64," + base64.b64encode(b"<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/><feColorMatrix values='0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 0 0 0 1.4 -.2'/></filter><rect width='260' height='260' filter='url(#n)'/></svg>").decode()
VAGAS = [(-70, 830, 250, -18, 7), (900, 470, 170, 16, 0), (30, 560, 120, -12, 1.5), (850, 1060, 300, 22, 9)]


def pinos(k, n):
    o = [f'<i class="pino v" style="left:{x}px;top:{y}px"></i>' for x in (360, 525, 690) for y in (0, 1304)]
    for y in (560, 700, 840):  # nos lados, o pino encosta no da imagem vizinha
        o += [f'<i class="pino h" style="left:-6px;top:{y}px"></i>', f'<i class="pino h" style="left:1042px;top:{y}px"></i>']
    return "".join(o)


def soltos(s, base):
    r = []
    for i, x in enumerate(s.get("soltos", [])[:4]):
        a = dict(zip(("x", "y", "t", "g", "b"), VAGAS[i])) | (x if isinstance(x, dict) else {}); n = x["objeto"] if isinstance(x, dict) else x
        r.append(f'<img class="solto" src="{img(n, base)}" style="left:{a["x"]}px;top:{a["y"]}px;width:{a["t"]}px;height:{a["t"]}px;transform:rotate({a["g"]}deg);filter:blur({a["b"]}px) drop-shadow(0 18px 16px rgba(4,8,58,.3));z-index:{5 if a["b"] > 3 else 2}">')
    return "".join(r)


def corpo(s, base):
    t = s["tipo"]; ch = f'<p class="cham">{tx(s["chamada"])}</p>' if s.get("chamada") else ""; fr = f'<h2 class="fr">{tx(s["frase"])}</h2>' if s.get("frase") else ""; te = f'<p class="tx">{tx(s["texto"])}</p>' if s.get("texto") else ""
    if t in ("capa", "cartaz"): return ch + titulo(s["titulo"]) + te
    if t == "ideia": return ch + fr + te
    if t == "passos":
        its = s["itens"]
        if not 2 <= len(its) <= 4: raise SystemExit("Passos levam de 2 a 4 itens.")
        return ch + fr + '<div class="ps">' + "".join(f'<div class="{"alvo" if s.get("alvo") == i + 1 else ""}"><i>{i + 1}</i><p><b>{tx(x["titulo"])}</b>{"<span>" + tx(x["texto"]) + "</span>" if x.get("texto") else ""}</p></div>' for i, x in enumerate(its)) + "</div>" + te
    if t == "conversa": return ch + fr + '<div class="cv">' + "".join(f'<p class="{"ia" if m.get("ia") else ""}">{"<small>Agente de IA</small>" if m.get("ia") else ""}{tx(m["texto"])}</p>' for m in s["mensagens"]) + "</div>" + te
    if t == "versus": return ch + fr + '<div class="vs">' + "".join(f'<div class="{c}"><h3>{tx(s[k]["titulo"])}</h3>' + "".join(f"<p>{tx(x)}</p>" for x in s[k]["itens"]) + "</div>" for k, c in (("antes", "ruim"), ("depois", "bom"))) + "</div>" + te
    if t == "numero":
        if not s.get("fonte"): raise SystemExit('Número precisa de "fonte": quem mediu e quando, ou a conta que você fez.')
        return ch + f'<div class="nu"><span class="g">{tx(s["numero"])}</span></div>' + fr + te + f'<p class="fonte">{tx(s["fonte"])}</p>'
    if t == "tela": return ch + fr + f'<div class="jan"><img src="{img(s["foto"], base)}" style="object-position:{html.escape(s.get("foco", "center"))}"></div>' + te
    if t == "leque":
        its = s["itens"]
        if len(its) != 3: raise SystemExit("O leque leva 3 cartões.")
        return ch + fr + '<div class="lq">' + "".join(f'<div style="transform:translate({(i - 1) * 300}px,{abs(i - 1) * 26}px) rotate({(i - 1) * 9}deg);z-index:{2 - abs(i - 1)}"><img src="{img(x["objeto"], base)}"><b>{tx(x["titulo"])}</b></div>' for i, x in enumerate(its)) + "</div>" + te
    if t == "desenho": return ch + fr + s["svg"] + te
    if t == "final": return ch + titulo(s.get("titulo", "Comente\n*" + s.get("palavra", "IA") + "*")) + te + '<div class="ct"><span>@agencianeotech</span><span>(22) 98159-5324</span></div>'
    raise SystemExit(f"Tipo desconhecido: {t}")


LIMITE = {"capa": 90, "cartaz": 110, "ideia": 190, "passos": 110, "conversa": 110, "versus": 110, "numero": 160, "tela": 130, "leque": 160, "desenho": 160, "final": 130}


def pagina(s, k, n, base, mundo):
    m, le = s.get("mundo", mundo), len(s.get("texto", ""))
    if m not in MUNDOS: raise SystemExit(f"Mundo desconhecido: {m}. Existem: {', '.join(MUNDOS)}")
    if le > LIMITE.get(s["tipo"], 150): erros.append(f"imagem {k + 1}: texto com {le} letras; o limite de {s['tipo']} é {LIMITE[s['tipo']]}. O resto vai na legenda.")
    if s["tipo"] in ("ideia", "tela", "final", "capa", "cartaz") and not (s.get("neo") or s.get("objeto") or s.get("foto")): erros.append(f"imagem {k + 1}: falta o Neo ou um objeto.")
    c = s.get("neo") or s.get("objeto"); cena = f'<div class="chao"></div><img class="cena" data-lado="{s.get("lado", "centro")}" data-tam="{s.get("tamanho", 1)}" src="{img(c, base, bool(s.get("neo")))}">' if c else ""
    cab = f'<header><span class="lg"><img src="{dado(AQUI / "assets/logo.png")}"><span><b>NEO</b> TECH</span></span>' + (f'<span class="cont">{k + 1} / {n}</span>' if n > 1 else "") + "</header>"
    pe = f'<div class="pe">{tx(s.get("pe", "Arraste pro lado"))}</div>' if s["tipo"] == "capa" and n > 1 else ""
    return f'<section class="{m} t-{s["tipo"]}" style="left:{k * W}px">{pinos(k, n)}<div class="placa"></div><div class="trilhas" style="border-radius:52px 150px 52px 150px">{TRILHAS}</div>{soltos(s, base)}{cab}<main>{corpo(s, base)}</main>{cena}{pe}<div class="grao" style="background:url({GRAO})"></div></section>'


ARRUMA = """() => { const falhas = [];
document.querySelectorAll('section').forEach((s, k) => {
  const x0 = s.getBoundingClientRect().left, m = s.querySelector('main'), tit = s.querySelector('.tit'), c = s.querySelector('.cena'), final = s.classList.contains('t-final');
  if (tit) { const n = tit.children.length, max = n === 1 ? 340 : n === 2 ? 270 : 212; for (const l of tit.children) { if (l.previousElementSibling && /[áéíóúâêôãõà]/i.test(l.textContent)) l.style.marginTop = '.09em'; l.style.fontSize = '100px'; l.style.fontSize = Math.min(max, 100 * 900 / l.offsetWidth) + 'px'; } }
  const nu = s.querySelector('.nu'); if (nu) { const w = nu.firstChild.offsetWidth; if (w > 880) nu.style.fontSize = 400 * 880 / w + 'px'; }
  const fim = () => Math.max(...[...m.children].map(e => e.getBoundingClientRect().bottom)); let base = fim();
  const fr = s.querySelector('.fr'); if (fr) { let f = 76; while (base > (c ? 900 : 1240) && f > 52) { f -= 3; fr.style.fontSize = f + 'px'; base = fim(); } }
  if (base > 1262) falhas.push(`imagem ${k + 1}: o conteúdo passou ${Math.round(base - 1262)} px do fim. Corte palavras.`);
  if (c) {  // o Neo ocupa o que sobra; em cartaz ele entra um pouco na frente do título
    const capa = tit && !final && !m.querySelector('.tx'), ult = tit && tit.lastElementChild.getBoundingClientRect(), topo = capa ? ult.bottom - ult.height * .2 : base + (s.querySelector('.vs,.lq,.jan') ? -14 : 12);
    const chao = 1350 - (capa ? 20 : 46), t = +c.dataset.tam; let h = Math.max(0, chao - topo) * t, r = c.naturalWidth / c.naturalHeight, w = h * r; const mw = capa ? 1040 : 930; if (w > mw) { w = mw; h = w / r; }
    if (h < 230) falhas.push(`imagem ${k + 1}: sobrou pouco espaço para o Neo (${Math.round(h)} px). Corte texto ou tire a cena.`);
    const livre = chao - topo - h, l = c.dataset.lado, x = l === 'direita' ? 1080 - w - 40 : l === 'esquerda' ? 40 : (1080 - w) / 2; Object.assign(c.style, { width: w + 'px', height: h + 'px', left: x + 'px', top: topo + livre * (capa ? .55 : .5) + 'px' });
    Object.assign(s.querySelector('.chao').style, { left: x + w * .2 + 'px', width: w * .6 + 'px', top: topo + livre * (capa ? .55 : .5) + h - 30 + 'px' });
  } else { const sobra = 1254 - base; if (sobra > 60) m.style.paddingTop = Math.min(150, sobra / 2.4) + 'px'; }
});
  // nada pode cobrir texto: compara o miolo de cada objeto da frente com as linhas escritas
  const linhas = []; document.querySelectorAll('section').forEach((s, k) => { const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); while (w.nextNode()) { if (!w.currentNode.data.trim()) continue; const g = document.createRange(); g.selectNodeContents(w.currentNode); const alto = w.currentNode.parentElement.closest('.tit') ? .2 : 0; for (const q of g.getClientRects()) linhas.push([k, q.left, q.top + q.height * alto, q.right, q.bottom - q.height * alto, w.currentNode.data.trim().slice(0, 24)]); } });
  document.querySelectorAll('.liga,.solto,.cena').forEach(e => { if (e.classList.contains('solto') && +getComputedStyle(e).zIndex < 3) return; const q = e.getBoundingClientRect(), f = Math.min(q.width / e.naturalWidth, q.height / e.naturalHeight), capa = e.classList.contains('cena'), w = e.naturalWidth * f * .43, h = e.naturalHeight * f * .43, x = (q.left + q.right) / 2, y = (q.top + q.bottom) / 2;
    if (capa && e.closest('.t-capa,.t-cartaz')) return; const a = linhas.find(l => l[1] < x + w && l[3] > x - w && l[2] < y + h && l[4] > y - h); if (a) falhas.push(`imagem ${a[0] + 1}: ${e.classList.contains('liga') ? 'o objeto que atravessa' : capa ? 'o Neo' : 'um objeto solto'} cobre "${a[5]}". Mude y, tamanho ou x.`); });
  return falhas; }"""


def navegador(p):
    args = ["--force-color-profile=srgb"]
    try:
        return p.chromium.launch(args=args)
    except Exception:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        return p.chromium.launch(args=args)


def confere_legenda(leg):
    if not leg: raise SystemExit('Falta a "legenda". Toda peça sai com uma.')
    ls, tags = leg.splitlines(), re.findall(r"#\w+", leg); c = re.sub(r"#\w+", "", leg).strip()
    if len(ls[0].strip()) > 80: erros.append(f"legenda: a primeira frase tem {len(ls[0].strip())} letras; o máximo é 80")
    if len(ls) < 2 or ls[1].strip(): erros.append("legenda: deixe a primeira frase sozinha, com uma linha em branco depois")
    if len(c) > 400: erros.append(f"legenda com {len(c)} letras; o máximo é 400, sem contar hashtags")
    if not 3 <= len(tags) <= 5: erros.append(f"legenda com {len(tags)} hashtags; use de 3 a 5")


def main():
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    arq, saida = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); peca = json.loads(arq.read_text(encoding="utf-8")); sl, leg, base = peca["imagens"], peca.get("legenda", "").strip(), arq.parent; n = len(sl)
    confere_legenda(leg)
    if not 1 <= n <= 7: raise SystemExit(f"São {n} imagens: o padrão é de 1 a 7.")
    usadas = [s["neo"] for s in sl if s.get("neo")]
    if len(set(usadas)) < len(usadas): erros.append("a mesma cena do Neo aparece duas vezes na peça")
    css = (AQUI / "assets/estilo.css").read_text(encoding="utf-8").replace("FONTE", dado(AQUI / "assets/figtree.woff2")).replace("TITULO", dado(AQUI / "assets/titulo.woff2"))
    lig = "".join(f'<img class="liga" src="{img(l["objeto"], base)}" style="left:{l["entre"] * W - l.get("tamanho", 380) / 2 + l.get("x", 0)}px;top:{l.get("y", 640) - l.get("tamanho", 380) / 2}px;width:{l.get("tamanho", 380)}px;height:{l.get("tamanho", 380)}px;transform:rotate({l.get("giro", -14)}deg)">' for l in peca.get("atravessa", []) if 1 <= l["entre"] < n)
    doc = f'<meta charset="utf-8"><style>{css}</style><div id="tira" style="width:{n * W}px">' + "".join(pagina(s, k, n, base, peca.get("mundo", "cobalto")) for k, s in enumerate(sl)) + lig + "</div>"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "playwright"], check=True); from playwright.sync_api import sync_playwright
    saida.mkdir(parents=True, exist_ok=True); [f.unlink() for f in saida.glob("[0-9][0-9].png")]
    with sync_playwright() as p:
        b = navegador(p); g = b.new_page(viewport={"width": n * W, "height": H}); g.set_content(doc); g.evaluate("Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())])"); erros.extend(g.evaluate(ARRUMA))
        for k in range(n): g.screenshot(path=str(saida / f"{k + 1:02d}.png"), clip={"x": k * W, "y": 0, "width": W, "height": H})
        b.close()
    (saida / "legenda.txt").write_text(leg + "\n", encoding="utf-8"); print(f"{n} imagens e legenda.txt em {saida}")
    if erros: raise SystemExit("Ajuste:\n- " + "\n- ".join(erros))


if __name__ == "__main__":
    main()
