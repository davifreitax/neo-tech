#!/usr/bin/env python3
"""Passo 2: monta o Reel.   python editar.py pasta [--previa]

Lê analise.json e edicao.json. Grava video.mp4, capa.jpg, conferir.jpg e legenda.txt. --previa sai em 540x960.
"""

import json
import pathlib
import re
import subprocess
import sys

from comum import ATIVOS, FPS, H, W, dado, ff, navegador, precisa, sonda, tx
from sons import FORCA, mistura

cv2, np = precisa("cv2", "opencv-python-headless"), precisa("numpy")
PADRAO = {"fundo": "#0b4dff", "texto": "#ffffff", "brilho": "#ffffff", "brilho_fundo": "#3f8cff", "escuro": "#04083a"}


def erro(t):
    raise SystemExit("Ajuste o edicao.json: " + t)


# ---------- curvas ----------
def c1(x):
    return max(0., min(1., x))


def entra(x):
    x = c1(x)
    return 1. if x >= 1 else (1 - 2 ** (-9 * x)) / (1 - 1 / 512)


def passa(x):
    x = c1(x)
    return .5 * (x / .42) ** 3 if x < .42 else 1 - .5 * ((1 - x) / .58) ** 3.4


# ---------- peças ----------
def cola(b, s, cx, cy, ex=1., ey=None, op=1., vx=0., vy=0.):
    """Cola a peça (BGRA) com centro em cx, cy. vx e vy são pixels por quadro: viram rastro."""
    ey = ex if ey is None else ey
    if op <= .004 or ex <= .01 or ey <= .01:
        return
    if abs(ex - 1) > 1e-3 or abs(ey - 1) > 1e-3:
        s = cv2.resize(s, (max(1, round(s.shape[1] * ex)), max(1, round(s.shape[0] * ey))), interpolation=cv2.INTER_AREA if ex < 1 else cv2.INTER_LINEAR)
    kx, ky = int(min(90, abs(vx) * .6)), int(min(90, abs(vy) * .6))
    if kx > 2 or ky > 2:
        s = cv2.copyMakeBorder(s, ky, ky, kx, kx, cv2.BORDER_CONSTANT)
        s = cv2.blur(s, (kx + 1, ky + 1))
    h, w = s.shape[:2]
    x, y = round(cx - w / 2), round(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    p, f = s[y0 - y:y1 - y, x0 - x:x1 - x], b[y0:y1, x0:x1]
    a = cv2.merge([p[:, :, 3]] * 3)
    if op < 1:
        a = cv2.convertScaleAbs(a, alpha=op)
        cor = cv2.convertScaleAbs(p[:, :, :3], alpha=op)
    else:
        cor = p[:, :, :3]
    b[y0:y1, x0:x1] = cv2.add(cv2.multiply(f, 255 - a, scale=1 / 255), cor)


def prem(s):
    s = s.copy()
    s[:, :, :3] = cv2.multiply(s[:, :, :3], cv2.merge([s[:, :, 3]] * 3), scale=1 / 255)
    return s


CSS = """@font-face{font-family:F;src:url(%s);font-weight:100 900}@font-face{font-family:N;src:url(%s);font-weight:400}@font-face{font-family:N;src:url(%s);font-weight:600}*{box-sizing:border-box;margin:0}body{width:1080px;font-family:F;color:var(--texto);background:transparent;-webkit-font-smoothing:antialiased}
.p{position:absolute;left:0;top:0;white-space:nowrap}
.perfil{display:grid;justify-items:center;padding:14px 24px;text-align:center;line-height:1.16;text-shadow:0 2px 18px rgba(0,0,0,.35)}.perfil span{font-size:43px;font-weight:300;letter-spacing:.01em;text-transform:uppercase}.perfil b{font-size:46px;font-weight:700;letter-spacing:-.005em}
.nome{font-weight:600;font-size:70px;letter-spacing:-.035em;line-height:1.1;padding:14px 24px;text-shadow:0 2px 22px rgba(0,0,0,.35)}
.chip{font-weight:500;font-size:29px;height:132px;display:grid;place-items:center;padding:0 28px;border-radius:26px;background:rgba(255,255,255,.14);border:2px solid rgba(255,255,255,.5)}
.leg{font-weight:700;font-size:52px;letter-spacing:-.025em;line-height:1.12;background:rgba(0,0,0,.78);color:#fff;border-radius:18px;padding:12px 28px;max-width:900px;white-space:normal;text-align:center}
.msg{font-family:N;width:960px;background:#fff;color:#04083a;border-radius:40px;padding:30px 34px 32px;white-space:normal}.msg header{display:flex;align-items:center;gap:20px;margin-bottom:22px}.msg i{width:82px;height:82px;border-radius:50%%;background:#0b4dff;color:#fff;font-style:normal;font-weight:800;font-size:38px;display:grid;place-items:center;overflow:hidden;flex:none}.msg i img{width:100%%;height:100%%;object-fit:cover}.msg b{display:block;font-size:38px;line-height:1.15}.msg small{font-size:27px;color:#56607f}.msg .bal{background:#e9efff;border-radius:10px 30px 30px 30px;padding:24px 28px;font-size:40px;line-height:1.28;font-weight:550}.msg .aud{display:flex;align-items:center;gap:22px;height:112px}.msg .aud u{width:62px;height:62px;border-radius:50%%;background:#0b4dff;flex:none;display:grid;place-items:center}.msg svg{display:block}
.not{display:flex;align-items:center;gap:28px;padding:30px 36px 32px 30px;border-radius:52px;background:rgba(250,251,255,.96)}.not i{width:124px;height:124px;font-size:56px}.not div{flex:1;min-width:0}.not p{display:flex;justify-content:space-between;font-size:26px;font-weight:550;color:#56607f;margin-bottom:4px}.not b{font-size:37px;font-weight:800;letter-spacing:-.01em;overflow-wrap:anywhere}.not em{display:block;font-style:normal;font-size:37px;line-height:1.24;font-weight:500;margin-top:4px;overflow-wrap:anywhere}

.fim{display:grid;justify-items:center;color:#fff;padding:8px;line-height:1.2}.fim img{width:190px;height:190px;margin-bottom:26px}.fim span{font-size:43px;font-weight:300;text-transform:uppercase}.fim b{font-size:46px;font-weight:700}"""
BARRAS = 44


APELIDO = {"html": "html5", "css": "css3", "js": "javascript", "ts": "typescript", "next": "nextjs", "vue": "vuejs", "nuxt": "nuxtjs", "node": "nodejs", "postgres": "postgresql", "mongo": "mongodb", "tailwind": "tailwindcss", "three": "threejs", "vite": "vitejs", "c#": "csharp", "c++": "cplusplus", "net": "dotnetcore", "aws": "amazonwebservices", "google cloud": "googlecloud", "vs code": "vscode", "rails": "rails", "windows": "windows11"}
LADO, VOLTA = 160, 180  # tamanho da logo em 3D e quantos ângulos são desenhados


def logos3d(ed, cores):
    """Logo de cada tecnologia em relevo, girando: devolve {posição: lista de quadros}. Sem logo, fica a etiqueta."""
    import base64
    from playwright.sync_api import sync_playwright
    todas = json.loads((ATIVOS / "logos.json").read_text(encoding="utf-8"))
    metal = ed.get("logos_metal")  # cor do metal, ex. "#ffcf7a"; vazio usa as cores oficiais
    acervo = {**todas["cor"], **todas["plano"]} if metal else todas["cor"]
    pede = {}
    for k, t in enumerate(ed.get("tecnologias", [])):
        if isinstance(t, dict):  # logo que Davi mandou: {"nome": "...", "svg": "arquivo.svg"}
            pede[k] = pathlib.Path(t["svg"]).read_text(encoding="utf-8")
            continue
        n = t.lower().strip()
        c = "".join(x for x in n if x.isalnum())
        n = next((x for x in (APELIDO.get(n), APELIDO.get(c), c, c + "js", c.removesuffix("js"), c.rstrip("0123456789")) if x in acervo), None)
        if n:
            pede[k] = acervo[n]
    if not pede:
        return {}
    fundo = np.array([int(cores["fundo"][i:i + 2], 16) for i in (5, 3, 1)], np.float32)
    r = {}
    with sync_playwright() as p:
        b = navegador(p)
        g = b.new_page()
        g.set_default_timeout(180000)
        g.set_content("<body></body>")
        g.add_script_tag(path=str(ATIVOS / "logo3d.js"))

        def faz(svg, n, troca, vidro=True):
            u = g.evaluate("a=>window.logo(...a)", [svg, LADO * 2, n, 15, troca, cores["fundo"], metal, vidro])
            return cv2.imdecode(np.frombuffer(base64.b64decode(u.split(",")[1]), np.uint8), cv2.IMREAD_UNCHANGED) if u else None

        for k, svg in pede.items():
            f = faz(svg, 1, None, False)
            if f is None:
                print(f"AVISO: não consegui montar a logo {k + 1} em 3D. Ficou a etiqueta.")
                continue
            v = f[f[:, :, 3] > 200][:, :3].astype(np.float32)
            some = len(v) == 0 or np.mean(((np.linalg.norm(v - fundo, axis=1) < 95) | (v.max(1) < 130)) & (np.ptp(v, axis=1) < 60)) > .6  # logo da cor do fundo sumiria
            a = faz(svg, VOLTA, cores["texto"] if some else None)
            D = LADO * 2
            qd = [cv2.resize(prem(a[i // 15 * D:(i // 15 + 1) * D, i % 15 * D:(i % 15 + 1) * D]), (LADO, LADO), interpolation=cv2.INTER_AREA) for i in range(VOLTA)]
            # luz da cor da própria logo, que vaza para o fundo
            halo = np.zeros((LADO * 2, LADO * 2, 3), np.uint8)
            cor = v.mean(0) if len(v) and not some else np.full(3, 200.)
            cv2.circle(halo, (LADO, LADO), LADO // 3, tuple(float(x) for x in cor), -1)
            r[k] = (qd, cv2.GaussianBlur(halo, (0, 0), 34))
        b.close()
    return r


def pecas(ed, legendas, cores, site):
    """Desenha textos e fundo uma vez só, no navegador."""
    from playwright.sync_api import sync_playwright
    logo = dado(ATIVOS / "logo.png")
    q = {}
    q["perfil"] = '<div class="p perfil">' + (f'<span>{tx(ed["apoio"])}</span>' if ed.get("apoio") else "") + f'<b>{tx(ed["perfil"])}</b></div>'
    if not ed.get("logo"):
        q["projeto"] = f'<div class="p nome">{tx(ed["projeto"])}</div>'
    for k, t in enumerate(ed.get("tecnologias", [])):
        q[f"chip{k}"] = f'<div class="p chip">{tx(t["nome"] if isinstance(t, dict) else t)}</div>'
    if ed.get("fim", True):
        q["fim"] = f'<div class="p fim"><img src="{logo}"><span>{tx(ed.get("assinatura", "Agência NEO TECH"))}</span><b>{tx(ed["perfil"])}</b></div>'
    m = ed["pessoa"].get("mensagem")
    if m:
        ft = f'<img src="{dado(m["foto"])}">' if m.get("foto") else tx(m["nome"].strip()[0].upper())
        topo = f'<header><i>{ft}</i><div><b>{tx(m["nome"])}</b><small>{tx(m.get("sub", "Mensagem de voz" if m["tipo"] == "audio" else "Nova mensagem"))}</small></div></header>'
        if m["tipo"] == "notificacao":
            letra = ft if m.get("foto") else tx(m["nome"].lstrip("@")[0].upper())
            q["msg"] = f'<div class="p msg not"><i>{letra}</i><div><p><span>{tx(m.get("app", "Instagram"))}</span><span>{tx(m.get("hora", "agora"))}</span></p><b>{tx(m["nome"])}</b><em>{tx(m["texto"])}</em></div></div>'
        elif m["tipo"] == "audio":
            r = np.random.default_rng(len(m["nome"]) + 3)
            alt = [round(16 + 62 * abs(np.sin(k * .55)) * r.uniform(.45, 1)) for k in range(BARRAS)]
            for n, cor in (("msg", "#aab9e4"), ("msgc", "#0b4dff")):  # a segunda cópia é revelada conforme o áudio toca
                q[n] = f'<div class="p msg">{topo}<div class="bal aud"><u><svg width="26" height="28"><rect x="3" width="7" height="28" rx="2" fill="#fff"/><rect x="16" width="7" height="28" rx="2" fill="#fff"/></svg></u><svg width="704" height="80">' + "".join(f'<rect x="{k * 16}" y="{40 - h / 2}" width="8" height="{h}" rx="4" fill="{cor}"/>' for k, h in enumerate(alt)) + "</svg></div></div>"
        else:
            q["msg"] = f'<div class="p msg">{topo}<div class="bal">{tx(m["texto"])}</div></div>'
    for k, l in enumerate(legendas):
        q[f"leg{k}"] = f'<div class="p leg">{tx(l["t"])}</div>'
    r = {}
    with sync_playwright() as p:
        b = navegador(p)
        g = b.new_page(viewport={"width": 1080, "height": 1920})
        g.set_content(f'<style>:root{{{";".join(f"--{k}:{v}" for k, v in cores.items())}}}{CSS % tuple(dado(ATIVOS / f"{n}.woff2") for n in ("montserrat", "inter-Regular", "inter-SemiBold"))}</style><div id="a"></div>')
        g.evaluate("Promise.all(['300 40px F','700 40px F','400 40px N','600 40px N'].map(f=>document.fonts.load(f)))")
        for k, h in q.items():
            g.evaluate("async h=>{const a=document.querySelector('#a');a.innerHTML=h;await Promise.all([...a.querySelectorAll('img')].map(i=>i.decode()))}", h)
            i = cv2.imdecode(np.frombuffer(g.locator("#a>*").screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED)
            if i.shape[2] == 3:
                i = cv2.cvtColor(i, cv2.COLOR_BGR2BGRA)
            if i.shape[1] > 1000:
                erro(f'texto largo demais em "{k}". Encurte.')
            r[k] = prem(i)
        b.close()
    if ed.get("logo"):
        i = logo_cliente(ed["logo"], site)
        if ed.get("logo_cor", "texto") == "texto":  # uma cor só, como nas peças de portfólio; "original" mantém
            i[:, :, :3] = [int(cores["texto"][k:k + 2], 16) for k in (5, 3, 1)]
        ys, xs = np.where(i[:, :, 3] > 40)
        i = i[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        e = min(470 / i.shape[1], 118 / i.shape[0])
        r["projeto"] = prem(cv2.resize(i, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC))
    return r


def logo_cliente(l, site):
    """PNG transparente, ou {"em": segundo, "area": [x, y, l, a]}: recorta a logo da gravação do site e tira o fundo liso."""
    if isinstance(l, dict):
        x, y, w, h = l["area"]
        q = np.frombuffer(ff("-ss", l["em"], "-i", site["arquivo"], "-frames:v", 1, "-pix_fmt", "bgr24", "-f", "rawvideo", "-"), np.uint8).reshape(site["h"], site["w"], 3)[y:y + h, x:x + w].astype(np.float32)
        borda = np.concatenate([q[0], q[-1], q[:, 0], q[:, -1]])
        f = np.median(borda, 0)
        d = np.linalg.norm(q - f, axis=2)
        a = np.clip((d - 14) / max(1, np.percentile(d[d > 40], 35) - 14), 0, 1) if (d > 40).any() else erro("não achei a logo nessa área.")
        return np.dstack([q, a * 255]).astype(np.uint8)
    i = cv2.imread(str(l), cv2.IMREAD_UNCHANGED)
    if i is None or i.ndim < 3 or i.shape[2] != 4:
        erro("a logo precisa ser um PNG com fundo transparente, ou um recorte da gravação.")
    return i.copy()


class Fumaca:
    """Fundo vivo: luz líquida nas cores do projeto, que se move o tempo todo e acompanha a cor que o site mostra."""

    def __init__(self, cores, arq, segue):
        g = np.random.default_rng(5)
        n = np.zeros((512, 512), np.float32)
        for s_, p_ in ((70, 1), (36, .4), (18, .1)):  # ruído macio que se repete sem emenda
            x = np.tile(g.standard_normal((512, 512)).astype(np.float32), (2, 2))
            x = cv2.GaussianBlur(np.pad(x, 256, mode="wrap"), (0, 0), s_)[512:1024, 512:1024]
            n += p_ * x / x.std()
        n = cv2.GaussianBlur(np.pad(n, 64, mode="wrap"), (0, 0), 3)[64:-64, 64:-64]
        self.t = np.argsort(np.argsort(n, axis=None)).reshape(n.shape).astype(np.float32) / n.size
        self.a, self.l = 480, 270
        self.y, self.x = np.mgrid[0:self.a, 0:self.l].astype(np.float32)
        self.grao = [g.normal(0, 2.1, (H, W, 1)).astype(np.int8).repeat(3, 2) for _ in range(4)]
        hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (5, 3, 1)], np.float32)
        self.base = np.stack([hx(cores["escuro"]) * .8 + hx(cores["fundo"]) * .2, hx(cores["fundo"]), hx(cores["brilho_fundo"])])
        # respiro escuro atrás dos textos e nas bordas, para dar profundidade e leitura
        v = 1 - .42 * np.clip(np.hypot((self.x / self.l - .5) * 1.15, (self.y / self.a - .47) * 1.0) / .62, 0, 1) ** 2.2
        for cy, h_ in ((.146, .07), (.735, .05)):
            v -= .16 * np.exp(-((self.y / self.a - cy) / h_) ** 2) * np.exp(-((self.x / self.l - .5) / .34) ** 2)
        self.v = v[:, :, None]
        self.segue, self.cor = segue, None
        if segue:
            q = np.frombuffer(ff("-i", arq, "-vf", "fps=5,scale=64:36", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"), np.uint8).reshape(-1, 36 * 64, 3).astype(np.float32)
            mx, mn = q.max(2), q.min(2)
            p = (mx - mn) * (mx > 24)
            forca = np.clip((p.mean(1) - 3) / 9, 0, 1)
            # cor que domina a tela em cada instante (pico de matiz, para não virar média barrenta)
            hm = np.stack([cv2.cvtColor(k.astype(np.uint8).reshape(1, -1, 3), cv2.COLOR_BGR2HSV)[0] for k in q]).astype(np.float32)
            cen = np.arange(0, 180, 5)
            peso = np.stack([(np.sqrt(p) * np.exp(-.5 * (((hm[:, :, 0] - k + 90) % 180 - 90) / 8) ** 2)).sum(1) for k in cen], 1)
            h_ = cen[peso.argmax(1)]
            hb, sb, vb = cv2.cvtColor(self.base[1].reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV)[0, 0]
            c = cv2.cvtColor(np.stack([h_, np.full(len(h_), min(sb, 205)), np.full(len(h_), vb)], 1).astype(np.uint8)[None], cv2.COLOR_HSV2BGR)[0].astype(np.float32)
            f = forca[:, None]
            c = self.base[1] * (1 - f) + c * f
            nuc = np.exp(-.5 * (np.arange(-14, 15) / 2.2) ** 2)
            nuc /= nuc.sum()
            self.cor = np.stack([np.convolve(np.pad(c[:, k], 14, mode="edge"), nuc, "valid") for k in range(3)], 1)

    def amostra(self, x, y):
        return cv2.remap(self.t, np.mod(x, 512).astype(np.float32), np.mod(y, 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

    def __call__(self, t, i):
        x, y = self.x * .8, self.y * .8
        a = self.amostra(x + 13 * t, y - 9 * t)
        b = self.amostra(x - 10 * t + 190, y + 12 * t + 70)
        n = self.amostra(x + 125 * a + 7 * t, y + 140 * b - 20 * t)
        n = cv2.GaussianBlur(n, (0, 0), 6)
        pal = self.base
        if self.cor is not None:
            p = min(max(0, t * 5), len(self.cor) - 1.001)
            k = int(p)
            c = self.cor[k] * (1 - p + k) + self.cor[min(k + 1, len(self.cor) - 1)] * (p - k)
            c = np.clip(c.max() - (c.max() - c) * min(1.5, .78 * c.max() / max(1, c.max() - c.min())), 0, 255)  # mantém a cor viva na passagem
            alvo = np.stack([c * .2, c, c * .45 + c / max(1, c.max()) * 255 * .55])
            pal = self.base * (1 - self.segue) + alvo * self.segue
        n = n[:, :, None]
        k1, k2 = np.clip((n + .22) / .82, 0, 1), np.clip((n - .5) / .5, 0, 1)
        k1, k2 = k1 * k1 * (3 - 2 * k1), k2 * k2 * (3 - 2 * k2)
        f = ((pal[0] * (1 - k1) + pal[1] * k1) * (1 - k2) + pal[2] * k2) * self.v
        f = cv2.resize(np.clip(f, 0, 255).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        return np.clip(f + self.grao[i % 4], 0, 255).astype(np.uint8)


# ---------- vídeos ----------
def fica(de, ate, cortar):
    r, a = [], de
    for x, y in sorted(cortar or []):
        x, y = max(de, x), min(ate, y)
        if y <= a:
            continue
        if x > a + .05:
            r.append((a, x))
        a = y
    if ate > a + .05:
        r.append((a, ate))
    return r


def le(arq, w, h):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(arq), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3)
    ult = None
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        ult = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        yield ult
    while True:  # segura o último quadro
        yield ult


HDR = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    pasta, previa = pathlib.Path(sys.argv[1]), "--previa" in sys.argv
    an, ed = (json.loads((pasta / n).read_text(encoding="utf-8")) for n in ("analise.json", "edicao.json"))
    P, S, ep, es = an["pessoa"], an["site"], ed["pessoa"], ed["site"]
    if not ed.get("projeto", "").strip():
        erro("falta o nome do projeto.")
    msg = ep.get("mensagem")
    if msg and (msg.get("tipo") not in ("notificacao", "audio", "texto") or not msg.get("nome") or msg["tipo"] != "audio" and not msg.get("texto")):
        erro('mensagem precisa de tipo ("notificacao", "texto" ou "audio"), nome e, menos no áudio, o texto.')
    if len(ed.get("tecnologias", [])) > 6:
        erro("no máximo 6 tecnologias.")
    cores = {**PADRAO, **ed.get("cores", {})}
    for k, v in cores.items():
        if k not in PADRAO or not re.fullmatch(r"#[0-9a-fA-F]{6}", v):
            erro(f"cor inválida: {k} {v}. Use {', '.join(PADRAO)} no formato #rrggbb.")
    tmp = pasta / "tmp"
    tmp.mkdir(exist_ok=True)

    # 1. a pessoa
    tp = fica(ep.get("de", 0), min(ep["ate"], P["dur"]), ep.get("cortar"))
    if not tp:
        erro("a parte da pessoa ficou vazia.")
    # câmera lenta: [[de, ate, velocidade]], ex. 0.5. Fica lisa se a gravação for de 60 quadros
    tl = []
    for a, b in tp:
        for x, y, v in sorted(ep.get("lento", [])):
            x, y = max(a, x), min(b, y)
            if y > x:
                tl += ([(a, x, 1.)] if x > a + .02 else []) + [(x, y, max(.5, v))]
                a = y
        if b > a + .02:
            tl.append((a, b, 1.))
    tp = tl
    foco = c1(ep.get("foco", .5))
    esc = max(W / P["w"], H / P["h"])
    vf = (HDR if P["hdr"] else "") + f"fps={FPS},scale={round(P['w'] * esc / 2 + .49) * 2}:{round(P['h'] * esc / 2 + .49) * 2}:flags=lanczos,crop={W}:{H}:(iw-ow)*{foco}:(ih-oh)*.5,setsar=1"
    g = "".join(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{v},{vf}[v{k}];" for k, (a, b, v) in enumerate(tp))
    ff("-i", P["arquivo"], "-filter_complex", g + "".join(f"[v{k}]" for k in range(len(tp))) + f"concat=n={len(tp)}[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, "-pix_fmt", "yuv420p", tmp / "pessoa.mp4")

    # 2. o site: recorta, tira o que está parado e acelera até caber
    x, y, w, h = es.get("recorte") or [0, 0, S["w"], S["h"]]
    if x < 0 or y < 0 or x + w > S["w"] or y + h > S["h"]:
        erro("o recorte do site passa da borda da gravação.")
    ts = fica(es.get("de", 0), min(es.get("ate", S["dur"]), S["dur"]), es.get("cortar"))
    if not ts:
        erro("a parte do site ficou vazia.")
    bruto = sum(b - a for a, b in ts)
    vel = max(1, bruto / es.get("duracao", 28))
    if vel > 2.6:
        print(f"AVISO: o site ficou {vel:.1f} vezes mais rápido. Corte trechos ou aumente a duracao para dar tempo de ver.")
    ds = bruto / vel
    em_pe = h > w
    larg = round(min(520, 900 * w / h)) if em_pe else 1000
    alt = round(larg * h / w)
    if not em_pe and alt > 720:
        larg, alt = round(720 * w / h), 720
    fw = round(min(w, larg * 1.8) / 2) * 2
    fh = round(fw * h / w / 2) * 2
    g = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{k}];" for k, (a, b) in enumerate(ts))
    ff("-i", S["arquivo"], "-filter_complex", g + "".join(f"[v{k}]" for k in range(len(ts))) + f"concat=n={len(ts)},setpts=PTS/{vel},{HDR if S['hdr'] else ''}fps={FPS},crop={w}:{h}:{x}:{y},scale={fw}:{fh}:flags=lanczos,setsar=1[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", 12, "-pix_fmt", "yuv420p", tmp / "site.mp4")
    dp, ds = (sonda(tmp / n)["dur"] for n in ("pessoa.mp4", "site.mp4"))

    # 3. legendas do que a pessoa fala
    def novo(t):  # tempo do bruto para o tempo do vídeo montado
        s = 0
        for a, b, v in tp:
            if t < a:
                return None
            if t <= b:
                return s + (t - a) / v
            s += (b - a) / v
        return None
    ps = [(novo(w_["a"]), novo(w_["b"]) or dp, ep.get("corrigir", {}).get(str(i), w_["p"])) for i, w_ in enumerate(P["palavras"])]
    ps = [p for p in ps if p[0] is not None and p[2]]
    legs = []
    for a, b, t in ps if ep.get("legendas") else []:
        u = legs[-1] if legs else None
        if u and len(u["t"]) + len(t) < 26 and a - u["b"] < .55 and not re.search(r"[.?!]$", u["t"]):
            u["t"] += " " + t
            u["b"] = b
        else:
            legs.append({"a": a, "b": b, "t": t})
    for k, l in enumerate(legs):
        l["f"] = min(l["b"] + .35, legs[k + 1]["a"] if k + 1 < len(legs) else dp)

    z = pecas(ed, legs, cores, S)
    escuro, brilho = (np.array([int(cores[k][i:i + 2], 16) for i in (5, 3, 1)], np.float32) for k in ("escuro", "brilho"))
    fumaca = Fumaca(cores, tmp / "site.mp4", ed.get("acompanha", 1))
    # composição: perfil em cima, gravação no centro, projeto e tecnologias embaixo
    ty = 860 if em_pe else 885
    pos = {"perfil": (W / 2, max(250, ty - alt / 2 - (90 if em_pe else 300))), "projeto": (W / 2, ty + alt / 2 + (100 if em_pe else 205))}
    chips = [z[f"chip{k}"] for k in range(len(ed.get("tecnologias", [])))]
    l3 = logos3d(ed, cores)
    ll = [132 if k in l3 else c.shape[1] for k, c in enumerate(chips)]
    lt = sum(ll) + 26 * (len(chips) - 1)
    if lt > 1000:
        erro("as tecnologias não cabem em uma linha. Tire uma ou encurte.")
    xx = (W - lt) / 2
    for k, c in enumerate(chips):
        pos[f"chip{k}"] = (xx + ll[k] / 2, pos["projeto"][1] + (150 if em_pe else 200))
        xx += ll[k] + 26
    raio, M = 40 if em_pe else 20, 70
    masc = np.zeros((alt, larg), np.uint8)
    cv2.rectangle(masc, (raio, 0), (larg - raio - 1, alt - 1), 255, -1)
    cv2.rectangle(masc, (0, raio), (larg - 1, alt - raio - 1), 255, -1)
    for a, b in ((raio, raio), (larg - raio - 1, raio), (raio, alt - raio - 1), (larg - raio - 1, alt - raio - 1)):
        cv2.circle(masc, (a, b), raio, 255, -1, cv2.LINE_AA)
    # sombra em curva, como papel levantado nas pontas, mais uma sombra larga e fraca
    M = 110
    so = cv2.copyMakeBorder(masc, M, M, M, M, cv2.BORDER_CONSTANT)
    larga = cv2.warpAffine(cv2.GaussianBlur(so, (0, 0), 34), np.float32([[1, 0, 0], [0, 1, 18]]), (so.shape[1], so.shape[0]))
    u_ = np.linspace(0, 1, 60)
    baixo = M + alt - 14 + np.interp(u_, [0, .08, .2, .5, .8, .92, 1], [0, 46, 52, 14, 52, 46, 0])
    pt = np.concatenate([np.stack([M + larg * (.07 + .86 * u_), baixo], 1), [[M + larg * .93, M + alt - 60], [M + larg * .07, M + alt - 60]]]).astype(np.int32)
    curva = np.zeros_like(so)
    cv2.fillPoly(curva, [pt], 255)
    curva = cv2.GaussianBlur(curva, (0, 0), 13)
    tela0 = np.zeros((*so.shape, 4), np.uint8)
    tela0[:, :, 3] = np.clip(larga * .38 + curva * .5, 0, 235).astype(np.uint8)
    tela0[M:M + alt, M:M + larg, 3] = cv2.max(tela0[M:M + alt, M:M + larg, 3], masc)
    momentos = sorted(es.get("momentos", []), key=lambda q: q["de"])

    def onde(t):
        """Aproximação em um pedaço do site, para ler no celular. Tempos em segundos da gravação original."""
        zz, fx, fy = 1., .5, .5
        for q in momentos:
            a, b = tempo_site(q["de"]), tempo_site(q["ate"])
            k = passa((t - a) / .6) * (1 - passa((t - b) / .6))
            if k > 0:
                zz, fx, fy = 1 + (min(2.6, q.get("zoom", 1.6)) - 1) * k, .5 + (q["foco"][0] - .5) * k, .5 + (q["foco"][1] - .5) * k
        return zz, fx, fy

    def tempo_site(t):
        s = 0
        for a, b in ts:
            if t <= b:
                return (s + max(0, t - a)) / vel
            s += b - a
        return s / vel

    def tela(q, t):
        s = tela0.copy()
        zz, fx, fy = onde(t)
        cw, ch = fw / zz, fh / zz
        cx, cy = min(fw - cw, max(0, fx * fw - cw / 2)), min(fh - ch, max(0, fy * fh - ch / 2))
        r = cv2.warpAffine(q, np.float32([[cw / larg, 0, cx], [0, ch / alt, cy]]), (larg, alt), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) if zz > 1.001 else cv2.resize(q, (larg, alt), interpolation=cv2.INTER_AREA)
        s[M:M + alt, M:M + larg, :3] = cv2.multiply(r, cv2.merge([masc] * 3), scale=1 / 255)
        return s

    # 4. linha do tempo
    vir = ep.get("virada") or {}
    ESC, ABRE = min(1.2, max(.1, vir.get("dura", .16))), .85  # escurece no gesto; depois a luz abre o site
    FIM = 3.6 if ed.get("fim", True) else 0
    t1 = max(.3, dp - ESC)
    t2 = t1 + ESC
    t3 = t2 + ds             # a tela segura o último quadro e apaga
    APAGA = 1.4 if FIM else .6
    total = t3 + APAGA + FIM
    saida = pasta / ("previa.mp4" if previa else "video.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *(["-vf", "scale=540:960"] if previa else []), "-c:v", "libx264", "-preset", "veryfast" if previa else "medium", "-crf", "23" if previa else "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(tmp / "mudo.mp4")], stdin=subprocess.PIPE)
    lp, ls = le(tmp / "pessoa.mp4", W, H), le(tmp / "site.mp4", fw, fh)
    gera = np.random.default_rng(11)
    luzes = [(gera.uniform(0, W), gera.uniform(0, H), gera.uniform(3, 11), gera.uniform(-260, -70), gera.uniform(.5, 1), gera.uniform(0, .25)) for _ in range(80)]

    def tinge(b, cor, k):
        k = c1(k)
        return b if k <= 0 else cv2.convertScaleAbs(b, alpha=1 - k) + (cor * k).astype(np.uint8)

    def particulas(b, u):
        """Pontos de luz que sobem enquanto o site aparece."""
        c = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, r, v, f, at in luzes:
            k = c1((u - at) / .12) * (1 - c1((u - at) / 1.1)) * f
            if k > .02:
                cv2.circle(c, (int(x / 2), int((y + v * u) / 2)), max(1, int(r / 2)), tuple(float(q) * k for q in brilho), -1, cv2.LINE_AA)
        c = cv2.add(c, cv2.convertScaleAbs(cv2.GaussianBlur(c, (0, 0), 7), alpha=1.8))
        return cv2.add(b, cv2.resize(c, (W, H)))

    def gira_logo(b, k, u):
        """A logo sobe girando, assenta com um quique, balança de leve e dá uma volta de tempos em tempos, em onda."""
        if u <= 0:
            return
        x, y = pos[f"chip{k}"]
        qd, halo = l3[k]
        m_ = 1 - np.exp(-7 * u) * np.cos(7 * u)
        ang = -250 * np.exp(-3.4 * u) + 24 * np.sin(u * 1.25 - k * .5) * c1(u / 1.5)
        v = (u - 6) % 8
        if u > 6 and v < 1.7:
            ang += 360 * passa(v / 1.7)
        i = (ang / 360 * VOLTA) % VOLTA
        a, f_ = int(i), i - int(i)
        s = cv2.addWeighted(qd[a % VOLTA], 1 - f_, qd[(a + 1) % VOLTA], f_, 0)
        y += 46 * (1 - m_) - 4 * np.sin(u * 1.6 - k * .7)
        x0, y0 = int(x) - LADO, int(y) - LADO
        ax, bx = max(0, x0), min(W, x0 + 2 * LADO)
        b[y0:y0 + 2 * LADO, ax:bx] = cv2.add(b[y0:y0 + 2 * LADO, ax:bx], cv2.convertScaleAbs(halo[:, ax - x0:bx - x0], alpha=(.42 + .12 * np.sin(u * 1.6 - k)) * c1(u * 2)))
        cola(b, s, x, y, max(.02, m_), op=c1(u * 6))

    def cena_site(t, q):
        u = t - t2
        b = fumaca(max(0, u), round(t * FPS))
        cola(b, tela(q, max(0, u)), W / 2, ty, 1 + .05 * (1 - entra(u / .9)))
        for n_, at in [("perfil", .12), ("projeto", .24)] + [(f"chip{k}", .34 + .06 * k) for k in range(len(chips))]:
            if n_.startswith("chip") and int(n_[4:]) in l3:
                gira_logo(b, int(n_[4:]), u - .45 - .13 * int(n_[4:]))
                continue
            e = entra((u - at) / .6)
            cola(b, z[n_], pos[n_][0], pos[n_][1] + 36 * (1 - e), op=c1((u - at) * 5))
        if u < ABRE:  # clarão que assenta: começa claro e desfocado, termina nítido
            k = 1 - passa(u / ABRE)
            if k > .02:
                m_ = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                m_ = cv2.resize(cv2.GaussianBlur(m_, (0, 0), 7), (W, H))
                b = cv2.addWeighted(b, 1 - .75 * k, m_, 1.15 * k, 0)
            b = tinge(b, escuro, 1 - c1(u / .22))
        if u < 1.5:
            b = particulas(b, u)
        return b

    def cena_msg(b, t):
        if not msg:
            return
        a, f_ = msg.get("de", .5), msg.get("ate", dp - 1)
        a, f_ = (novo(a) if novo(a) is not None else a), (novo(f_) if novo(f_) is not None else min(f_, dp))
        if not a <= t <= f_ + .3:
            return
        e, e_ = entra((t - a) / .45), entra((t - a - 1 / FPS) / .45)
        k = 1 - c1((t - f_) / .25)
        i = z["msg"]
        if "msgc" in z:  # as barras pintam no ritmo do áudio
            i = i.copy()
            c = int(i.shape[1] - 34 - 28 - 704 - 34 + 704 * c1((t - a - .5) / max(.3, f_ - a - .6)))
            i[:, :c] = z["msgc"][:, :c]
        yy = msg.get("y", .16) * H
        if msg["tipo"] == "notificacao":  # cai do alto e assenta com um leve quique
            u = max(0, t - a)
            e = 1 - np.exp(-9 * u) * np.cos(11 * u)
            cola(b, i, W / 2, yy - 420 * (1 - e) - 60 * (1 - k), op=k * c1(u * 12), vy=0)
            return
        cola(b, i, W / 2, yy - 260 * (1 - e) - 30 * (1 - k), .97 + .03 * e, op=k * c1((t - a) * 9), vy=260 * (e - e_))

    amostras = sorted({.1, t1 - .1, t2 + .06, t2 + .2, t2 + .45, t2 + 1.3, t2 + ds * .35, t2 + ds * .7, t3 + .6, total - 2} | ({min(dp - .4, (msg.get("de", .5) + 1.2)), min(dp - .4, msg.get("ate", dp) - .3)} if msg else set()))
    fotos, capa, qp, qs = [], None, None, next(ls)
    for i in range(round(total * FPS)):
        t = i / FPS
        if t < t2:
            qp = next(lp)
            b = qp.copy()
            cena_msg(b, t)
            for j, l in enumerate(legs):
                if l["a"] <= t < l["f"]:
                    cola(b, z[f"leg{j}"], W / 2, 1330)
            k = c1((t - t1 + 1 / FPS) / ESC)
            if vir and k > 0:  # objeto chegando na lente: a imagem avança para ele, perde o foco e só então apaga
                zm, (ox, oy) = 1 + (vir.get("zoom", 1.7) - 1) * k ** 2, vir.get("centro", [.5, .5])
                b = cv2.warpAffine(b, np.float32([[zm, 0, ox * W * (1 - zm)], [0, zm, oy * H * (1 - zm)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
                m_ = cv2.GaussianBlur(cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .3 + 9 * k)
                b = cv2.addWeighted(b, 1 - c1(k * 2), cv2.resize(m_, (W, H)), c1(k * 2), 0)
                k = c1((k - .35) / .65)
            b = tinge(b, escuro, k)
        elif t < t3 + APAGA:
            if t > t2 and t < t3:
                qs = next(ls)
            b = tinge(cena_site(t, qs), escuro, passa((t - t3) / APAGA))
        else:
            b = np.empty((H, W, 3), np.uint8)
            b[:] = escuro.astype(np.uint8)
            u = t - t3 - APAGA
            e = entra(u / .7)
            cola(b, z["fim"], W / 2, 900 + 24 * (1 - e), .96 + .04 * e, op=c1(u / .5) * (1 - c1((u - FIM + .55) / .45)))
        enc.stdin.write(b.tobytes())
        if capa is None and t >= t2 + 1.6:
            capa = b.copy()
        while amostras and t >= amostras[0]:
            amostras.pop(0)
            fotos.append(cv2.resize(b, (270, 480), interpolation=cv2.INTER_AREA))
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("O vídeo não foi gravado.")
    cv2.imwrite(str(pasta / "capa.jpg"), capa, [cv2.IMWRITE_JPEG_QUALITY, 94])
    while len(fotos) % 6:
        fotos.append(np.zeros_like(fotos[0]))
    cv2.imwrite(str(pasta / "conferir.jpg"), np.vstack([np.hstack(fotos[j:j + 6]) for j in range(0, len(fotos), 6)]))

    # 5. som: a fala da pessoa, os efeitos e a música
    N = round(total * 48000)
    voz = np.zeros(N, np.float32)
    if P["som"] and ep.get("som", True):
        g = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v}[a{k}];" for k, (a, b, v) in enumerate(tp))
        x_ = np.frombuffer(ff("-i", P["arquivo"], "-filter_complex", g + "".join(f"[a{k}]" for k in range(len(tp))) + f"concat=n={len(tp)}:v=0:a=1,highpass=f=70,loudnorm=I=-15:TP=-2:LRA=11,aresample=48000,aformat=channel_layouts=mono[a]", "-map", "[a]", "-f", "f32le", "-"), np.float32) * float(ep.get("volume", 1))
        k = min(9600, len(x_))
        x_[-k:] *= np.linspace(1, 0, k)
        voz[: min(N, len(x_))] = x_[:N]
    ev = [(t2 + .12, "circulo", 0), (t2 + .3, "brilho", 0)] + [(t2 + tempo_site(q["de"]) + .25, "desliza", 0) for q in momentos]
    if msg:
        ev.append(((novo(msg.get("de", .5)) or msg.get("de", .5)), "aviso", 0))
        if msg.get("audio"):  # o áudio da mensagem, quando Davi manda separado
            mp = pathlib.Path(msg["audio"])
            x_ = np.frombuffer(ff("-i", mp if mp.is_absolute() else pasta / mp, "-af", "loudnorm=I=-15:TP=-2,aresample=48000", "-ac", 1, "-f", "f32le", "-"), np.float32)
            k = int(((novo(msg.get("de", .5)) or 0) + .5) * 48000)
            x_ = x_[: max(0, min(N, int(t2 * 48000)) - k)]
            voz[k:k + len(x_)] = voz[k:k + len(x_)] * .25 + x_
    for q in ed.get("sons", []):
        if q["som"] not in FORCA:
            erro(f'som "{q["som"]}" não existe. Use: {", ".join(FORCA)}.')
        ev.append((q["em"], q["som"], 0))
    est = np.stack([voz, voz], 1)
    if ed.get("efeitos", True):
        est = est + mistura(sorted(ev), voz, ed["projeto"]) * float(ed.get("volume_efeitos", 1))
    if ed.get("musica"):
        mp = pathlib.Path(ed["musica"])
        mp = mp if mp.is_absolute() else pasta / mp
        x_ = np.frombuffer(ff("-stream_loop", -1, "-i", mp, "-t", total, "-af", "loudnorm=I=-16:TP=-2", "-ac", 2, "-ar", 48000, "-f", "f32le", "-"), np.float32).reshape(-1, 2)[:N]
        # música baixa enquanto a pessoa aparece, cresce quando o site entra
        tt = np.arange(len(x_)) / 48000
        v = np.interp(tt, [0, t1, t2 + .5, t3, total], [.08, .1, .62, .62, 0])[:, None]
        est[: len(x_)] += x_ * v
    pcm = np.clip(est, -.97, .97).astype("<f4").tobytes()
    ff("-f", "f32le", "-ar", 48000, "-ac", 2, "-i", "-", "-i", tmp / "mudo.mp4", "-map", "1:v", "-map", "0:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", total, saida, entrada=pcm)
    if ed.get("legenda"):
        (pasta / "legenda.txt").write_text(ed["legenda"].strip() + "\n", encoding="utf-8")
    print(f"{saida}: {total:.1f} s (pessoa {t2:.1f}, site {ds:.1f} em {vel:.2f}x, assinatura {FIM}), {len(legs)} legendas. Olhe {pasta / 'conferir.jpg'}.")


if __name__ == "__main__":
    main()
