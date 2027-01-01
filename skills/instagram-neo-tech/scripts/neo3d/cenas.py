"""Objetos e cenas do Neo. Para criar uma cena nova, acrescente uma função e uma linha em CENAS."""
from neo3d import *

B, A, AC, M_, ME_, PT = (lambda: mat(BR, .3)), (lambda: mat(AZ, .28, verniz=.8)), (lambda: mat(AZC, .35)), (lambda: mat(MAR, .3, verniz=.8)), (lambda: mat(ME, .35)), (lambda: mat('#1b2450', .35))
OURO, METAL = (lambda: mat('#ffc23d', .24, .22)), (lambda: mat('#dfe6f7', .22, .85)); LUZ = lambda: mat(ME, .4, brilho=1.1, verniz=0)
X90 = (pi / 2, 0, 0)


# ---------------------------------------------------------------- objetos (centro na origem, frente em -Y)
def moeda(r=.5, loc=(0, 0, 0), rot=(0, 0, 0)):
    with grupo(loc, rot): cil(r, r * .3, OURO(), rot=X90, bis=r * .07); rosca(r * .8, r * .06, mat('#ffdf8a', .25, .2), (0, -r * .15, 0), X90); texto('$', r * 1.15, mat('#fff1c4', .3, .3), (0, -r * .16, 0), esp=r * .05)


def cedula(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): caixa(1.5, .05, .74, .06, ME_()); caixa(1.3, .06, .56, .05, mat('#7df0cc', .4)); cil(.2, .09, B(), rot=X90, bis=.02); texto('$', .34, mat('#0a7a55', .4), (0, -.05, 0), esp=.01)


def documento(loc=(0, 0, 0), rot=(0, 0, 0), e=1, ok=False, cor=None):
    with grupo(loc, rot, e):
        poe(placa(folha(1.1, 1.45, .12, .12, 8), .07, .02, 3), B()); caixa(.42, .1, .1, .04, cor or A(), (-.24, -.02, .5))
        for k, w in enumerate((.8, .8, .62)): caixa(w, .1, .065, .03, mat('#a9b8dc', .4), (-.4 + w / 2, -.02, .24 - k * .2))
        if ok: cil(.24, .12, ME_(), (.32, -.05, -.5), X90, bis=.03); linha([(.21, -.13, -.5), (.29, -.13, -.59), (.44, -.13, -.4)], .032, B())


def balao(t='', cor=None, loc=(0, 0, 0), rot=(0, 0, 0), e=1, lado=-1, linhas=0, ct='#ffffff', w=1.7, h=1.0):
    with grupo(loc, rot, e):
        m = cor or A(); poe(placa(folha(w, h, .3, .3, 10), .3, .09, 5), m); poe(placa([(lado * .3, -h / 2 + .1), (lado * .62, -h / 2 - .32), (lado * .68, -h / 2 + .16)], .24, .05, 3), m)
        if t: texto(t, .55, mat(ct, .4), (0, -.17, 0), esp=.03)
        elif linhas:
            for k in range(linhas): caixa(w * (.66 if k % 2 == 0 else .46), .06, .11, .05, mat(ct, .4), (-w * (.0 if k % 2 == 0 else .1), -.17, (linhas - 1) * .12 - k * .24))
        else:
            for x in (-.38, 0, .38): bola(.12, mat(ct, .35), (x, -.16, 0))


