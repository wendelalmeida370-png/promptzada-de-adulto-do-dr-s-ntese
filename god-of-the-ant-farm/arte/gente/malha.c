/* malha.c: what the mesh of the game asks of the sculpture (malha.py builds it after cabeca.c, bracos.py after mao.c, so the field is the very same one): the skin
   alone — without hair, cloth or globe —, the bent frame where the eye, the mouth and the ear are written, rays, and the bakes. Millimetres. */

/* where a point falls in the frame of the numbers (the head unturned, unbent, of the size of the master) */
#ifndef SO_BRACO                                          /* (the arms are cut by these same tools, over mao.c: there is no bent frame there, no globe) */
void dobra(const F *p, long n, F *o) { for (long i = 0; i < n; i++) { DOBRA = o + 3 * i; campo_(p[3 * i], p[3 * i + 1], p[3 * i + 2], 0); } DOBRA = 0; }
void modos(long so_pele, long sem_globo) { SO_PELE = so_pele; SEM_GLOBO = sem_globo; }
#endif
void tabela(long i, const F *x, long n, F *y) { for (long k = 0; k < n; k++) y[k] = tb(i, x[k]); }

/* along a way from each point: the first place where the field turns from out to in (sinal 1) or from in to out (-1); -1 when it never does */
void raios(const F *p, const F *u, long n, F ate, F passo, long sinal, F *t) {
#pragma omp parallel for schedule(dynamic, 64) num_threads(2)
  for (long i = 0; i < n; i++) { const F *a = p + 3 * i, *w = u + 3 * i; F s = 0, d0 = sinal * campo_(a[0], a[1], a[2], 0), r = -1; if (d0 < 0) { t[i] = 0; continue; }
    while (s < ate) { F h = mx(mn(d0 * .6f, 3), passo), s1 = s + h, d1 = sinal * campo_(a[0] + s1 * w[0], a[1] + s1 * w[1], a[2] + s1 * w[2], 0);
      if (d1 < 0) { F lo = s, hi = s1; for (int k = 0; k < 14; k++) { F m = (lo + hi) / 2; if (sinal * campo_(a[0] + m * w[0], a[1] + m * w[1], a[2] + m * w[2], 0) < 0) hi = m; else lo = m; } r = (lo + hi) / 2; break; }
      s = s1; d0 = d1; } t[i] = r; }
}

/* the sculpture through a lens, straight from the field, no net between: for each point of a picture how far the skin is along its ray (mm; -1: nothing there), the skin's way out, how much of the
   lamp reaches it, how open it lies. o: the eye; E: the camera's right, up and back; luz: the way to the lamp, mole: how wide it is. Bundles of eight by eight go first, as far as a whole one is in
   the air; then each ray alone. What the mesh loses is measured against this, and a face is judged by it in seconds */
