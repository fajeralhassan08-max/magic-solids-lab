"""Minimal glTF 2.0 binary (GLB) writer with meshes, PBR materials, node hierarchy and
TRS keyframe animations. No external dependencies besides numpy."""
import json, struct, math
import numpy as np


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h, a=1.0):
    h = h.lstrip('#')
    return [srgb_to_linear(int(h[i:i + 2], 16)) for i in (0, 2, 4)] + [a]


def quat_axis_angle(axis, ang):
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    s = math.sin(ang / 2)
    return [axis[0] * s, axis[1] * s, axis[2] * s, math.cos(ang / 2)]


def quat_mul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return [w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2]


def quat_from_euler(x=0, y=0, z=0):
    q = quat_axis_angle([0, 1, 0], y)
    q = quat_mul(q, quat_axis_angle([1, 0, 0], x))
    return quat_mul(q, quat_axis_angle([0, 0, 1], z))


def quat_y_to(d):
    """Quaternion rotating +Y onto direction d."""
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    y = np.array([0, 1.0, 0])
    c = float(np.dot(y, d))
    if c > 0.99999:
        return [0, 0, 0, 1]
    if c < -0.99999:
        return [1, 0, 0, 0]
    ax = np.cross(y, d)
    return quat_axis_angle(ax, math.acos(c))


class GLB:
    def __init__(self):
        self.bin = bytearray()
        self.views, self.accessors, self.meshes, self.materials = [], [], [], []
        self.nodes, self.anims = [], []
        self.roots = []
        self._matcache = {}

    # ---------- low level ----------
    def _view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin += b'\0'
        off = len(self.bin)
        self.bin += data
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        self.views.append(v)
        return len(self.views) - 1

    def _acc(self, arr, typ, comp=5126, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        view = self._view(arr.tobytes(), target)
        count = arr.shape[0]
        a = {"bufferView": view, "componentType": comp, "count": int(count), "type": typ}
        if minmax:
            flat = arr.reshape(count, -1)
            a["min"] = [float(x) for x in flat.min(0)]
            a["max"] = [float(x) for x in flat.max(0)]
        self.accessors.append(a)
        return len(self.accessors) - 1

    # ---------- public ----------
    def material(self, color, rough=0.55, metal=0.0, emissive=None, alpha=1.0, double=False, name=None):
        key = (color, rough, metal, emissive, alpha, double)
        if key in self._matcache:
            return self._matcache[key]
        m = {"name": name or ("m_" + color.strip('#')),
             "pbrMetallicRoughness": {"baseColorFactor": hex_lin(color, alpha),
                                      "metallicFactor": metal, "roughnessFactor": rough}}
        if emissive:
            e, k = emissive if isinstance(emissive, tuple) else (emissive, 1.0)
            m["emissiveFactor"] = [c * k for c in hex_lin(e)[:3]]
        if alpha < 1.0:
            m["alphaMode"] = "BLEND"
        if double:
            m["doubleSided"] = True
        self.materials.append(m)
        self._matcache[key] = len(self.materials) - 1
        return self._matcache[key]

    def mesh(self, geom, mat, name="mesh"):
        pos, nrm, idx = geom
        pa = self._acc(pos.astype(np.float32), "VEC3", target=34962, minmax=True)
        na = self._acc(nrm.astype(np.float32), "VEC3", target=34962)
        if pos.shape[0] < 65535:
            ia = self._acc(idx.astype(np.uint16).reshape(-1), "SCALAR", 5123, target=34963, minmax=False)
        else:
            ia = self._acc(idx.astype(np.uint32).reshape(-1), "SCALAR", 5125, target=34963)
        self.meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": pa, "NORMAL": na},
                                                          "indices": ia, "material": mat}]})
        return len(self.meshes) - 1

    def node(self, name, mesh=None, t=None, r=None, s=None, children=None, parent=None, root=False):
        n = {"name": name}
        if mesh is not None:
            n["mesh"] = mesh
        if t is not None:
            n["translation"] = [float(x) for x in t]
        if r is not None:
            n["rotation"] = [float(x) for x in r]
        if s is not None:
            n["scale"] = [float(x) for x in s]
        if children:
            n["children"] = list(children)
        self.nodes.append(n)
        i = len(self.nodes) - 1
        if parent is not None:
            self.nodes[parent].setdefault("children", []).append(i)
        elif root:
            self.roots.append(i)
        return i

    def part(self, name, geom, color, parent, t=None, r=None, s=None, **mk):
        return self.node(name, self.mesh(geom, self.material(color, **mk), name), t, r, s, parent=parent)

    def animation(self, name, channels):
        """channels: list of (node, path, times, values)"""
        samplers, chans = [], []
        for node, path, times, values in channels:
            ti = self._acc(np.asarray(times, np.float32), "SCALAR", minmax=True)
            typ = "VEC4" if path == "rotation" else "VEC3"
            vo = self._acc(np.asarray(values, np.float32), typ)
            samplers.append({"input": ti, "output": vo, "interpolation": "LINEAR"})
            chans.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})
        self.anims.append({"name": name, "samplers": samplers, "channels": chans})

    def save(self, path):
        g = {"asset": {"version": "2.0", "generator": "magic-solids-lab generator"},
             "scene": 0, "scenes": [{"nodes": self.roots}], "nodes": self.nodes,
             "meshes": self.meshes, "materials": self.materials, "accessors": self.accessors,
             "bufferViews": self.views, "buffers": [{"byteLength": len(self.bin)}]}
        if self.anims:
            g["animations"] = self.anims
        js = json.dumps(g, separators=(',', ':')).encode()
        while len(js) % 4:
            js += b' '
        b = bytes(self.bin)
        while len(b) % 4:
            b += b'\0'
        total = 12 + 8 + len(js) + 8 + len(b)
        with open(path, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, total))
            f.write(struct.pack('<II', len(js), 0x4E4F534A) + js)
            f.write(struct.pack('<II', len(b), 0x004E4942) + b)