def engrenagem(r=.6, cor=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    ps = []; n = 9
    for k in range(n):
        for a, q in ((-.3, .78), (-.19, 1), (.19, 1), (.3, .78)): t = (k + a) * 2 * pi / n; ps.append((r * q * cos(t), r * q * sin(t)))
    with grupo(loc, rot): m = cor or METAL(); poe(placa(ps, r * .42, r * .07, 4), m, liso=False); rosca(r * .42, r * .12, m, (0, -r * .16, 0), X90); cil(r * .36, r * .46, M_(), rot=X90, bis=.02)


def raio(loc=(0, 0, 0), rot=(0, 0, 0), e=1): liso(poe(placa([(x * e, z * e) for x, z in ((.18, 1.0), (-.52, -.12), (-.06, -.12), (-.2, -1.0), (.52, .22), (.06, .22))], .34 * e, .08 * e, 4), OURO(), loc, rot))


def estrela(loc=(0, 0, 0), rot=(0, 0, 0), e=1, cor=None): liso(poe(placa([(e * (1 if k % 2 == 0 else .5) * sin(k * pi / 5), e * (1 if k % 2 == 0 else .5) * cos(k * pi / 5)) for k in range(10)], .4 * e, .13 * e, 5), cor or OURO(), loc, rot))


def chip(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e):
        liso(poe(placa(folha(1.5, 1.5, .48, .16, 12), .34, .1, 5), B())); liso(poe(placa(folha(1.16, 1.16, .36, .1, 12), .1, .03, 4), A(), (0, -.18, 0))); letra_n(.72, B(), (0, -.25, 0), .1)
        for k in (-.4, 0, .4): caixa(.16, .14, .32, .05, METAL(), (k, 0, .86)); caixa(.16, .14, .32, .05, METAL(), (k, 0, -.86)); caixa(.32, .14, .16, .05, METAL(), (.86, 0, k)); caixa(.32, .14, .16, .05, METAL(), (-.86, 0, k))


def celular(loc=(0, 0, 0), rot=(0, 0, 0), e=1, tela='conversa'):
    with grupo(loc, rot, e):
        liso(poe(placa(folha(1.5, 2.9, .28, .28, 10), .2, .06, 4), PT())); poe(placa(folha(1.34, 2.74, .22, .22, 10), .06, .01, 2), mat('#eef3ff', .3), (0, -.09, 0)); caixa(.4, .05, .09, .04, PT(), (0, -.12, 1.22))
        if tela == 'conversa':
            for z, x, w, m in ((.82, -.18, .78, mat('#cdd9f7', .4)), (.36, .16, .86, A()), (-.1, -.24, .66, mat('#cdd9f7', .4)), (-.56, .1, .98, A())): poe(placa(folha(w, .32, .12, .12, 8), .08, .03, 3), m, (x, -.15, z))
            caixa(1.1, .07, .22, .1, ME_(), (0, -.14, -1.1))
        else:
            for k, h in enumerate((.4, .62, .55, .9, 1.25)): caixa(.16, .08, h, .04, A() if k < 4 else ME_(), (-.46 + k * .23, -.14, -.95 + h / 2))
            caixa(.7, .06, .13, .05, M_(), (-.2, -.13, .85)); caixa(.44, .06, .09, .04, mat('#a9b8dc', .4), (-.33, -.13, .6))


def notebook(loc=(0, 0, 0), rot=(0, 0, 0), e=1, tela='codigo'):
    """Tela virada para -Y; dobradiça em y .55."""
    with grupo(loc, rot, e):
        c = mat('#c9d3ea', .3, .5); caixa(2.3, 1.5, .1, .05, c, (0, -.2, 0)); caixa(1.95, .72, .03, .01, PT(), (0, -.02, .05)); caixa(.7, .4, .02, .01, mat('#aebbd8', .4), (0, -.67, .055))
        with grupo((0, .55, .05), (-.24, 0, 0)):
            caixa(2.3, .08, 1.5, .04, c, (0, 0, .75)); caixa(2.12, .03, 1.33, .01, mat('#070c44', .15, brilho=.15), (0, -.04, .76))
            if tela == 'codigo':
                for k, (x, w, h) in enumerate(((0, .5, ME), (.2, .9, AZC), (.2, .6, '#ffffff'), (.4, .7, OU), (.2, .4, AZC), (0, .35, ME))): caixa(w, .03, .08, .03, mat(h, .4, brilho=.8, verniz=0), (-.85 + x + w / 2, -.06, 1.24 - k * .18))
            else:
                for k, h in enumerate((.3, .45, .4, .65, .85)): caixa(.2, .03, h, .03, mat(ME if k == 4 else AZC, .4, brilho=.8, verniz=0), (-.6 + k * .3, -.06, .25 + h / 2))


def grafico(loc=(0, 0, 0), rot=(0, 0, 0), e=1, sobe=True):
    with grupo(loc, rot, e):
        hs = (.5, .85, 1.2, 1.7) if sobe else (1.7, 1.25, .85, .45)
        for k, h in enumerate(hs): caixa(.42, .42, h, .1, (ME_() if k == 3 else A()) if sobe else mat(VE, .3), (-.84 + k * .56, 0, h / 2))
        ps = [(-1.0, -.32, hs[0] + .3), (-.3, -.32, hs[1] + .34), (.2, -.32, hs[2] + .3), (.95, -.32, hs[3] + .42)]; linha(ps, .06, B()); a, b = V(ps[2]), V(ps[3]); d = (b - a).normalized(); cil(.18, .34, B(), b + d * .1, d.to_track_quat('Z', 'Y').to_euler(), r2=.005)


def foguete(loc=(0, 0, 0), rot=(0, 0, 0), e=1, fogo=True):
    with grupo(loc, rot, e):
        bola(.62, B(), (0, 0, .35), (1, 1, 2.1)); cil(.4, .3, PT(), (0, 0, -.98), r2=.46); bola(.3, A(), (0, -.5, .55), (1, .45, 1)); bola(.22, mat('#bfe0ff', .08), (0, -.6, .55), (1, .4, 1)); cil(.6, .12, A(), (0, 0, 1.0), r2=.53) if False else None
        cil(.36, .62, A(), (0, 0, 1.45), r2=.03, bis=.02)
        for a in (0, 2 * pi / 3, 4 * pi / 3):
            with grupo((0, 0, 0), (0, 0, a - pi / 2)): poe(placa([(.45, .1), (1.05, -.65), (1.02, -1.15), (.42, -.75)], .16, .06, 4), A())
        if fogo: bola(.34, mat('#ffb72b', .5, brilho=1.2, verniz=0), (0, 0, -1.5), (1, 1, 1.9)); bola(.2, mat('#fff3c4', .5, brilho=1.4, verniz=0), (0, -.16, -1.4), (1, 1, 1.7))


def lampada(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e):
        bola(.72, mat('#ffd34d', .12, brilho=.55), (0, 0, .4)); cil(.34, .5, mat('#ffd34d', .12, brilho=.45), (0, 0, -.3), r2=.55, bis=0)
        for z in (-.6, -.74, -.88): rosca(.3, .07, METAL(), (0, 0, z))
        cil(.28, .4, METAL(), (0, 0, -.74)); bola(.18, PT(), (0, 0, -1.0), (1, 1, .6))


def alvo(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e):
        for r, m, y in ((1.05, A(), 0), (.78, B(), -.05), (.52, A(), -.1), (.26, B(), -.15)): cil(r, .24, m, (0, y, 0), X90, bis=.05)
        cil(.05, 1.3, PT(), (.36, -.72, .3), (1.05, 0, .62)); [caixa(.3, .02, .34, .01, mat(VE, .4), (.66, -1.2, .56), (1.05, k, .62)) for k in (0, pi / 2)]


def relogio(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e):
        cil(.86, .46, A(), rot=X90, bis=.12); cil(.68, .1, B(), (0, -.22, 0), X90, bis=.02)
        for s in (-1, 1): bola(.32, OURO(), (s * .56, 0, .82), (1, .8, .72), (0, s * .6, 0)); cil(.08, .36, PT(), (s * .52, 0, -.88), (0, -s * .5, 0))
        linha([(0, -.3, 0), (0, -.3, .42)], .05, M_()); linha([(0, -.31, 0), (.3, -.31, -.16)], .05, M_()); bola(.09, mat(VE, .3), (0, -.31, 0))


def megafone(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    """Boca para +X."""
    with grupo(loc, rot, e): cil(.26, 1.15, B(), (.2, 0, 0), (0, pi / 2, 0), r2=.78); rosca(.78, .09, A(), (.78, 0, 0), (0, pi / 2, 0)); cil(.3, .52, A(), (-.58, 0, 0), (0, pi / 2, 0), bis=.12); caixa(.2, .2, .55, .09, PT(), (-.42, 0, -.45)); cil(.7, .02, mat('#0a1a80', .5), (.72, 0, 0), (0, pi / 2, 0), bis=0)


def lupa(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): rosca(.72, .11, A(), (0, 0, .5), X90); cil(.68, .05, mat('#cfe8ff', .05, verniz=1, alfa=.22), (0, 0, .5), X90, bis=.01); cil(.12, 1.1, PT(), (0, 0, -.85), bis=.06); cil(.14, .2, METAL(), (0, 0, -.32))


def xicara(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): cil(.42, .84, B(), r2=.48, bis=.09); cil(.4, .02, mat('#5a2f16', .2), (0, 0, .425), bis=0); rosca(.24, .075, B(), (.55, 0, .02), X90); letra_n(.34, A(), (0, -.455, 0), .05)


def lua(loc=(0, 0, 0), rot=(0, 0, 0), R=2.4):
    f = [(R * cos(a), R * sin(a)) for a in [math.radians(40 + 280 * k / 60) for k in range(61)]]; cx, r = R * .35, R * .766; a0 = math.atan2(f[-1][1], f[-1][0] - cx); a1 = math.atan2(f[0][1], f[0][0] - cx); a0 += 2 * pi if a0 < 0 else 0
    g = [(cx + r * cos(t), r * sin(t)) for t in [a0 + (a1 - a0) * k / 50 for k in range(1, 50)]]; liso(poe(placa(f + g, .95, .3, 7), mat('#ffd76a', .45, brilho=.12), loc, rot))


def trofeu(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): o = OURO(); cil(.26, .9, o, (0, 0, .45), r2=.66, bis=.06); rosca(.64, .07, o, (0, 0, .9)); cil(.1, .5, o, (0, 0, -.2)); cil(.42, .16, o, (0, 0, -.48)); caixa(.95, .95, .36, .08, M_(), (0, 0, -.74)); [rosca(.27, .07, o, (s * .62, 0, .52), X90) for s in (-1, 1)]; estrela((0, -.6, .5), (-.32, 0, 0), .24, B())


def cofre(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): caixa(1.9, 1.5, 1.8, .2, A()); caixa(1.5, .12, 1.4, .1, AC(), (0, -.76, 0)); rosca(.36, .07, METAL(), (.1, -.9, 0), X90); cil(.12, .3, METAL(), (.1, -.88, 0), X90); [linha([(.1, -.92, 0), (.1 + .5 * cos(a), -.92, .5 * sin(a))], .045, METAL()) for a in (pi / 2, pi / 2 + 2.09, pi / 2 + 4.19)]; [caixa(.36, .4, .22, .08, PT(), (s * .62, -.3, -.98)) for s in (-1, 1)]


def servidor(loc=(0, 0, 0), rot=(0, 0, 0), e=1, n=3):
    with grupo(loc, rot, e):
        for k in range(n):
            z = (k - (n - 1) / 2) * .72; caixa(1.9, 1.3, .62, .12, PT(), (0, 0, z)); caixa(1.7, .06, .44, .05, mat('#2b3878', .35), (0, -.64, z)); [bola(.055, LUZ() if q < 2 else mat(AZC, .4, brilho=1), (-.65 + q * .17, -.68, z + .06), (1, .5, 1)) for q in range(3)]; [caixa(.07, .05, .28, .02, PT(), (.1 + q * .15, -.68, z)) for q in range(5)]


def camera(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): caixa(.8, 1.35, .72, .2, B()); cil(.3, .26, PT(), (0, -.68, 0), X90, bis=.05); bola(.2, mat('#0a1a80', .05), (0, -.78, 0), (1, .5, 1)); bola(.05, mat(VE, .4, brilho=1.2), (.26, -.7, .22)); cil(.1, .7, METAL(), (0, .35, .5)); cil(.32, .12, METAL(), (0, .35, .86))


def ima(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    """Pontas para +Z."""
    with grupo(loc, rot, e): tubo([(-.55, 0, .35), (-.52, 0, -.2), (0, 0, -.68), (.52, 0, -.2), (.55, 0, .35)], .26, mat(VE, .28)); [cil(.29, .42, B(), (s * .55, 0, .5), bis=.05) for s in (-1, 1)]


def escudo(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    f = lambda q: [(x * q, z * q) for x, z in [(0, 1.15), (.45, .98), (.92, .88), (.92, .1), (.7, -.5), (.35, -.9), (0, -1.15), (-.35, -.9), (-.7, -.5), (-.92, .1), (-.92, .88), (-.45, .98)]]
    with grupo(loc, rot, e): liso(poe(placa(f(1), .34, .1, 5), B())); liso(poe(placa(f(.8), .16, .05, 4), A(), (0, -.16, 0))); linha([(-.32, -.32, 0), (-.08, -.32, -.26), (.38, -.32, .28)], .085, ME_())


def envelope(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): caixa(1.5, .2, 1.0, .1, B()); linha([(-.68, -.12, .42), (0, -.13, -.1), (.68, -.12, .42)], .05, A()); cil(.2, .12, mat(VE, .3), (.68, -.12, .45), X90, bis=.03); texto('1', .26, B(), (.68, -.2, .45), esp=.01)


def ampulheta(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): v = mat('#cfe6ff', .05, vidro=.85, verniz=1); cil(.5, .7, v, (0, 0, .4), r2=.5, bis=.2) if False else None; bola(.46, v, (0, 0, .4), (1, 1, .95)); bola(.46, v, (0, 0, -.4), (1, 1, .95)); bola(.33, OURO(), (0, 0, -.5), (1, 1, .7)); bola(.2, OURO(), (0, 0, .24), (1, 1, .7)); [cil(.6, .16, A(), (0, 0, z), bis=.06) for z in (.92, -.92)]; [cil(.05, 1.7, METAL(), (.5 * cos(a), .5 * sin(a), 0)) for a in (.5, 2.6, 4.7)]


def calendario(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): caixa(1.5, .28, 1.4, .12, B()); caixa(1.5, .32, .36, .1, A(), (0, 0, .56)); [cil(.06, .34, METAL(), (x, 0, .78)) for x in (-.4, .4)]; [caixa(.2, .08, .18, .05, ME_() if (i, j) == (2, 1) else mat('#c4d0ee', .4), (-.48 + i * .32, -.13, .1 - j * .3)) for i in range(4) for j in range(3)]


def coroa(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e):
        cil(.6, .3, OURO(), (0, 0, 0), r2=.64, bis=.04)
        for k in range(6): a = k * pi / 3 + .3; cil(.2, .5, OURO(), (.55 * cos(a), .55 * sin(a), .34), r2=.03, bis=.01); bola(.1, LUZ() if k % 2 else mat(AZC, .2), (.55 * cos(a), .55 * sin(a), .64))


def haltere(loc=(0, 0, 0), rot=(0, 0, 0), e=1):
    with grupo(loc, rot, e): cil(.09, 4.6, METAL(), rot=(0, pi / 2, 0)); [cil(r, .24, m, (s * x, 0, 0), (0, pi / 2, 0), bis=.07) for s in (-1, 1) for x, r, m in ((1.75, .78, A()), (2.02, .62, PT()), (1.55, .3, METAL()))]


def pilha(n=9, loc=(0, 0, 0), e=1, torto=1):
    with grupo(loc, (0, 0, 0), e):
        for k in range(n): caixa(1.5, 1.1, .13, .04, B() if k % 3 else mat('#cdd9f7', .4), (.09 * sin(k * 2.3) * torto, .05 * cos(k * 1.7), .07 + k * .15), (0, 0, .16 * sin(k * 1.9) * torto))


def mesa(w=3.6, z=-.62):
    caixa(w, 1.5, .16, .07, B(), (0, -1.25, z)); [cil(.09, 1.0, METAL(), (x, y, z - .55)) for x in (-w / 2 + .3, w / 2 - .3) for y in (-1.75, -.75)]


def seta(loc=(0, 0, 0), rot=(0, 0, 0), e=1, cor=None): liso(poe(placa([(x * e, z * e) for x, z in ((0, 1), (.75, .15), (.3, .15), (.3, -.95), (-.3, -.95), (-.3, .15), (-.75, .15))], .36 * e, .1 * e, 4), cor or ME_(), loc, rot))


def nuvem(loc=(0, 0, 0), rot=(0, 0, 0), e=1, cor='#ffffff'):
    with grupo(loc, rot, e): m = mat(cor, .7, verniz=0); [bola(r, m, p) for r, p in ((.62, (0, 0, .1)), (.46, (-.66, .05, -.08)), (.5, (.64, .05, -.05)), (.34, (-1.1, .1, -.2)), (.36, (1.1, .1, -.2)), (.45, (.3, -.2, .32)))]


# ---------------------------------------------------------------- cenas do Neo
P = lambda x, y, z, d='solta', g=(0, 0, 0): ((x, y, z), d, g)


def oi(): neo('feliz', (0, 0, .12), me=P(-.95, -.42, -.62, 'punho'), md=P(1.75, -.35, 1.0), boca='sorriso')
def aponta_cima(): neo('cima', (-.12, 0, .1), me=P(-.95, -.42, -.62, 'punho'), md=P(1.62, -.3, 1.75, 'aponta'), boca='sorriso')
def aponta_voce(): neo('pisca', (0, 0, .1), me=P(-.95, -.42, -.62, 'punho'), md=P(1.0, -1.9, .15, 'aponta', (pi / 2 - .15, 0, .1)), boca='sorriso')
def joia(): neo('feliz', (0, .1, .1), me=P(-1.2, -1.0, .2, 'joia', (0, pi / 2, 0)), md=P(1.2, -1.0, .2, 'joia', (0, -pi / 2, 0)), boca='sorriso')
def atende(): neo('feliz', (0, 0, .1), me=P(-1.5, -.8, .1), md=P(1.5, -.75, .3), fone=True, boca='aberta'); balao(loc=(-2.3, -.4, 1.9), rot=(0, 0, .2), e=.8, lado=1, linhas=2); balao(cor=ME_(), loc=(2.35, -.3, 2.3), rot=(0, 0, -.1), e=.72, lado=-1, ct=MAR)
def celular_gigante(): neo('pisca', (0, .05, .2), me=P(-1.15, -.3, -.5), md=P(1.32, -.62, .3, 'segura', (0, .5, .5)), boca='sorriso'); celular((2.15, -.25, .1), (0, .08, -.2), 1.3); balao(cor=ME_(), loc=(3.35, -.7, 1.6), rot=(0, 0, -.2), e=.6, linhas=2, ct=MAR)
def programa(): neo('foco', (.14, 0, 0), me=P(-.62, -1.15, -.42, 'punho', (1.2, 0, 0)), md=P(.62, -1.15, -.42, 'punho', (1.2, 0, 0))); mesa(); notebook((0, -1.3, -.5), (0, 0, pi), .95); xicara((-1.35, -1.35, -.3), e=.5)
def lotus(): neo('feliz', (0, 0, 0), me=P(-1.35, -.8, -.45, 'solta', (.4, -.3, 0)), md=P(1.35, -.8, -.45, 'solta', (.4, .3, 0)), pernas='lotus', boca='sorriso'); [f for f in (documento((-2.3, .5, 1.4), (.1, .2, .4), .62, True), envelope((2.4, .5, 1.7), (.1, -.2, -.3), .62), engrenagem(.45, None, (-1.9, .6, 2.9), (0, 0, .3)), balao(loc=(2.0, .6, 3.1), e=.5), moeda(.36, (2.7, .2, .25), (0, 0, -.5)), calendario((-2.7, .3, .0), (0, -.15, .4), .5))]
def dinheiro(): neo('dinheiro', (-.05, 0, .08), me=P(-1.6, -.5, 1.15), md=P(1.6, -.5, 1.15), boca='aberta'); [cedula((x, y, z), (a, b, c), .68) for x, y, z, a, b, c in ((-2.3, -.2, 2.4, .5, .4, .3), (2.3, .1, 2.7, -.3, -.5, .5), (-1.2, -.9, 3.1, .8, .2, 0), (1.25, -.7, 3.3, .4, -.3, .4), (2.7, -.6, .9, .2, .6, -.4), (-2.8, -.5, .7, .3, -.4, .5), (-2.0, -.8, -.7, .9, .3, .2), (2.1, -.9, -.6, .8, -.4, .1))]; [moeda(.3, p, (0, 0, a)) for p, a in (((0, -.3, 3.7), .4), ((-2.9, 0, 1.7), .7), ((3.1, .1, 1.9), -.5))]
def corta(): neo('foco', (0, .06, .15), me=P(-1.1, -.5, -.5, 'punho'), md=P(1.35, -.85, .4, 'punho', (.5, .5, 0)), boca='sorriso'); [caixa(.12, .06, 1.5, .05, METAL(), (1.35 + s * .2, -1.15, 1.35), (0, s * .24, 0)) for s in (-1, 1)]; [rosca(.24, .07, mat(VE, .3), (1.35 - s * .22, -1.15, .32), X90) for s in (-1, 1)]; documento((2.3, -.9, 2.3), (0, .3, -.1), .85, cor=mat(VE, .3)); texto('R$', .42, mat(VE, .4), (2.38, -1.05, 1.9), (pi / 2, .3, 0))
def foguete_monta(): foguete((0, .3, .2), (0, .62, 0), 1.55); [None for _ in [grupo]]; g = grupo((-.35, -.55, 1.35), (0, .4, 0), .78); g.__enter__(); neo('feliz', (0, -.2, .1), me=P(-1.1, -.9, -.1, 'segura', (.6, 0, 0)), md=P(1.7, -.3, 1.4, 'punho'), pernas='senta', boca='aberta'); g.__exit__(); [nuvem((x, y, z), e=q) for x, y, z, q in ((-2.6, .6, -2.2, .75), (-3.3, .1, -1.6, .5))]
def heroi(): neo('foco', (-.08, 0, .15), (.0, .1, 0), me=P(-.95, -.42, -.62, 'punho'), md=P(1.15, -.35, 2.75, 'punho'), pernas='voa', capa='#ff4d5e', boca='sorriso')
def heroi_pe(): neo('normal', (-.05, 0, .08), me=P(-.95, -.42, -.62, 'punho'), md=P(.95, -.42, -.62, 'punho'), capa='#ff4d5e', boca='sorriso')
def megafone_fala(): neo('feliz', (0, -.05, -.25), me=P(-1.0, -.42, -.62, 'punho'), md=P(1.05, -1.0, .5, 'segura', (.2, 0, -.3)), boca='aberta'); megafone((1.45, -1.25, .95), (0, -.22, -.25), 1.0); [raio((2.95, -1.5, 1.9), (0, .5, 0), .36), raio((3.2, -1.5, 1.1), (0, 1.2, 0), .32)]
def cafe(): neo('feliz', (0, .08, .1), me=P(-1.35, -.2, -.45), md=P(1.15, -.95, .25, 'segura', (0, 0, -.5)), pernas='senta', boca='sorriso'); caixa(1.9, 1.5, .8, .22, AC(), (0, .1, -1.38)); xicara((1.2, -1.35, .5), e=.72); [tubo([(1.1 + x, -1.35, .95), (1.2 + x, -1.35, 1.2), (1.08 + x, -1.35, 1.45)], .035, mat('#dfe9ff', .8)) for x in (0, .2)]
def dorme_lua(): lua((0, .35, 0), (0, -.35, 0), 2.7); g = grupo((.35, -.25, -.55), (0, .18, 0), .72); g.__enter__(); neo('sono', (.12, .22, .1), me=P(-1.1, -.7, -.4), md=P(1.05, -.8, -.35), pernas='senta', boca='sorriso'); cil(.9, 1.3, A(), (.1, .1, 3.25), (0, .5, 0), r2=.05, bis=.02); rosca(.88, .16, B(), (-.18, .1, 2.72), (0, .5, 0)); bola(.22, B(), (.55, .1, 3.95)); g.__exit__(); [texto('z', t, mat(AZC, .4), (x, -.4, z)) for t, x, z in ((.7, 1.9, 1.9), (.95, 2.35, 2.5), (1.25, 2.85, 3.2))]; estrela((-2.6, 0, 2.7), e=.26); estrela((3.1, 0, -.6), e=.2)
def atrasado(): neo('surpreso', (0, -.1, .1), (.18, .0, 0), me=P(-1.5, -.9, .7), md=P(1.35, -1.0, -.1, 'segura', (0, 0, -.5)), pernas='corre', boca='aberta'); relogio((1.6, -1.35, .45), (0, .15, -.2), .72); [documento((x, y, z), (a, b, .3), .5) for x, y, z, a, b in ((-1.9, 1.2, 1.6, .4, .5), (-2.3, 1.6, .4, .2, -.4), (-1.5, 1.6, 2.7, .6, .2))]
def papelada(): pilha(13, (-1.75, -1.3, -.54), .82); pilha(17, (1.7, -1.3, -.54), .82); mesa(5.4); neo('sono', (.25, .12, 0), me=P(-.72, -1.35, -.3, 'solta', (1.3, 0, .3)), md=P(.95, -1.1, .55, 'punho', (.2, -.4, 0)), boca='reta'); documento((0, -1.5, -.5), (-1.45, 0, .15), .7); documento((2.7, -.6, 2.6), (.3, .5, .2), .5); documento((-2.6, -.6, 2.2), (.2, -.4, .3), .5)
def robo_papeis(): neo('feliz', (0, 0, .1), me=P(-1.55, -.7, .85, 'segura'), md=P(1.55, -.7, .85, 'segura'), boca='sorriso'); [documento((2.25 * cos(a), -.5 + .7 * sin(a) * -1 - .3, .7 + 1.9 * sin(a)), (.1, .25 * cos(a), .2), .56, True) for a in (0.05, .75, 1.57, 2.4, 3.1)]
def lupa_olha(): neo('surpreso', (0, .05, .15), me=P(-1.0, -.42, -.62, 'punho'), md=P(1.25, -1.35, .2, 'segura', (.1, 0, -.4)), boca='sorriso'); lupa((1.2, -1.65, 1.05), (0, .12, -.1), .9)
def ideia(): neo('cima', (-.15, 0, .05), me=P(-.95, -.42, -.62, 'punho'), md=P(1.55, -.5, 1.5, 'aponta'), boca='aberta'); lampada((1.35, -.2, 3.15), (0, .16, 0), .8)
def campeao(): neo('feliz', (0, 0, .05), me=P(-1.1, -.4, -.5, 'punho'), md=P(1.3, -.45, 1.55, 'segura', (0, .1, 0)), boca='aberta'); trofeu((1.42, -.75, 2.45), (0, .12, 0), .95); [estrela(p, e=q) for p, q in (((-2.1, 0, 2.5), .24), ((2.75, .1, 1.5), .2), ((-1.9, .2, .5), .16))]
def forte(): neo('foco', (-.05, 0, .05), me=P(-1.55, -.3, 2.55, 'punho'), md=P(1.55, -.3, 2.55, 'punho'), boca='sorriso'); haltere((0, -.45, 2.95), e=1.0)
def ima_clientes(): neo('foco', (0, 0, -.15), (0, .08, 0), me=P(-1.05, -.42, -.62, 'punho'), md=P(1.35, -.9, .3, 'segura', (0, .9, -.2)), boca='sorriso'); ima((1.95, -1.1, .5), (0, pi / 2 - .1, 0), .85); [balao(cor=c, loc=p, e=.52, lado=-1, linhas=2, ct=t) for c, p, t in ((A(), (3.7, -.9, 1.5), '#ffffff'), (ME_(), (4.0, -1.0, .35), MAR), (A(), (3.6, -1.2, -.65), '#ffffff'))]
def guarda(): neo('foco', (0, 0, .1), me=P(-.95, -1.1, -.1, 'segura'), md=P(.95, -.42, -.62, 'punho')); escudo((-.85, -1.45, -.1), (0, -.06, .15), .95); servidor((2.35, .4, -.7), (0, 0, -.35), .95); camera((2.35, .1, 1.6), (.25, 0, .3), .62)
def monitora(): neo('lado', (0, 0, -.12), me=P(-1.0, -.42, -.62, 'punho'), md=P(1.45, -.85, .75, 'aponta')); servidor((2.7, .2, -.78), (0, 0, -.35), 1.05, 3); grafico((2.65, -.2, .75), (0, 0, -.3), .62); camera((-2.2, .2, 1.9), (.25, 0, .3), .6)
def grafico_sobe(): grafico((1.75, .1, -1.78), (0, 0, -.2), 1.55); neo('feliz', (0, 0, -.1), me=P(-.95, -.42, -.62, 'punho'), md=P(1.2, -.95, .95, 'aponta', (.1, .5, 0)), boca='sorriso')
def grafico_cai(): grafico((1.85, .1, -1.78), (0, 0, -.2), 1.5, False); neo('surpreso', (0, .1, -.15), me=P(-1.35, -.85, 1.15), md=P(1.25, -.95, .3), boca='aberta')
def cofre_guarda(): cofre((1.95, -.1, -.8), (0, 0, -.25), 1.0); moeda(.42, (1.75, -.3, .95), (0, 0, -.3)); moeda(.36, (2.4, 0, 1.7), (0, .3, .5)); neo('feliz', (0, 0, -.1), me=P(-.95, -.42, -.62, 'punho'), md=P(1.45, -.55, .55, 'segura', (0, .5, 0)), boca='sorriso')
def pensa(): neo('cima', (-.05, .16, .1), me=P(-.2, -.95, -.32, 'punho', (.3, 1.3, 0)), md=P(.72, -1.05, .32, 'aponta', (0, -.35, 0)), boca='reta'); balao('?', AC(), (1.95, .1, 2.7), e=.85)
def equipe():
    for x, y, o, h, k in ((-3.0, 1.0, 'normal', .3, 1), (3.0, 1.0, 'pisca', -.3, 2), (0, -.3, 'feliz', 0, 0)):
        with grupo((x, y, 0)): neo(o, (0, 0, h * .4), me=P(-.95, -.42, -.62, 'punho'), md=P(.95, -.42, -.62, 'punho') if k else P(.95, -.42, -.62, 'punho'), fone=k == 1, boca='sorriso')
        if k == 2:
            with grupo((x, y, 0)): lupa((1.5, -.6, .0), (0, .3, 0), .55)
def rei(): neo('pisca', (-.03, 0, .1), me=P(-.95, -.42, -.62, 'punho'), md=P(.95, -.42, -.62, 'punho'), capa=AZC, boca='sorriso'); coroa((.05, 0, 3.0), (0, .08, 0), 1.0)
def xadrez(): neo('foco', (.08, 0, 0), me=P(-.6, -1.3, -.38, 'solta', (1.3, 0, .2)), md=P(.95, -1.45, .28, 'segura', (.2, 0, 0)), boca='sorriso'); mesa(3.9); [caixa(.34, .34, .06, .01, A() if (i + j) % 2 else B(), (-1.02 + i * .34, -1.75 + j * .34, -.5)) for i in range(7) for j in range(4)]; g = lambda x, y, m, q=1: (cil(.13 * q, .1, m, (x, y, -.42)), cil(.1 * q, .34 * q, m, (x, y, -.26), r2=.05 * q), bola(.1 * q, m, (x, y, -.05 + .1 * (q - 1)))); [g(x, y, m) for x, y, m in ((-.7, -1.4, B()), (-.36, -1.75, B()), (.3, -1.05, M_()), (-.02, -1.4, M_()), (.66, -1.4, M_()))]; cil(.17, .12, OURO(), (.98, -1.72, .22)); cil(.13, .5, OURO(), (.98, -1.72, .5), r2=.07); bola(.13, OURO(), (.98, -1.72, .8)); coroa((.98, -1.72, .95), e=.2)
def presente(): neo('feliz', (0, 0, .05), me=P(-.85, -1.2, -.35, 'segura', (.5, 0, .2)), md=P(.85, -1.2, -.35, 'segura', (.5, 0, -.2)), boca='sorriso'); caixa(1.5, 1.2, 1.0, .12, A(), (0, -1.6, -.05)); caixa(1.62, 1.3, .28, .09, AC(), (0, -1.6, .5)); caixa(.26, 1.34, 1.32, .04, ME_(), (0, -1.6, .02)); [rosca(.24, .08, ME_(), (s * .24, -1.6, .85), (pi / 2, s * .5, 0)) for s in (-1, 1)]


R3 = dict(olhar=(-.34, -1, .08)); F = dict(olhar=(-.12, -1, .1)); D = dict(olhar=(.3, -1, .1)); T = dict(olhar=(-.25, -1, .22))
CENAS = {'oi': (oi, R3), 'aponta-cima': (aponta_cima, R3), 'aponta-voce': (aponta_voce, F), 'joia': (joia, F), 'atende': (atende, F), 'celular': (celular_gigante, F), 'programa': (programa, dict(olhar=(-.5, -1, .28))), 'lotus': (lotus, F), 'dinheiro': (dinheiro, F), 'corta-custo': (corta, F),
         'foguete': (foguete_monta, F), 'heroi-voa': (heroi, R3), 'heroi': (heroi_pe, R3), 'megafone': (megafone_fala, F), 'cafe': (cafe, R3), 'dorme': (dorme_lua, F), 'atrasado': (atrasado, dict(olhar=(-.75, -1, .1))), 'papelada': (papelada, T), 'papeis-ok': (robo_papeis, F), 'lupa': (lupa_olha, R3), 'ideia': (ideia, R3),
         'campeao': (campeao, R3), 'forte': (forte, F), 'ima': (ima_clientes, F), 'guarda': (guarda, F), 'monitora': (monitora, F), 'grafico-sobe': (grafico_sobe, F), 'grafico-cai': (grafico_cai, F), 'cofre': (cofre_guarda, F), 'pensa': (pensa, R3), 'equipe': (equipe, F), 'rei': (rei, R3), 'xadrez': (xadrez, T), 'presente': (presente, T)}
O = dict(olhar=(-.45, -1, .3)); OBJETOS = {}
for n, f, a in (('moeda', moeda, {}), ('cedula', cedula, {}), ('documento', documento, dict(ok=True)), ('balao', balao, {}), ('balao-menta', balao, dict(cor='M', ct=MAR, linhas=2)), ('engrenagem', engrenagem, {}), ('raio', raio, {}), ('estrela', estrela, {}), ('chip', chip, {}), ('celular', celular, {}), ('celular-grafico', celular, dict(tela='g')), ('notebook', notebook, {}), ('notebook-grafico', notebook, dict(tela='g')), ('grafico', grafico, {}), ('grafico-cai', grafico, dict(sobe=False)), ('foguete', foguete, {}), ('lampada', lampada, {}), ('alvo', alvo, {}), ('relogio', relogio, {}), ('megafone', megafone, {}), ('lupa', lupa, {}), ('xicara', xicara, {}), ('trofeu', trofeu, {}), ('cofre', cofre, {}), ('servidor', servidor, {}), ('camera', camera, {}), ('ima', ima, {}), ('escudo', escudo, {}), ('envelope', envelope, {}), ('ampulheta', ampulheta, {}), ('calendario', calendario, {}), ('coroa', coroa, {}), ('seta', seta, {}), ('nuvem', nuvem, {}), ('pilha', pilha, dict(n=12))):
    OBJETOS[n] = ((lambda f=f, a=a: f(**{k: (ME_() if v == 'M' else v) for k, v in a.items()})), O)
