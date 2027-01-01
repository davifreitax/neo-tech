#!/usr/bin/env python3
"""Passo 2: monta o vídeo vertical (1080 x 1920) a partir de analise.json e edicao.json.

    python editar.py pasta [--previa] [--historico historico.json]

Grava video.mp4, capa.jpg, legendas.srt e legenda.txt na pasta. --previa sai menor e mais rápido.
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import wave

from vocabulario import faltou
from cenas import filma
from movimento import FORCA, escolhe, eventos, mistura
from acervo import Acervo
from comum import ATIVOS, FPS, H, W, dado, ff, limpa, navegador, precisa, tx

np = precisa("numpy")
COR = "scale=out_color_matrix=bt709:out_range=tv,format=yuva420p"  # a cor da marca sai igual à do site
TOPO = 820  # altura do painel quando a tela divide


def quadro(t):
    return round(t * FPS) / FPS


def trechos(ps, fora, pausa, dur):
    """Junta as palavras que ficam em trechos contínuos, tirando pausas e cortes."""
    r = []
    for i, p in enumerate(ps):
        if i in fora:
            continue
        if r and r[-1]["ate"] == i - 1 and p["a"] - ps[i - 1]["b"] <= pausa:
            r[-1]["ate"] = i
        else:
            r.append({"de": i, "ate": i})
    for t in r:
        a, b = ps[t["de"]], ps[t["ate"]]
        antes = ps[t["de"] - 1]["b"] if t["de"] else 0
        depois = ps[t["ate"] + 1]["a"] if t["ate"] + 1 < len(ps) else dur
        t["a"] = quadro(max(a["a"] - .09, (antes + a["a"]) / 2 if t["de"] else 0, 0))
        t["b"] = quadro(min(b["b"] + .16, (depois + b["b"]) / 2 if t["ate"] + 1 < len(ps) else dur, dur))
        t["b"] = max(t["b"], t["a"] + 2 / FPS)
    if r and r[-1]["ate"] == len(ps) - 1:  # respiro depois da última palavra
        r[-1]["b"] = quadro(min(dur, ps[-1]["b"] + .9))
    return r


CSS = """@font-face{font-family:Figtree;src:url(FONTE);font-weight:300 900}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Figtree,sans-serif;background:transparent;color:#04083a}.traco{white-space:nowrap;background:linear-gradient(#3fe0b0,#3fe0b0) 0 96%/100% .09em no-repeat;padding-bottom:.05em}
.leg{width:1080px;height:360px;display:flex;align-items:center;justify-content:center;padding:0 90px}.leg p{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 6px;font-size:74px;font-weight:800;line-height:1.12;letter-spacing:-.015em;color:#fff}
.leg span{padding:2px 8px 8px;text-shadow:0 0 14px rgba(4,8,58,.75),0 3px 5px rgba(4,8,58,.9);-webkit-text-stroke:10px rgba(4,8,58,.78);paint-order:stroke fill}.leg .d{color:#3fe0b0}.leg .on{background:linear-gradient(#0b4dff,#0b4dff) 50% 100%/calc(100% - 16px) 9px no-repeat}.leg .falta{visibility:hidden}
.leg.limpa span{-webkit-text-stroke:0;text-shadow:none}.leg.claro p{color:#04083a}.leg.claro .d{color:#0b4dff}
.marca{display:inline-flex;align-items:center;gap:14px;font-size:36px;color:#fff;padding:10px 26px 10px 12px;background:rgba(4,8,58,.62);border-radius:24px}.marca img{height:62px}
.gancho{width:920px;background:#fff;border-radius:44px;padding:40px 46px 46px}.gancho h1{font-size:76px;line-height:1.05;font-weight:800;letter-spacing:-.025em;text-wrap:balance}
.cartao{width:920px;background:#fff;border-radius:40px;padding:30px 36px;display:flex;gap:32px;align-items:center}.cartao .q{width:230px;height:200px;flex:none;border-radius:28px;background:linear-gradient(125deg,#d9d6f5,#d6e6fb 45%,#c4f2e2);display:grid;place-items:center}.cartao .q img{width:190px;height:160px;object-fit:contain}.cartao b{display:block;font-size:52px;line-height:1.1;font-weight:800;letter-spacing:-.02em}.cartao p{font-size:36px;line-height:1.25;color:#46527a;margin-top:8px}
.meia{width:1080px;height:820px;border-radius:0 0 72px 72px;overflow:hidden;background:linear-gradient(125deg,#d9d6f5,#d6e6fb 45%,#c4f2e2);background-size:cover;background-position:center;position:relative}.meia img.o{position:absolute;left:14%;top:23%;width:72%;height:66%;object-fit:contain;filter:drop-shadow(0 26px 26px rgba(8,20,80,.28))}.meia h2{position:absolute;left:60px;right:60px;bottom:44px;background:rgba(4,8,58,.86);color:#fff;border-radius:28px;padding:20px 32px;font-size:48px;line-height:1.12;text-align:center}
.tela{width:1080px;height:1920px;position:relative;overflow:hidden;color:#fff;background:radial-gradient(120% 90% at 85% 0,#0c1a78 0,#070d4a 45%,#04083a 100%)}.tela .f{position:absolute;inset:0;background-size:cover;background-position:center;opacity:.3;-webkit-mask-image:linear-gradient(100deg,rgba(0,0,0,.3),rgba(0,0,0,.5) 45%,#000 85%)}.tela .foto{position:absolute;left:0;right:0;top:0;height:1080px;background-size:cover;background-position:center;border-radius:0 0 90px 90px}
.tela main{position:absolute;left:90px;right:110px;top:300px;height:880px;display:flex;flex-direction:column;justify-content:center;gap:34px}.tela.comfoto main{top:1110px;height:190px;gap:0}.tela.comfoto h1{font-size:60px}.tela h1{font-size:96px;line-height:1.04;font-weight:800;letter-spacing:-.025em;text-wrap:balance}.tela .n{font-size:300px;line-height:.9;font-weight:850;letter-spacing:-.05em;color:#3fe0b0}.tela p{font-size:46px;line-height:1.3;color:#c3cff5}.tela small{font-size:30px;color:#a9b8ea}"""


def desenho(i, ac):
    t = i["tipo"]
    if t == "meia":
        if not (i.get("foto") or i.get("objeto")):
            raise SystemExit('"meia" precisa de foto ou objeto.')
        f = f' style="background-image:url({ac.foto(i["foto"])})"' if i.get("foto") else ""
        o = f'<img class="o" src="{ac.imagem(i["objeto"])}">' if i.get("objeto") else ""
        return f'<div class="meia"{f}>{o}{"<h2>" + tx(i["titulo"]) + "</h2>" if i.get("titulo") else ""}</div>'
    if t == "cartao":
        o = f'<div class="q"><img src="{ac.imagem(i["objeto"])}"></div>' if i.get("objeto") else ""
        return f'<div class="cartao">{o}<div><b>{tx(i["titulo"])}</b>{"<p>" + tx(i["texto"]) + "</p>" if i.get("texto") else ""}</div></div>'
    if t == "tela":
        if i.get("numero") and not i.get("fonte"):
            raise SystemExit('Número precisa de "fonte".')
        f = f'<div class="foto" style="background-image:url({ac.foto(i["foto"])})"></div>' if i.get("foto") else ""
        return f'<div class="tela{" comfoto" if f else ""}"><div class="f" style="background-image:url({ac.fundo(i.get("fundo", "blocos"))[1]})"></div>{f}<main>' + (f'<div class="n">{tx(i["numero"])}</div>' if i.get("numero") else "") + (f'<h1>{tx(i["titulo"])}</h1>' if i.get("titulo") else "") + (f'<p>{tx(i["texto"])}</p>' if i.get("texto") else "") + (f'<small>Fonte: {tx(i["fonte"])}</small>' if i.get("fonte") else "") + "</main></div>"
    raise SystemExit(f"Tipo desconhecido em inserir: {t}. Existem: cena, meia, cartao, tela.")


def grupos(ps, fica, fala):
    """Legendas curtas: até 4 palavras ou 24 letras, quebrando em pontuação e em corte."""
    r = []
    for i in fica:
        t = fala[i]
        if not t:
            continue
        g = r[-1] if r else None
        cheio = g and (len(g) >= 4 or sum(len(fala[j]) + 1 for j in g) + len(t) > 24 or re.search(r"[.?!:;]$", fala[g[-1]]) or (re.search(r",$", fala[g[-1]]) and len(g) > 1) or ps[i]["o"] - ps[g[-1]]["f"] > .5)
        r.append([i]) if not g or cheio else g.append(i)
    if len(r) > 1:  # palavra sozinha volta para o grupo anterior quando cabe
        for k in range(len(r) - 1, 0, -1):
            if len(r[k]) == 1 and len(r[k - 1]) < 5 and not re.search(r"[.?!]$", fala[r[k - 1][-1]]) and ps[r[k][0]]["o"] - ps[r[k - 1][-1]]["f"] < .3 and sum(len(fala[j]) + 1 for j in r[k - 1] + r[k]) < 32:
                r[k - 1] += r.pop(k)
    return r


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    pasta, previa = pathlib.Path(sys.argv[1]), "--previa" in sys.argv
    arq = pathlib.Path(sys.argv[sys.argv.index("--historico") + 1]) if "--historico" in sys.argv else pasta.resolve().parent / "historico.json"
    an, ed = (json.loads((pasta / n).read_text(encoding="utf-8")) for n in ("analise.json", "edicao.json"))
    ps, v = an["palavras"], an["video"]
    n = len(ps)
    if not n:
        raise SystemExit("Não ouvi fala nenhuma no vídeo.")
    fora = {j for a, b in ed.get("cortar", []) for j in range(a, b + 1)}
    fala = [ed.get("corrigir", {}).get(str(i), p["p"]) for i, p in enumerate(ps)]
    ts = trechos(ps, fora, ed.get("pausa_maxima", .35), an["dur"])
    if not ts:
        raise SystemExit("Os cortes tiraram o vídeo inteiro.")
    ins = sorted(ed.get("inserir", []), key=lambda i: i["de"])
    for k, i in enumerate(ins):
        if not 0 <= i["de"] <= i["ate"] < n:
            raise SystemExit(f"inserir {k + 1}: palavras fora do vídeo.")
        if k and i["de"] <= ins[k - 1]["ate"]:
            raise SystemExit(f"inserir {k} e {k + 1} estão um em cima do outro.")
    # tempo de cada palavra no vídeo pronto
    t0 = 0
    for t in ts:
        t["o"] = t0
        for i in range(t["de"], t["ate"] + 1):
            ps[i]["o"], ps[i]["f"] = t0 + ps[i]["a"] - t["a"], min(t0 + ps[i]["b"] - t["a"], t0 + t["b"] - t["a"])
        t0 = quadro(t0 + t["b"] - t["a"])
    total_fala = t0
    fica = [i for t in ts for i in range(t["de"], t["ate"] + 1)]
    for i in ins:
        q = [j for j in fica if i["de"] <= j <= i["ate"]]
        if not q:
            raise SystemExit(f"A inserção nas palavras {i['de']} a {i['ate']} caiu em trecho cortado.")
        i["o"], i["f"] = quadro(max(0, ps[q[0]]["o"] - .05)), quadro(min(total_fala, ps[q[-1]]["f"] + .25))
        if i["f"] - i["o"] < 1.2:
            i["f"] = quadro(min(total_fala, i["o"] + 1.2))
    for a, b in zip(ins, ins[1:]):
        a["f"] = b["o"] if a["tipo"] == b["tipo"] == "cena" and not any(a["ate"] < j < b["de"] for j in fica) else min(a["f"], b["o"])
    fim = ed.get("fechamento") or {}
    dfim = 3.0 if fim.get("titulo") else 0
    total = quadro(total_fala + dfim)
    cenas = [i for i in ins if i["tipo"] == "cena"]
    if an.get("so_audio"):  # sem imagem gravada, as cenas se esticam até a próxima e cobrem tudo
        if not cenas or len(cenas) != len(ins):
            raise SystemExit('Gravação só de voz: use apenas "cena" em inserir, do começo ao fim.')
        cenas[0]["o"] = 0
        for a, b in zip(cenas, cenas[1:]):
            a["f"] = b["o"]
        cenas[-1]["f"] = total_fala
        ed["gancho"] = {}
        longas = [f'{c.get("titulo", "")} ({c["f"] - c["o"]:.0f} s)' for c in cenas if c["f"] - c["o"] > 9]
        if longas:
            print("Aviso: cena longa demais, divida em duas:", "; ".join(longas))
    if cenas and cenas[0]["o"] < .4:
        cenas[0]["o"] = 0
    if cenas and total_fala - cenas[-1]["f"] < .4:
        cenas[-1]["f"] = total_fala
    for i in cenas:  # cada item entra na palavra "em"; sem "em", dividem a cena por igual
        its = i.get("itens") or []
        for k, x in enumerate(its):
            if "em" in x and x["em"] not in fica:
                raise SystemExit(f'Item "{x.get("titulo")}": a palavra {x["em"]} foi cortada ou não existe.')
            x["t"] = max(i["o"] + .1, ps[x["em"]]["o"] - .08) if "em" in x else i["o"] + .3 + (i["f"] - i["o"] - .6) * k / len(its)
            if x["t"] > i["f"] - .2:
                raise SystemExit(f'Item "{x.get("titulo")}": a palavra {x["em"]} vem depois do fim da cena.')
    if dfim:
        cenas = cenas + [{"tipo": "cena", "modelo": "chamada", **fim, "o": total_fala, "f": total}]
    vivas = [c for c in cenas if c.get("modelo") in ("acao", "vitrine")]
    if len(cenas) >= 5 and not ed.get("livre"):
        parte = sum(c["f"] - c["o"] for c in vivas) / sum(c["f"] - c["o"] for c in cenas)
        if parte < .6:
            raise SystemExit(f'Só {parte:.0%} do vídeo mostra lugar, pessoa ou aparelho. O padrão é 60% ou mais em "acao" e "vitrine": troque cartões e símbolos por cenas vivas.')
        for a, b, c in zip(cenas, cenas[1:], cenas[2:]):
            if a.get("modelo") == b.get("modelo") == c.get("modelo") and a.get("modelo") not in ("acao", "vitrine"):
                raise SystemExit(f'Três cenas "{a["modelo"]}" seguidas. Alterne.')
        for x in faltou(fala, [i for i in ins if i["tipo"] == "cena"]):
            print("Falta mostrar:", x)
    seqs = []
    for i in cenas:
        seqs[-1].append(i) if seqs and i["o"] - seqs[-1][-1]["f"] < .01 else seqs.append([i])
    semente = hashlib.md5(" ".join(w["p"] for w in ps).encode()).hexdigest()[:8]
    for q in seqs:
        escolhe(q, semente + str(q[0]["o"]))
    meus = []
    for x in ed.get("sons", []):
        if x.get("som") not in FORCA or x.get("em") not in fica:
            raise SystemExit(f'Som "{x.get("som")}" na palavra {x.get("em")}: confira o nome ({", ".join(FORCA)}) e a palavra.')
        meus.append((ps[x["em"]]["o"], x["som"]))
    tmp = pasta / "tmp"
    limpa(tmp)

    # desenhos
    precisa("playwright")
    from playwright.sync_api import sync_playwright
    gs = grupos(ps, fica, fala)
    dest = set(ed.get("destacar", []))
    gan = ed.get("gancho") or {}
    with sync_playwright() as p:
        b = navegador(p)
        ac = Acervo(b, pasta, semente, arq)
        g = b.new_page(viewport={"width": W, "height": H})
        g.set_content(f'<meta charset="utf-8"><style>{CSS.replace("FONTE", dado(ATIVOS / "figtree.woff2"))}</style><div id="x" style="display:inline-block"></div>')
        g.evaluate("document.fonts.load('800 40px Figtree')")

        def foto(h, nome):
            g.evaluate("h => { x.innerHTML = h; return Promise.all([...x.querySelectorAll('img')].map(i => i.decode())) }", h)
            e = g.query_selector("#x > *")
            sobra = e.evaluate("e => { const m = e.querySelector('main'); return m ? m.scrollHeight - m.clientHeight : 0 }")
            if sobra > 4:
                raise SystemExit(f"{nome}: o texto não coube na tela. Corte palavras.")
            e.screenshot(path=str(tmp / f"{nome}.png"), omit_background=True)
            c = e.bounding_box()
            return round(c["width"]), round(c["height"])

        foto('<div class="leg"></div>', "leg-vazia")
        lista, t, cont = [], 0.0, 0
        for k, gr in enumerate(gs):
            ini = ps[gr[0]]["o"]
            prox = ps[gs[k + 1][0]]["o"] if k + 1 < len(gs) else total_fala
            sai = min(prox, ps[gr[-1]]["f"] + .35)
            if prox - sai < .25:
                sai = prox
            if ini > t + .001:
                lista.append(("leg-vazia", ini - t))
                t = ini
            for j, i in enumerate(gr):
                ate = ps[gr[j + 1]]["o"] if j + 1 < len(gr) else sai
                nome = f"leg-{cont:04d}"
                cont += 1
                cn = next((c for c in cenas if c["o"] <= ps[i]["o"] + .02 < c["f"]), None)
                foto(f'<div class="leg{" limpa" if cn and cn.get("modelo") not in ("vitrine", "acao") else ""}{" claro" if cn and cn.get("tom") == "claro" else ""}"><p>' + "".join(f'<span class="{"d " if m in dest else ""}{"on" if m == i else "falta" if m > i else ""}">{tx(fala[m])}</span>' for m in gr) + "</p></div>", nome)
                lista.append((nome, max(1 / FPS, ate - t)))
                t = max(t + 1 / FPS, ate)
        lista.append(("leg-vazia", max(.1, total - t)))
        foto(f'<div class="marca"><img src="{dado(ATIVOS / "logo.png")}"><span><b>NEO</b> TECH</span></div>', "marca")
        if gan.get("titulo"):
            gan["wh"] = foto(f'<div class="gancho"><h1>{tx(gan["titulo"])}</h1></div>', "gancho")
        for k, i in enumerate(ins):
            if i["tipo"] == "cena":
                continue
            i["wh"], i["arq"] = foto(desenho(i, ac), f"ins-{k}"), tmp / f"ins-{k}.png"
        for k, q in enumerate(seqs):
            filma(b, q, ac, ed.get("trilha"), tmp / f"cena-{k}.mp4", previa)
        print(ac.avisos(), end="\n" if ac.avisos() else "")
        if not previa:
            ac.guarda(ed.get("nome") or pasta.name)
        b.close()
    # a lista de legendas em quadros exatos, para não escorregar em vídeo longo
    ac, linhas = 0.0, ["ffconcat version 1.0"]
    for nome, d in lista:
        a, ac = quadro(ac), ac + d
        q = round((quadro(ac) - a) * FPS)
        if q > 0:
            linhas += [f"file {nome}.png", f"duration {q / FPS:.6f}"]
    linhas.append("file leg-vazia.png")
    (tmp / "leg.txt").write_text("\n".join(linhas))

    # imagem: um arquivo por pedaço, com enquadramento no rosto
    ro = an.get("rostos") or []

    def rosto(a, b):
        q = [r for r in ro if a - .8 <= r[0] <= b + .8] or ro
        return [float(np.median([r[k] for r in q])) for k in (1, 2, 3)] if q else [.5, .4, 0]

    pecas = []
    for k, t in enumerate(ts):
        marcos = sorted({t["o"], quadro(t["o"] + t["b"] - t["a"]), *(x for i in ins if i["tipo"] == "meia" for x in (i["o"], i["f"]) if t["o"] < x < t["o"] + t["b"] - t["a"])})
        for a, b in zip(marcos, marcos[1:]):
            if round((b - a) * FPS) > 0:
                pecas.append((a, b, t["a"] + a - t["o"], 1.0 if k % 2 == 0 else ed.get("zoom", 1.1), any(i["tipo"] == "meia" and i["o"] <= a + .001 < i["f"] for i in ins)))
    if an.get("so_audio"):
        ff("-f", "lavfi", "-i", f"color=0x04083a:s={W}x{H}:r={FPS}", "-frames:v", round(total_fala * FPS), "-vf", "format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-video_track_timescale", 15360, tmp / "voz.mp4")
        pecas = []
    lin, caras = [], []  # caras: topo e queixo em cada pedaço, para cartão nunca tapar o rosto
    for k, (a, b, s, z, meia) in enumerate(pecas):
        alt = H - TOPO + 72 if meia else H
        e = max(W / an["w"], alt / an["h"]) * z
        lw, lh = int(np.ceil(an["w"] * e / 2) * 2), int(np.ceil(an["h"] * e / 2) * 2)
        cx, cy, ch = rosto(s, s + b - a)
        x, y = int(np.clip(cx * lw - W / 2, 0, lw - W)), int(np.clip(cy * lh - alt * (.42 if meia else .38), 0, lh - alt))
        caras.append((a, b, cy * lh - y - ch * lh * .72, cy * lh - y + ch * lh * .62) if ch else (a, b, W, 0))
        cor = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv," if an["hdr"] else ""
        f = f"{cor}fps={FPS},scale={lw}:{lh}:flags=lanczos:out_color_matrix=bt709:out_range=tv,crop={W}:{alt}:{x}:{y}" + (f",pad={W}:{H}:0:{H - alt}:color=0x04083a" if meia else "") + ",tpad=stop_mode=clone:stop_duration=1,setsar=1,format=yuv420p"
        q = tmp / f"p{k:04d}.mp4"
        ff("-ss", f"{s:.4f}", "-i", v, "-an", "-vf", f, "-frames:v", round((b - a) * FPS), "-r", FPS, "-c:v", "libx264", "-preset", "ultrafast" if previa else "veryfast", "-crf", 15, "-video_track_timescale", 15360, q)
        lin.append(f"file {q.name}")
    if an.get("so_audio"):
        lin.append("file voz.mp4")
    if dfim:
        ff("-f", "lavfi", "-i", f"color=0x04083a:s={W}x{H}:r={FPS}", "-frames:v", round(dfim * FPS), "-vf", "format=yuv420p,setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", 15, "-video_track_timescale", 15360, tmp / "fim.mp4")
        lin.append("file fim.mp4")
    (tmp / "pecas.txt").write_text("\n".join(lin))
    ff("-f", "concat", "-i", tmp / "pecas.txt", "-c", "copy", tmp / "base.mp4")

    # som: corta no mesmo quadro da imagem, com uma entrada e saída de 8 ms para não estalar
    x = np.frombuffer(ff("-i", v, "-vn", "-ac", 1, "-ar", 48000, "-af", "highpass=f=75,afftdn=nr=10:nf=-40", "-f", "f32le", "-"), np.float32)
    voz = np.zeros(int(round(total * 48000)), np.float32)
    rampa = np.linspace(0, 1, 384)
    for t in ts:
        q = x[int(t["a"] * 48000):int(round(t["b"] * 48000))].copy()
        if len(q) > 800:
            q[:384] *= rampa
            q[-384:] *= rampa[::-1]
        o = int(round(t["o"] * 48000))
        voz[o:o + len(q)] += q[: len(voz) - o]
    grava = lambda arq, s: _wav(tmp / arq, s)
    grava("voz.wav", voz)
    ff("-i", tmp / "voz.wav", "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160,loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", 48000, "-ac", 1, tmp / "voz2.wav")
    efe = np.zeros((len(voz), 2), np.float32)
    if ed.get("efeitos", True):
        pronta = np.frombuffer(ff("-i", tmp / "voz2.wav", "-ac", 1, "-ar", 48000, "-f", "f32le", "-"), np.float32)
        pronta = np.pad(pronta, (0, max(0, len(voz) - len(pronta))))[: len(voz)]
        ev = eventos(seqs, meus + [(i["o"] + .05, "pop" if i["tipo"] == "cartao" else "desliza") for i in ins if i["tipo"] != "cena" and i["o"] > .1])
        efe = mistura(ev, pronta, semente) * float(ed.get("volume_efeitos", 1))
    grava("efe.wav", efe)
    ent, mix = ["-i", tmp / "voz2.wav", "-i", tmp / "efe.wav"], "[0]aformat=channel_layouts=stereo[f];[f][1]amix=2:normalize=0[m]"
    if ed.get("musica"):
        m = next((q for q in (pasta / ed["musica"], pathlib.Path(ed["musica"])) if q.is_file()), None)
        if not m:
            raise SystemExit(f"Música não encontrada: {ed['musica']}")
        ent += ["-stream_loop", -1, "-i", m]
        mix = f"[0]aformat=channel_layouts=stereo,asplit[a][k];[2]aformat=channel_layouts=stereo,volume={ed.get('volume_musica', .16)}[u];[u][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[d];[a][1][d]amix=3:normalize=0:duration=first,afade=t=out:st={max(0, total - 1.2)}:d=1.2[m]"
    ff(*ent, "-filter_complex", mix + ";[m]alimiter=limit=0.84:level=0[s]", "-map", "[s]", "-t", total, "-ar", 48000, "-ac", 2, tmp / "som.wav")

    # junta tudo
    ent, fil, u, k = ["-i", tmp / "base.mp4", "-f", "concat", "-i", tmp / "leg.txt", "-loop", 1, "-framerate", FPS, "-t", total_fala, "-i", tmp / "marca.png"], [], "[0:v]", 3
    ordem = [{"tipo": "seq", "o": q[0]["o"], "f": q[-1]["f"], "wh": (W, H), "arq": tmp / f"cena-{j}.mp4"} for j, q in enumerate(seqs)] + [i for i in ins if i["tipo"] in ("meia", "tela")] + [i for i in ins if i["tipo"] == "cartao"]
    if gan.get("wh"):
        ordem.append({"tipo": "gancho", "o": 0, "f": quadro(min(total_fala, gan.get("segundos", 3), min([i["o"] for i in ins], default=99))), "wh": gan["wh"], "arq": tmp / "gancho.png"})

    def poe(o, dd, xx, yy, extra=""):
        nonlocal u, k
        fil.append(f"{u}{o}overlay=x={xx}:y={yy}:eof_action=pass{extra}[v{k}]")
        u = f"[v{k}]"

    for i in ordem:
        d = i["f"] - i["o"]
        if d < .3:
            continue
        ent += ["-i", i["arq"]] if i["tipo"] == "seq" else ["-loop", 1, "-framerate", FPS, "-t", f"{d:.4f}", "-i", i["arq"]]
        w, h = i["wh"]
        s = f"[{k}:v]{COR},"
        if i["tipo"] == "tela":
            s += "fade=t=in:st=0:d=0.18:alpha=1,"
        elif i["tipo"] not in ("meia", "seq"):
            s += f"fade=t=in:st=0:d=0.16:alpha=1,fade=t=out:st={d - .18:.3f}:d=0.18:alpha=1,"
        fil.append(s + f"setpts=PTS-STARTPTS+{i['o']:.4f}/TB[i{k}]")
        q = [c for c in caras if c[0] < i["f"] and c[1] > i["o"] and c[3]]
        lugar = 250
        if q and i["tipo"] in ("cartao", "gancho"):
            topo, queixo = min(c[2] for c in q), max(c[3] for c in q)
            if topo < lugar + h + 12:  # não cabe acima da cabeça: vai para baixo do queixo, antes da legenda
                lugar = int(min(1225 - h, max(queixo + 24, 250)))
        r = f"max(0\\,1-(t-{i['o']:.4f})/0.28)"  # entrada que desacelera
        y = {"meia": f"'-{h}*pow({r}\\,3)'", "tela": "0", "seq": f"'{h}*pow({r}\\,3)'" if i["o"] > .1 else "0"}.get(i["tipo"], f"'{lugar}-60*pow({r}\\,3)'")
        poe(f"[i{k}]", d, (W - w) // 2, y)
        k += 1
    fil.append(f"[2:v]{COR}[mk]")
    poe("[mk]", 0, 60, 120)
    k += 1
    fil.append(f"[1:v]fps={FPS},{COR}[lg]")
    fil.append(f"{u}[lg]overlay=0:1235:eof_action=pass,format=yuv420p" + (",scale=540:-2" if previa else "") + "[z]")
    saida = pasta / ("previa.mp4" if previa else "video.mp4")
    ff(*ent, "-i", tmp / "som.wav", "-filter_complex_threads", os.cpu_count() or 2, "-filter_complex", ";".join(fil), "-map", "[z]", "-map", f"{sum(1 for z in ent if z == '-i')}:a", "-t", total, "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", 26 if previa else 19, "-profile:v", "high", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida)

    # o que acompanha
    seg = lambda s: f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
    (pasta / "legendas.srt").write_text("\n".join(f"{k + 1}\n{seg(ps[g[0]]['o'])} --> {seg(ps[g[-1]]['f'])}\n{' '.join(fala[i] for i in g)}\n" for k, g in enumerate(gs)), encoding="utf-8")
    (pasta / "falado.txt").write_text(" ".join(fala[i] for i in fica if fala[i]), encoding="utf-8")
    (pasta / "ouvido.txt").write_text(" ".join(ps[i]["p"] for i in fica), encoding="utf-8")
    if ed.get("legenda"):
        (pasta / "legenda.txt").write_text(ed["legenda"].strip() + "\n", encoding="utf-8")
    ff("-ss", min(1.0, total_fala / 2), "-i", saida, "-frames:v", 1, "-q:v", 2, pasta / "capa.jpg")
    if not previa:
        limpa(tmp)
        tmp.rmdir()
    print(f"{saida}: {total:.1f} s (o bruto tinha {an['dur']:.1f} s), {len(ts)} trechos, {len(gs)} legendas, {len(ins)} imagens.")


def _wav(arq, s):
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(s.ndim)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes((np.clip(s, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
