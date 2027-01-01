"""Neo, o mascote da NEO TECH, em 3D (Blender como biblioteca Python, gratuito).

    python neo3d.py lista                      cenas e objetos que existem
    python neo3d.py cena NOME saida.png [px]   renderiza uma cena pronta de cenas.py
    python neo3d.py objeto NOME saida.png [px] renderiza um objeto solto

Se faltar o Blender: pip install bpy --break-system-packages
"""
import math
import sys
from math import cos, pi, sin

import warnings
warnings.filterwarnings('ignore')
import bpy
import bmesh  # só existe depois do bpy
from mathutils import Euler, Matrix, Vector

AZ, AZC, MAR, ME, BR, CZ, OU, VE, PR = '#0b4dff', '#4f8dff', '#04083a', '#3fe0b0', '#f3f6ff', '#aab8d8', '#ffb72b', '#ff4d5e', '#10131f'
V = Vector


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


_mats = {}


def mat(cor, rug=.32, metal=0, brilho=0, verniz=.5, vidro=0, alfa=1):
    k = (cor, rug, metal, brilho, verniz, vidro, alfa)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = lin(cor)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = verniz; b.inputs['Coat Roughness'].default_value = .12
    if brilho:
        b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = brilho
    if alfa < 1: b.inputs['Alpha'].default_value = alfa
    if vidro:
        b.inputs['Transmission Weight'].default_value = vidro
    _mats[k] = m
    return m


# ---------------------------------------------------------------- formas
pai = [None]


def poe(ob, m, loc=(0, 0, 0), rot=(0, 0, 0), liso=True):
    ob.location = loc; ob.rotation_euler = rot
    if m: ob.data.materials.clear(); ob.data.materials.append(m)
    if liso and ob.type == 'MESH':
        for p in ob.data.polygons: p.use_smooth = True
    if ob.name not in bpy.context.collection.objects: bpy.context.collection.objects.link(ob)
    if pai[0]: ob.parent = pai[0]
    return ob


class grupo:
    """Tudo o que nasce aqui dentro anda junto."""
    def __init__(s, loc=(0, 0, 0), rot=(0, 0, 0), esc=1): s.a = (loc, rot, esc)
    def __enter__(s):
        e = bpy.data.objects.new('g', None); bpy.context.collection.objects.link(e); e.location, e.rotation_euler = s.a[0], s.a[1]; e.scale = (s.a[2],) * 3; e.parent = pai[0]; s.ant = pai[0]; pai[0] = e; return e
    def __exit__(s, *a): pai[0] = s.ant


def folha(w, h, gde, peq, n=14):
    """Contorno da logo: dois cantos grandes e dois pequenos."""
    ps = []
    for cx, cy, r, a in ((w / 2 - gde, h / 2 - gde, gde, 0), (-w / 2 + peq, h / 2 - peq, peq, 90), (-w / 2 + gde, -h / 2 + gde, gde, 180), (w / 2 - peq, -h / 2 + peq, peq, 270)):
        ps += [(cx + r * cos(math.radians(a + 90 * k / n)), cy + r * sin(math.radians(a + 90 * k / n))) for k in range(n + 1)]
    return ps


def placa(ps, d, bis=.06, seg=5):
    """Contorno no plano XZ com espessura d em Y e bordas arredondadas. Frente em -Y."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -d / 2, z)) for x, z in ps]); bm.normal_update()
    if f.normal.y > 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, d, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bis:
        es = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
        bmesh.ops.bevel(bm, geom=es, offset=bis, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('p', me); return o


def liso(o):
    md = o.modifiers.new('n', 'WEIGHTED_NORMAL'); md.keep_sharp = False; return o


def caixa(w, d, h, r, m, loc=(0, 0, 0), rot=(0, 0, 0), afina=1, seg=6):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = afina if v.co.z < 0 else 1; v.co = V((v.co.x * w * k, v.co.y * d * k, v.co.z * h))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, min(w, d, h) * .499), segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); return liso(poe(bpy.data.objects.new('c', me), m, loc, rot))


def bola(r, m, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r); bmesh.ops.scale(bm, vec=esc, verts=bm.verts); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return poe(bpy.data.objects.new('b', me), m, loc, rot)


def cil(r, h, m, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, bis=.03):
    """Cilindro ou cone em pé (eixo Z)."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=56, radius1=r, radius2=r if r2 is None else r2, depth=h)
    es = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6 and len(e.link_faces) == 2]
    if bis and (r2 is None or r2 > .02): bmesh.ops.bevel(bm, geom=es, offset=min(bis, h * .45), segments=4, profile=.5, affect='EDGES', clamp_overlap=True)
    me = bpy.data.meshes.new('y'); bm.to_mesh(me); bm.free(); return liso(poe(bpy.data.objects.new('y', me), m, loc, rot))