# ---------------- geometry ----------------
def _merge(parts):
    P, N, I, o = [], [], [], 0
    for p, n, i in parts:
        P.append(p); N.append(n); I.append(i + o); o += len(p)
    return np.vstack(P), np.vstack(N), np.vstack(I)


def quad(c, u, v, n):
    c, u, v = map(np.asarray, (c, u, v))
    p = np.array([c - u - v, c + u - v, c + u + v, c - u + v], float)
    nn = np.tile(np.asarray(n, float), (4, 1))
    # make winding CCW w.r.t. n
    if np.dot(np.cross(u, v), n) > 0:
        i = np.array([[0, 1, 2], [0, 2, 3]])
    else:
        i = np.array([[0, 2, 1], [0, 3, 2]])
    return p, nn, i


def box(w, h, d, center=(0, 0, 0)):
    cx, cy, cz = center
    hx, hy, hz = w / 2, h / 2, d / 2
    f = []
    for ax in range(3):
        for sgn in (1, -1):
            n = [0, 0, 0]; n[ax] = sgn
            c = [cx, cy, cz]; c[ax] += sgn * [hx, hy, hz][ax]
            a1, a2 = [(1, 2), (0, 2), (0, 1)][ax]
            u = [0, 0, 0]; u[a1] = [hx, hy, hz][a1]
            v = [0, 0, 0]; v[a2] = [hx, hy, hz][a2]
            f.append(quad(c, u, v, n))
    return _merge(f)


def box_faces(w, h, d):
    """Return dict name->(quad geom) for the 6 faces of a box centered at origin."""
    hx, hy, hz = w / 2, h / 2, d / 2
    out = {}
    names = {(0, 1): 'right', (0, -1): 'left', (1, 1): 'top', (1, -1): 'bottom', (2, 1): 'front', (2, -1): 'back'}
    for ax in range(3):
        for sgn in (1, -1):
            n = [0, 0, 0]; n[ax] = sgn
            c = [0, 0, 0]; c[ax] = sgn * [hx, hy, hz][ax]
            a1, a2 = [(1, 2), (0, 2), (0, 1)][ax]
            u = [0, 0, 0]; u[a1] = [hx, hy, hz][a1]
            v = [0, 0, 0]; v[a2] = [hx, hy, hz][a2]
            out[names[(ax, sgn)]] = quad(c, u, v, n)
    return out


def rounded_box(w, h, d, r, seg=6, center=(0, 0, 0)):
    r = min(r, w / 2, h / 2, d / 2) * 0.999
    hs = np.array([w / 2, h / 2, d / 2])
    inner = hs - r
    parts = []
    n = seg * 2 + 2
    for ax in range(3):
        for sgn in (1, -1):
            a1, a2 = [(1, 2), (0, 2), (0, 1)][ax]
            P = []
            for i in range(n + 1):
                for j in range(n + 1):
                    p = np.zeros(3)
                    p[ax] = sgn * hs[ax]
                    p[a1] = -hs[a1] + 2 * hs[a1] * i / n
                    p[a2] = -hs[a2] + 2 * hs[a2] * j / n
                    P.append(p)
            P = np.array(P)
            q = np.clip(P, -inner, inner)
            dvec = P - q
            ln = np.linalg.norm(dvec, axis=1, keepdims=True)
            ln[ln == 0] = 1
            N = dvec / ln
            pos = q + N * r + np.asarray(center)
            I = []
            for i in range(n):
                for j in range(n):
                    a = i * (n + 1) + j; b = a + 1; c = a + n + 1; d2 = c + 1
                    I += [[a, c, d2], [a, d2, b]]
            I = np.array(I)
            # fix winding
            tri = pos[I[0]]
            if np.dot(np.cross(tri[1] - tri[0], tri[2] - tri[0]), N[I[0][0]]) < 0:
                I = I[:, [0, 2, 1]]
            parts.append((pos, N, I))
    return _merge(parts)