void retrato(const F *o, const F *E, F foc, long w, long h, F t0, F t1, const F *luz, F mole, F *S) {
  enum { B = 8 };
#pragma omp parallel for collapse(2) schedule(dynamic, 2) num_threads(2)
  for (long J = 0; J < (h + B - 1) / B; J++) for (long I = 0; I < (w + B - 1) / B; I++) { F tb = t0, larg = .72f * B / foc; int fora = 0;
#define RAIO(i, j, u) F u[3]; { F a = ((i) - w * .5f) / foc, b = (h * .5f - (j)) / foc, l = 1 / sqrtf(1 + a * a + b * b); for (int k = 0; k < 3; k++) u[k] = (a * E[k] + b * E[3 + k] - E[6 + k]) * l; }
#define EM(u, t) campo_(o[0] + (t) * u[0], o[1] + (t) * u[1], o[2] + (t) * u[2], 0)
    { RAIO(I * B + B * .5f, J * B + B * .5f, u) while (1) { F d = EM(u, tb) * .62f - larg * tb; if (d < .4f) break; tb += d; if (tb > t1) { fora = 1; break; } } }
    for (long j = J * B; j < (J + 1) * B && j < h; j++) for (long i = I * B; i < (I + 1) * B && i < w; i++) { F *s = S + 6 * (j * w + i); s[0] = -1; for (int k = 1; k < 6; k++) s[k] = 0; if (fora) continue; RAIO(i + .5f, j + .5f, u)
      F t = tb, a = tb; int bate = 0; for (int n = 0; n < 200 && t < t1; n++) { F d = EM(u, t); if (d < .012f) { if (d < 0) { F lo = a, hi = t; for (int k = 0; k < 9; k++) { F m = .5f * (lo + hi); if (EM(u, m) < 0) hi = m; else lo = m; } t = lo; } bate = 1; break; } a = t; t += mx(d * .7f, .03f); }
      if (!bate) continue; F p[3], g[3] = {0, 0, 0}, q[3]; for (int k = 0; k < 3; k++) p[k] = o[k] + t * u[k]; for (int c = 0; c < 4; c++) { F e[3] = {c == 0 || c == 3 ? .22f : -.22f, c == 1 || c == 3 ? .22f : -.22f, c == 2 || c == 3 ? .22f : -.22f}, d = campo_(p[0] + e[0], p[1] + e[1], p[2] + e[2], 0); for (int k = 0; k < 3; k++) g[k] += e[k] * d; }
      F l = 1 / mx(len3(g[0], g[1], g[2]), 1e-9f); s[0] = t; for (int k = 0; k < 3; k++) { s[1 + k] = g[k] *= l; q[k] = p[k] + .6f * g[k]; }
      F c = g[0] * luz[0] + g[1] * luz[1] + g[2] * luz[2], v = c > 0; if (c > 0) for (F r = .8f; r < 170 && v > .01f;) { F d = campo_(q[0] + r * luz[0], q[1] + r * luz[1], q[2] + r * luz[2], 0); v = mn(v, .5f + .5f * d / (mole * r)); r += cl(d * .8f, .5f, 14); } s[4] = mx(v, 0);
      static const F H[4] = {1.6f, 4.5f, 10, 20}, W[4] = {.28f, .30f, .26f, .16f}; F oc = 0; for (int k = 0; k < 4; k++) oc += W[k] * cl(1 - campo_(p[0] + H[k] * g[0], p[1] + H[k] * g[1], p[2] + H[k] * g[2], 0) / H[k], 0, 1); s[5] = 1 - oc; } }
}

/* a point laid on the skin along its own way out (so that it keeps its place over the mesh): the bakes look there. ate: how far it may go */
void prumo(F *p, const F *n, long np, F ate, F *g) {
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
  for (long i = 0; i < np; i++) { F *q = p + 3 * i; const F *w = n + 3 * i; F s = 0, d = campo_(q[0], q[1], q[2], 0); 
    F lo = 0, hi = 0, dl = d, dh = d; F dir = d > 0 ? -1 : 1; int ok = 0; for (F h = .06f; h < ate; h *= 1.5f) { hi = dir * h; dh = campo_(q[0] + hi * w[0], q[1] + hi * w[1], q[2] + hi * w[2], 0); if ((dh > 0) != (d > 0)) { ok = 1; break; } lo = hi; dl = dh; }
    if (ok) { for (int k = 0; k < 7; k++) { F m = lo + (hi - lo) * cl(dl / (dl - dh), .1f, .9f), dm = campo_(q[0] + m * w[0], q[1] + m * w[1], q[2] + m * w[2], 0); if ((dm > 0) == (dl > 0)) { lo = m; dl = dm; } else { hi = m; dh = dm; } } s = lo + (hi - lo) * cl(dl / (dl - dh), 0, 1); }
    for (int k = 0; k < 3; k++) q[k] += s * w[k]; grad(q, .16f, g + 3 * i); if (!ok) g[3 * i] = NAN; }
}

