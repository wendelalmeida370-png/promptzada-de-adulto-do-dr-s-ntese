/* cabeca.c: the head as a solid field, evaluated for cabeca.py — negative inside, millimetres, the origin between the eyes, +x its left,
   +z where it looks. From the bone out: skull and face block, jaw, orbits, cheekbones; the nose's cartilages, the globes and the shells of the
   lids, the lips, the ears; the neck's cords; then what the skin does (pads, folds: lumps and swept lines given by the python); then hair
   (locks swept along the skin) and cloth. cabeca.py writes before this file the names of the numbers (P_…), of the tables (T_…). */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
#define P(n) PAR[P_##n]
static F PAR[1024];
typedef struct { F x0, dx; int n; F *v; } Tab;
static Tab TAB[64];
void poe_par(const F *p, long n) { memcpy(PAR, p, n * sizeof(F)); }
void poe_tab(long i, F x0, F dx, long n, const F *v) { free(TAB[i].v); TAB[i].v = malloc(n * sizeof(F)); memcpy(TAB[i].v, v, n * sizeof(F)); TAB[i].x0 = x0; TAB[i].dx = dx; TAB[i].n = n; }
static inline F tb(int i, F x) { const Tab *t = TAB + i; F u = (x - t->x0) / t->dx; if (u <= 0) return t->v[0]; if (u >= t->n - 1) return t->v[t->n - 1]; int k = (int)u; u -= k; return t->v[k] + (t->v[k + 1] - t->v[k]) * u; }

