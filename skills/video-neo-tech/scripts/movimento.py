"""Passagens entre cenas e som de cada movimento. Usado por cenas.py e editar.py. Tudo feito aqui, sem arquivo de terceiros."""
import random

from comum import precisa

np = precisa("numpy")
TAXA = 48000
PASSAGENS = ("empurra", "sobe", "circulo", "cortina", "mergulho", "encolhe", "corte")
ANTES, DEPOIS = .1, .32  # a passagem começa um pouco antes da palavra e termina depois dela


def escolhe(cenas, semente):
    """Dá uma passagem a cada cena, sem repetir a das duas anteriores. "transicao" na cena manda."""
    r, ult = random.Random(f"passagem{semente}"), []
    for k, c in enumerate(cenas):
        p = c.get("transicao")
        if p and p not in PASSAGENS:
            raise SystemExit(f'Transição desconhecida: {p}. Existem: {", ".join(PASSAGENS)}.')
        if not p:
            m = c.get("modelo", "destaque")
            pref = ["circulo", "cortina"] if m == "chamada" else ["mergulho", "circulo"] if m == "vitrine" else ["cortina", "empurra", "encolhe"] if m != "acao" else ["empurra", "corte", "circulo", "sobe", "mergulho", "encolhe", "corte", "cortina"]
            curta = min(c["f"] - c["o"], cenas[k - 1]["f"] - cenas[k - 1]["o"] if k else 9) < 1.3
            livres = [x for x in pref if x not in ult[-2:]] or [x for x in PASSAGENS if x not in ult[-2:]]
            p = "corte" if curta else r.choice(livres)
        c["_passa"], c["_lado"] = p, r.choice((-1, 1))
        ult.append(p)


# ---------- sons ----------
def _t(d):
    return np.arange(int(TAXA * d)) / TAXA


def _faixa(x, f0, f1, q=1.1):
    """Ruído por um filtro que varre de f0 a f1 em blocos: é o que dá a sensação de ar passando."""
    n, b = len(x), 1024
    s, jan, h = np.zeros(n + b), np.hanning(b), b // 2
    fr = np.fft.rfftfreq(b, 1 / TAXA) + 1
    for i in range(0, n - b, h):
        f = f0 * (f1 / f0) ** (i / max(1, n - b))
        s[i:i + b] += np.fft.irfft(np.fft.rfft(x[i:i + b] * jan) * np.exp(-(np.log2(fr / f) / q) ** 2), b)
    return s[:n]


def _nota(f, d, cai, harm=(1, .3, .1)):
    t = _t(d)
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(harm)) * np.exp(-t * cai) * np.minimum(1, t / .002)


def _soma(*partes):
    s = np.zeros(max(int(o * TAXA) + len(x) for o, x in partes))
    for o, x in partes:
        i = int(o * TAXA)
        s[i:i + len(x)] += x
    return s


def som(tipo, r):
    """Devolve (onda com pico 1, segundo do ponto forte). O ponto forte cai exatamente no movimento."""
    v = 2 ** (r.uniform(-1.5, 1.5) / 12)  # nunca duas vezes o mesmo som
    g = np.random.default_rng(r.randrange(1 << 30))

    def ar(d, f0, f1, pico):
        t = _t(d)
        e = np.where(t < pico, (t / pico) ** 2.2, np.exp(-(t - pico) * 5 / (d - pico)))
        return _faixa(g.standard_normal(len(t)), f0 * v, f1 * v) * e

    def baque(f, d=.3):
        t = _t(d)
        return np.sin(2 * np.pi * f * v * (t + .035 * (1 - np.exp(-t * 34)))) * np.exp(-t * 15)

    n1 = lambda x: x / (np.abs(x).max() + 1e-9)
    if tipo == "empurra":
        x, p = ar(.42, 500, 2600, .17), .17
    elif tipo in ("circulo", "sobe", "cortina"):
        x, p = ar(.5, 260, 3000 if tipo == "circulo" else 1900, .24), .24
    elif tipo == "mergulho":
        x, p = _soma((0, n1(ar(.45, 240, 1500, .22))), (.2, .8 * n1(baque(52)))), .22
    elif tipo == "encolhe":
        x, p = _soma((0, .7 * n1(ar(.36, 2600, 420, .1))), (.26, .8 * n1(_nota(420 * v, .09, 48)))), .12
    elif tipo in ("cai", "corte"):
        x, p = _soma((0, n1(baque(62 if tipo == "cai" else 78, .3))), (0, .3 * n1(ar(.05, 1800, 900, .003)))), .004
    elif tipo in ("pop", "balao"):
        t = _t(.11)
        f = (360 if tipo == "pop" else 540) * v
        x, p = np.sin(2 * np.pi * (f * t + f * 3.2 * t * t)) * np.exp(-t * 34) * np.minimum(1, t / .002), .006
    elif tipo == "toque":
        x, p = _soma((0, _nota(1150 * v, .07, 75)), (0, .35 * n1(ar(.02, 5000, 3500, .002)))), .002
    elif tipo == "marca":
        x, p = _soma((0, .7 * _nota(880 * v, .09, 40)), (.06, _nota(1320 * v, .16, 26))), .06
    elif tipo == "clique":
        x, p = _soma((0, n1(ar(.018, 3200, 2200, .001))), (.075, .55 * n1(ar(.016, 4200, 3000, .001)))), .001
    elif tipo == "desliza":
        x, p = ar(.24, 1500, 3800, .08), .08
    elif tipo == "teclado":
        o, l = 0, []
        for _ in range(7):
            l.append((o, r.uniform(.45, 1) * n1(ar(.022, r.uniform(1700, 3200), 1400, .001))))
            o += r.uniform(.055, .12)
        x, p = _soma(*l), 0
    elif tipo == "aviso":
        x, p = _soma((0, .8 * _nota(784 * v, .22, 17)), (.09, _nota(1175 * v, .32, 13))), 0
    elif tipo == "erro":
        x, p = _soma((0, _nota(196 * v, .13, 13, (1, .6, .4, .25))), (.14, _nota(165 * v, .2, 12, (1, .6, .4, .25)))), 0
    elif tipo == "brilho":
        x, p = _soma(*((.055 * k, (.6 + .1 * k) * _nota(1047 * v * 2 ** (s / 12), .4, 9, (1, .15))) for k, s in enumerate((0, 4, 7, 12)))), .16
    elif tipo == "moeda":
        x, p = _soma((0, .7 * _nota(1568 * v, .1, 28)), (.07, _nota(2093 * v, .36, 11))), .07
    else:
        raise SystemExit(f'Som desconhecido: {tipo}. Existem: {", ".join(FORCA)}.')
    x = n1(x)
    k = min(len(x), 480)
    x[-k:] *= np.linspace(1, 0, k)
    return x, p