/* the skin's own numbers at a point: the mean curvature (1/mm, + where it swells), the fine hollow (0..1), how much flesh there is behind (mm) */
void medidas(const F *p, const F *n, long np, F *o) {
#pragma omp parallel for schedule(dynamic, 128) num_threads(2)
  for (long i = 0; i < np; i++) { const F *q = p + 3 * i, *w = n + 3 * i; F h = .8f, d0 = campo_(q[0], q[1], q[2], 0), L = 0, G = 0;
    for (int k = 0; k < 3; k++) { F a[3] = {q[0], q[1], q[2]}, b[3] = {q[0], q[1], q[2]}; a[k] += h; b[k] -= h; F da = campo_(a[0], a[1], a[2], 0), db = campo_(b[0], b[1], b[2], 0); L += (da + db - 2 * d0) / (h * h); G += (da - db) * (da - db) / (4 * h * h); }
    G = sqrtf(mx(G, 1e-4f)); /* (the field's own second way along the normal is not curvature: taken out) */
    { F a = campo_(q[0] + h * w[0], q[1] + h * w[1], q[2] + h * w[2], 0), b = campo_(q[0] - h * w[0], q[1] - h * w[1], q[2] - h * w[2], 0); L -= (a + b - 2 * d0) / (h * h); }
    o[3 * i] = .5f * L / G;
    F c = 0, pe = 0; static const F H[4] = {.5f, 1.f, 2.f, 3.5f}, W[4] = {.8f, 1.f, .8f, .5f}; for (int k = 0; k < 4; k++) { F d = campo_(q[0] + H[k] * w[0], q[1] + H[k] * w[1], q[2] + H[k] * w[2], 0) / mx(G, .3f); c += W[k] * cl(1 - d / H[k], 0, 1); pe += W[k]; } o[3 * i + 1] = c / pe;
    /* the flesh: straight in and four ways leaning, the harmonic middle (light goes out by the thinnest) */
    F u[3] = {fabsf(w[1]) > .8f ? 1.f : 0.f, fabsf(w[1]) > .8f ? 0.f : 1.f, 0}, a[3] = {w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]}; F l = len3(a[0], a[1], a[2]); for (int k = 0; k < 3; k++) a[k] /= l; F b[3] = {w[1] * a[2] - w[2] * a[1], w[2] * a[0] - w[0] * a[2], w[0] * a[1] - w[1] * a[0]}, soma = 0;
    for (int k = 0; k < 7; k++) { F t = k ? .62f : 0, f = k * 1.0472f, v[3]; for (int j = 0; j < 3; j++) v[j] = -w[j] * cosf(t) + sinf(t) * (cosf(f) * a[j] + sinf(f) * b[j]); F s = .8f; for (int it = 0; it < 60 && s < 40; it++) { F d = campo_(q[0] + s * v[0], q[1] + s * v[1], q[2] + s * v[2], 0); if (d > -.02f) break; s += mx(-d * .7f, .25f); } soma += 1 / mn(s, 40); }
    o[3 * i + 2] = 7 / soma; }
}

/* the sky each point sees: a pile of pictures of depth, one a direction, of the mesh itself (barro.c's way). O: seen part, weighted by the cosine; B: the way most of it comes from */
static void risca(const F *S, const int *f, long nf, long r, F *Z) {
  for (long t = 0; t < nf; t++) { const F *a = S + 3 * f[3 * t], *b = S + 3 * f[3 * t + 1], *c = S + 3 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (!(fabsf(q) > 1e-7f)) continue; q = 1 / q;
    F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > r - 1 ? r - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > r - 1 ? r - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-5f || v < -1e-5f || u + v > 1.00001f) continue; F z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); long k = j * r + i; if (z < Z[k]) Z[k] = z; } }
}
void ceu(const F *V, long nv, const int *f, long nf, const F *P_, const F *N, long np, const F *D, long nd, long res, const F *centro, F R, F folga, F *O) {
  memset(O, 0, np * sizeof(F)); F *W = calloc(np, sizeof(F));
#pragma omp parallel num_threads(2)
  { F *S = malloc(3 * nv * sizeof(F)), *Z = malloc(res * res * sizeof(F)), *o = calloc(np, sizeof(F)), *wt = calloc(np, sizeof(F));
#pragma omp for schedule(dynamic, 4)
    for (long d = 0; d < nd; d++) { const F *L = D + 3 * d; F ux = fabsf(L[1]) > .9f ? 1 : 0, uy = ux ? 0 : 1, a[3] = {uy * L[2], -ux * L[2], ux * L[1] - uy * L[0]}, l = 1 / len3(a[0], a[1], a[2]); a[0] *= l; a[1] *= l; a[2] *= l; F b[3] = {L[1] * a[2] - L[2] * a[1], L[2] * a[0] - L[0] * a[2], L[0] * a[1] - L[1] * a[0]}, e = res * .5f / R;
      for (long k = 0; k < res * res; k++) Z[k] = 1e30f;
#define PX(p, S) { F x = (p)[0] - centro[0], y = (p)[1] - centro[1], z = (p)[2] - centro[2]; (S)[0] = (x * a[0] + y * a[1] + z * a[2]) * e + res * .5f; (S)[1] = (x * b[0] + y * b[1] + z * b[2]) * e + res * .5f; (S)[2] = -(x * L[0] + y * L[1] + z * L[2]); }
      for (long i = 0; i < nv; i++) PX(V + 3 * i, S + 3 * i) risca(S, f, nf, res, Z);
      for (long i = 0; i < np; i++) { const F *n = N + 3 * i; F c = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]; if (c <= .01f) continue; wt[i] += c; F q[3], k = folga * (1.3f - c) * 1.5f, p[3] = {P_[3 * i] + n[0] * k, P_[3 * i + 1] + n[1] * k, P_[3 * i + 2] + n[2] * k}; PX(p, q) q[0] -= .5f; q[1] -= .5f; F z = q[2] - folga * .5f; long X = (long)floorf(q[0]), Y = (long)floorf(q[1]); F fx = q[0] - X, fy = q[1] - Y, m = 0;
        for (int g = 0; g < 4; g++) { long xx = X + (g & 1), yy = Y + (g >> 1); F w = ((g & 1) ? fx : 1 - fx) * ((g >> 1) ? fy : 1 - fy); m += w * ((xx < 0 || yy < 0 || xx >= res || yy >= res || Z[yy * res + xx] >= z) ? 1 : 0); } o[i] += c * m; } }
#pragma omp critical
    { for (long i = 0; i < np; i++) { O[i] += o[i]; W[i] += wt[i]; } } free(S); free(Z); free(o); free(wt); }
  for (long i = 0; i < np; i++) O[i] /= mx(W[i], 1e-6f); free(W);
}
/* the triangles of the uv into a picture: which triangle and where in it (u, v); a point outside all is -1 */
void tinta(const F *uv, const int *f, long nf, long r, int *T, F *B) {
  for (long k = 0; k < r * r; k++) T[k] = -1;
  for (long t = 0; t < nf; t++) { const F *a = uv + 2 * f[3 * t], *b = uv + 2 * f[3 * t + 1], *c = uv + 2 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (fabsf(q) < 1e-9f) continue; q = 1 / q; F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > r - 1 ? r - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > r - 1 ? r - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-4f || v < -1e-4f || u + v > 1.0001f) continue; long k = j * r + i; T[k] = t; B[2 * k] = u; B[2 * k + 1] = v; } }
}