static inline F mx(F a, F b) { return a > b ? a : b; }
static inline F mn(F a, F b) { return a < b ? a : b; }
static inline F cl(F x, F a, F b) { return x < a ? a : x > b ? b : x; }
static inline F sst(F a, F b, F x) { F t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline F smin(F a, F b, F k) { F h = mx(k - fabsf(a - b), 0) / k; return mn(a, b) - h * h * h * k * (1.f / 6); }
static inline F smax(F a, F b, F k) { return -smin(-a, -b, k); }
static inline F len3(F x, F y, F z) { return sqrtf(x * x + y * y + z * z); }
/* an ellipsoid about the origin */
static inline F elip(F x, F y, F z, F a, F b, F c) { F k0 = len3(x / a, y / b, z / c), k1 = len3(x / (a * a), y / (b * b), z / (c * c)); return k1 < 1e-9f ? -mn(a, mn(b, c)) : k0 * (k0 - 1) / k1; }
/* a capsule whose radius goes from ra to rb */
static inline F cap(F x, F y, F z, F ax, F ay, F az, F bx, F by, F bz, F ra, F rb) { F ux = bx - ax, uy = by - ay, uz = bz - az, vx = x - ax, vy = y - ay, vz = z - az, t = cl((ux * vx + uy * vy + uz * vz) / (ux * ux + uy * uy + uz * uz), 0, 1); return len3(vx - t * ux, vy - t * uy, vz - t * uz) - (ra + (rb - ra) * t); }

/* ---- lumps of fat and hollows, and lines swept on the skin ---- */
typedef struct { F c[3], m[9], a, b; } Bola;            /* centre, the matrix that makes it round, its height on the left and on the right */
static Bola *BO; static long NBO;
void poe_bolas(const F *v, long n) { free(BO); BO = malloc(n * sizeof(Bola)); memcpy(BO, v, n * sizeof(Bola)); NBO = n; }
static F bolas(F x, F y, F z) {
  F s = 0;
  for (long i = 0; i < NBO; i++) { const Bola *b = BO + i;
    for (int l = 0; l < 2; l++) { F h = l ? b->b : b->a; if (h == 0) continue; F X = (l ? -x : x) - b->c[0], Y = y - b->c[1], Z = z - b->c[2]; const F *m = b->m;
      F u = m[6] * X + m[7] * Y + m[8] * Z, q = u * u; if (q > 7) continue; u = m[0] * X + m[1] * Y + m[2] * Z; q += u * u; if (q > 7) continue; u = m[3] * X + m[4] * Y + m[5] * Z; q += u * u; if (q > 7) continue;
      s += h * (expf(-q) - 9.119e-4f); } }
  return s;
}
#define NL 28
typedef struct { F p[NL][3], n[NL][3], a[NL], b[NL], c[3], r, wv, wb, wt, e; int k, lado; } Linha;  /* points, normals, the depth of the groove, the height of the roll beside it (positive: at the left of the way it runs) */
static Linha *LI; static long NLI;
void poe_linhas(long n) { free(LI); LI = calloc(n + 1, sizeof(Linha)); NLI = n; }
void poe_linha(long i, long k, const F *p, const F *n, const F *a, const F *b, F wv, F wb, F wt, F e, long lado) {
  Linha *l = LI + i; l->k = k; l->lado = lado; l->wv = wv; l->wb = wb; l->wt = wt; l->e = e; F c[3] = {0, 0, 0};
  for (int j = 0; j < k; j++) { for (int q = 0; q < 3; q++) { l->p[j][q] = p[3 * j + q]; l->n[j][q] = n[3 * j + q]; c[q] += p[3 * j + q] / k; } l->a[j] = a[j]; l->b[j] = b[j]; }
  F r = 0; for (int j = 0; j < k; j++) r = mx(r, len3(p[3 * j] - c[0], p[3 * j + 1] - c[1], p[3 * j + 2] - c[2])); for (int q = 0; q < 3; q++) l->c[q] = c[q]; l->r = r + 3.2f * mx(mx(wv, wb), wt);
}
static F linhas(F x0, F y, F z) {
  F s = 0;
  for (long i = 0; i < NLI; i++) { const Linha *l = LI + i;
    for (int m = 0; m < 2; m++) { if (l->lado == 1 && m) continue; if (l->lado == -1 && !m) continue; if (l->lado == 2 && m) continue; F x = m ? -x0 : x0;
      F dx = x - l->c[0], dy = y - l->c[1], dz = z - l->c[2]; if (dx * dx + dy * dy + dz * dz > l->r * l->r) continue;
      F best = 1e9, bt = 0; int bj = 0;
      for (int j = 0; j < l->k - 1; j++) { const F *A = l->p[j], *B = l->p[j + 1]; F ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = x - A[0], vy = y - A[1], vz = z - A[2], t = cl((ux * vx + uy * vy + uz * vz) / (ux * ux + uy * uy + uz * uz), 0, 1); vx -= t * ux; vy -= t * uy; vz -= t * uz; F d = vx * vx + vy * vy + vz * vz; if (d < best) { best = d; bj = j; bt = t; } }
      const F *A = l->p[bj], *B = l->p[bj + 1], *N = l->n[bj], *M = l->n[bj + 1]; F T[3] = {B[0] - A[0], B[1] - A[1], B[2] - A[2]}, n[3], v[3]; for (int q = 0; q < 3; q++) n[q] = N[q] + (M[q] - N[q]) * bt; F ln = len3(n[0], n[1], n[2]); for (int q = 0; q < 3; q++) n[q] /= ln;
      v[0] = x - A[0] - bt * T[0]; v[1] = y - A[1] - bt * T[1]; v[2] = z - A[2] - bt * T[2]; F h = v[0] * n[0] + v[1] * n[1] + v[2] * n[2]; F w[3] = {v[0] - h * n[0], v[1] - h * n[1], v[2] - h * n[2]}; F d = len3(w[0], w[1], w[2]);
      F g[3] = {n[1] * T[2] - n[2] * T[1], n[2] * T[0] - n[0] * T[2], n[0] * T[1] - n[1] * T[0]}; F sd = (w[0] * g[0] + w[1] * g[1] + w[2] * g[2]) / (len3(g[0], g[1], g[2]) * mx(d, 1e-6f));   /* -1 … 1: which side, and past the ends 0 */
      F fa = l->a[bj] + (l->a[bj + 1] - l->a[bj]) * bt, fb = l->b[bj] + (l->b[bj + 1] - l->b[bj]) * bt, fora = expf(-h * h / 200.f), e = l->e;
      s -= fa * expf(-(sqrtf(d * d + e * e) - e) / l->wv) * fora;
      if (fb != 0) { F u = d / l->wb, sb = sd * (fb > 0 ? 1 : -1); if (sb > 0) s += fabsf(fb) * sb * (1 - expf(-d / (l->wt))) * expf(-u * u) * fora; } } }
  return s;
}

/* a body turned on a wheel that is not round: at each height a front, a back, a half width, where it is widest, and how square */
static F loft(F x, F y, F z, int tf, int tb_, int tw, int tz, int tn) {
  F k0[2], gx = 0, gz = 0;
  for (int i = 0; i < 2; i++) { F Y = y + i; F w = tb(tw, Y), zc = tb(tz, Y), dz = z - zc, r = dz > 0 ? tb(tf, Y) - zc : zc - tb(tb_, Y), n = dz > 0 ? tb(tn, Y) : 2.05f; w = mx(w, 1); r = mx(r, 1); F a = fabsf(x) / w, b = fabsf(dz) / r; a = mx(a, 1e-4f); b = mx(b, 1e-4f); F pa = powf(a, n), pb = powf(b, n), s = pa + pb; k0[i] = powf(s, 1 / n); if (!i) { F q = k0[0] / s; gx = q * pa / a / w; gz = q * pb / b / r; } }
  F gy = k0[1] - k0[0]; return (k0[0] - 1) / mx(len3(gx, gy, gz), 2e-3f);
}

/* ---- the ear, in its own frame: v back, u up, w out from the head ---- */
static F orelha(F v, F u, F w) {
  static const F H[13][4] = {{-3,-3,-3.5,1.7},{-8.5,1,0,2.0},{-13.2,7.5,2.0,2.35},{-14.2,15.5,2.6,2.6},{-10.5,24,2.6,2.8},{-3,29.6,2.4,2.9},{5,29.8,2.4,2.9},{11.8,25.2,2.6,2.8},{15.6,17,2.8,2.6},{16.4,7,2.8,2.4},{14.6,-3,2.4,2.2},{11,-12,1.6,2.0},{6.6,-19.5,.6,2.0}};
  static const F A[5][4] = {{2.6,-14.5,1.4,2.3},{7.8,-9,2.0,2.5},{9.6,-1,2.4,2.7},{8,7.5,2.2,2.9},{4.6,13.5,1.6,2.6}};
  static const F A1[3][4] = {{4.6,13.5,1.6,2.6},{2.6,19,1.0,2.5},{.5,24.5,.2,2.0}}, A2[3][4] = {{4.6,13.5,1.6,2.4},{-2.5,14.6,1.0,2.0},{-9.5,13.2,.2,1.6}};
  F lo = P(orelha_lobulo);
  /* the plate: an egg, dished */
  F uu = u - 3, vv = v - 1.2f + .06f * uu, egg = elip(vv, uu, 0, 15.2f - .10f * uu * (uu < 0 ? -1 : 0), 27.f, 1e3f); F wc = -.2f + .0065f * (vv * vv + .35f * uu * uu) * .6f; F d = smax(egg, fabsf(w - wc + .6f) - 1.5f, 2.f);
  F t = 1e9; for (int i = 0; i < 12; i++) t = mn(t, cap(v, u, w, H[i][0], H[i][1], H[i][2], H[i+1][0], H[i+1][1], H[i+1][2], H[i][3], H[i+1][3])); d = smin(d, t, 2.0f);
  t = 1e9; for (int i = 0; i < 4; i++) t = smin(t, cap(v, u, w, A[i][0], A[i][1], A[i][2], A[i+1][0], A[i+1][1], A[i+1][2], A[i][3], A[i+1][3]), 1);
  for (int i = 0; i < 2; i++) { t = smin(t, cap(v, u, w, A1[i][0], A1[i][1], A1[i][2], A1[i+1][0], A1[i+1][1], A1[i+1][2], A1[i][3], A1[i+1][3]), 2); t = smin(t, cap(v, u, w, A2[i][0], A2[i][1], A2[i][2], A2[i+1][0], A2[i+1][1], A2[i+1][2], A2[i][3], A2[i+1][3]), 2); } d = smin(d, t, 3.2f);
  /* the lobe, soft */
  d = smin(d, elip(v + .6f, u + 21.5f + lo * .5f, w - .3f, 8.2f, 8.4f + lo * .6f, 3.6f), 4.5f);
  /* the bowl, and the little one over it */
  d = smax(d, -elip(v + .6f, u + 5.2f, w - 5.0f, 8.6f, 9.2f, 10.5f), 2.2f); d = smax(d, -elip(v + 3.5f, u - 7.6f, w - 3.6f, 7.0f, 4.0f, 5.2f), 1.8f);
  t = cap(v, u, w, H[0][0], H[0][1], H[0][2], H[1][0], H[1][1], H[1][2], 1.5f, 1.9f); d = smin(d, t, 1.6f);
  /* tragus, antitragus */
  d = smin(d, elip(v + 11.0f - .25f * (w - 1), u + 6.5f, w - 1.6f, 3.4f, 5.8f, 4.2f), 2.4f); d = smin(d, elip(v - 1.2f, u + 15.4f, w - 1.8f, 4.0f, 2.7f, 2.8f), 2.4f);
  return d;
}

/* ---- hair and cloth: swept locks ---- */
typedef struct { F a[3], b[3], na[3], nb[3], ra, rb, ha, hb, ta, tb; int m; } Seg;   /* two ends, the way out of the skin at each, the half width, the half thickness, how far along the lock */
typedef struct { F sulcos, fundo, fase, k; } Mecha;
static Seg *SG; static Mecha *ME; static long NSG, NME; static F GX0[3], GH = 7; static int GN[3]; static int *GI, *GL; static F SBUX;
void poe_mechas(const F *s, long ns, const F *m, long nm, F folga) {
  free(SG); free(ME); free(GI); free(GL); GI = GL = 0; SG = malloc((ns + 1) * sizeof(Seg)); ME = malloc((nm + 1) * sizeof(Mecha)); NSG = ns; NME = nm; memcpy(ME, m, nm * sizeof(Mecha)); SBUX = folga; if (!ns) return;
  F lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9};
  for (long i = 0; i < ns; i++) { const F *q = s + 19 * i; Seg *g = SG + i; memcpy(g, q, 18 * sizeof(F)); g->m = (int)q[18]; for (int k = 0; k < 3; k++) { lo[k] = mn(lo[k], mn(g->a[k], g->b[k])); hi[k] = mx(hi[k], mx(g->a[k], g->b[k])); } }
  long tot = 1; for (int k = 0; k < 3; k++) { GX0[k] = lo[k] - 26; GN[k] = (int)((hi[k] - lo[k] + 52) / GH) + 1; tot *= GN[k]; }
  GI = calloc(tot + 1, sizeof(int));
  for (int pass = 0; pass < 2; pass++) {
    if (pass) { long acc = 0; for (long c = 0; c <= tot; c++) { int t = c < tot ? GI[c] : 0; GI[c] = acc; acc += t; } GL = malloc((acc + 1) * sizeof(int)); }
    for (long i = 0; i < ns; i++) { Seg *g = SG + i; F r = mx(mx(g->ra, g->rb), mx(g->ha, g->hb)) + folga; int a[3], b[3]; for (int k = 0; k < 3; k++) { a[k] = (int)((mn(g->a[k], g->b[k]) - r - GX0[k]) / GH); b[k] = (int)((mx(g->a[k], g->b[k]) + r - GX0[k]) / GH); a[k] = a[k] < 0 ? 0 : a[k]; b[k] = b[k] >= GN[k] ? GN[k] - 1 : b[k]; }
      for (int z = a[2]; z <= b[2]; z++) for (int y = a[1]; y <= b[1]; y++) for (int x = a[0]; x <= b[0]; x++) { long c = ((long)z * GN[1] + y) * GN[0] + x; if (pass) GL[GI[c]++] = i; else GI[c]++; } }
    if (pass) { memmove(GI + 1, GI, tot * sizeof(int)); GI[0] = 0; } }
}
static F mechas(F x, F y, F z, F longe) {
  if (!NSG) return longe; int c[3] = {(int)floorf((x - GX0[0]) / GH), (int)floorf((y - GX0[1]) / GH), (int)floorf((z - GX0[2]) / GH)}; for (int k = 0; k < 3; k++) if (c[k] < 0 || c[k] >= GN[k]) return longe;
  long ci = ((long)c[2] * GN[1] + c[1]) * GN[0] + c[0]; F tot = longe; int ult = -1; F dm = longe, km = 1;
  for (int i = GI[ci]; i < GI[ci + 1]; i++) { const Seg *g = SG + GL[i]; if (g->m != ult) { if (ult >= 0) tot = smin(tot, dm, km); ult = g->m; dm = longe; km = ME[ult].k; }
    F ux = g->b[0] - g->a[0], uy = g->b[1] - g->a[1], uz = g->b[2] - g->a[2], vx = x - g->a[0], vy = y - g->a[1], vz = z - g->a[2], L2 = ux * ux + uy * uy + uz * uz, t = cl((ux * vx + uy * vy + uz * vz) / L2, 0, 1); vx -= t * ux; vy -= t * uy; vz -= t * uz;
    F r = g->ra + (g->rb - g->ra) * t, h = g->ha + (g->hb - g->ha) * t; F far = len3(vx, vy, vz) - mx(r, h); if (far > dm + 1.5f) continue;
    F nx = g->na[0] + (g->nb[0] - g->na[0]) * t, ny = g->na[1] + (g->nb[1] - g->na[1]) * t, nz = g->na[2] + (g->nb[2] - g->na[2]) * t, il = 1 / sqrtf(L2), tx = ux * il, ty = uy * il, tz = uz * il, dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; il = 1 / len3(nx, ny, nz); nx *= il; ny *= il; nz *= il;
    F bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, H = vx * nx + vy * ny + vz * nz, B = vx * bx + vy * by + vz * bz, T = vx * tx + vy * ty + vz * tz;
    F a = B / r, b = H / h, k0 = sqrtf(a * a + b * b + 1e-9f), k1 = sqrtf(a * a / (r * r) + b * b / (h * h) + 1e-12f), d = k0 * (k0 - 1) / k1; if (T != 0) d = sqrtf(mx(d, 0) * mx(d, 0) + T * T) + mn(d, 0);
    const Mecha *M = ME + ult; if (M->sulcos > 0 && d < 4 && H > -.4f * h) { F s = g->ta + (g->tb - g->ta) * t, f = M->fundo * sst(0, .12f, s) * (1 - .6f * sst(.75f, 1, s)); F q = cl(a, -1.1f, 1.1f) * M->sulcos * .5f + M->fase + .35f * sinf(s * 5.1f + M->fase * 7); q -= floorf(q); F v = 1 - fabsf(2 * q - 1); d += f * (1 - sqrtf(1 - (1 - v) * (1 - v) * .98f)) * mn(r / 3.5f, 1.2f); }
    dm = mn(dm, d); }
  if (ult >= 0) tot = smin(tot, dm, km); return tot;
}

