import math, sys, os
import numpy as np
from glb import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'models'
os.makedirs(OUT, exist_ok=True)

# Palette
BG, LAV, TUR, SKY, CREAM, INK, GOLD = '#EFECFC', '#9875DC', '#A8DDD5', '#C5DDF5', '#FAF8F3', '#51416F', '#EBC66B'
LAV_L, LAV_XL = '#C9B8F0', '#E3DBF8'
TUR_D, SKY_D = '#3FB3A0', '#5B9BD5'
SOLID = '#DCD3F5'          # neutral solid body
FACE_COLORS = ['#9875DC', '#A8DDD5', '#C5DDF5', '#B9A3EA', '#6FC7B8', '#8FBBEA']
EDGE_TOP, EDGE_BOT, EDGE_VERT = LAV, SKY_D, TUR_D
TINY = 1e-4


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def track(keys, n_per=12):
    """keys: list of (time, value-list). Returns times, values with smoothstep easing between keys."""
    T, V = [], []
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        v0, v1 = np.asarray(v0, float), np.asarray(v1, float)
        steps = n_per if not np.allclose(v0, v1) else 1
        for k in range(steps):
            u = k / steps
            T.append(t0 + (t1 - t0) * u)
            v = v0 + (v1 - v0) * smooth(u)
            if len(v) == 4:
                v = v / np.linalg.norm(v)
            V.append(v)
    T.append(keys[-1][0]); V.append(np.asarray(keys[-1][1], float))
    return T, V


def spin_track(period, tilt=0.0, total=None, t0=0.0, n=48):
    total = total or period
    T, V = [], []
    for k in range(n + 1):
        t = total * k / n
        ang = 2 * math.pi * t / period
        V.append(quat_from_euler(x=tilt * math.sin(ang), y=ang))
        T.append(t0 + t)
    return T, V


def unit_cyl(r):
    return cylinder(r, 1.0, seg=14, y0=-0.5)


def edge_node(g, name, p0, p1, r, color, parent, hidden=False, **mk):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    s = [TINY, TINY, TINY] if hidden else [1, L, 1]
    n = g.part(name, unit_cyl(r), color, parent, t=(p0 + p1) / 2, r=quat_y_to(p1 - p0), s=s, **mk)
    return n, L


