#!/usr/bin/env python3
"""Passo 3: ouve o vídeo pronto e compara com o que deveria estar nele.

    python conferir.py pasta

Aponta palavra comida por corte, som e imagem fora de tempo e volume errado. Grava conferir.jpg para olhar.
"""
import difflib
import pathlib
import re
import subprocess
import sys

from comum import ff, ouve, sonda, som


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    pasta = pathlib.Path(sys.argv[1])
    v = pasta / "video.mp4"
    v = v if v.exists() else pasta / "previa.mp4"
    n = lambda s: re.sub(r"[^\w\s]", " ", s.lower()).split()
    quer, tem = n((pasta / "ouvido.txt").read_text(encoding="utf-8")), n(" ".join(p["p"] for p in ouve(som(v))))
    m = difflib.SequenceMatcher(None, quer, tem, autojunk=False)
    print(f"Fala preservada: {m.ratio() * 100:.0f}%")
    for t, a, b, c, d in m.get_opcodes():
        if t != "equal":
            print(f"  esperado “{' '.join(quer[a:b])}”, ouvido “{' '.join(tem[c:d])}”  (perto de “{' '.join(quer[max(0, a - 3):a])}”)")
    s = sonda(v)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(v), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    print(f"{s['w']}x{s['h']}, {s['dur']:.1f} s, volume {i[-1] if i else '?'} LUFS (o certo é perto de -14)")
    k = 12
    ff("-i", v, "-vf", f"fps={k / s['dur']},scale=300:-2,tile=6x2", "-frames:v", 1, pasta / "conferir.jpg")
    print(f"Olhe {pasta / 'conferir.jpg'}")


if __name__ == "__main__":
    main()