enum { PELE = 0, OLHO = 1, CABELO = 2, PANO = 3 };

static F cranio_e_rosto(F x, F y, F z) {
  F X = fabsf(x);
  /* the skull: an egg a little square */
  F cy = y - P(cranio_y), cz = z - P(cranio_z), rz = cz > 0 ? P(cranio_f) : P(cranio_b), ry = cy > 0 ? P(cranio_a) : P(cranio_a) * 1.02f, rx = P(cranio_l) * (1 - P(cranio_ovo) * cl(cz / 100, -1, 1)); F n = 2.18f, a = mx(X / rx, 1e-4f), b = mx(fabsf(cy) / ry, 1e-4f), c = mx(fabsf(cz) / rz, 1e-4f), pa = powf(a, n), pb = powf(b, n), pc = powf(c, n), s = pa + pb + pc, k = powf(s, 1 / n), q = k / s; F d = (k - 1) / mx(len3(q * pa / a / rx, q * pb / b / ry, q * pc / c / rz), 1.5e-3f);
  /* the block of the face, cut under by the jaw's border */
  F f = loft(x, y, z, T_rosto_f, T_rosto_b, T_rosto_l, T_rosto_z, T_rosto_n); F jy = tb(T_mandibula, z), js = (tb(T_mandibula, z + 1) - jy); F under = (jy - y - P(mandibula_x) * X) / sqrtf(1 + js * js); f = smax(f, under, P(mandibula_quina)); f = smax(f, y - 34 - .12f * z, 24); d = smin(d, f, 20);
  /* brow, cheekbones, chin */
  F br = mn(cap(X, y, z, 6, P(glabela_y), P(glabela_z), 32, P(arcada_y), P(arcada_z), 8, 8), cap(X, y, z, 32, P(arcada_y), P(arcada_z), 51, P(arcada_y) - 9, 63, 8, 6)); d = smin(d, br, 11);
  d = smin(d, mn(cap(X, y, z, P(maca_x), P(maca_y), P(maca_z), P(maca_x) + 14, P(maca_y) + 5, P(maca_z) - 24, 11, 8), cap(X, y, z, P(maca_x) + 14, P(maca_y) + 5, P(maca_z) - 24, 62.5f, P(maca_y) + 8, 8, 8, 5)), 20);
  d = smin(d, elip(x, y - P(queixo_y), z - P(queixo_z), P(queixo_l), 14, 16), 13);
  /* the orbit: hollowed in the bone, its roof crisper than its floor */
  { F ox = X - P(olho_x) - 1, oy = y + 1.5f, oz = z - P(olho_z) - 21, c1 = cosf(P(orbita_giro)), s1 = sinf(P(orbita_giro)); F o = elip(ox * c1 + oz * -s1, oy, ox * s1 + oz * c1, P(orbita_l), P(orbita_a), P(orbita_f)); d = smax(d, -o, y > 0 ? 9 : 9 + mn(-y * .8f, 8)); }
  return d;
}

