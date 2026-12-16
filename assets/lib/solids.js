/* مختبر المجسمات السحري – محرّك رسم المجسمات (SVG، بلا مكتبات خارجية)
   Solids: cube / cuboid / square pyramid. Modes: faces, vertices, edges. Drag to rotate. */

export const C = {
  bg: '#EFECFC', lav: '#9875DC', tur: '#A8DDD5', sky: '#C5DDF5', cream: '#FAF8F3', ink: '#51416F', gold: '#EBC66B',
  lavL: '#C9B8F0', lavXL: '#E3DBF8', turD: '#3FB3A0', skyD: '#5B9BD5', solid: '#DCD3F5',
};
export const FACE_COLORS = ['#9875DC', '#6FC7B8', '#8FBBEA', '#B9A3EA', '#A8DDD5', '#C5DDF5'];
export const EDGE_COLORS = { top: C.lav, bottom: C.skyD, side: C.turD, base: C.skyD, lateral: C.lav };
export const VERTEX_COLORS = { top: C.lav, bottom: C.turD, base: C.turD, apex: C.lav };
const AR = ['٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩'];
export const ar = (n) => String(n).replace(/[0-9]/g, (d) => AR[d]);
const NS = 'http://www.w3.org/2000/svg';

/* ---------------- geometry ---------------- */
export function cuboid(w = 1, h = 1, d = 1, xShift = 0) {
  const x = w / 2, y = h / 2, z = d / 2;
  const V = [[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z], [-x, y, -z], [x, y, -z], [x, y, z], [-x, y, z]]
    .map((p) => [p[0] + xShift, p[1], p[2]]);
  const F = [[4, 7, 6, 5], [0, 1, 2, 3], [1, 5, 6, 2], [0, 3, 7, 4], [3, 2, 6, 7], [0, 4, 5, 1]]; // top,bottom,right,left,front,back
  const faceNames = ['top', 'bottom', 'right', 'left', 'front', 'back'];
  const vGroup = (i) => (i >= 4 ? 'top' : 'bottom');
  return finish({ kind: 'cuboid', V, F, faceNames, vGroup, eGroup: (a, b) => (a >= 4 && b >= 4 ? 'top' : a < 4 && b < 4 ? 'bottom' : 'side') });
}
export const cube = (a = 1) => cuboid(a, a, a);
export function pyramid(s = 1, h = 1) {
  const k = s / 2, y0 = -h / 2;
  const V = [[-k, y0, -k], [k, y0, -k], [k, y0, k], [-k, y0, k], [0, y0 + h, 0]];
  const F = [[0, 1, 2, 3], [3, 2, 4], [2, 1, 4], [1, 0, 4], [0, 3, 4]];
  return finish({ kind: 'pyramid', V, F, faceNames: ['base', 'front', 'right', 'back', 'left'],
    vGroup: (i) => (i === 4 ? 'apex' : 'base'), eGroup: (a, b) => (a < 4 && b < 4 ? 'base' : 'lateral') });
}
function finish(s) {
  // edges with adjacent faces
  const map = new Map();
  s.F.forEach((f, fi) => f.forEach((a, i) => {
    const b = f[(i + 1) % f.length], key = a < b ? a + '-' + b : b + '-' + a;
    if (!map.has(key)) map.set(key, { a: Math.min(a, b), b: Math.max(a, b), faces: [] });
    map.get(key).faces.push(fi);
  }));
  s.E = [...map.values()].map((e) => ({ ...e, group: s.eGroup(e.a, e.b) }));
  // make sure faces wind outward
  const c = s.V.reduce((m, p) => [m[0] + p[0] / s.V.length, m[1] + p[1] / s.V.length, m[2] + p[2] / s.V.length], [0, 0, 0]);
  s.F = s.F.map((f) => { const n = normal(f.map((i) => s.V[i])); const fc = cen(f.map((i) => s.V[i]));
    return dot(n, sub(fc, c)) < 0 ? [...f].reverse() : f; });
  s.counts = { faces: s.F.length, vertices: s.V.length, edges: s.E.length };
  return s;
}
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const cen = (P) => P.reduce((m, p) => [m[0] + p[0] / P.length, m[1] + p[1] / P.length, m[2] + p[2] / P.length], [0, 0, 0]);
function normal(P) { const n = cross(sub(P[1], P[0]), sub(P[2], P[0])); const l = Math.hypot(...n) || 1; return n.map((v) => v / l); }