/* the levels: points taken out one by one, each into a neighbour (so that the coarse mesh stands on points of the fine one, with their uv and their normals), the cheapest first — cheap for every
   head at once (ns shapes of the same cage), and never turning a triangle over, in space or in the uv. A point of a seam goes only along its seam, a point of the border along the border. */
typedef struct { double q[10]; } Quad;
static void qmais(Quad *a, const double *p, double w) { double x = p[0], y = p[1], z = p[2], d = p[3]; double v[10] = {x * x, x * y, x * z, x * d, y * y, y * z, y * d, z * z, z * d, d * d}; for (int i = 0; i < 10; i++) a->q[i] += w * v[i]; }
static double qval(const Quad *a, const F *p) { double x = p[0], y = p[1], z = p[2]; const double *q = a->q; return q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]; }
typedef struct { const F *V, *U; long ns, nv; int *f, *w, **l, *n, *c; Quad *Q; const F *pe; } Red;
static void nor3(const F *a, const F *b, const F *c, double *n) { double u[3], v[3]; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; v[k] = c[k] - a[k]; } n[0] = u[1] * v[2] - u[2] * v[1]; n[1] = u[2] * v[0] - u[0] * v[2]; n[2] = u[0] * v[1] - u[1] * v[0]; }
static int canto_de(const int *f, int v) { return f[0] == v ? 0 : f[1] == v ? 1 : f[2] == v ? 2 : -1; }
/* the neighbours of v: how many faces share each, whether that thread is a seam or a border */
static int volta_de(const Red *R, int v, int *nb, int *k, int *esp, int (*wv)[2], int (*wu)[2]) { int m = 0; for (int i = 0; i < R->n[v]; i++) { int t = R->l[v][i], a = canto_de(R->f + 3 * t, v); for (int e = 1; e < 3; e++) { int b = (a + e) % 3, u = R->f[3 * t + b], j = 0; while (j < m && nb[j] != u) j++; if (j == m) { nb[m] = u; k[m++] = 0; } if (k[j] < 2) { wv[j][k[j]] = R->w[3 * t + a]; wu[j][k[j]] = R->w[3 * t + b]; } k[j]++; } }
  int s = 0; for (int j = 0; j < m; j++) { esp[j] = k[j] != 2 || wv[j][0] != wv[j][1] || wu[j][0] != wu[j][1]; s += esp[j]; } return m | s << 16; }