def rosca(R, r, m, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=72, minor_segments=20); o = bpy.context.object; bpy.context.collection.objects.unlink(o); return poe(o, m, loc, rot)


def tubo(ps, r, m, fecha=False, raios=None):
    """Tubo macio que passa pelos pontos."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.resolution_u = 20; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(ps) - 1); s.use_cyclic_u = fecha
    for k, p in enumerate(ps):
        b = s.bezier_points[k]; b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
        if raios: b.radius = raios[k]
    o = poe(bpy.data.objects.new('t', cu), m)
    if not fecha:
        for k in (0, -1): bola(r * (raios[k] if raios else 1), m, ps[k])
    return o


def linha(ps, r, m, fecha=False):
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6
    s = cu.splines.new('POLY'); s.points.add(len(ps) - 1); s.use_cyclic_u = fecha
    for k, p in enumerate(ps): s.points[k].co = (*p, 1)
    return poe(bpy.data.objects.new('l', cu), m)


def texto(t, tam, m, loc=(0, 0, 0), rot=(pi / 2, 0, 0), esp=.03, fonte=None):
    cu = bpy.data.curves.new('x', 'FONT'); cu.body = t; cu.size = tam; cu.extrude = esp; cu.bevel_depth = esp * .3; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    if fonte: cu.font = bpy.data.fonts.load(fonte, check_existing=True)
    return poe(bpy.data.objects.new('x', cu), m, loc, rot)


def letra_n(t, m, loc, esp=.05, rot=(0, 0, 0)):
    a, b, c = t * .36, t * .5, t * .2
    return poe(placa([(-a, -b), (-a, b), (-a + c, b), (a - c, -b + c * 1.55), (a - c, b), (a, b), (a, -b), (a - c, -b), (-a + c, b - c * 1.55), (-a + c, -b)], esp, .012, 2), m, loc, rot, liso=False)


# ---------------------------------------------------------------- o Neo
def olhos(jeito, y):
    m = mat('#5cf5cb', .4, brilho=1.25, verniz=0)
    q = {'esq': -.36, 'dir': .36}
    def cap(x, w=.18, h=.36, z=0): poe(placa(folha(w, h, w * .49, w * .49, 10), .05, .015, 2), m, (x, y, z))
    def arco(x, s=1, z=0): tubo([(x - .17, y, z - .07 * s), (x, y, z + .1 * s), (x + .17, y, z - .07 * s)], .05, m)
    for k, x in q.items():
        if jeito == 'feliz': arco(x)
        elif jeito == 'pisca': arco(x) if k == 'dir' else cap(x)
        elif jeito == 'surpreso': bola(.2, m, (x, y, 0), (1, .2, 1))
        elif jeito == 'foco': caixa(.32, .05, .13, .06, m, (x, y, 0), (0, .16 * (1 if x < 0 else -1), 0))
        elif jeito == 'sono': tubo([(x - .17, y, .03), (x, y, -.06), (x + .17, y, .03)], .042, m)
        elif jeito == 'dinheiro': texto('$', .52, m, (x, y, 0), esp=.02)
        elif jeito == 'bravo': caixa(.3, .05, .2, .07, m, (x, y, 0), (0, .38 * (1 if x < 0 else -1), 0))
        elif jeito == 'cima': cap(x + .06, h=.28, z=.12)
        elif jeito == 'lado': cap(x + .14, h=.32)
        else: cap(x)


def mao(p, m, dedos='solta', giro=(0, 0, 0), lado=1):
    """Luva com três dedos e polegar. A palma olha para -Y e os dedos para +Z antes do giro."""
    with grupo(p, giro, 1.4):
        bola(.2, m, (0, 0, .05), (1, .72, 1.05)); cil(.155, .1, mat(AZC, .4), (0, 0, -.16), bis=.04)
        d = dedos
        for k, x in enumerate((-.125, 0, .125)):
            if d in ('punho', 'joia') or (d == 'aponta' and k != (0 if lado > 0 else 2)) or (d == 'paz' and k == 1 and False): tubo([(x, -.03, .18), (x, -.17, .2), (x, -.17, .07)], .068, m)
            elif d == 'segura': tubo([(x, -.02, .17), (x, -.15, .27), (x, -.26, .19)], .066, m)
            else: tubo([(x * .9, 0, .16), (x * 1.35, -.02, .3), (x * 1.5, -.05, .42 if k == 1 else .38)], .068, m)
        s = -lado
        if d == 'joia': tubo([(lado * .12, -.03, .06), (lado * .3, -.05, .1), (lado * .5, -.05, .07)], .09, m)
        elif d in ('punho', 'aponta'): tubo([(s * .16, -.08, .05), (s * .1, -.21, .12)], .07, m)
        else: tubo([(s * .15, -.02, .02), (s * .27, -.08, .1), (s * .31, -.1, .21)], .07, m)


def neo(olho='normal', cabeca=(0, 0, 0), corpo=(0, 0, 0), me=((-1.25, -.25, -.55), 'solta', (0, 0, 0)), md=((1.25, -.25, -.55), 'solta', (0, 0, 0)), pernas='pe', boca=None, capa=None, fone=False):
    """me e md: (posição da mão, dedos, giro). Ombros em x ±.72, z .35. Chão em z -1.78."""
    casca, azul, metal, vis = mat(BR, .3), mat(AZ, .28, verniz=.8), mat('#dfe6f7', .22, .85), mat('#050a3c', .06, verniz=1)
    luz = mat(ME, .4, brilho=1.1, verniz=0)
    with grupo((0, 0, 0), corpo):
        # tronco
        caixa(1.32, 1.02, 1.36, .44, azul, (0, 0, -.32), afina=.86, seg=10)
        rosca(.43, .035, luz, (0, -.45, -.27), (pi / 2, 0, 0)) if False else None
        letra_n(.52, mat('#ffffff', .3), (0, -.525, -.24), .07)
        linha([(-.42, -.47, -.72), (-.2, -.5, -.72), (-.12, -.5, -.8), (.3, -.49, -.8)], .018, luz); bola(.04, luz, (.33, -.49, -.8))
        cil(.27, .3, mat('#1a2450', .5), (0, 0, .47)); [rosca(.27, .035, mat('#33407a', .4), (0, 0, z)) for z in (.42, .52)]
        # cabeça
        with grupo((0, 0, .62), cabeca):
            cab = placa(folha(2.42, 1.94, .74, .26, 16), 1.62, .3, 9); liso(poe(cab, casca, (0, 0, .97)))
            vz = placa(folha(1.86, 1.36, .54, .17, 16), .2, .07, 6); liso(poe(vz, vis, (0, -.78, .96)))
            linha([(x, -.87, .96 + z) for x, z in folha(1.8, 1.3, .52, .16, 16)], .026, luz, True)
            with grupo((0, 0, 1.0)): olhos(olho, -.905)
            mb = mat('#5cf5cb', .4, brilho=1.25, verniz=0)
            if boca == 'aberta': bola(.13, mb, (0, -.9, .57), (1.15, .2, .85))
            elif boca == 'reta': caixa(.24, .04, .06, .03, mb, (0, -.9, .6))
            elif boca == 'sorriso': tubo([(-.13, -.905, .63), (0, -.905, .56), (.13, -.905, .63)], .032, mb)
            for x in (-.52, 0, .52):
                caixa(.2, .34, .36, .07, metal, (x, .05, 2.0))
            for z in (.62, 1.12):
                caixa(.36, .34, .2, .07, metal, (-1.27, .05, z)); caixa(.36, .34, .2, .07, metal, (1.27, .05, z + .16))
            if fone:
                esc = mat('#101a55', .35); tubo([(-1.32, .05, 1.0), (-1.22, .05, 1.85), (-.5, .05, 2.3), (.5, .05, 2.3), (1.22, .05, 1.85), (1.32, .05, 1.0)], .085, esc)
                for s in (-1, 1): cil(.4, .3, esc, (s * 1.36, .02, .93), (0, pi / 2, 0), bis=.1); cil(.24, .32, luz, (s * 1.38, .02, .93), (0, pi / 2, 0), bis=.05)
                tubo([(-1.38, -.2, .72), (-1.2, -.95, .34), (-.5, -1.2, .3)], .04, esc); bola(.1, luz, (-.46, -1.2, .3))
        # braços
        for s, (p, d, g) in ((-1, me), (1, md)):
            o = V((s * .7, 0, .16)); h = V(p); bola(.24, azul, o); meio = (o + h) / 2; fora = V((s * .3, .12, -.22)) if h.z < .7 else V((s * .38, .1, -.12))
            if d == 'joia': fora = V((s * .75, .0, -.42))
            cot = meio + fora
            if len(g) == 1 or tuple(g) == (0, 0, 0):  # sem giro: a mão segue o antebraço, com a palma para a frente
                z = (h - cot).normalized(); y = V((0, 1, 0)) - z * z.y; y = (y if y.length > .2 else V((0, 0, 1)) - z * z.z).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed()
                if len(g) == 1: M = M @ Matrix.Rotation(g[0], 3, 'Z')
                g = tuple(M.to_euler())
            pulso = h - (Euler(g).to_matrix() @ V((0, 0, .26)))
            tubo([o, cot, pulso], .155, azul, raios=[1.15, 1, .92]); mao(h, casca, d, g, s)
        if capa:
            c = mat(capa, .55, verniz=.1); bm = bmesh.new(); N = 24; vs = [[bm.verts.new(((-.62 - .75 * t) + (1.24 + 1.5 * t) * u + .1 * sin(t * 5), .56 + .9 * t ** 1.4 + .13 * sin(u * 16 + t * 3) * t, .42 - 1.9 * t)) for u in [k / N for k in range(N + 1)]] for t in [k / N for k in range(N + 1)]]
            for a in range(N):
                for b in range(N): bm.faces.new((vs[a][b], vs[a][b + 1], vs[a + 1][b + 1], vs[a + 1][b]))
            me_ = bpy.data.meshes.new('capa'); bm.to_mesh(me_); bm.free(); o = poe(bpy.data.objects.new('capa', me_), c); o.modifiers.new('s', 'SOLIDIFY').thickness = .04; o.modifiers.new('b', 'SUBSURF').render_levels = 1
            tubo([(-.6, .3, .42), (0, -.5, .36), (.6, .3, .42)], .07, c)
    # pernas
    sola = mat('#dfe6f7', .35)
    if pernas == 'pe':
        for s in (-1, 1): tubo([(s * .36, 0, -.9), (s * .4, 0, -1.4)], .22, azul); caixa(.62, .92, .42, .19, casca, (s * .42, -.12, -1.55)); caixa(.66, .96, .11, .05, mat(ME, .4), (s * .42, -.12, -1.72))
    elif pernas == 'corre':
        for s, k, f in ((-1, (-.5, -.75, -1.35), (-.5, -.45, -1.95)), (1, (.45, .2, -1.5), (.5, 1.0, -1.7))): tubo([(s * .36, 0, -.9), k, f], .19, azul); caixa(.52, .8, .36, .17, casca, (f[0], f[1] - .1, f[2] - .1), (.0 if s < 0 else 1.0, 0, 0))
    elif pernas == 'senta':
        for s in (-1, 1): tubo([(s * .38, -.1, -.85), (s * .5, -.95, -.86), (s * .52, -1.2, -1.45)], .19, azul); caixa(.52, .8, .36, .17, casca, (s * .53, -1.33, -1.68))
    elif pernas == 'lotus':
        for s in (-1, 1): tubo([(s * .4, -.1, -.88), (s * 1.0, -.6, -1.0), (s * .1, -1.0, -1.08)], .19, azul); caixa(.78, .5, .34, .16, casca, (s * -.18, -1.02 - .12 * s, -1.05))
    elif pernas == 'voa':
        for s in (-1, 1): tubo([(s * .34, .05, -.9), (s * .36, .3, -1.35), (s * .38, .75, -1.65)], .19, azul); caixa(.5, .74, .34, .16, casca, (s * .39, .98, -1.8), (1.15, 0, 0))


# ---------------------------------------------------------------- estúdio
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); pai[0] = None


def luz_area(loc, alvo, tam, forca, cor='#ffffff'):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = forca; l.size = tam; l.color = lin(cor)[:3]; o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(alvo) - V(loc)).to_track_quat('-Z', 'Y').to_euler()


def caixa_visivel():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ps = []
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'CURVE', 'FONT'): e = o.evaluated_get(dg); t = e.to_mesh(); ps += [e.matrix_world @ v.co for v in t.vertices]; e.to_mesh_clear()
    return ps


def fotografa(saida, px=1200, amostras=int(__import__('os').environ.get('AMOSTRAS', 40)), olhar=(-.34, -1, .08), lente=70, folga=1.04):
    """Enquadra tudo sozinho e salva PNG com fundo transparente, já cortado."""
    sc = bpy.context.scene; ps = caixa_visivel(); lo = V((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps))); hi = V((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps))); c = (lo + hi) / 2; R = max((hi - lo).length / 2, .1)
    if R > 3.2: R = 3.2 + (R - 3.2) * .8
    cam = bpy.data.cameras.new('c'); cam.lens = lente; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; dr = V(olhar).normalized()
    d = max((p - c).length for p in ps) * 3.4; co.location = c + dr * d; co.rotation_euler = (-dr).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    inv = co.matrix_world.inverted(); q = [inv @ p for p in ps]; ax = [p.x / -p.z for p in q]; ay = [p.y / -p.z for p in q]; w, h = max(ax) - min(ax), max(ay) - min(ay)
    esc = px / max(w, h); sc.render.resolution_x, sc.render.resolution_y = max(64, int(w * esc)), max(64, int(h * esc)); m = max(w, h) * folga; cam.sensor_fit = 'AUTO'; cam.sensor_width = 36; cam.lens = 36 / m
    cam.shift_x = (max(ax) + min(ax)) / 2 / m; cam.shift_y = (max(ay) + min(ay)) / 2 / m; cam.clip_end = 500
    s = R / 2.4
    luz_area(c + V((-3.6, -4.6, 4.6)) * s, c, 3.6 * s, 620 * s * s); luz_area(c + V((4.6, -3.4, 1.6)) * s, c, 3.2 * s, 210 * s * s, '#dbe6ff'); luz_area(c + V((3.2, 4.2, 3.4)) * s, c, 2.4 * s, 900 * s * s, '#8fb4ff'); luz_area(c + V((-4.2, 3.4, .4)) * s, c, 2.2 * s, 520 * s * s, '#7dfbd9'); luz_area(c + V((0, -3, -4)) * s, c, 3 * s, 60 * s * s, '#b9ccff')
    w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.use_nodes = True; bg = w_.node_tree.nodes['Background']; bg.inputs[0].default_value = lin('#c9d6f7'); bg.inputs[1].default_value = .42
    r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; sc.cycles.film_transparent_glass = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = saida
    cy = sc.cycles; cy.samples = amostras; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.use_adaptive_sampling = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.5
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    im = Image.open(saida); b = im.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox(); im.crop(b).save(saida)


if __name__ == '__main__':
    import cenas
    a = sys.argv[1:]
    if not a or a[0] == 'lista': print('Cenas:', ', '.join(cenas.CENAS)); print('Objetos:', ', '.join(cenas.OBJETOS)); sys.exit()
    limpa(); f, op = (cenas.CENAS if a[0] == 'cena' else cenas.OBJETOS)[a[1]]; f(); fotografa(a[2], int(a[3]) if len(a) > 3 else 1200, **op)