/* ---------------- color helpers ---------------- */
function shade(hex, k) {
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, g = (n >> 8) & 255, b = n & 255;
  const f = (v) => Math.max(0, Math.min(255, Math.round(k >= 1 ? v + (255 - v) * (k - 1) : v * k)));
  return '#' + [f(r), f(g), f(b)].map((v) => v.toString(16).padStart(2, '0')).join('');
}
function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}

/* ---------------- Stage ----------------
   items: [{ solid, x, y, size, label, opts:{mode:'faces'|'none', faceNumbers, explode, vertexGroups:Set, edgeGroups:Set,
             xray, highlightFace} }] */
export class Stage {
  constructor(svg, { width = 640, height = 360, yaw = -0.6, pitch = 0.42, draggable = true } = {}) {
    this.svg = svg; this.W = width; this.H = height; this.yaw = yaw; this.pitch = pitch; this.items = [];
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
    svg.classList.add('stage-svg');
    if (draggable) this._drag();
  }
  add(item) { item.opts = { ...(item.opts || {}) }; this.items.push(item); return item; }
  clear() { this.items = []; }
  _drag() {
    let p = null;
    this.svg.addEventListener('pointerdown', (e) => { p = [e.clientX, e.clientY, this.yaw, this.pitch]; this.svg.setPointerCapture(e.pointerId); this.onInteract?.(); });
    this.svg.addEventListener('pointermove', (e) => {
      if (!p) return; const r = this.svg.getBoundingClientRect(); const k = 4.2 / Math.max(r.width, 1);
      this.yaw = p[2] - (e.clientX - p[0]) * k; this.pitch = Math.max(-1.2, Math.min(1.25, p[3] + (e.clientY - p[1]) * k)); this.draw();
    });
    const up = () => { p = null; }; this.svg.addEventListener('pointerup', up); this.svg.addEventListener('pointercancel', up);
  }
  project(p, it) {
    const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    let x = p[0] * cy + p[2] * sy, z = -p[0] * sy + p[2] * cy, y = p[1];
    const y2 = y * cp - z * sp, z2 = y * sp + z * cp;
    const persp = 1 / (1 - z2 * 0.08);
    return [it.x + x * it.size * persp, it.y - y2 * it.size * persp, z2];
  }
  rotN(n) {
    const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    let x = n[0] * cy + n[2] * sy, z = -n[0] * sy + n[2] * cy, y = n[1];
    return [x, y * cp - z * sp, y * sp + z * cp];
  }
  draw() {
    const svg = this.svg; while (svg.firstChild) svg.removeChild(svg.firstChild);
    const defs = el('defs', {}, svg);
    const fl = el('filter', { id: 'glow', x: '-50%', y: '-50%', width: '200%', height: '200%' }, defs);
    el('feGaussianBlur', { stdDeviation: '3.5' }, fl);
    for (const it of this.items) this._drawItem(it);
  }
  _drawItem(it) {
    const s = it.solid, o = it.opts, g = el('g', { class: 'solid' }, this.svg);
    if (o.onClick) { g.style.cursor = 'pointer'; g.addEventListener('click', o.onClick); }
    const light = [0.35, 0.8, 0.5];
    const ex = o.explode || 0;
    const faces = s.F.map((f, fi) => {
      const P3 = f.map((i) => s.V[i]); const n = normal(P3);
      const off = n.map((v) => v * ex * 0.45);
      const P = P3.map((p) => this.project([p[0] + off[0], p[1] + off[1], p[2] + off[2]], it));
      const nr = this.rotN(n); const depth = P.reduce((m, p) => m + p[2], 0) / P.length;
      return { fi, P, nr, depth, front: nr[2] > 0.001, c: this.project(cen(P3).map((v, k) => v + off[k] * 1.0), it) };
    }).sort((a, b) => a.depth - b.depth);
    const xray = o.xray ?? !!(o.mode === 'faces' || o.vertexGroups?.size || o.edgeGroups?.size || o.dots || ex > 0);
    // ground shadow
    const base = s.V.map((p) => this.project([p[0], Math.min(...s.V.map((q) => q[1])), p[2]], it));
    const bx = base.map((p) => p[0]), by = base.map((p) => p[1]);
    el('ellipse', { cx: (Math.min(...bx) + Math.max(...bx)) / 2, cy: Math.max(...by) + 6, rx: (Math.max(...bx) - Math.min(...bx)) / 2 + 10, ry: 9, fill: C.ink, opacity: 0.09 }, g);
    const drawFace = (f) => {
      const lam = Math.max(0, dot(f.nr, light));
      let col = o.mode === 'faces' ? FACE_COLORS[f.fi % FACE_COLORS.length] : (o.faceColor || C.solid);
      if (o.highlightFace !== undefined && o.highlightFace !== f.fi) col = C.solid;
      if (o.faceColorsMap && o.faceColorsMap[f.fi]) col = o.faceColorsMap[f.fi];
      const fill = shade(col, 0.86 + lam * 0.3);
      const op = f.front ? (o.mode === 'faces' || !xray ? 1 : 0.78) : (xray ? (o.mode === 'faces' ? 0.55 : 0.22) : 0);
      if (op <= 0) return;
      el('polygon', { points: f.P.map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '), fill, 'fill-opacity': op,
        stroke: ex > 0 ? shade(col, 0.7) : 'none', 'stroke-width': ex > 0 ? 2 : 0, 'stroke-linejoin': 'round' }, g);
    };
    faces.filter((f) => !f.front).forEach(drawFace);
    // edges
    const vis = (e) => e.faces.some((fi) => faces.find((f) => f.fi === fi).front);
    const edgeLines = [];
    if (ex === 0) for (const e of s.E) {
      const A = this.project(s.V[e.a], it), B = this.project(s.V[e.b], it);
      const on = o.edgeGroups?.has(e.group);
      edgeLines.push({ A, B, front: vis(e), on, col: on ? EDGE_COLORS[e.group] : C.ink });
    }
    const drawEdge = (L) => {
      if (!L.front && !xray && !L.on) return;
      el('line', { x1: L.A[0], y1: L.A[1], x2: L.B[0], y2: L.B[1], stroke: L.col, 'stroke-width': L.on ? 6 : 2.2,
        'stroke-linecap': 'round', 'stroke-dasharray': L.front ? '' : '6 6', opacity: L.front ? 1 : 0.6 }, g);
    };
    edgeLines.filter((L) => !L.front).forEach(drawEdge);
    faces.filter((f) => f.front).forEach(drawFace);
    edgeLines.filter((L) => L.front).forEach(drawEdge);
    // face numbers
    if (o.faceNumbers) faces.forEach((f, k) => {
      const order = (o.faceOrder || s.F.map((_, i) => i)).indexOf(f.fi) + 1; if (!order) return;
      el('circle', { cx: f.c[0], cy: f.c[1], r: 15, fill: C.cream, opacity: f.front ? 0.95 : 0.7, stroke: C.ink, 'stroke-width': 1.5 }, g);
      const t = el('text', { x: f.c[0], y: f.c[1] + 6, 'text-anchor': 'middle', 'font-size': 18, 'font-weight': 800, fill: C.ink, opacity: f.front ? 1 : 0.75 }, g);
      t.textContent = ar(order);
    });
    // vertices
    if (o.vertexGroups?.size || o.dots) s.V.forEach((p, i) => {
      const grp = s.vGroup(i); if (o.dots ? !o.dots.includes(i) : !o.vertexGroups.has(grp)) return;
      const P = this.project(p, it); const front = faces.some((f) => f.front && s.F[f.fi].includes(i));
      const col = VERTEX_COLORS[grp];
      el('circle', { cx: P[0], cy: P[1], r: 14, fill: col, opacity: 0.35, filter: 'url(#glow)' }, g);
      el('circle', { cx: P[0], cy: P[1], r: 8, fill: col, stroke: C.cream, 'stroke-width': 2.5, opacity: front ? 1 : 0.6 }, g);
    });
    if (it.label) {
      const ys = faces.flatMap((f) => f.P.map((p) => p[1]));
      const t = el('text', { x: it.x, y: Math.max(...ys) + (it.labelGap || 32), 'text-anchor': 'middle', 'font-size': it.labelSize || 22, 'font-weight': 800, fill: C.ink, direction: 'rtl' }, g);
      t.textContent = it.label;
    }
  }
  _occluded(s, i, faces) { return faces.some((f) => f.front && !s.F[f.fi].includes(i)); }
}

/* small tween helper */
export function tween(ms, fn, done) {
  const t0 = performance.now();
  const step = (t) => { const u = Math.min(1, (t - t0) / ms); fn(u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2); if (u < 1) requestAnimationFrame(step); else done?.(); };
  requestAnimationFrame(step);
}

/* static thumbnail: returns an <svg> */
export function thumb(items, { w = 260, h = 186, yaw = -0.6, pitch = 0.42 } = {}) {
  const svg = document.createElementNS(NS, 'svg');
  const st = new Stage(svg, { width: w, height: h, yaw, pitch, draggable: false });
  items.forEach((i) => st.add(i)); st.draw();
  return svg;
}