static F nariz(F x, F y, F z, F d) {
  F X = fabsf(x), zs = P(nariz_sub_z), yt = P(ponta_y), zt = P(ponta_z);
  F zr = tb(T_nariz_z, y), a = tb(T_nariz_a, y), s = tb(T_nariz_s, y), sl = tb(T_nariz_z, y + 1) - zr; F top = (z - zr) / sqrtf(1 + sl * sl), sd = (X - a - s * (zr - z)) / sqrtf(1 + s * s); F n = smax(top, sd, 5); n = smax(n, yt - 2 - y, 6); n = smax(n, y - 26, 8);
  F tip = elip(x, y - yt, z - (zt - P(ponta_r)), P(ponta_l), P(ponta_r) * .92f, P(ponta_r)); tip = smin(tip, len3(X - 4.0f, y - yt + .5f, z - (zt - 8.3f)) - 7.0f, 3); n = smin(n, tip, 5);
  F ys = P(nariz_sub_y), w = P(asa_x); F col = cap(X, y, z, 0, yt - 5.0f, zt - 7.5f, 0, ys - 1.0f, zs - 1, 4.2f, 4.4f); n = smin(n, col, 3.5f);
  /* the wing: a leaf that turns from the tip into the cheek */
  F ax = X - w, ay = y - P(asa_y), az = z - P(asa_z), c1 = .927f, s1 = .375f, u = ax * c1 + az * s1, v = -ax * s1 + az * c1; F wing = elip(u, ay + .10f * v, v, P(asa_e), P(asa_a), 10.0f); n = smin(n, wing, 3.0f);
  F kn = 3.2f + 8.5f * sst(yt + 6, yt + 24, y); d = smin(d, n, kn);
  /* the nostrils: drops, narrow in front, that open down and a little out */
  F nx = X - P(narina_x), ny = y - (ys - .6f), nz = z - (zs + P(narina_z)); F ca = cosf(P(narina_giro)), sa = sinf(P(narina_giro)); u = nx * ca - nz * sa * -1; v = -nx * sa + nz * ca; F e = P(narina_e) * (1 - .055f * cl(v, -6, 6)); F h = elip(u - .16f * ny, ny + .22f * v, v, e, 6.6f, P(narina_l)); d = smax(d, -h, 1.4f);
  return d;
}

