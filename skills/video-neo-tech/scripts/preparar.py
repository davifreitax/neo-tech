#!/usr/bin/env python3
"""Passo 1: ouve a gravação (só a voz ou vídeo) e, se houver imagem, olha.

    python preparar.py voz.m4a pasta

Grava na pasta: analise.json (tempos), fala.txt (para ler e decidir), quadros.jpg (para olhar) e edicao.json (rascunho).
"""
import json
import pathlib
import re
import sys

from vocabulario import pistas
from comum import ATIVOS, ff, ouve, precisa, sonda, som

VICIOS = {"né", "tipo", "hum", "hã", "ahn", "ah", "eh", "éé", "ããã", "hmm", "uh", "um", "assim", "então", "aí"}


def rostos(v, dur, dados):
    cv2, np = precisa("cv2", "opencv-python-headless<5"), precisa("numpy")
    c = cv2.CascadeClassifier(str(ATIVOS / "rosto.xml"))
    L = 480
    A = round(L * dados["h"] / dados["w"] / 2) * 2
    passo = max(.5, dur / 240)
    b = np.frombuffer(ff("-i", v, "-vf", f"fps={1 / passo},scale={L}:{A}", "-pix_fmt", "gray", "-f", "rawvideo", "-"), np.uint8).reshape(-1, A, L)
    r = []
    for k, q in enumerate(b):
        f = c.detectMultiScale(cv2.equalizeHist(q), 1.1, 5, minSize=(L // 12, L // 12))
        if len(f):
            x, y, w, h = max(f, key=lambda z: z[2] * z[3])
            r.append([round(k * passo, 2), round((x + w / 2) / L, 3), round((y + h / 2) / A, 3), round(h / A, 3)])
    return r


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    v, pasta = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
    pasta.mkdir(parents=True, exist_ok=True)
    d = sonda(v)
    if not d["som"]:
        raise SystemExit("O vídeo não tem som. Sem fala não há o que legendar: peça a gravação da voz.")
    ps = ouve(som(v))
    try:
        ro = [] if d.get("so_audio") else rostos(v, d["dur"], d)
    except Exception as e:  # sem rosto o enquadramento fica no centro
        print("Aviso: não procurei rostos:", e)
        ro = []
    (pasta / "analise.json").write_text(json.dumps({"video": str(v), **d, "rostos": ro, "palavras": ps}, ensure_ascii=False), encoding="utf-8")
    linhas, atual, dicas = [], [], []
    for i, p in enumerate(ps):
        pausa = p["a"] - ps[i - 1]["b"] if i else p["a"]
        if atual and (pausa > .6 or re.search(r"[.?!]$", ps[i - 1]["p"])):
            linhas.append(" ".join(atual))
            atual = []
        if pausa > .6:
            linhas.append(f"      ... pausa de {pausa:.1f} s")
        if not atual:
            atual.append(f"[{int(p['a'] // 60)}:{p['a'] % 60:04.1f}]")
        atual.append(f"{i}:{p['p']}")
        n = re.sub(r"\W", "", p["p"]).lower()
        if i and n and n == re.sub(r"\W", "", ps[i - 1]["p"]).lower():
            dicas.append(f"{i - 1} e {i}: palavra repetida ({n})")
        elif n in VICIOS:
            dicas.append(f"{i}: possível vício de fala ({n})")
    linhas.append(" ".join(atual))
    (pasta / "fala.txt").write_text("\n".join(linhas) + ("\n\nOlhar com atenção:\n" + "\n".join(dicas) if dicas else "") + "\n", encoding="utf-8")
    ps2 = pistas([p["p"] for p in ps])
    if ps2:
        with open(pasta / "fala.txt", "a", encoding="utf-8") as f:
            f.write("\nFalou, mostra (sugestão por palavra):\n" + "\n".join(f'{i}: {t} -> ' + ", ".join(f"{k} {v}" for k, v in m.items()) for i, _, t, m in ps2) + "\n")
    n = min(12, max(3, int(d["dur"] / 4)))
    if not d.get("so_audio"):
        ff("-i", v, "-vf", f"fps={n / d['dur']},scale=-2:420,tile={min(n, 6)}x{-(-n // 6)}", "-frames:v", 1, pasta / "quadros.jpg")
    e = pasta / "edicao.json"
    if not e.exists():
        e.write_text(json.dumps({"cortar": [], "corrigir": {}, "pausa_maxima": .35, "destacar": [], "gancho": {"titulo": ""}, "inserir": [], "fechamento": {"titulo": "", "texto": ""}, "musica": None, "legenda": ""}, ensure_ascii=False, indent=1), encoding="utf-8")
    fala = sum(p["b"] - p["a"] for p in ps)
    if d.get("so_audio"):
        print(f"Só a voz, {d['dur']:.1f} s, {len(ps)} palavras, cerca de {fala:.0f} s de fala.\nLeia {pasta / 'fala.txt'}. As cenas precisam cobrir o vídeo inteiro.")
        return
    print(f"{d['w']}x{d['h']}, {d['dur']:.1f} s, {len(ps)} palavras, cerca de {fala:.0f} s de fala, rosto em {len(ro)} amostras{', HDR' if d['hdr'] else ''}.\nLeia {pasta / 'fala.txt'} e olhe {pasta / 'quadros.jpg'}.")


if __name__ == "__main__":
    main()