# altura de cada som quando não há fala; por cima da voz, cai pela metade
FORCA = dict(empurra=.26, circulo=.24, sobe=.24, cortina=.24, mergulho=.34, encolhe=.24, corte=.26, cai=.34, pop=.2, balao=.2, toque=.15, marca=.16, clique=.24, desliza=.12, teclado=.1, aviso=.15, erro=.15, brilho=.13, moeda=.13)
ITEM = dict(lista="toque", colunas="pop", painel="marca", tabela="toque", fluxo="marca", conversa="balao", frase="cai")
TELA = dict(planilha="teclado", codigo="teclado", formulario="teclado", login="teclado", busca="teclado", ia="teclado", email="aviso", whatsapp="aviso", erro="erro", seguranca="marca", backup="marca", pagamento="moeda", caixa="moeda", loja="pop", anuncio="pop")
GESTO = dict(comemorando="brilho", ideia="brilho", aprovado="marca", joinha="pop", proibido="erro", dinheiro="moeda", ligacao="aviso", digitando="teclado", surpreso="pop", acordo="marca", tocaaqui="corte")


def eventos(seqs, outros=()):
    """Lista (segundo, som, lado de -1 a 1) lendo o que se mexe em cada cena."""
    ev = [(t, s, 0) for t, s in outros]
    for q in seqs:
        for k, c in enumerate(q):
            a, m = c["o"], c.get("modelo", "destaque")
            if k:
                ev.append((a + (.02 if c["_passa"] == "corte" else (DEPOIS - ANTES) / 2), c["_passa"], c["_lado"]))
            elif a > .1:
                ev.append((a + .06, "sobe", 0))
            if m == "destaque" and c.get("objeto"):
                ev.append((a + .42, "cai", 0))
            if m == "chamada":
                ev += [(a + .22, "cai", 0), (a + .55, "pop", 0), (a + 1.42, "clique", .2)] + ([(a + .42, "desliza", -.4)] if c.get("bloco") else [])
            if m == "acao":
                g = TELA.get(c.get("tela")) or GESTO.get(str(c.get("quem", "")).partition(":")[2])
                if g and c["f"] - a > 1.2:
                    ev.append((a + .55, g, 0))
            n = max(1, len(c.get("itens") or []) - 1)
            for j, i in enumerate(c.get("itens") or []):
                ev.append((i["t"] + (.02 if m != "conversa" else .05), ITEM.get(m, "toque"), (j / n - .5) * .8 if m in ("colunas", "tabela") else -.25))
    return sorted(ev)


def mistura(ev, voz, semente):
    """Faixa estéreo dos efeitos, com volume que respeita a fala. Devolve amostras x 2."""
    s = np.zeros((len(voz), 2), np.float32)
    r = random.Random(f"som{semente}")
    fala = np.sqrt(np.convolve(np.asarray(voz[::48], np.float64) ** 2, np.ones(240) / 240, "same"))  # 1 ms por ponto
    ult = {}
    for t, tipo, lado in ev:
        if t - ult.get(tipo, -9) < .1:
            continue  # dois iguais colados viram estalo
        ult[tipo] = t
        x, p = som(tipo, r)
        i = int((t - p) * TAXA)
        if i < 0:
            x, i = x[-i:], 0
        x = x[: len(voz) - i]
        if not len(x):
            continue
        z = fala[max(0, int(t * 1000) - 60): int(t * 1000) + 60]
        g = FORCA[tipo] * (.5 if len(z) and z.mean() > .03 else 1)
        pan = np.linspace(-lado, lado, len(x)) * .7 if tipo == "empurra" else np.full(len(x), lado * .6)
        s[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414
        s[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
    return np.clip(s, -.6, .6)