def sphere(r, seg=24, rings=16, center=(0, 0, 0)):
    P, N = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg + 1):
            ph = 2 * math.pi * j / seg
            n = [math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)]
            N.append(n); P.append([r * x for x in n])
    I = []
    for i in range(rings):
        for j in range(seg):
            a = i * (seg + 1) + j; b = a + seg + 1
            I += [[a, a + 1, b], [b, a + 1, b + 1]]
    P = np.array(P) + np.asarray(center)
    return P, np.array(N), np.array(I)


def cylinder(r, h, seg=32, y0=0.0, caps=True, r_top=None):
    rt = r if r_top is None else r_top
    P, N, I = [], [], []
    slope = (r - rt) / h if h else 0
    for j in range(seg + 1):
        a = 2 * math.pi * j / seg
        c, s = math.cos(a), math.sin(a)
        n = np.array([c, slope, s]); n /= np.linalg.norm(n)
        P += [[r * c, y0, r * s], [rt * c, y0 + h, rt * s]]
        N += [n, n]
    for j in range(seg):
        a = 2 * j
        I += [[a, a + 1, a + 2], [a + 2, a + 1, a + 3]]
    parts = [(np.array(P), np.array(N), np.array(I))]
    if caps:
        for yy, rr, sg in ((y0, r, -1), (y0 + h, rt, 1)):
            if rr <= 0:
                continue
            p = [[0, yy, 0]] + [[rr * math.cos(2 * math.pi * j / seg), yy, rr * math.sin(2 * math.pi * j / seg)] for j in range(seg)]
            n = [[0, sg, 0]] * (seg + 1)
            ii = [[0, 1 + (j + 1) % seg, 1 + j] if sg > 0 else [0, 1 + j, 1 + (j + 1) % seg] for j in range(seg)]
            parts.append((np.array(p, float), np.array(n, float), np.array(ii)))
    return _merge(parts)


def torus(R, r, seg=48, sides=16):
    P, N, I = [], [], []
    for i in range(seg + 1):
        u = 2 * math.pi * i / seg
        for j in range(sides + 1):
            v = 2 * math.pi * j / sides
            n = [math.cos(v) * math.cos(u), math.sin(v), math.cos(v) * math.sin(u)]
            P.append([(R + r * math.cos(v)) * math.cos(u), r * math.sin(v), (R + r * math.cos(v)) * math.sin(u)])
            N.append(n)
    for i in range(seg):
        for j in range(sides):
            a = i * (sides + 1) + j; b = a + sides + 1
            I += [[a, a + 1, b], [b, a + 1, b + 1]]
    return np.array(P), np.array(N), np.array(I)


def tri(a, b, c):
    a, b, c = map(np.asarray, (a, b, c))
    n = np.cross(b - a, c - a); n = n / np.linalg.norm(n)
    return np.array([a, b, c], float), np.tile(n, (3, 1)), np.array([[0, 1, 2]])


def pyramid_faces(s, h):
    """Square pyramid, base centered at origin on y=0. Returns dict of faces."""
    k = s / 2
    A, B, C, D = [-k, 0, k], [k, 0, k], [k, 0, -k], [-k, 0, -k]
    T = [0, h, 0]
    faces = {
        'front': tri(A, B, T), 'right': tri(B, C, T), 'back': tri(C, D, T), 'left': tri(D, A, T),
        'base': _merge([tri(A, C, B), tri(A, D, C)]),
    }
    return faces, {'A': A, 'B': B, 'C': C, 'D': D, 'T': T}


def octahedron(r, h=None):
    h = h or r * 1.6
    top, bot = [0, h, 0], [0, -h, 0]
    ring = [[r, 0, 0], [0, 0, -r], [-r, 0, 0], [0, 0, r]]
    parts = []
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        parts.append(tri(a, b, top))
        parts.append(tri(b, a, bot))
    return _merge(parts)