/* the lips: over the arch of the teeth, one section from the fold of the chin to the nose, that thins toward the corners */
static F labios(F x, F y, F z) {
  if (z < 45) return 0; F X = fabsf(x), W = P(boca_l) + (x > 0 ? P(boca_torta) : -P(boca_torta)), t = X / W, m = sst(45, 62, z); if (t > 1.5f) return 0;
  F ys = tb(T_boca_meio, t) + P(boca_y) + (x > 0 ? 1 : -1) * P(boca_sobe) * t, yu = tb(T_boca_cima, t) + P(boca_y), yl = tb(T_boca_baixo, t) + P(boca_y), v, s, r = 0;
  if (y > ys) { v = (y - ys) / mx(yu - ys, .9f); F lo = mx(P(nariz_sub_y) - yu, 4); s = v < 1 ? v : 1 + (y - yu) / lo; r = tb(T_labio_cima, s) * tb(T_boca_vc, t); }
  else { v = (ys - y) / mx(ys - yl, .9f); s = v < 1 ? v : 1 + (yl - y) / P(sulco_mento); r = tb(T_labio_baixo, s) * tb(T_boca_vb, t); }
  F g = fabsf(y - ys), corte = tb(T_boca_corte, t); r -= corte * expf(-(sqrtf(g * g + .06f) - .245f) / .85f);
  return r * m;
}

