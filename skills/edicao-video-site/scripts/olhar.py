#!/usr/bin/env python3
"""Passo 1: olha os dois vídeos e sugere os pontos de corte.

    python olhar.py pessoa.mp4 site.mp4 pasta

Grava na pasta: analise.json, pessoa.jpg e site.jpg (quadros com o segundo escrito) e edicao.json (rascunho).
"""
import json
import pathlib
import sys

from comum import ff, ouve, precisa, sonda, som, volume

cv2, np = precisa("cv2", "opencv-python-headless"), precisa("numpy")


def quadros(v, d, fps, larg):
    a = round(larg * d["h"] / d["w"] / 2) * 2
    return np.frombuffer(ff("-i", v, "-vf", f"fps={fps},scale={larg}:{a}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"), np.uint8).reshape(-1, a, larg, 3)


def folha(v, d, saida, n=20):
    q = quadros(v, d, n / d["dur"], 270 if d["h"] > d["w"] else 480)[:n]
    col = 10 if d["h"] > d["w"] else 5
    l = []
    for k, x in enumerate(q):
        x = x.copy()
        cv2.rectangle(x, (0, 0), (78, 26), (0, 0, 0), -1)
        cv2.putText(x, f"{(k + .5) * d['dur'] / n:.1f}", (4, 20), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 255, 255), 2)
        l.append(x)
    while len(l) % col:
        l.append(np.zeros_like(l[0]))
    cv2.imwrite(str(saida), np.vstack([np.hstack(l[i:i + col]) for i in range(0, len(l), col)]))


def tampada(v, d):
    """Momento em que a mão ou um objeto chega na lente: o centro perde o detalhe ou escurece de uma vez."""
    q = quadros(v, d, 15, 180)
    a, l = q.shape[1:3]
    g = np.stack([cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in q])[:, a // 5:a * 4 // 5, l // 6:l * 5 // 6]
    f = np.array([cv2.Laplacian(x, cv2.CV_32F).var() for x in g])
    m = g.reshape(len(g), -1).mean(1)
    baixo = (f < np.median(f) * .22) | (m < np.median(m) * .35)
    ini = len(f) // 4  # nunca no começo
    c = [k for k in range(ini, len(f) - 1) if baixo[k] and baixo[k + 1]]
    return round(c[0] / 15, 2) if c else None


def parado(v, d):
    """Trechos em que nada muda na gravação do site por mais de 1,2 s."""
    q = quadros(v, d, 6, 320).astype(np.int16)
    m = np.array([0] + [np.abs(q[k] - q[k - 1]).mean() for k in range(1, len(q))]) < .12
    r, ini = [], None
    for k, p in enumerate([*m, False]):
        if p and ini is None:
            ini = k
        elif not p and ini is not None:
            if (k - ini) / 6 > 1.2:
                r.append([round(ini / 6, 1), round(k / 6, 1)])
            ini = None
    return r


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    p, s, pasta = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3])
    pasta.mkdir(parents=True, exist_ok=True)
    dp, ds = sonda(p), sonda(s)
    if dp.get("so_audio") or ds.get("so_audio"):
        raise SystemExit("Um dos arquivos só tem som. Preciso de dois vídeos.")
    folha(p, dp, pasta / "pessoa.jpg")
    folha(s, ds, pasta / "site.jpg")
    palavras, picos = [], []
    if dp["som"]:
        x = som(p)
        e, lim = volume(x)
        try:
            palavras = ouve(x)
        except (Exception, SystemExit) as err:
            print("Aviso: não consegui ouvir a fala:", err)
        o = np.argsort(-e)
        for k in o:
            if e[k] > np.median(e) * 8 and all(abs(k - z) > 40 for z in picos):
                picos.append(int(k))
            if len(picos) == 4:
                break
    mao, par = tampada(p, dp), parado(s, ds)
    a = {"pessoa": {"arquivo": str(p), **dp, "palavras": palavras, "mao": mao, "picos": sorted(round(k / 100, 2) for k in picos)}, "site": {"arquivo": str(s), **ds, "parado": par}}
    (pasta / "analise.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    ed = pasta / "edicao.json"
    if not ed.exists():
        ini, fim = 0, ds["dur"]
        if par and par[0][0] < .4:
            ini = max(0, par[0][1] - .4)
        if par and par[-1][1] > ds["dur"] - .4:
            fim = par[-1][0] + .6
        ed.write_text(json.dumps({"projeto": "", "logo": None, "tecnologias": [], "perfil": "@agencianeotech", "apoio": "Site desenvolvido por", "cores": {},
                                  "pessoa": {"de": 0, "ate": round(mao + .1, 2) if mao else min(dp["dur"], 12), "cortar": [], "foco": .5, "mensagem": None, "virada": None, "legendas": False, "corrigir": {}},
                                  "site": {"de": round(ini, 2), "ate": round(fim, 2), "recorte": None, "cortar": [[round(x + .5, 2), round(y - .3, 2)] for x, y in par if x > ini and y < fim and y - x > 1.6], "duracao": 32, "momentos": []},
                                  "fim": True, "musica": None, "legenda": ""}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Pessoa: {dp['w']}x{dp['h']}, {dp['dur']:.1f} s{', HDR' if dp['hdr'] else ''}. Lente coberta: {mao if mao else 'não achei'}. Sons fortes: {a['pessoa']['picos'] or 'nenhum'}.")
    print("Fala: " + (" ".join(f"{i}:{w['p']}[{w['a']:.1f}]" for i, w in enumerate(palavras)) or "nenhuma"))
    print(f"Site: {ds['w']}x{ds['h']}, {ds['dur']:.1f} s. Parado em: {par or 'nenhum trecho'}.\nOlhe {pasta / 'pessoa.jpg'} e {pasta / 'site.jpg'}, depois ajuste {ed}.")


if __name__ == "__main__":
    main()