static double melhor(const Red *R, int v, int *para, const unsigned char *trava) { enum { M = 64 }; int nb[M], k[M], esp[M], wv[M][2], wu[M][2]; *para = -1; if (trava[v] || R->n[v] > 28 || !R->n[v]) return 1e30; int r = volta_de(R, v, nb, k, esp, wv, wu), m = r & 65535, s = r >> 16; if (s != 0 && s != 2) return 1e30; double best = 1e30;
  for (int j = 0; j < m; j++) { if (s && !esp[j]) continue; int u = nb[j]; if (k[j] > 2) continue; if (s && k[j] == 2 && (wv[j][0] == wv[j][1])) continue; /* the link: only the points across the thread are shared */
    int com = 0; for (int i = 0; i < m; i++) if (i != j) { int ok = 0; for (int q = 0; q < R->n[u] && !ok; q++) ok = canto_de(R->f + 3 * R->l[u][q], nb[i]) >= 0; com += ok; } if (com != k[j]) continue;
    double c = 0; int ok = 1; for (long z = 0; z < R->ns; z++) c += qval(R->Q + z * R->nv + v, R->V + 3 * (z * R->nv + u));
    for (int i = 0; i < R->n[v] && ok; i++) { int t = R->l[v][i]; const int *f = R->f + 3 * t, *w = R->w + 3 * t; if (canto_de(f, u) >= 0) continue; int a = canto_de(f, v), g[3] = {f[0], f[1], f[2]}, h[3] = {w[0], w[1], w[2]}; g[a] = u; h[a] = k[j] == 1 || wv[j][0] == w[a] ? wu[j][0] : wu[j][1];
      const F *A = R->U + 2 * w[0], *B = R->U + 2 * w[1], *C = R->U + 2 * w[2]; double q0 = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]); A = R->U + 2 * h[0]; B = R->U + 2 * h[1]; C = R->U + 2 * h[2]; double q1 = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]); if (q0 * q1 <= 0 || fabs(q1) < 1e-7) { ok = 0; break; }
      for (long z = 0; z < R->ns; z++) { const F *V = R->V + 3 * z * R->nv; double n0[3], n1[3]; nor3(V + 3 * f[0], V + 3 * f[1], V + 3 * f[2], n0); nor3(V + 3 * g[0], V + 3 * g[1], V + 3 * g[2], n1); double l0 = sqrt(n0[0] * n0[0] + n0[1] * n0[1] + n0[2] * n0[2]), l1 = sqrt(n1[0] * n1[0] + n1[1] * n1[1] + n1[2] * n1[2]), d = n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2];
        if (l0 > .02 && d < .35 * l0 * l1) { ok = 0; break; } double e = 0; for (int b = 0; b < 3; b++) { const F *p = V + 3 * g[b], *q = V + 3 * g[(b + 1) % 3]; e += (p[0] - q[0]) * (p[0] - q[0]) + (p[1] - q[1]) * (p[1] - q[1]) + (p[2] - q[2]) * (p[2] - q[2]); } c += 2e-4 * e * e / (l1 + .02) / (R->n[v]) + 1e-5 * e; } }
    if (ok && c < best) { best = c; *para = u; } }
  return best; }