static F pele(F x, F y, F z, int *mat, F *so) {
  F X = fabsf(x); F d = cranio_e_rosto(x, y, z); int perto = z > 30 && y > -62 && y < 40; F lado = x > 0 ? 1 : -1;
  F dl = 0; if (d < 26 && d > -26) { dl = bolas(x, y, z); d -= dl; }
  if (z > 40 && y > -60 && y < 34 && X < 40) d = nariz(x, y, z, d);
  if (z > 45 && y < -38 && y > -112) d -= labios(x, y, z);
  /* the neck and the shoulders */
  if (y < 10) { F p = loft(x, y, z, T_tronco_f, T_tronco_b, T_tronco_l, T_tronco_z, T_tronco_n);
    F sx = X, c1 = mn(cap(sx, y, z, 57, -32, -22, 40, -110, 6, P(ecm_r) + 2, P(ecm_r)), cap(sx, y, z, 40, -110, 6, 11, P(fossa_y), P(fossa_z) - 3, P(ecm_r), P(ecm_r) - 3.2f)); p = smin(p, c1, 7);
    p = smin(p, elip(X, y - P(laringe_y), z - P(laringe_z), 9, 13, 9), 9);
    c1 = mn(cap(X, y, z, 13, P(fossa_y) - 7, P(fossa_z) + 1, 90, P(fossa_y) + 4, P(fossa_z) - 24, 7.5f, 6), cap(X, y, z, 90, P(fossa_y) + 4, P(fossa_z) - 24, 160, P(fossa_y) - 2, P(fossa_z) - 58, 6, 8)); p = smin(p, c1, 10); d = smin(d, p, P(pescoco_junta)); }
  if (d < 14 && d > -14) d -= linhas(x, y, z);
  /* the eye */
  *mat = PELE; F olho = 1e3;
  if (perto && X > 4 && X < 66 && y > -26 && y < 30 && z > 45) {
    F ex = X - P(olho_x), ey = y - lado * P(olho_torto), ez = z - P(olho_z), R = P(olho_r), c1 = cosf(P(palpebra_giro)), s1 = sinf(P(palpebra_giro)), u = ex * c1 - ez * s1 * -1, w = -ex * s1 + ez * c1; u = ex * c1 + ez * s1 * 0 - ez * s1 * 0; w = ez + .12f * mx(ex, 0) ; u = ex;
    F tilt = P(olho_inclina) * ex / 15.5f, yy = ey - tilt; F yu = tb(T_palpebra_c, ex) * (1 + lado * P(olho_desigual)), yl = tb(T_palpebra_b, ex), yc = tb(T_prega_y, ex), yb = tb(T_bolsa_y, ex);
    F g = P(palpebra_e); F lid = elip(u, yy, w, R + g + P(olho_canto), R + g + .4f, R + g); d = smin(d, lid, 4.5f);
    F m = sst(0, 7, ez) * sst(36, 26, fabsf(ex));
    /* the fold over the upper lid, the bag under the lower */
    { F q = yy - yc, f = tb(T_prega_v, ex) * m; d -= f * sst(-.7f, .5f, q) * expf(-mx(q, 0) * mx(q, 0) / (P(prega_some) * P(prega_some))); d += P(prega_corte) * m * tb(T_prega_c, ex) * expf(-fabsf(q + .3f) / .8f); }
    { F q = yb - yy, f = tb(T_bolsa_v, ex) * m; d -= f * sst(0, 6, yl - 2.5f - yy) * sst(1.6f, -2.2f, q); d += tb(T_bolsa_c, ex) * m * expf(-sqrtf(q * q + .3f) / 1.6f); }
    /* the opening, with the thickness of the lids */
    F ab = mx(yy - yu, yl - yy); F ab2 = elip(ex - (P(canto_o) - P(canto_i)) / 2 , 0, 0, (P(canto_o) + P(canto_i)) / 2, 1e3f, 1e3f); ab = smax(ab, ab2, .5f); if (ez > 0) { d -= .30f * expf(-(ab - 1.3f) * (ab - 1.3f) / 1.1f) * m; d = smax(d, -ab, .7f); }
    /* the globe: its corners filled, the iris cut in the clay */
    F gx = ex, gy = ey, gz = ez, gl = len3(gx, gy, gz) - R; gl = smin(gl, elip(ex, yy, gz + .5f + .10f * ex, P(canto_o) + 1.2f, 9.2f, 8.6f), 1.5f);
    { F a = P(olhar_x) * lado, b = P(olhar_y), ox = gx - R * sinf(a), oy = gy - R * sinf(b); F r = sqrtf(ox * ox + oy * oy), ir = P(iris_r); if (gz > 0) { gl += .55f * expf(-(r - ir) * (r - ir) / .16f) + .35f * sst(ir, ir - .9f, r); F pr = P(pupila_r); F hol = sst(pr + .35f, pr - .55f, r); F qx = ox + .9f * lado * -1, qy = oy - 1.35f; hol *= sst(.75f, 1.35f, sqrtf(qx * qx + qy * qy)); gl += 1.9f * hol; } }
    { F ca = elip(ex + P(canto_i) - 2.2f, yy + .6f, gz - 6.3f, 2.2f, 1.7f, 1.9f); gl = smin(gl, ca, .8f); }
    olho = gl; if (gl < d) { *mat = OLHO; }
    d = smin(d, gl, .35f);
  }
  /* the ears */
  if (X > 48 && fabsf(z) < 60 && y > -75 && y < 45) { F s = P(orelha_t), px = (X - P(orelha_x)), py = y - P(orelha_y), pz = z - P(orelha_z), c1 = cosf(P(orelha_abre)), s1 = sinf(P(orelha_abre)); F ct = cosf(P(orelha_tomba)), st = sinf(P(orelha_tomba));
    /* z back = -v; the plate opens about its front edge */
    F v0 = -pz, w = px * c1 - v0 * s1, v1 = px * s1 + v0 * c1, v = v1 * ct - py * st, u = v1 * st + py * ct; F vs = P(orelha_l); F o = orelha(v / (s * vs) , u / s, w / s) * s * mn(vs, 1); d = smin(d, o, 3.0f); }
  *so = olho; return d;
}

