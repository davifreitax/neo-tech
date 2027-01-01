#!/usr/bin/env python3
"""Busca fotos de uso livre (domínio público ou CC0) na internet, sem chave.

    python fotos.py pasta "server room" "business meeting laptop"      palavras em inglês

Baixa até 6 por busca na pasta do vídeo, pula as que já saíram antes e grava fotos.jpg para escolher. Precisa de internet liberada em Configurações > Capacidades.
"""
import hashlib
import io
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

from comum import precisa

CAB = {"User-Agent": "Mozilla/5.0 (compatible; NeoTechVideo/1.0; neotech@proton.me)"}


def abre(u, **q):
    return urllib.request.urlopen(urllib.request.Request(u + ("?" + urllib.parse.urlencode(q) if q else ""), headers=CAB), timeout=25).read()


def openverse(q):
    for fonte in ("stocksnap,rawpixel", "flickr,wikimedia,nasa"):
        for r in json.loads(abre("https://api.openverse.org/v1/images/", q=q, license="cc0,pdm", source=fonte, page_size=20, mature="false"))["results"]:
            if min(r.get("width") or 0, r.get("height") or 0) >= 900:
                yield r["url"], r["foreign_landing_url"], r.get("title") or ""


def commons(q):
    j = json.loads(abre("https://commons.wikimedia.org/w/api.php", action="query", format="json", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=50, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=1600))
    if "error" in j:
        raise OSError(j["error"].get("info", "busca fora do ar"))
    for p in j.get("query", {}).get("pages", {}).values():
        i = p["imageinfo"][0]
        if i["mime"] == "image/jpeg" and min(i["width"], i["height"]) >= 900 and i["extmetadata"].get("LicenseShortName", {}).get("value") in ("CC0", "Public domain"):
            yield i["thumburl"], i["descriptionurl"], p["title"]


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    I = precisa("PIL.Image", "pillow")
    pasta = pathlib.Path(sys.argv[1])
    pasta.mkdir(parents=True, exist_ok=True)
    reg = pasta.parent / "fotos-usadas.json"
    ja = json.loads(reg.read_text(encoding="utf-8")) if reg.is_file() else {}
    novas, erros = [], []
    for q in sys.argv[2:]:
        n = 0
        for fonte in (openverse, commons):
            try:
                for u, pag, tit in fonte(q):
                    if n >= 6:
                        break
                    if pag in ja:
                        continue
                    try:
                        im = I.open(io.BytesIO(abre(u))).convert("RGB")
                    except Exception as e:
                        erros.append(f"{urllib.parse.urlparse(u).netloc}: {e}")
                        continue
                    if min(im.size) < 600:
                        continue
                    arq = "web-" + re.sub(r"[^a-z0-9]+", "-", q.lower()) + "-" + hashlib.md5(pag.encode()).hexdigest()[:5] + ".jpg"
                    im.thumbnail((2000, 2000))
                    im.save(pasta / arq, quality=90)
                    ja[pag] = {"arquivo": arq, "titulo": tit, "video": pasta.name}
                    novas.append(arq)
                    n += 1
            except Exception as e:
                erros.append(f"{fonte.__name__}: {e}")
        print(f"{q}: {n} fotos")
    if novas:
        reg.write_text(json.dumps(ja, ensure_ascii=False, indent=1), encoding="utf-8")
        f = I.new("RGB", (6 * 300, 300 * -(-len(novas) // 6)), "white")
        for k, a in enumerate(novas):
            x = I.open(pasta / a)
            x.thumbnail((290, 290))
            f.paste(x, (k % 6 * 300, k // 6 * 300))
        f.save(pasta / "fotos.jpg")
        print("Olhe", pasta / "fotos.jpg", "na ordem:", ", ".join(novas))
    else:
        print("Nenhuma foto veio. Siga com cenários e símbolos do acervo.", *sorted(set(erros))[:4], sep="\n  ")


if __name__ == "__main__":
    main()