long reduz(const F *V, long ns, long nv, const F *U, int *f, int *w, long nf, const F *peso, const unsigned char *trava, const long *alvo, long na, int *S, long *SN) {
  Red R = {V, U, ns, nv, f, w, malloc(nv * sizeof(int *)), calloc(nv, sizeof(int)), calloc(nv, sizeof(int)), calloc(ns * nv, sizeof(Quad)), peso};
  for (long t = 0; t < nf; t++) for (int k = 0; k < 3; k++) R.c[f[3 * t + k]]++; for (long v = 0; v < nv; v++) { R.c[v] += 40; R.l[v] = malloc(R.c[v] * sizeof(int)); } for (long t = 0; t < nf; t++) for (int k = 0; k < 3; k++) { int v = f[3 * t + k]; R.l[v][R.n[v]++] = t; }
  for (long z = 0; z < ns; z++) for (long t = 0; t < nf; t++) { const F *P = V + 3 * z * nv; double n[3]; nor3(P + 3 * f[3 * t], P + 3 * f[3 * t + 1], P + 3 * f[3 * t + 2], n); double l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); if (l < 1e-9) continue; for (int k = 0; k < 3; k++) n[k] /= l; const F *a = P + 3 * f[3 * t]; double p[4] = {n[0], n[1], n[2], -(n[0] * a[0] + n[1] * a[1] + n[2] * a[2])}, pe = (peso[f[3 * t]] + peso[f[3 * t + 1]] + peso[f[3 * t + 2]]) / 3;
    for (int k = 0; k < 3; k++) { int A = f[3 * t + k], B = f[3 * t + (k + 1) % 3]; qmais(R.Q + z * nv + A, p, pe * l / 6);
      int viz = 0; for (int i = 0; i < R.n[A]; i++) if (R.l[A][i] != t && canto_de(f + 3 * R.l[A][i], B) >= 0) viz = 1; if (!viz) { const F *pa = P + 3 * A, *pb = P + 3 * B; double e[3] = {pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2]}, m[4] = {e[1] * n[2] - e[2] * n[1], e[2] * n[0] - e[0] * n[2], e[0] * n[1] - e[1] * n[0]}, q = sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]) + 1e-12; for (int i = 0; i < 3; i++) m[i] /= q; m[3] = -(m[0] * pa[0] + m[1] * pa[1] + m[2] * pa[2]); qmais(R.Q + z * nv + A, m, pe * q * q * .5); qmais(R.Q + z * nv + B, m, pe * q * q * .5); } } }
  double *C = malloc(nv * sizeof(double)); int *T = malloc(nv * sizeof(int)); for (long v = 0; v < nv; v++) C[v] = melhor(&R, v, T + v, trava); long vivos = nf, feito = 0, o = 0; unsigned char *m = calloc(nv, 1); int *mud = malloc(nv * sizeof(int));
  while (feito < na) {
    if (vivos <= alvo[feito]) { long c = 0; for (long t = 0; t < nf; t++) if (f[3 * t] >= 0) { for (int k = 0; k < 3; k++) S[3 * (o + c) + k] = w[3 * t + k]; c++; } SN[feito++] = c; o += c; continue; }
    long v = 0; for (long i = 1; i < nv; i++) if (C[i] < C[v]) v = i; if (C[v] > 1e29) break; int u = T[v]; { int p; double c = melhor(&R, v, &p, trava); if (p != u) { C[v] = c; T[v] = p; continue; } }
    int nb[64], k[64], esp[64], wv[64][2], wu[64][2], j = 0; volta_de(&R, v, nb, k, esp, wv, wu); while (nb[j] != u) j++;
    for (int i = 0; i < R.n[v]; i++) { int t = R.l[v][i], a = canto_de(f + 3 * t, v); if (canto_de(f + 3 * t, u) >= 0) { for (int q = 0; q < 3; q++) { int x = f[3 * t + q]; if (x == v) continue; int g = 0; for (int h = 0; h < R.n[x]; h++) if (R.l[x][h] != t) R.l[x][g++] = R.l[x][h]; R.n[x] = g; } f[3 * t] = f[3 * t + 1] = f[3 * t + 2] = -1; vivos--; continue; }
      w[3 * t + a] = k[j] == 1 || wv[j][0] == w[3 * t + a] ? wu[j][0] : wu[j][1]; f[3 * t + a] = u; if (R.n[u] >= R.c[u]) { R.c[u] *= 2; R.l[u] = realloc(R.l[u], R.c[u] * sizeof(int)); } R.l[u][R.n[u]++] = t; }
    R.n[v] = 0; C[v] = 1e30; for (long z = 0; z < ns; z++) for (int q = 0; q < 10; q++) R.Q[z * nv + u].q[q] += R.Q[z * nv + v].q[q];
    int nm = 0; for (int i = 0; i < R.n[u]; i++) for (int q = 0; q < 3; q++) { int x = f[3 * R.l[u][i] + q]; if (!m[x]) { m[x] = 1; mud[nm++] = x; } } for (int i = 0; i < nm; i++) { m[mud[i]] = 0; C[mud[i]] = melhor(&R, mud[i], T + mud[i], trava); } }
  for (long v = 0; v < nv; v++) free(R.l[v]); free(R.l); free(R.n); free(R.c); free(R.Q); free(C); free(T); free(m); free(mud); return feito;
}