def box_edges(w, h, d, yoff):
    x, y, z = w / 2, h / 2, d / 2
    c = lambda sx, sy, sz: [sx * x, yoff + sy * y, sz * z]
    top = [(c(-1, 1, -1), c(1, 1, -1)), (c(1, 1, -1), c(1, 1, 1)), (c(1, 1, 1), c(-1, 1, 1)), (c(-1, 1, 1), c(-1, 1, -1))]
    bot = [(c(-1, -1, -1), c(1, -1, -1)), (c(1, -1, -1), c(1, -1, 1)), (c(1, -1, 1), c(-1, -1, 1)), (c(-1, -1, 1), c(-1, -1, -1))]
    ver = [(c(sx, -1, sz), c(sx, 1, sz)) for sx, sz in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    return top, bot, ver


def neutral_body(g, parent, w, h, d, yoff, line=0.0028):
    g.part('body', box(w, h, d, center=(0, yoff, 0)), SOLID, parent, rough=0.7)
    top, bot, ver = box_edges(w, h, d, yoff)
    for i, (a, b) in enumerate(top + bot + ver):
        edge_node(g, f'line_{i}', a, b, line, INK, parent, rough=0.6)


# ---------------------------------------------------------------- face detector solids
def faces_solid(name, a):
    g = GLB()
    root = g.node(name, root=True)
    piv = g.node('pivot', t=[0, a / 2, 0], parent=root)
    neutral_body(g, piv, a, a, a, 0)
    tiles = []
    th = 0.006
    specs = [('top', [0, 1, 0]), ('bottom', [0, -1, 0]), ('right', [1, 0, 0]), ('left', [-1, 0, 0]), ('front', [0, 0, 1]), ('back', [0, 0, -1])]
    for i, (fn, n) in enumerate(specs):
        n = np.array(n, float)
        dims = [a * 0.92 if abs(n[k]) < 0.5 else th for k in range(3)]
        base = n * (a / 2 + th / 2 + 0.001)
        nd = g.part('face_' + fn, box(*dims), FACE_COLORS[i], piv, t=base, s=[TINY] * 3, rough=0.5)
        tiles.append((nd, base, n))
    # idle: slow turn, tiles hidden
    T, Q = spin_track(16.0, tilt=0.0)
    g.animation('idle_turn', [(piv, 'rotation', T, Q)])
    # detect: tiles appear, peel outward, turn with tilt (so the hidden faces show), come back, hold
    ch = []
    for k, (nd, base, n) in enumerate(tiles):
        out = base + n * a * 0.32
        tA = 0.2 + 0.25 * k
        T, V = track([(0, [TINY] * 3), (tA, [TINY] * 3), (tA + 0.4, [1, 1, 1]), (14, [1, 1, 1])])
        ch.append((nd, 'scale', T, V))
        T, V = track([(0, base), (2.4, base), (3.6, out), (9.5, out), (10.8, base), (14, base)])
        ch.append((nd, 'translation', T, V))
    T, Q = spin_track(7.0, tilt=0.55, total=7.0, t0=3.0)
    T = [0.0] + T + [14.0]
    Q = [Q[0]] + Q + [Q[-1]]
    ch.append((piv, 'rotation', T, Q))
    g.animation('detect_faces', ch)
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- edges detector solids
def edges_solid(name, w, h, d):
    g = GLB()
    root = g.node(name, root=True)
    piv = g.node('pivot', parent=root)
    g.part('body', box(w, h, d, center=(0, h / 2, 0)), SOLID, piv, rough=0.7, alpha=0.6, double=True)
    top, bot, ver = box_edges(w, h, d, h / 2)
    for i, (a, b) in enumerate(top + bot + ver):
        edge_node(g, f'line_{i}', a, b, 0.0028, INK, piv)
    ch = []
    groups = [(top, EDGE_TOP, 'top', 0.3), (bot, EDGE_BOT, 'bottom', 2.3), (ver, EDGE_VERT, 'side', 4.3)]
    for edges, col, gname, t0 in groups:
        for i, (a, b) in enumerate(edges):
            nd, L = edge_node(g, f'edge_{gname}_{i}', a, b, 0.0075, col, piv, hidden=True, emissive=(col, 0.25))
            ts = t0 + 0.4 * i
            T, V = track([(0, [TINY] * 3), (ts, [TINY] * 3), (ts + 0.35, [1, L, 1]), (14, [1, L, 1])])
            ch.append((nd, 'scale', T, V))
    T, Q = spin_track(14.0, tilt=0.25)
    ch.append((piv, 'rotation', T, Q))
    g.animation('idle_turn', [(piv, 'rotation',) + spin_track(16.0)])
    g.animation('detect_edges', ch)
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- vertices detector pyramid
def vertices_pyramid(name, s, h):
    g = GLB()
    root = g.node(name, root=True)
    piv = g.node('pivot', parent=root)
    faces, V = pyramid_faces(s, h)
    for fn, geo in faces.items():
        g.part('face_' + fn, geo, SOLID, piv, rough=0.7, alpha=0.62, double=True)
    A, B, C, D, T = V['A'], V['B'], V['C'], V['D'], V['T']
    for i, (p, q) in enumerate([(A, B), (B, C), (C, D), (D, A), (A, T), (B, T), (C, T), (D, T)]):
        edge_node(g, f'line_{i}', p, q, 0.0028, INK, piv)
    ch = []
    dots = [(A, TUR_D, 'base'), (B, TUR_D, 'base'), (C, TUR_D, 'base'), (D, TUR_D, 'base'), (T, LAV, 'top')]
    for i, (p, col, kind) in enumerate(dots):
        d = g.node(f'vertex_{kind}_{i}', t=p, s=[TINY] * 3, parent=piv)
        g.part('dot', sphere(0.016), col, d, emissive=(col, 0.6))
        g.part('halo', sphere(0.032), TUR if kind == 'base' else LAV_L, d, alpha=0.35, emissive=(TUR if kind == 'base' else LAV_L, 0.5))
        ts = 0.5 + 0.7 * i + (0.6 if kind == 'top' else 0)
        Tt, Vv = track([(0, [TINY] * 3), (ts, [TINY] * 3), (ts + 0.3, [1.35] * 3), (ts + 0.55, [1, 1, 1]), (14, [1, 1, 1])], n_per=6)
        ch.append((d, 'scale', Tt, Vv))
    Tq, Q = spin_track(14.0, tilt=0.3)
    ch.append((piv, 'rotation', Tq, Q))
    g.animation('idle_turn', [(piv, 'rotation',) + spin_track(16.0)])
    g.animation('detect_vertices', ch)
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- magic transformation (cube -> cuboid)
def morph_model(name, a=0.22, k=2.0, static=None):
    """Cube [-a,0]x[0,a]x[-a/2,a/2] stretches along +x to length k*a.
    static: None -> animated; 'before'/'after' -> no animation, fixed pose."""
    g = GLB()
    root = g.node(name, root=True)
    L1 = k * a
    fac = 1.0 if static != 'after' else k
    th = 0.004
    cy = a / 2
    # faces: (name, color, center0, dims0, stretches?, moves_with_right?)
    faces = [
        ('left', FACE_COLORS[0], [-a, cy, 0], [th, a * 0.98, a * 0.98], False, False),
        ('right', FACE_COLORS[1], [0, cy, 0], [th, a * 0.98, a * 0.98], False, True),
        ('top', FACE_COLORS[2], [-a / 2, a, 0], [a * 0.98, th, a * 0.98], True, False),
        ('bottom', FACE_COLORS[3], [-a / 2, 0.002, 0], [a * 0.98, th, a * 0.98], True, False),
        ('front', FACE_COLORS[4], [-a / 2, cy, a / 2], [a * 0.98, a * 0.98, th], True, False),
        ('back', FACE_COLORS[5], [-a / 2, cy, -a / 2], [a * 0.98, a * 0.98, th], True, False),
    ]
    ch = []

    def keys(v0, v1):
        return [(0, v0), (1.0, v0), (4.0, v1), (9.0, v1), (11.0, v0), (12.0, v0)]

    def keys_s(v0, v1):
        return [(0, v0), (3.0, v1)]

    def keys_b(v0, v1):
        return [(0, v1), (2.5, v0)]

    anim = {'cycle': [], 'stretch': [], 'back': []}

    def add(nd, path, v0, v1):
        for nm, kf in (('cycle', keys), ('stretch', keys_s), ('back', keys_b)):
            T, V = track(kf(v0, v1), n_per=16)
            anim[nm].append((nd, path, T, V))

    for fn, col, c0, dims, stretch, moves in faces:
        c0 = np.array(c0, float)
        c1 = c0.copy()
        s0, s1 = [1, 1, 1], [1, 1, 1]
        if stretch:
            c1[0] = -a + L1 / 2
            s1 = [k, 1, 1]
        if moves:
            c1[0] = -a + L1
        tt = c0 if static != 'after' else c1
        ss = s0 if static != 'after' else s1
        nd = g.part('face_' + fn, box(*dims), col, root, t=tt, s=ss, rough=0.5)
        if not static:
            add(nd, 'translation', c0, c1)
            if stretch:
                add(nd, 'scale', s0, s1)
    # edges
    x0, x1 = -a, 0.0
    ys, zs = (0.0, a), (-a / 2, a / 2)
    er = 0.0055
    for y in ys:
        for z in zs:  # 4 edges along x
            p0, p1 = np.array([x0, y, z]), np.array([x1, y, z])
            Ln0 = a
            nd = g.part(f'edge_x_{y:.2f}_{z:.2f}', unit_cyl(er), INK, root,
                        t=(p0 + p1) / 2 if static != 'after' else np.array([-a + L1 / 2, y, z]),
                        r=quat_y_to([1, 0, 0]), s=[1, Ln0 if static != 'after' else L1, 1])
            if not static:
                add(nd, 'translation', (p0 + p1) / 2, [-a + L1 / 2, y, z])
                add(nd, 'scale', [1, Ln0, 1], [1, L1, 1])
    for side, xx in (('l', x0), ('r', x1)):
        for (p0, p1, nm) in [([xx, 0, -a / 2], [xx, a, -a / 2], 'v1'), ([xx, 0, a / 2], [xx, a, a / 2], 'v2'),
                             ([xx, 0, -a / 2], [xx, 0, a / 2], 'b'), ([xx, a, -a / 2], [xx, a, a / 2], 't')]:
            p0, p1 = np.array(p0, float), np.array(p1, float)
            mid0 = (p0 + p1) / 2
            mid1 = mid0.copy()
            if side == 'r':
                mid1[0] = -a + L1
            nd = g.part(f'edge_{side}_{nm}', unit_cyl(er), INK, root, t=mid0 if static != 'after' else mid1,
                        r=quat_y_to(p1 - p0), s=[1, a, 1])
            if not static and side == 'r':
                add(nd, 'translation', mid0, mid1)
    # vertices
    for xx, side in ((x0, 'l'), (x1, 'r')):
        for y in ys:
            for z in zs:
                p0 = np.array([xx, y, z]); p1 = p0.copy()
                if side == 'r':
                    p1[0] = -a + L1
                nd = g.part(f'vertex_{side}', sphere(0.013, 16, 10), TUR_D, root, t=p0 if static != 'after' else p1,
                            emissive=(TUR_D, 0.35))
                if not static and side == 'r':
                    add(nd, 'translation', p0, p1)
    if not static:
        g.animation('transform_cycle', anim['cycle'])
        g.animation('stretch_once', anim['stretch'])
        g.animation('back_to_cube', anim['back'])
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- machines (platforms)
def lens_pillar(g, parent, x, z, hgt, lens_col):
    g.part('pillar', rounded_box(0.05, hgt, 0.05, 0.02, 4, center=(x, hgt / 2, z)), CREAM, parent, rough=0.6)
    g.part('lens_ring', torus(0.045, 0.01), LAV, parent, t=[x, hgt + 0.045, z], r=quat_axis_angle([1, 0, 0], math.pi / 2))
    g.part('lens', sphere(0.034, 24, 14), lens_col, parent, t=[x, hgt + 0.045, z], s=[1, 1, 0.45],
           emissive=(lens_col, 0.45), rough=0.25)


def machine_round(name, r, lens_col, pillar=True):
    g = GLB()
    root = g.node(name, root=True)
    g.part('base', cylinder(r, 0.05, 64, 0.0, r_top=r * 0.97), CREAM, root, rough=0.65)
    g.part('top', cylinder(r * 0.86, 0.012, 64, 0.05), LAV_XL, root, rough=0.6)
    g.part('rim', torus(r * 0.92, 0.008, 72, 10), lens_col, root, t=[0, 0.056, 0], emissive=(lens_col, 0.2))
    g.part('slot', rounded_box(0.12, 0.03, 0.07, 0.012, 4, center=(0, 0.02, r + 0.02)), LAV_L, root)
    if pillar:
        lens_pillar(g, root, 0, -r + 0.02, 0.34, lens_col)
    g.save(f'{OUT}/{name}.glb')


def machine_edges(name):
    g = GLB()
    root = g.node(name, root=True)
    w, d = 0.78, 0.40
    g.part('base', rounded_box(w, 0.05, d, 0.02, 5, center=(0, 0.025, 0)), CREAM, root, rough=0.65)
    g.part('top', rounded_box(w - 0.06, 0.012, d - 0.06, 0.006, 3, center=(0, 0.056, 0)), LAV_XL, root)
    for x in (-w / 2 + 0.05, w / 2 - 0.05):
        g.part('rail', rounded_box(0.02, 0.012, d - 0.1, 0.005, 2, center=(x, 0.066, 0)), SKY_D, root, emissive=(SKY, 0.2))
    g.part('slot', rounded_box(0.12, 0.03, 0.07, 0.012, 4, center=(0, 0.02, d / 2 + 0.03)), LAV_L, root)
    lens_pillar(g, root, 0, -d / 2 + 0.03, 0.34, SKY)
    g.save(f'{OUT}/{name}.glb')


def machine_transform(name):
    g = GLB()
    root = g.node(name, root=True)
    R = 0.36
    g.part('base', cylinder(R, 0.07, 6, 0.0, r_top=R * 0.96), CREAM, root, rough=0.6)
    g.part('top', cylinder(R * 0.88, 0.012, 6, 0.07), LAV_XL, root)
    g.part('ring', torus(R * 0.78, 0.009, 72, 10), LAV, root, t=[0, 0.083, 0], emissive=(LAV, 0.25))
    # stretch-direction rail + chevrons (+x)
    g.part('rail', rounded_box(0.46, 0.008, 0.03, 0.004, 2, center=(0.0, 0.087, 0.15)), TUR, root, emissive=(TUR, 0.3))
    for i, x in enumerate((0.12, 0.18, 0.24)):
        for sgn in (1, -1):
            g.part(f'chev{i}', rounded_box(0.045, 0.008, 0.012, 0.004, 2), TUR_D, root,
                   t=[x, 0.09, 0.15 + sgn * 0.012], r=quat_axis_angle([0, 1, 0], sgn * 0.7))
    for x in (-0.3, 0.3):
        g.part('post', rounded_box(0.05, 0.2, 0.05, 0.02, 4, center=(x, 0.17, -0.2)), CREAM, root)
        g.part('cap', sphere(0.03, 20, 12), SKY, root, t=[x, 0.29, -0.2], emissive=(SKY, 0.5))
    g.part('slot', rounded_box(0.14, 0.035, 0.08, 0.014, 4, center=(0, 0.025, R + 0.03)), LAV_L, root)
    g.save(f'{OUT}/{name}.glb')


def button(name, cap_col, big=False):
    g = GLB()
    root = g.node(name, root=True)
    r = 0.045 if big else 0.038
    g.part('base', cylinder(r * 1.25, 0.022, 40, 0.0), INK, root, rough=0.5)
    cap = g.node('cap', t=[0, 0.022, 0], parent=root)
    g.part('cap_mesh', cylinder(r, 0.022, 40, 0.0, r_top=r * 0.92), cap_col, cap, emissive=(cap_col, 0.35), rough=0.35)
    g.part('cap_dot', sphere(r * 0.35, 20, 10), CREAM, cap, t=[0, 0.022, 0], s=[1, 0.35, 1])
    T, V = track([(0, [0, 0.022, 0]), (0.15, [0, 0.008, 0]), (0.4, [0, 0.022, 0])], n_per=4)
    g.animation('press', [(cap, 'translation', T, V)])
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- robot Lammah
def robot(name):
    g = GLB()
    root = g.node(name, root=True)
    body = g.node('body_root', parent=root)
    g.part('hover_disc', cylinder(0.09, 0.01, 40, 0.0), TUR, root, alpha=0.55, emissive=(TUR, 0.4))
    g.part('torso', rounded_box(0.17, 0.17, 0.13, 0.05, 6, center=(0, 0.14, 0)), CREAM, body, rough=0.5)
    g.part('chest', rounded_box(0.1, 0.07, 0.012, 0.01, 3, center=(0, 0.15, 0.066)), SKY, body, emissive=(SKY, 0.25))
    g.part('chest_cube', box(0.026, 0.026, 0.026), LAV, body, t=[0, 0.15, 0.078], r=quat_from_euler(0.5, 0.7, 0))
    g.part('neck', cylinder(0.025, 0.03, 20, 0.22), LAV_L, body)
    head = g.node('head', t=[0, 0.33, 0], parent=body)
    g.part('head_shell', rounded_box(0.22, 0.16, 0.16, 0.06, 6), LAV_L, head, rough=0.45)
    g.part('visor', rounded_box(0.17, 0.095, 0.02, 0.03, 5, center=(0, 0, 0.075)), INK, head, rough=0.3)
    for x in (-0.04, 0.04):
        g.part('eye', sphere(0.019, 20, 12), TUR, head, t=[x, 0.005, 0.087], s=[1, 1.25, 0.5], emissive=(TUR, 0.9))
    g.part('smile', torus(0.022, 0.004, 24, 8), TUR, head, t=[0, -0.02, 0.087],
           r=quat_axis_angle([1, 0, 0], math.pi / 2), s=[1, 1, 0.5], emissive=(TUR, 0.6))
    for x in (-0.115, 0.115):
        g.part('ear', cylinder(0.03, 0.02, 24, -0.01), LAV, head, t=[x, 0, 0], r=quat_axis_angle([0, 0, 1], math.pi / 2))
    g.part('antenna', cylinder(0.006, 0.07, 10, 0.08), INK, head)
    g.part('antenna_gem', octahedron(0.02, 0.03), TUR, head, t=[0, 0.17, 0], emissive=(TUR, 0.7), rough=0.3)
    arms = []
    for sgn in (1, -1):
        sh = g.node('arm_l' if sgn > 0 else 'arm_r', t=[sgn * 0.1, 0.19, 0], parent=body)
        g.part('arm', cylinder(0.018, 0.09, 16, -0.09), LAV, sh)
        g.part('hand', sphere(0.026, 18, 12), CREAM, sh, t=[0, -0.1, 0])
        arms.append(sh)
    # idle: float + wave right arm (+ head tilt)
    T, V = track([(0, [0, 0.03, 0]), (1.5, [0, 0.045, 0]), (3, [0, 0.03, 0]), (4.5, [0, 0.045, 0]), (6, [0, 0.03, 0])], n_per=8)
    ch = [(body, 'translation', T, V)]
    q0 = quat_axis_angle([0, 0, 1], 0)
    up = quat_axis_angle([0, 0, 1], -2.4)
    upw = quat_axis_angle([0, 0, 1], -2.0)
    T, V = track([(0, q0), (0.6, up), (0.9, upw), (1.2, up), (1.5, upw), (1.8, up), (2.4, q0), (6, q0)], n_per=6)
    ch.append((arms[1], 'rotation', T, V))
    T, V = track([(0, quat_axis_angle([0, 0, 1], 0)), (1.0, quat_axis_angle([0, 0, 1], 0.12)), (2.4, quat_axis_angle([0, 0, 1], 0)), (6, quat_axis_angle([0, 0, 1], 0))], n_per=6)
    ch.append((head, 'rotation', T, V))
    g.animation('idle_wave', ch)
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- activity boxes
def activity_box(name, body_col, lid_col, ribbon_col, topper):
    g = GLB()
    root = g.node(name, root=True)
    s = 0.24
    g.part('body', rounded_box(s, s * 0.8, s, 0.03, 6, center=(0, s * 0.4, 0)), body_col, root, rough=0.5)
    g.part('band_v', rounded_box(0.04, s * 0.8 + 0.004, s + 0.004, 0.01, 3, center=(0, s * 0.4, 0)), ribbon_col, root)
    lid = g.node('lid', t=[0, s * 0.8, 0], parent=root)
    g.part('lid_mesh', rounded_box(s + 0.02, 0.05, s + 0.02, 0.02, 5, center=(0, 0.025, 0)), lid_col, lid, rough=0.45)
    g.part('lid_band', rounded_box(0.042, 0.054, s + 0.024, 0.01, 3, center=(0, 0.025, 0)), ribbon_col, lid)
    if topper == 'shapes':
        g.part('t_cube', box(0.05, 0.05, 0.05, center=(-0.05, 0.075, 0)), TUR, lid, r=quat_axis_angle([0, 1, 0], 0.5))
        fc, _ = pyramid_faces(0.06, 0.06)
        for fn, geo in fc.items():
            g.part('t_pyr_' + fn, geo, LAV, lid, t=[0.055, 0.05, 0])
    else:
        g.part('crystal', octahedron(0.035, 0.06), GOLD, lid, t=[0, 0.12, 0], emissive=(GOLD, 0.35), rough=0.25)
    T, V = track([(0, [0, s * 0.8, 0]), (1.2, [0, s * 0.8, 0]), (1.6, [0, s * 0.8 + 0.018, 0]), (2.0, [0, s * 0.8, 0]), (2.2, [0, s * 0.8 + 0.008, 0]), (2.4, [0, s * 0.8, 0]), (5, [0, s * 0.8, 0])], n_per=6)
    g.animation('invite', [(lid, 'translation', T, V)])
    g.save(f'{OUT}/{name}.glb')


# ---------------------------------------------------------------- floor + wall
def hexagon_plate(cx, cz, r, h, y=0):
    p, n, i = cylinder(r, h, 6, y)
    p = p + np.array([cx, 0, cz])
    return p, n, i


def lab_floor(name, R=1.25):
    g = GLB()
    root = g.node(name, root=True)
    g.part('disc', cylinder(R, 0.03, 96, 0.0, r_top=R * 0.995), CREAM, root, rough=0.8)
    g.part('edge_ring', torus(R * 0.985, 0.012, 120, 10), LAV_L, root, t=[0, 0.03, 0])
    hx = 0.13
    plates = {LAV_XL: [], '#F3F0FB': []}
    for q in range(-12, 13):
        for rr in range(-12, 13):
            x = hx * 1.5 * q
            z = hx * math.sqrt(3) * (rr + q / 2)
            if math.hypot(x, z) < R - 0.16:
                col = LAV_XL if (q + rr) % 3 == 0 else '#F3F0FB'
                plates[col].append(hexagon_plate(x, z, hx * 0.92, 0.003, 0.03))
    for col, ps in plates.items():
        geo = _merge_list(ps)
        g.part('tiles', geo, col, root, rough=0.85)
    g.save(f'{OUT}/{name}.glb')


def _merge_list(parts):
    from glb import _merge
    return _merge(parts)


def arc_wall(R, h, a0, a1, th, seg=64):
    P, N, I = [], [], []
    for side, rr, sg in (('o', R + th, 1), ('i', R, -1)):
        base = len(P)
        for j in range(seg + 1):
            a = a0 + (a1 - a0) * j / seg
            c, s = math.cos(a), math.sin(a)
            P += [[rr * c, 0, rr * s], [rr * c, h, rr * s]]
            N += [[sg * c, 0, sg * s]] * 2
        for j in range(seg):
            a = base + 2 * j
            if sg > 0:
                I += [[a, a + 1, a + 2], [a + 2, a + 1, a + 3]]
            else:
                I += [[a, a + 2, a + 1], [a + 2, a + 3, a + 1]]
    base = len(P)
    for j in range(seg + 1):
        a = a0 + (a1 - a0) * j / seg
        c, s = math.cos(a), math.sin(a)
        P += [[R * c, h, R * s], [(R + th) * c, h, (R + th) * s]]
        N += [[0, 1, 0]] * 2
    for j in range(seg):
        a = base + 2 * j
        I += [[a, a + 1, a + 2], [a + 2, a + 1, a + 3]]
    P, N, I = np.array(P, float), np.array(N, float), np.array(I)
    # winding check per triangle vs normal
    t = P[I]
    cr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    flip = (cr * N[I[:, 0]]).sum(1) < 0
    I[flip] = I[flip][:, [0, 2, 1]]
    return P, N, I


def lab_wall(name):
    g = GLB()
    root = g.node(name, root=True)
    a0, a1 = math.radians(205), math.radians(335)
    g.part('wall', arc_wall(1.22, 1.0, a0, a1, 0.03), CREAM, root, rough=0.85, double=True)
    g.part('stripe', arc_wall(1.205, 0.025, a0 + 0.02, a1 - 0.02, 0.012), LAV_L, root, t=[0, 0.8, 0])
    g.part('stripe2', arc_wall(1.205, 0.012, a0 + 0.02, a1 - 0.02, 0.012), TUR, root, t=[0, 0.75, 0])
    g.save(f'{OUT}/{name}.glb')


if __name__ == '__main__':
    faces_solid('cube_small', 0.14)
    faces_solid('cube_large', 0.24)
    vertices_pyramid('pyramid_square', 0.24, 0.22)
    edges_solid('cube_edges', 0.18, 0.18, 0.18)
    edges_solid('cuboid_edges', 0.34, 0.15, 0.2)
    morph_model('transform_cube_to_cuboid')
    morph_model('transform_before', static='before')
    morph_model('transform_after', static='after')
    machine_round('machine_faces', 0.32, TUR)
    machine_round('machine_vertices', 0.24, LAV)
    machine_edges('machine_edges')
    machine_transform('machine_transform')
    button('button_detect', TUR_D)
    button('button_transform', LAV, big=True)
    robot('robot_lammah')
    activity_box('box_training', TUR, SKY, CREAM, 'shapes')
    activity_box('box_assessment', LAV_L, LAV, CREAM, 'crystal')
    lab_floor('lab_floor')
    lab_wall('lab_wall')
    print('ok')