static F torce(F *x, F *y, F *z) { /* no face is the same on both sides: a slow bend of the whole */
  F X = *x, Y = *y; *x = X - P(torto_x) * sinf((Y + 20) / 48.f) * sst(-10, 60, *z) ; *y = Y - P(torto_y) * tanhf(X / 40.f) * sst(0, 60, *z); return 0;
}

static F campo_(F x, F y, F z, int *mat) {
  F e = P(escala), ox; x /= e; y /= e; z /= e; torce(&x, &y, &z); int m; F d = pele(x, y, z, &m, &ox);
  F h = mechas(x, y, z, 9); if (h < d) m = CABELO; d = smin(d, h, P(cabelo_junta)); if (mat) *mat = m; return d * e;
}
void campo(const F *p, long n, F *d, int *m) {
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
  for (long i = 0; i < n; i++) { int k; d[i] = campo_(p[3 * i], p[3 * i + 1], p[3 * i + 2], &k); if (m) m[i] = k; }
}
static void grad(const F *p, F h, F *g) { for (int k = 0; k < 3; k++) { F a[3] = {p[0], p[1], p[2]}, b[3] = {p[0], p[1], p[2]}; a[k] += h; b[k] -= h; g[k] = (campo_(a[0], a[1], a[2], 0) - campo_(b[0], b[1], b[2], 0)) / (2 * h); } }
/* put points on the skin, and the skin's way out there */
void assenta(F *p, long n, F *nn, long voltas, F h) {
#pragma omp parallel for schedule(dynamic, 128) num_threads(2)
  for (long i = 0; i < n; i++) { F g[3], *q = p + 3 * i; for (int v = 0; v < voltas; v++) { grad(q, h, g); F l2 = g[0] * g[0] + g[1] * g[1] + g[2] * g[2], d = campo_(q[0], q[1], q[2], 0), s = cl(d / mx(l2, .15f), -6, 6); for (int k = 0; k < 3; k++) q[k] -= s * g[k]; } grad(q, h, g); F l = len3(g[0], g[1], g[2]); for (int k = 0; k < 3; k++) nn[3 * i + k] = g[k] / mx(l, 1e-6f); }
}

/* the skin as a net of quads, on a grid whose steps are finer where the face is. Returns the number of points; the second call takes them. */
static F *RV; static int *RF, *RM; static long RNV, RNF;
long malha(const F *gx, long nx, const F *gy, long ny, const F *gz, long nz, long *nf) {
  const int B = 6; F *D = malloc(sizeof(F) * nx * ny * nz); long N = nx * ny * nz;
#define ID(i, j, k) (((long)(k) * ny + (j)) * nx + (i))
  long bx = (nx + B - 1) / B, by = (ny + B - 1) / B, bz = (nz + B - 1) / B;
#pragma omp parallel for collapse(3) schedule(dynamic, 16) num_threads(2)
  for (long c = 0; c < bz; c++) for (long b = 0; b < by; b++) for (long a = 0; a < bx; a++) {
    long i0 = a * B, j0 = b * B, k0 = c * B, i1 = i0 + B < nx ? i0 + B : nx, j1 = j0 + B < ny ? j0 + B : ny, k1 = k0 + B < nz ? k0 + B : nz; F X = (gx[i0] + gx[i1 - 1]) / 2, Y = (gy[j0] + gy[j1 - 1]) / 2, Z = (gz[k0] + gz[k1 - 1]) / 2, r = len3(gx[i1 - 1] - X, gy[j1 - 1] - Y, gz[k1 - 1] - Z), d = campo_(X, Y, Z, 0);
    int fora = fabsf(d) > 1.7f * r + 2.5f; for (long k = k0; k < k1; k++) for (long j = j0; j < j1; j++) for (long i = i0; i < i1; i++) D[ID(i, j, k)] = fora ? d : campo_(gx[i], gy[j], gz[k], 0); }
  int *V = malloc(sizeof(int) * N); memset(V, -1, sizeof(int) * N); long cap_ = 1 << 20, nv = 0; free(RV); free(RF); free(RM); RV = malloc(cap_ * 3 * sizeof(F));
  for (long k = 0; k < nz - 1; k++) for (long j = 0; j < ny - 1; j++) for (long i = 0; i < nx - 1; i++) {
    F c[8]; int s = 0; for (int q = 0; q < 8; q++) { c[q] = D[ID(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; s |= (c[q] < 0) << q; } if (s == 0 || s == 255) continue;
    static const int E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}}; F p[3] = {0, 0, 0}; int m = 0;
    for (int e = 0; e < 12; e++) { int A = E[e][0], Q = E[e][1]; if ((c[A] < 0) == (c[Q] < 0)) continue; F t = c[A] / (c[A] - c[Q]); p[0] += (A & 1) + t * ((Q & 1) - (A & 1)); p[1] += ((A >> 1) & 1) + t * (((Q >> 1) & 1) - ((A >> 1) & 1)); p[2] += (A >> 2) + t * ((Q >> 2) - (A >> 2)); m++; }
    if (nv >= cap_) { cap_ *= 2; RV = realloc(RV, cap_ * 3 * sizeof(F)); } RV[3 * nv] = gx[i] + (gx[i + 1] - gx[i]) * p[0] / m; RV[3 * nv + 1] = gy[j] + (gy[j + 1] - gy[j]) * p[1] / m; RV[3 * nv + 2] = gz[k] + (gz[k + 1] - gz[k]) * p[2] / m; V[ID(i, j, k)] = nv++; }
  long cf = nv * 2 + 16, f = 0; RF = malloc(cf * 4 * sizeof(int));
  for (long k = 1; k < nz - 1; k++) for (long j = 1; j < ny - 1; j++) for (long i = 1; i < nx - 1; i++) { F a = D[ID(i, j, k)];
    for (int e = 0; e < 3; e++) { F b = D[ID(i + (e == 0), j + (e == 1), k + (e == 2))]; if ((a < 0) == (b < 0)) continue; int q[4];
      if (e == 0) { q[0] = V[ID(i, j - 1, k - 1)]; q[1] = V[ID(i, j, k - 1)]; q[2] = V[ID(i, j, k)]; q[3] = V[ID(i, j - 1, k)]; } else if (e == 1) { q[0] = V[ID(i - 1, j, k - 1)]; q[1] = V[ID(i - 1, j, k)]; q[2] = V[ID(i, j, k)]; q[3] = V[ID(i, j, k - 1)]; } else { q[0] = V[ID(i - 1, j - 1, k)]; q[1] = V[ID(i, j - 1, k)]; q[2] = V[ID(i, j, k)]; q[3] = V[ID(i - 1, j, k)]; }
      if (q[0] < 0 || q[1] < 0 || q[2] < 0 || q[3] < 0) continue; if (f >= cf) { cf *= 2; RF = realloc(RF, cf * 4 * sizeof(int)); } if (a < 0) { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[u]; } else { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[3 - u]; } f++; } }
  free(D); free(V); RNV = nv; RNF = f; *nf = f; return nv;
}
/* the points onto the true skin (a crease is found, not rounded), their way out and what they are */
void toma(F *v, F *n, int *m, int *f, F passo) {
  memcpy(f, RF, RNF * 4 * sizeof(int));
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
  for (long i = 0; i < RNV; i++) { F *q = RV + 3 * i, p[3] = {q[0], q[1], q[2]}, g[3]; for (int k = 0; k < 2; k++) { grad(p, .22f, g); F l2 = mx(g[0] * g[0] + g[1] * g[1] + g[2] * g[2], .3f), s = cl(campo_(p[0], p[1], p[2], 0) / l2, -passo, passo); for (int u = 0; u < 3; u++) p[u] -= s * g[u]; } for (int u = 0; u < 3; u++) p[u] = q[u] + cl(p[u] - q[u], -passo, passo);
    grad(p, .3f, g); F l = mx(len3(g[0], g[1], g[2]), 1e-6f); for (int u = 0; u < 3; u++) { v[3 * i + u] = p[u]; n[3 * i + u] = g[u] / l; } campo_(p[0], p[1], p[2], m + i); }
  free(RV); free(RF); RV = 0; RF = 0;
}
