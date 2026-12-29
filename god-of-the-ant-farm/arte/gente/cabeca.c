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
static void orelha_faz(void);
void poe_par(const F *p, long n) { orelha_faz(); memcpy(PAR, p, n * sizeof(F)); }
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
static Bola *BO; static long NBO, NBP;   /* (the last NBP belong to the neck) */
void poe_bolas(const F *v, long n, long np) { free(BO); BO = malloc(n * sizeof(Bola)); memcpy(BO, v, n * sizeof(Bola)); NBO = n - np; NBP = np; }
static F bolas(F x, F y, F z, long de, long n) {
  F s = 0;
  for (long i = de; i < de + n; i++) { const Bola *b = BO + i;
    for (int l = 0; l < 2; l++) { F h = l ? b->b : b->a; if (h == 0) continue; F X = (l ? -x : x) - b->c[0], Y = y - b->c[1], Z = z - b->c[2]; const F *m = b->m;
      F u = m[6] * X + m[7] * Y + m[8] * Z, q = u * u; if (q > 7) continue; u = m[0] * X + m[1] * Y + m[2] * Z; q += u * u; if (q > 7) continue; u = m[3] * X + m[4] * Y + m[5] * Z; q += u * u; if (q > 7) continue;
      s += h * (expf(-q) - 9.119e-4f); } }
  return s;
}
/* the cheek by its sections (cabeca.py, talha): on a plan seen from the front, how far the flesh built of lumps still is from the sections wanted; a cubic spline, the same on both sides */
static F *RL; static F RO[2], RP; static int RN[2];
void poe_relevo(const F *g, F ox, F oy, F p, long nx, long ny) { free(RL); RL = 0; if (!nx) return; RL = malloc(nx * ny * sizeof(F)); memcpy(RL, g, nx * ny * sizeof(F)); RO[0] = ox; RO[1] = oy; RP = p; RN[0] = nx; RN[1] = ny; }
static F relevo(F X, F y, F z) {
  if (!RL || z < 14) return 0; F u = (X - RO[0]) / RP, v = (y - RO[1]) / RP; if (u < 1 || v < 1 || u >= RN[0] - 2 || v >= RN[1] - 2) return 0; F beira = sst(1, 2.4f, u) * sst(1, 2.4f, v) * sst(RN[0] - 2, RN[0] - 3.4f, u) * sst(RN[1] - 2, RN[1] - 3.4f, v); int i = (int)u, j = (int)v; u -= i; v -= j;
  F A[2][4], s = 0; for (int k = 0; k < 2; k++) { F t = k ? v : u, q = 1 - t; A[k][0] = q * q * q / 6; A[k][1] = (3 * t * t * t - 6 * t * t + 4) / 6; A[k][2] = (3 * q * q * q - 6 * q * q + 4) / 6; A[k][3] = t * t * t / 6; }
  for (int b = 0; b < 4; b++) for (int a = 0; a < 4; a++) s += A[0][a] * A[1][b] * RL[(j + b - 1) * RN[0] + i + a - 1]; return s * sst(14, 34, z) * beira; }   /* (it ends in nothing at the edge of its plan: cut there, it left a hairline down the lip) */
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
      F best = 1e9, bt = 0, D2[32], TT[32]; int bj = 0;
      for (int j = 0; j < l->k - 1; j++) { const F *A = l->p[j], *B = l->p[j + 1]; F ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = x - A[0], vy = y - A[1], vz = z - A[2], t = cl((ux * vx + uy * vy + uz * vz) / (ux * ux + uy * uy + uz * uz), 0, 1); vx -= t * ux; vy -= t * uy; vz -= t * uz; F d = vx * vx + vy * vy + vz * vz; D2[j] = d; TT[j] = t; if (d < best) { best = d; bj = j; bt = t; } }
      const F *A = l->p[bj], *B = l->p[bj + 1], *N = l->n[bj], *M = l->n[bj + 1]; F T[3] = {B[0] - A[0], B[1] - A[1], B[2] - A[2]}, n[3], v[3]; for (int q = 0; q < 3; q++) n[q] = N[q] + (M[q] - N[q]) * bt; F ln = len3(n[0], n[1], n[2]); for (int q = 0; q < 3; q++) n[q] /= ln;
      v[0] = x - A[0] - bt * T[0]; v[1] = y - A[1] - bt * T[1]; v[2] = z - A[2] - bt * T[2]; F h = v[0] * n[0] + v[1] * n[1] + v[2] * n[2]; F w[3] = {v[0] - h * n[0], v[1] - h * n[1], v[2] - h * n[2]}; F d = len3(w[0], w[1], w[2]);
      F g[3] = {n[1] * T[2] - n[2] * T[1], n[2] * T[0] - n[0] * T[2], n[0] * T[1] - n[1] * T[0]}; F sd = (w[0] * g[0] + w[1] * g[1] + w[2] * g[2]) / (len3(g[0], g[1], g[2]) * mx(d, 1e-6f));   /* -1 … 1: which side, and past the ends 0 */
      /* the strength is read over a stretch of the line and not at its nearest point: at each joint it would stand still, and a roll that dies away would show a fan of steps */
      F fa = 0, fb = 0, sw = 0, fora = expf(-h * h / 200.f), e = l->e; for (int j = 0; j < l->k - 1; j++) { F q = D2[j] - best; if (q > 40) continue; q = expf(-q / 8.f); sw += q; fa += q * (l->a[j] + (l->a[j + 1] - l->a[j]) * TT[j]); fb += q * (l->b[j] + (l->b[j + 1] - l->b[j]) * TT[j]); } fa /= sw; fb /= sw;
      s -= fa * expf(-(sqrtf(d * d + e * e) - e) / l->wv) * fora;
      if (fb != 0) { F u = d / l->wb, sb = mn(1.15f * sd * (fb > 0 ? 1 : -1), 1); if (sb > 0) s += fabsf(fb) * sb * (1 - expf(-d * d / (l->wt * l->wt))) * expf(-u * u) * fora; } } }
  return s;
}

/* a body turned on a wheel that is not round: at each height a front, a back, a half width, where it is widest, and how square */
static F loft(F x, F y, F z, int tf, int tb_, int tw, int tz, int tn) {
  F k0[2], gx = 0, gz = 0;
  for (int i = 0; i < 2; i++) { F Y = y + i; F w = tb(tw, Y), zc = tb(tz, Y), dz = z - zc, r = dz > 0 ? tb(tf, Y) - zc : zc - tb(tb_, Y), n = dz > 0 ? tb(tn, Y) : 2.05f; w = mx(w, 1); r = mx(r, 1); F a = fabsf(x) / w, b = fabsf(dz) / r; a = mx(a, 1e-4f); b = mx(b, 1e-4f); F pa = powf(a, n), pb = powf(b, n), s = pa + pb; k0[i] = powf(s, 1 / n); if (!i) { F q = k0[0] / s; gx = q * pa / a / w; gz = q * pb / b / r; } }
  F gy = k0[1] - k0[0]; return (k0[0] - 1) / mx(len3(gx, gy, gz), 2e-3f);
}

/* ---- the ear, in its own frame: v back, u up, w out from the head. A leaf of cartilage two or three millimetres thick, its rim rolled, and in it a CLOSED bowl that
   bulges toward the skull behind; only the canal goes in, forward, half hidden by the tragus ---- */
typedef struct { F q[96][4]; int n; } Curva;
static Curva EC[5];
static void curva(Curva *c, const F (*k)[4], int n, int por) { c->n = 0; for (int i = 0; i < n - 1; i++) for (int j = 0; j < por; j++) { F t = (F)j / por; const F *a = k[i ? i - 1 : 0], *b = k[i], *d = k[i + 1], *e = k[i + 2 < n ? i + 2 : n - 1]; for (int q = 0; q < 4; q++) c->q[c->n][q] = .5f * (2 * b[q] + (d[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * d[q] - e[q]) * t * t + (3 * b[q] - a[q] - 3 * d[q] + e[q]) * t * t * t); c->n++; } memcpy(c->q[c->n++], k[n - 1], 4 * sizeof(F)); }
static void orelha_faz(void) {
  /* the rim: from its root in the bowl, forward and up over the canal, round the top, down the back to the lobe. The second fold: up from the little flap over the lobe, and at its top in two, a Y. The furrow between them */
  static const F H[14][4] = {{-1.4,-1.4,-8.6,1.0},{-6.0,.6,-5.6,1.4},{-10.6,4.2,-1.8,1.9},{-13.7,10,.7,2.3},{-13.5,18.4,1.7,2.6},{-9.4,26.0,2.5,2.9},{-1.4,30.4,3.0,3.1},{7.2,29.4,3.2,3.1},{13.4,23.8,3.3,3.0},{16.5,15,3.1,2.8},{16.8,5.5,2.7,2.5},{15.2,-4,2.0,2.2},{11.9,-12.6,1.2,2.0},{7.4,-19.4,.4,2.2}};
  static const F A[7][4] = {{-.6,-15.6,.9,2.1},{4.4,-13.2,1.8,2.3},{8.0,-8.4,2.7,2.5},{9.6,-1.6,3.3,2.7},{9.0,5.6,3.4,2.8},{6.8,11.4,3.0,2.8},{4.6,15.4,2.4,2.7}};
  static const F A1[3][4] = {{4.6,15.4,2.4,2.8},{2.4,20.4,1.2,3.3},{-.4,25.4,.1,2.7}}, A2[4][4] = {{4.6,15.4,2.4,2.5},{-.8,15.8,1.8,1.7},{-6.6,15.0,1.1,1.4},{-10.8,13.4,.4,1.2}};
  static const F S[6][4] = {{6.6,25.0,2.3,1.3},{9.6,22.0,2.1,1.9},{12.1,16.4,2.0,2.2},{13.0,8,1.9,2.1},{12.4,-.6,1.7,1.8},{10.0,-8.6,1.6,1.2}};
  curva(EC, H, 14, 6); curva(EC + 1, A, 7, 5); curva(EC + 2, A1, 3, 6); curva(EC + 3, A2, 4, 5); curva(EC + 4, S, 6, 6); }
static F tubo(const Curva *c, F v, F u, F w) { F b = 1e9; for (int i = 0; i < c->n - 1; i++) b = mn(b, cap(v, u, w, c->q[i][0], c->q[i][1], c->q[i][2], c->q[i+1][0], c->q[i+1][1], c->q[i+1][2], c->q[i][3], c->q[i+1][3])); return b; }
static F orelha(F v, F u, F w, F *oco) {
  w += .10f * mx(2 - u, 0);   /* (its lower half lies nearer the head) */
  F lo = P(orelha_lobulo), q = elip(v - 1, u - 2 + lo * .25f, w + 1, 22, 36 + lo * .3f, 15); if (q > 9) { *oco = 1e3f; return q; }
  /* the leaf, an egg a little dished that climbs to its rim; and the wall of the bowl: the bowl itself grown by its thickness, that swells behind toward the skull */
  F uu = u - 3.5f, vv = v - 1.6f + .05f * uu, egg = elip(vv, uu, 0, 16.2f + mn(uu, 0) * .16f, 27.f, 1e3f), wc = -.4f + .0062f * (vv * vv + .22f * uu * uu), d = smax(egg, fabsf(w - wc) - 1.3f, 1.8f);
  F o = smin(elip(v + .8f, u + 5.3f, w - 3.6f, 8.5f, 9.1f, 11.5f), elip(v + 2.0f - .22f * (u - 6), u - 7.0f, w - 3.4f, 8.4f, 6.6f, 9.6f), 4.f); d = smin(d, smax(o - 2.4f, w + .4f, 1.5f), 2.5f);
  d = smin(d, elip(v - 1.f, u - 1.f, w + 6.5f, 9.8f, 14.5f, 8.5f), 6.f);
  /* the second fold, broad and soft; then the furrow behind it and the little valley in the fork of the Y are cut, and the rim laid last, rolled over the furrow */
  F y2 = smin(tubo(EC + 1, v, u, w), smin(tubo(EC + 2, v, u, w), tubo(EC + 3, v, u, w), 1.6f), 2.2f); d = smin(d, y2, 2.4f);
  d = smax(d, -tubo(EC + 4, v, u, w), 1.6f); d = smax(d, -elip(v + 5.4f - .35f * (u - 20.f), u - 20.4f, w - 3.6f, 4.8f, 3.6f, 4.9f), 1.6f);
  d = smax(d, -o, 1.1f); d = smin(d, tubo(EC, v, u, w), .9f);
  /* the lobe: round and thick, its front grown into the cheek */
  d = smin(d, elip(v + 1.4f, u + 21.0f + lo * .45f, w - .3f + .06f * (v + 1.4f), 7.6f, 7.4f + lo * .45f, 3.5f), 4.f);
  d = smin(d, elip(v + 10.4f, u + 17.5f + lo * .30f, w + 7.f - .5f * (v + 9.8f), 4.0f, 7.0f + lo * .30f, 8.0f), 5.f);
  /* the two little flaps that close the bowl, and the notch between them; the canal goes in forward, under the first */
  F tr = elip(v + 12.6f - .45f * (w - 1), u + 5.4f + .18f * (v + 12.6f), w - .2f, 4.1f, 5.6f, 4.9f); d = smin(d, tr, 3.6f); tr = smin(tr, elip(v + .4f, u + 15.2f, w - 1.0f, 4.0f, 2.4f, 2.9f), .4f); d = smin(d, elip(v + .4f, u + 15.2f, w - 1.0f, 4.0f, 2.4f, 2.9f), 1.8f);
  F ca = cap(v, u * .8f, w, -6.6f, -4.4f, -5.0f, -13.f, -4.0f, -11.f, 2.6f, 2.2f); d = smax(d, -ca, 1.2f); *oco = smin(smax(o, -tr, 1.5f), ca, 1.f); return d;
}

/* ---- hair and cloth: swept locks ---- */
typedef struct { F a[3], b[3], na[3], nb[3], ua[3], ub[3], ra, rb, ha, hb, ta, tb; int m; } Seg;   /* two ends, the way out of the skin and the way it runs at each, the half width, the half thickness, how far along the lock */
typedef struct { F sulcos, fundo, fase, k, cai; } Mecha;   /* (cai: how deep it is filled under its middle line, down into the head: no lock hangs over a slit) */
static Seg *SG; static Mecha *ME; static long NSG, NME; static F GX0[3], GH = 7; static int GN[3]; static int *GI, *GL; static F SBUX;
void poe_mechas(const F *s, long ns, const F *m, long nm, F folga) {
  free(SG); free(ME); free(GI); free(GL); GI = GL = 0; SG = malloc((ns + 1) * sizeof(Seg)); ME = malloc((nm + 1) * sizeof(Mecha)); NSG = ns; NME = nm; memcpy(ME, m, nm * sizeof(Mecha)); SBUX = folga; if (!ns) return;
  F lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9};
  for (long i = 0; i < ns; i++) { const F *q = s + 25 * i; Seg *g = SG + i; memcpy(g, q, 24 * sizeof(F)); g->m = (int)q[24]; for (int k = 0; k < 3; k++) { lo[k] = mn(lo[k], mn(g->a[k], g->b[k])); hi[k] = mx(hi[k], mx(g->a[k], g->b[k])); } }
  long tot = 1; for (int k = 0; k < 3; k++) { GX0[k] = lo[k] - 26; GN[k] = (int)((hi[k] - lo[k] + 52) / GH) + 1; tot *= GN[k]; }
  GI = calloc(tot + 1, sizeof(int));
  for (int pass = 0; pass < 2; pass++) {
    if (pass) { long acc = 0; for (long c = 0; c <= tot; c++) { int t = c < tot ? GI[c] : 0; GI[c] = acc; acc += t; } GL = malloc((acc + 1) * sizeof(int)); }
    for (long i = 0; i < ns; i++) { Seg *g = SG + i; F r = mx(mx(g->ra, g->rb), mx(g->ha, g->hb)) + folga; int a[3], b[3]; for (int k = 0; k < 3; k++) { a[k] = (int)((mn(g->a[k], g->b[k]) - r - GX0[k]) / GH); b[k] = (int)((mx(g->a[k], g->b[k]) + r - GX0[k]) / GH); a[k] = a[k] < 0 ? 0 : a[k]; b[k] = b[k] >= GN[k] ? GN[k] - 1 : b[k]; }
      for (int z = a[2]; z <= b[2]; z++) for (int y = a[1]; y <= b[1]; y++) for (int x = a[0]; x <= b[0]; x++) { long c = ((long)z * GN[1] + y) * GN[0] + x; if (pass) GL[GI[c]++] = i; else GI[c]++; } }
    if (pass) { memmove(GI + 1, GI, tot * sizeof(int)); GI[0] = 0; } }
}
/* one lock where the point is nearest its middle line: its frame turns smoothly from end to end, so the strands run on */
static F uma_mecha(const Seg *g, F t, F x, F y, F z) {
  /* the middle line bends between its points (a curve, not a chain): the place on it nearest the point, by the way it runs there */
  F L = len3(g->b[0] - g->a[0], g->b[1] - g->a[1], g->b[2] - g->a[2]), c[3], T3[3], il; int A = g->ta < .001f, Z = g->tb > .999f;
  for (int it = 0; it < 3; it++) { F t2 = t * t, t3 = t2 * t, h1 = 2 * t3 - 3 * t2 + 1, h2 = t3 - 2 * t2 + t, h3 = 3 * t2 - 2 * t3, h4 = t3 - t2, m = 0, q = 0; for (int k = 0; k < 3; k++) { c[k] = h1 * g->a[k] + h2 * L * g->ua[k] + h3 * g->b[k] + h4 * L * g->ub[k]; T3[k] = g->ua[k] + (g->ub[k] - g->ua[k]) * t; } m = (x - c[0]) * T3[0] + (y - c[1]) * T3[1] + (z - c[2]) * T3[2]; q = T3[0] * T3[0] + T3[1] * T3[1] + T3[2] * T3[2]; if (it < 2) t = cl(t + m / (L * mx(q, .2f)), A ? 0 : -.3f, Z ? 1 : 1.3f); }
  F vx = x - c[0], vy = y - c[1], vz = z - c[2], r = g->ra + (g->rb - g->ra) * t, h = g->ha + (g->hb - g->ha) * t, tx = T3[0], ty = T3[1], tz = T3[2]; il = 1 / mx(len3(tx, ty, tz), 1e-4f); tx *= il; ty *= il; tz *= il; r = mx(r, .1f); h = mx(h, .1f);
  F nx = g->na[0] + (g->nb[0] - g->na[0]) * t, ny = g->na[1] + (g->nb[1] - g->na[1]) * t, nz = g->na[2] + (g->nb[2] - g->na[2]) * t, dt = nx * tx + ny * ty + nz * tz; nx -= dt * tx; ny -= dt * ty; nz -= dt * tz; il = 1 / mx(len3(nx, ny, nz), 1e-4f); nx *= il; ny *= il; nz *= il;
  F bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx, H = vx * nx + vy * ny + vz * nz, B = vx * bx + vy * by + vz * bz, s = g->ta + (g->tb - g->ta) * t, T = (s < .001f || s > .999f) ? vx * tx + vy * ty + vz * tz : 0;
  H = H < 0 ? mn(H + ME[g->m].cai, 0) : H; F a = B / r, b = H / h, k0 = sqrtf(a * a + b * b + 1e-9f), k1 = sqrtf(a * a / (r * r) + b * b / (h * h) + 1e-12f), d = k0 * (k0 - 1) / k1; if (T != 0) d = sqrtf(mx(d, 0) * mx(d, 0) + T * T) + mn(d, 0);
  const Mecha *M = ME + g->m; if (M->sulcos > 0 && d < 4 && H > -.5f * h) { F f = M->fundo * sst(0, .12f, s) * (1 - .6f * sst(.75f, 1, s)); F q = cl(a, -1.1f, 1.1f) * M->sulcos * .5f + M->fase + .35f * sinf(s * 5.1f + M->fase * 7); q -= floorf(q); F v = 1 - fabsf(2 * q - 1); d += f * (.5f + .5f * cosf(3.14159f * v)) * mn(r / 3.5f, 1.2f); }
  return d;
}
static F mechas(F x, F y, F z, F longe) {
  if (!NSG) return 1e3f; int c[3] = {(int)floorf((x - GX0[0]) / GH), (int)floorf((y - GX0[1]) / GH), (int)floorf((z - GX0[2]) / GH)}; for (int k = 0; k < 3; k++) if (c[k] < 0 || c[k] >= GN[k]) return longe;
  long ci = ((long)c[2] * GN[1] + c[1]) * GN[0] + c[0]; F tot = longe, best = 1e9, bt = 0; const Seg *bg = 0;
  for (int i = GI[ci]; i < GI[ci + 1]; i++) { const Seg *g = SG + GL[i]; if (bg && g->m != bg->m) { F r = mx(mx(bg->ra, bg->rb), mx(bg->ha, bg->hb)); if (sqrtf(best) - r < tot + 1.5f) tot = smin(tot, uma_mecha(bg, bt, x, y, z), ME[bg->m].k); bg = 0; best = 1e9; }
    F ux = g->b[0] - g->a[0], uy = g->b[1] - g->a[1], uz = g->b[2] - g->a[2], vx = x - g->a[0], vy = y - g->a[1], vz = z - g->a[2], t = cl((ux * vx + uy * vy + uz * vz) / mx(ux * ux + uy * uy + uz * uz, 1e-6f), 0, 1); vx -= t * ux; vy -= t * uy; vz -= t * uz; F q = vx * vx + vy * vy + vz * vz; if (q < best) { best = q; bg = g; bt = t; } }
  if (bg) tot = smin(tot, uma_mecha(bg, bt, x, y, z), ME[bg->m].k); return tot;
}

/* the combed sheet (long hair): the skull's own skin lifted by a height drawn on a plan — s across the strands, from the hairline to the back, t along them, from the
   parting to the knot. MG: where on the plan each place of the air near the skull falls (a coarse net: s, t; the half x > 0); MA: the plan of each side */
static F *MG, *MA; static F MO[3], MP, MS0, MS1; static int MN[3], MH[2];
void poe_manto(const F *g, F ox, F oy, F oz, F p, long nx, long ny, long nz, const F *a, long ns, long nt, F s0, F s1) { free(MG); free(MA); MG = MA = 0; if (!nx) return; MO[0] = ox; MO[1] = oy; MO[2] = oz; MP = p; MN[0] = nx; MN[1] = ny; MN[2] = nz; MH[0] = ns; MH[1] = nt; MS0 = s0; MS1 = s1; MG = malloc(nx * ny * nz * 2 * sizeof(F)); memcpy(MG, g, nx * ny * nz * 2 * sizeof(F)); MA = malloc(2 * ns * nt * sizeof(F)); memcpy(MA, a, 2 * ns * nt * sizeof(F)); }
static F planta(int l, F s, F t) { F u = cl((s - MS0) / (MS1 - MS0), 0, 1) * (MH[0] - 1.001f), v = cl(t, 0, 1) * (MH[1] - 1.001f); int i = (int)u, j = (int)v; u -= i; v -= j; const F *q = MA + ((long)l * MH[0] + i) * MH[1] + j; return (q[0] * (1 - v) + q[1] * v) * (1 - u) + (q[MH[1]] * (1 - v) + q[MH[1] + 1] * v) * u; }
static F manto(F x, F y, F z, F couro) {
  if (!MG || couro > 24 || couro < -12) return 1e3f; F X = fabsf(x), q[3] = {(X - MO[0]) / MP, (y - MO[1]) / MP, (z - MO[2]) / MP}, W[3][3]; int k[3];
  /* (a quadratic spline over the net: with straight steps the strands took a kink at each of its cells, and every groove a saw's edge) */
  for (int i = 0; i < 3; i++) { if (q[i] < 1 || q[i] >= MN[i] - 2) return 1e3f; k[i] = (int)(q[i] + .5f); F f = q[i] - k[i]; W[i][0] = .5f * (.5f - f) * (.5f - f); W[i][1] = .75f - f * f; W[i][2] = .5f * (.5f + f) * (.5f + f); }
  F s = 0, t = 0; for (int c = 0; c < 3; c++) for (int b = 0; b < 3; b++) { const F *g = MG + 2 * (((long)(k[2] + c - 1) * MN[1] + k[1] + b - 1) * MN[0] + k[0] - 1); for (int a = 0; a < 3; a++, g += 2) { if (g[0] < -50) return 1e3f; F w = W[0][a] * W[1][b] * W[2][c]; s += w * g[0]; t += w * g[1]; } }
  F w = cl(.5f + x / 5, 0, 1), h = w > .999f ? planta(0, s, t) : w < .001f ? planta(1, s, t) : w * planta(0, s, t) + (1 - w) * planta(1, s, t); return (couro - h) * .85f;
}

/* the short hair's mass: a coat born from NOTHING at the hairline (its first millimetres lie on the skin), thinner over the crown. T_borda: how low it comes, by the angle round the head */
static F grao(F x, F y, F z);
static F casaco(F x, F y, F z, F couro) {
  if (P(casaco_h) <= 0 || couro > 20 || couro < -10 || y < -70) return 1e3f; F f = atan2f(fabsf(x), z + 10) * 57.29578f, b = tb(T_borda, f), s = (tb(T_borda, f + 1.5f) - tb(T_borda, f - 1.5f)) / 4.4f, q = (y - b) / sqrtf(1 + s * s) + 2.4f * grao(.13f * x + 7, .13f * y, .13f * z) + .4f * grao(.4f * x, .4f * y, .4f * z);
  F t = mx(q, 0) / P(casaco_n), alto = 1 - .35f * sst(80, 104, y), h = P(casaco_h) * alto * (1 - expf(-t * sqrtf(t))) - .3f + .2f * mn(q, 0); return (couro - h) * .9f;
}

/* and no lock stands over the coat's edge: from the temple to the nape the locks sink bodily, straight down through the scalp, as they come near it (over the forehead the commas are free) */
static F mechas_na_borda(F x, F y, F z, F couro) {
  if (P(casaco_h) <= 0 || couro > 20) return mechas(x, y, z, 9); F f = atan2f(fabsf(x), z + 10) * 57.29578f, livre = sst(40, 27, f); if (livre > .999f) return mechas(x, y, z, 9);
  F s = (tb(T_borda, f + 1.5f) - tb(T_borda, f - 1.5f)) / 4.4f, q = (y - tb(T_borda, f)) / sqrtf(1 + s * s) + 3.f * grao(.14f * x + 3, .14f * y, .14f * z), a = 8 * (1 - mx(sst(-1, 17, q), livre)), l = len3(x, y - 25, z + 12) + 1e-3f;
  return mechas(x + a * x / l, y + a * (y - 25) / l, z + a * (z + 12) / l, 9); }

enum { PELE = 0, OLHO = 1, CABELO = 2, PANO = 3 };

/* the way from the middle without a crease in the middle */
static inline F ab_(F x, F e) { return sqrtf(x * x + e * e) - e; }

static F cranio_e_rosto(F x, F y, F z) {
  F X = fabsf(x), Xs = ab_(x, 7);
  /* the skull: an egg a little square */
  F cy = y - P(cranio_y), cz = z - P(cranio_z), rz = cz > 0 ? P(cranio_f) : P(cranio_b), ry = cy > 0 ? P(cranio_a) : P(cranio_a) * 1.02f, rx = P(cranio_l) * (1 - P(cranio_ovo) * cl(cz / 100, -1, 1)); F n = 2.18f, a = mx(X / rx, 1e-4f), b = mx(fabsf(cy) / ry, 1e-4f), c = mx(fabsf(cz) / rz, 1e-4f), pa = powf(a, n), pb = powf(b, n), pc = powf(c, n), s = pa + pb + pc, k = powf(s, 1 / n), q = k / s; F d = (k - 1) / mx(len3(q * pa / a / rx, q * pb / b / ry, q * pc / c / rz), 1.5e-3f);
  /* the block of the face, cut under by the jaw's border */
  F f = loft(x, y, z, T_rosto_f, T_rosto_b, T_rosto_l, T_rosto_z, T_rosto_n); F jy = tb(T_mandibula, z), js = (tb(T_mandibula, z + 1) - jy); F under = (jy - y - P(mandibula_x) * Xs) / sqrtf(1 + js * js); f = smax(f, under, P(mandibula_quina)); f = smax(f, y - 30 - .10f * z, 34); d = smin(d, f, 26);
  /* brow, cheekbones, chin */
  F br = smin(smin(cap(Xs, y, z, 2, P(glabela_y), P(glabela_z), 29, P(arcada_y), P(arcada_z), 8, 8), cap(X, y, z, 29, P(arcada_y), P(arcada_z), 48, P(arcada_y) - 8, P(arcada_fz), 8, 6.5f), 9), cap(X, y, z, 48, P(arcada_y) - 8, P(arcada_fz), P(borda_x), P(arcada_y) - 27, 57, 6.5f, 5.5f), P(borda_k)); d = smin(d, br, 12);
  d = smin(d, smin(cap(X, y, z, P(maca_x), P(maca_y), P(maca_z), P(maca_l) - 3, P(maca_y) + 5, P(maca_z) - 24, P(maca_r), 8), cap(X, y, z, P(maca_l) - 3, P(maca_y) + 5, P(maca_z) - 24, P(maca_l), P(maca_y) + 8, 8, 8, 5), 9), P(maca_junta));
  d = smin(d, elip(x, y - P(queixo_y), z - P(queixo_z), P(queixo_l), 14, 15), 18);
  /* the orbit: hollowed in the bone, its roof crisper than its floor */
  { F ox = X - P(olho_x) - 1, oy = y + 1.5f, oz = z - P(olho_z) - 21, c1 = cosf(P(orbita_giro)), s1 = sinf(P(orbita_giro)); F o = elip(ox * c1 + oz * -s1, oy, ox * s1 + oz * c1, P(orbita_l), P(orbita_a), P(orbita_f)); d = smax(d, -o, 9 + 8 * sst(2, -10, y) + 5 * sst(40, 54, X)); }
  return d;
}

static F nariz(F x, F y, F z, F d) {
  /* under the bone it leaves the middle a little; the tip half comes back */
  x -= P(nariz_desvio) * (sst(-10, -26, y) - .45f * sst(-28, -42, y)) * sst(70, 95, z);
  F X = fabsf(x), zs = P(nariz_sub_z), ys = P(nariz_sub_y), yt = P(ponta_y), zt = P(ponta_z), w = P(asa_x);
  /* the back: three widths — the root, the bone, the waist under it —, its top round, its sides running out in a hollow to the cheek. It ends OVER the ball, that alone makes the tip */
  F kq = P(nariz_quina), zr = tb(T_nariz_z, y) + .17f * (kq - 5.5f), a = tb(T_nariz_a, y), s = tb(T_nariz_s, y), sl = tb(T_nariz_z, y + 1) - zr, Xm = ab_(x, 1.2f); F top = (z - zr + Xm * Xm * P(nariz_rol)) / sqrtf(1 + sl * sl), sd = (Xm - a - s * (zr - z)) / sqrtf(1 + s * s); F n = smax(top, sd, kq); n = smax(n, yt + P(ponta_sobe) - y, 9); n = smax(n, y - 26, 8);
  /* the ball, and the two domes of its cartilage */
  F r = P(ponta_r); F tip = elip(x, y - yt, z - (zt - r), P(ponta_l), r * .92f, r); tip = smin(tip, len3(X - P(ponta_d), y - yt + .5f, z - (zt - P(ponta_dr) - 1.1f)) - P(ponta_dr), 3); n = smin(n, tip, P(ponta_k));
  /* the wing: one lobe, long, that comes out of the ball and curls into the cheek — fullest low and behind, thinner before */
  F ay = P(asa_y), az = P(asa_z), e = P(asa_e), A = P(asa_a);
  F ax = X - w + 1.4f, a3 = z - az - 1.5f, ca2 = .925f, sa2 = .38f, au = ax * ca2 + a3 * sa2, av = -ax * sa2 + a3 * ca2, ah = y - ay - .05f * av + .012f * av * av; au += .010f * av * av + .05f * mx(ah, 0) * mx(ah, 0) / 3; F asa = elip(au, ah, av, e, A, P(asa_c)); n = smin(n, asa, P(asa_k) + 4.f * sst(-.2f * A, A, ah) + 2.f * sst(2, 8, av));
  n = smin(n, cap(X, y, z, P(ponta_d) + 1.8f, yt - .3f + P(ponte_sobe), zt - r + 1.f, w - 1.2f, ay - .2f + P(ponte_sobe), az + 5.f, e * P(ponte), e * (P(ponte) - .04f)), 4);   /* (and what fills between the ball and the wing) */
  /* what stands between the nostrils: out of the ball in a curve, two millimetres lower than the rims of the wings, wider where it meets the lip */
  F yb = ys - P(columela), zm = zs + .45f * (zt - r - zs) + 1.5f, col = smin(cap(X, y, z, .5f, yt - r * .55f, zt - r - .5f, .5f, yb + 2.9f, zm, 3.6f, P(columela_l)), cap(X, y, z, .5f, yb + 2.9f, zm, 1.f, ys + 1.6f, zs - 2.5f, P(columela_l), P(columela_l) + .3f), 3); n = smin(n, col, 3.8f);
  F kn = 3.4f + 9.5f * sst(yt - 1, yt + 18, y); d = smin(d, n, kn);
  /* the nostrils: drops, narrow before and round behind, whose axes meet at the tip; a round rim, a floor that slips into the lip. What divides them is laid again over the cut */
  F nx = X - P(narina_x), nz = z - (zs + P(narina_z)), ca = cosf(P(narina_giro)), sa = sinf(P(narina_giro)), u = nx * ca + nz * sa, v = -nx * sa + nz * ca, ny = y - (ys + 1.f), fundo = P(narina_a), L = P(narina_l), E = P(narina_e); ny = ny > fundo ? ny - fundo : ny < -2.5f ? .6f * (ny + 2.5f) : 0;
  F h = cap(u - .16f * (y - ys), ny, v, 0, 0, -(L - E), 0, 0, L - E * .55f, E, E * .55f); d = smax(d, -h, 2.4f); d = smin(d, col, 2.6f);
  return d;
}

/* the bones of the face as planes, over the flesh: where the cheek turns from its front to its side — a flat oval before, a soft edge that climbs to the tragus */
static F malar(F X, F y, F z, F lado) {
  F cy = P(malar_y) + lado * .5f, u = (X - P(malar_x)) * .94f - (y - cy) * .34f, v = (X - P(malar_x)) * .34f + (y - cy) * .94f, a = u / (u > 0 ? 10.f : 16.f), b = v / (v > 0 ? P(malar_sobe) : 9.f), q = a * a + b * b;
  F frente_ = expf(-powf(q, P(malar_quina))) * sst(40, 58, z);                                          /* the oval: flat in the middle, quicker at its edge the leaner the face */
  F t = cl((P(malar_z) - z) / 52.f, 0, 1), yl = cy + 3.f + 7.f * t, h = y - yl, arco = expf(-h * h / (h > 0 ? 190.f : 60.f)) * sst(P(malar_z) + 8, P(malar_z) - 8, z) * sst(4, 24, z);   /* the ridge along the bone to the ear */
  return P(malar_h) * frente_ + P(malar_arco) * arco;
}

/* the lips: over the arch of the teeth, one section from the fold of the chin to the nose, that thins toward the corners */
static F labios(F x, F y, F z, F *vinco) {   /* vinco: how far across the line of the mouth (mm), 1e3 where there is none */
  *vinco = 1e3f; if (z < 45) return 0; F X = fabsf(x), W = P(boca_l) + (x > 0 ? P(boca_torta) : -P(boca_torta)), t = ab_(x, 2.2f) / W, m = sst(45, 62, z); if (t > 1.5f) return 0;
  F ys = tb(T_boca_meio, t) + P(boca_y) + (x > 0 ? 1 : -1) * P(boca_sobe) * t, yu = tb(T_boca_cima, t) + P(boca_y), yl = tb(T_boca_baixo, t) + P(boca_y), v, s, r = 0;
  /* two rolls that meet at one height: each turns in only in its last millimetre */
  F ru, rl, mole = .9f + P(boca_folga) * sst(.80f, 1.02f, t), a = .55f * P(boca_canto) * sst(.74f, .97f, t);   /* toward the corner each lip turns in less and less (a), over a pad that does not thin to a wire (mole) */
  { F h = smax(yu - ys, mole, 1.2f), lo = mx(P(nariz_sub_y) - ys - h, 4); v = (y - ys) / h; s = v < 1 ? a + (1 - a) * v : 1 + (y - ys - h) / lo; ru = tb(T_labio_cima, mx(s, a)) * tb(T_boca_vc, t); }
  { F h = smax(ys - yl, mole, 1.2f); v = (ys - y) / h; s = v < 1 ? a + (1 - a) * v : 1 + (ys - h - y) / P(sulco_mento); rl = tb(T_labio_baixo, mx(s, a)) * tb(T_boca_vb, t); }
  { F q = sst(-1.f, 1.f, y - ys); r = rl + (ru - rl) * q; }
  *vinco = y - ys;
  r += P(labio_fio) * expf(-(y - yu) * (y - yu) / 1.1f) * sst(1.f, .7f, t);
  return r * m * sst(1.42f, .92f, t);
}

/* unequal like a hand's work: a smooth noise over a lattice of hashed heights, -1..1 (a product of sines shows its weave in a low light) */
static F canto_(int i, int j, int k) { unsigned h = (unsigned)i * 374761393u + (unsigned)j * 668265263u + (unsigned)k * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 65535) / 32767.5f - 1; }
static F grao(F x, F y, F z) {
  int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z); F u = x - i, v = y - j, w = z - k; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); F r = 0;
  for (int c = 0; c < 8; c++) r += canto_(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2)) * ((c & 1) ? u : 1 - u) * ((c >> 1 & 1) ? v : 1 - v) * ((c >> 2) ? w : 1 - w);
  return r;
}

static F pele(F x, F y, F z, const F *o, int *mat, F *so) {   /* o: the point before the face was bent — where the lines were drawn */
  F X = fabsf(x); F d = cranio_e_rosto(x, y, z); int perto = z > 30 && y > -62 && y < 40; F lado = x > 0 ? 1 : -1;
  F dl = 0; if (d < 26 && d > -26) { dl = bolas(x, y, z, 0, NBO) + relevo(X, y, z); d -= dl; }
  if (z > 40 && y > -60 && y < 34 && X < 40) d = nariz(x, y, z, d);
  F vinco = 1e3f; if (z > 45 && y < -38 && y > -112) d -= labios(x, y, z, &vinco);
  if (y > -50 && y < 20 && X > 8 && z > 0 && d < 20 && d > -20) d -= malar(X, y, z, lado) * sst(8, 20, X);
  /* the neck and the shoulders */
  if (y < 10) { F p = loft(x, y, z, T_tronco_f, T_tronco_b, T_tronco_l, T_tronco_z, T_tronco_n);
    /* the muscle: at each height where its middle is and how thick */
    if (y < -30 && y > -190) { F ex = tb(T_ecm_x, y), ez = tb(T_ecm_z, y), dx = tb(T_ecm_x, y + 1) - ex, dz = tb(T_ecm_z, y + 1) - ez, m = (len3(X - ex, z - ez, 0) - tb(T_ecm_r, y)) / sqrtf(1 + dx * dx + dz * dz); p = smin(p, m, 7); }
    if (p < 20 && p > -20) p -= bolas(x, y, z, NBO, NBP);
    p = smin(p, elip(X, y - P(laringe_y) + .25f * (z - P(laringe_z)), z - P(laringe_z), P(laringe_l), P(laringe_a), P(laringe_l)), P(laringe_k));
    F c1 = smin(cap(X, y, z, 14 + P(clav_mole), P(fossa_y) - 7, P(fossa_z) - 1 - P(clav_mole), 58, P(fossa_y) - 3, P(fossa_z) - 13, 7.f - .3f * P(clav_mole), 5.5f), cap(X, y, z, 58, P(fossa_y) - 3, P(fossa_z) - 13, 122, P(fossa_y) - 8, P(fossa_z) - 66, 5.5f, 1.f), 3); p = smin(p, c1, 9); d = smin(d, p, P(pescoco_junta)); }
  if (d < 14 && d > -14) d -= linhas(o[0], o[1], o[2]);
  /* the line of the mouth: one furrow drawn by one curve, soft enough at its rims for the net to follow (a cut with straight walls came out as a saw), that dies in the hollow of the corner */
  if (vinco < 20 && vinco > -20 && d < 8 && d > -8) { F W = P(boca_l) + lado * P(boca_torta), t = X / W, q = vinco / .6f; d += P(boca_fundo) * sst(P(boca_fim), P(boca_fim) - .32f, t) * expf(-(sqrtf(q * q + .09f) - .3f) * (.45f + fabsf(q))); }
  /* a woman's brow: the bone's edge raised by half a millimetre that has no edge of its own, and on it hairs of two tenths that run along the arch */
  if (P(sobr_h) > 0 && X > 6 && X < 60 && y > 2 && y < 36 && z > 40 && d < 8 && d > -8) { F xx = X + (lado > 0 ? 0 : .7f), t = (xx - 9) / 46, o = (y - tb(T_sobr_y, xx) - lado * .5f) / tb(T_sobr_m, xx), env = expf(-1.6f * o * o) * sst(-.02f, .16f, t) * sst(1.02f, .66f, t);
    F fio = (y - tb(T_sobr_a, xx) + .5f * grao(.12f * x, .2f * y, 3)) * 4.4f + 1.3f * grao(.35f * x, .35f * y, 9); d -= P(sobr_h) * env * (1 + .15f * sinf(fio) * cl(.62f + 1.1f * grao(.22f * x + 3, .8f * y, 5), .1f, 1)); }
  /* the hand on the clay: nothing alive is a perfect surface */
  { F q = sst(-122, -104, y); d -= P(pele_fina) * (1.5f * grao(.17f * x, .15f * y, .17f * z) + .8f * grao(.41f * x + 9, .37f * y, .41f * z)) * q + P(pele_larga) * grao(.105f * x + 3, .085f * y, .105f * z); }
  /* the eye */
  *mat = PELE; 
  if (perto && X > 4 && X < 66 && y > -26 && y < 30 && z > 45) {
    F ex = X - P(olho_x), ey = y - lado * P(olho_torto), ez = z - P(olho_z), R = P(olho_r), c1 = cosf(P(palpebra_giro)), s1 = sinf(P(palpebra_giro)), u = ex * c1 - ez * s1 * -1, w = -ex * s1 + ez * c1; u = ex * c1 + ez * s1 * 0 - ez * s1 * 0; w = ez + .12f * mx(ex, 0) ; u = ex;
    F tilt = P(olho_inclina) * ex / 15.5f, yy = ey - tilt; F yu = tb(T_palpebra_c, ex) - lado * P(olho_desigual) * sst(17, 8, fabsf(ex)), yl = tb(T_palpebra_b, ex), yc = tb(T_prega_y, ex), yb = tb(T_bolsa_y, ex);
    F g = P(palpebra_e); F lid = elip(u, yy, w, P(canto_o) + P(olho_canto), R + g + .4f, R + g); F kl = 4.5f + 4.5f * sst(-1, -7, yy); kl += (1.2f - kl) * sst(P(palpebra_beira), .3f, yl - yy) * sst(0, -3, yy); d = smin(d, lid, kl);   /* (by its edge the lower lid is its own two millimetres and no more: fused broadly with the cheek it stood off the globe) */
    F m = sst(0, 7, ez) * sst(36, 26, fabsf(ex));
    /* the fold over the upper lid, the bag under the lower */
    { F q = yy - yc, f = tb(T_prega_v, ex) * m; d -= f * sst(-1.05f, .8f, q) * expf(-mx(q, 0) * mx(q, 0) / (P(prega_some) * P(prega_some))); d += P(prega_corte) * m * tb(T_prega_c, ex) * expf(-(sqrtf((q + .3f) * (q + .3f) + .3f) - .55f) / .95f); }
    { F q = yb + lado * P(bolsa_torta) - yy, f = tb(T_bolsa_v, ex) * m * (1 + lado * .14f); d -= f * sst(0, 6, yl - 2.0f - yy) * sst(4.5f, -4.5f, q); d += tb(T_bolsa_c, ex) * m * expf(-(sqrtf(q * q + 2.2f) - 1.5f) / 2.2f); }
    /* the opening, with the thickness of the lids: the upper one stands forward and shades the globe */
    F ab = mx(yy - yu, yl - yy); F ab2 = elip(ex - (P(canto_o) - P(canto_i)) / 2 , 0, 0, (P(canto_o) + P(canto_i)) / 2, 1e3f, 1e3f); ab = smax(ab, ab2, .5f); if (ez > 0) { F q = (yy - yu - 1.7f), t = (yl - yy - 1.2f); d -= (P(palpebra_borda) * expf(-q * q / 1.9f) + .04f * expf(-t * t / 1.6f)) * m * sst(16, 12, fabsf(ex)); d = smax(d, -ab, P(palpebra_quina)); }
    /* the globe: round from corner to corner, two millimetres inside the lids all the way; the cornea a low dome with no rim */
    F gx = ex, gy = ey, gz = ez, gl = len3(gx, gy, gz) - R; gl = smin(gl, elip(ex - .3f, yy, gz, ex > 0 ? P(canto_o) + P(olho_canto) - 1.4f : P(canto_i) + 5.6f, R + .3f, R), 1.5f);
    /* the iris is one line — a groove, twelve millimetres round — and in it a shallow dish, plain; the pupil a bean against its upper third, its roof steep, its floor
       climbing like a ramp, and from the roof hangs the bridge that is its light */
    { F a = P(olhar_x) * lado + P(olhar_l), b = P(olhar_y), ox = gx - R * sinf(a), oy = gy - R * sinf(b); F r = sqrtf(ox * ox + oy * oy), ir = P(iris_r); if (gz > 0) { gl += P(iris_risco) * expf(-(r - ir) * (r - ir) / .30f) + P(iris_fundo) * sst(ir + .1f, ir - 1.1f, r);
      /* a real hole, not a height: its walls straight, the upper one going under, its floor deep above and climbing to the iris below; the light is a smooth tooth left standing from the roof */
      F px = ox / P(pupila_l), oyb = oy - P(pupila_y) + .5f * px * px, py = oyb / P(pupila_a), pr = sqrtf(px * px + py * py) + 1e-4f, sd2 = (pr - 1) * mn(P(pupila_l), P(pupila_a)), prof = P(pupila_f) * sst(-1.9f, -.1f, py); sd2 -= .35f * sst(0, 2.f, -gl) * (py > 0); F furo = smax(sd2, -(gl + prof), .5f), dy = mn(oy - P(pupila_y) - 1.85f, 0), dente = sqrtf((ox - .75f) * (ox - .75f) + dy * dy) - P(lume_l); furo = smax(furo, -smax(dente, -gl - 2.2f, .3f), .35f); gl = smax(gl, -furo, .4f); } }
    /* the little pink of the inner corner, and the wet fold beside it */
    { F ca = elip(ex + P(canto_i) - P(carunc_x), yy + 1.2f, gz - P(caruncula), P(carunc_l), 2.7f, 2.8f); gl = smin(gl, ca, 1.4f); } gl = smax(gl, ab2 - 1.2f, .8f);
    if (gl < d) { *mat = OLHO; }
    d = smin(d, gl, .35f);
  }
  *so = d;   /* (the skull before its ears: what the hair lies on) */
  /* the ears */
  if (X > 48 && fabsf(z) < 60 && y > -75 && y < 45) { F s = P(orelha_t), px = X - P(orelha_x), py = y - P(orelha_y) - lado * .8f, pz = z - P(orelha_z), ab = P(orelha_abre) + lado * .03f, c1 = cosf(ab), s1 = sinf(ab), ct = cosf(P(orelha_tomba)), st = sinf(P(orelha_tomba));
    /* it opens about the tragus, like a door */
    F v0 = -pz, w = px * c1 - v0 * s1, v1 = px * s1 + v0 * c1 - 11 * s, v = v1 * ct - py * st, u = v1 * st + py * ct, oco; F o = orelha(v / (s * P(orelha_l)), u / s, w / s, &oco) * s; d = smax(d, -oco * s, 2.5f); d = smin(d, o, 3.2f); }
  return d;
}

/* the tunic: a shell over the shoulders with its hem open round the neck; the folds hang from one shoulder to the other, one under the other,
   and fan out on the arms. */
static F TRONCO(F x, F y, F z) { return loft(x, y, z, T_tronco_f, T_tronco_b, T_tronco_l, T_tronco_z, T_tronco_n); }
static F corpo_(F x, F y, F z) { F X = fabsf(x), p = TRONCO(x, y, z); if (p > 60 || p < -60) return p; if (P(peito) > 0) p = smin(p, elip(ab_(x, 14) - 42, y + 288, z - 24, 50, 48, P(peito)), 34); return smin(p, elip(X - P(ombro_x), y - P(ombro_y), z + 36, 74, 46, 52), 26); }
/* the folds, one by one: where (q0, across), width, depth, from where to where they run (w0, w1), how they lean, and the fork — a fold with one leaves its neighbour's place and goes its own way.
   Its upper side is long, its lower one falls quickly; the crest is narrow and the valley wide. Where two meet, the greater swallows the lesser. */
static F PRG[2][20][8]; static int NPRG[2];
void poe_pregas(long g, const F *p, long n) { NPRG[g] = n > 20 ? 20 : n; memcpy(PRG[g], p, NPRG[g] * 8 * sizeof(F)); }
static F pregas(int g, F q, F w) {
  F s = 0; for (int i = 0; i < NPRG[g]; i++) { const F *p = PRG[g][i]; F u = (q - p[0] - p[5] * w - p[6] * sst(p[7], p[7] + .5f, w)) / p[1]; if (u < -2 || u > 1.3f) continue; u /= u < 0 ? .98f : .56f; F h = p[2] * sst(p[3], p[3] + .45f, w) * sst(p[4], p[4] - .45f, w) * expf(-2.2f * u * u); s += h * h * h; }
  return cbrtf(s);
}
static F pano(F x, F y, F z, F *por_dentro, F *coberto) {
  if (y > -116) { *por_dentro = 1e3f; *coberto = -1e3f; return 1e3f; } F X = fabsf(x), p = corpo_(x, y, z); *por_dentro = p; *coberto = -1e3f; if (p > 45 || p < -45) return p;
  F gx = x - 2, E = elip(gx, mn(y - P(gola_y) + .05f * gx, 0), z - P(gola_z), P(gola_l), P(gola_a), P(gola_f)), frente = sst(-62, -14, z); *coberto = E; F xs = P(prega_xs), ys = P(prega_ys), w = (x - P(prega_x)) / xs, junto = 1 - w * w - P(prega_vv) * (ab_(w, .12f) - w * w), q = (ys - y) / mx(junto, .12f), abre = cl(1 - w * w, 0, 1), f = 0, lento = grao(.021f * x + 5, .017f * y, .02f * z);
  /* in front: the same line through both shoulders for each fold, none like its neighbour; one of them breaks and hooks */
  { F kx = (x - P(quebra_x)) / 15; q += P(prega_ladeira) * w + 5.f * lento + P(quebra) * expf(-kx * kx) * sst(46, 74, q) * sst(150, 110, q); }
  f += pregas(0, q, w) * sst(.22f, .74f, junto) * frente * powf(sst(.09f + .0021f * cl(q, 0, 170), .95f, abre), .8f) * sst(2, 26, E);
  /* behind: fewer and flatter */
  f += .8f * tb(T_prega_costas, q * .8f + 14) * (1 - frente) * sst(.2f, .9f, abre) * sst(0, 24, E);
  /* over the arm: they leave the point of the shoulder like the ribs of a fan */
  { F a = atan2f(z + 38, mx(P(ombro_y) + 40 - y, 0) + 14 + .35f * mx(X - 100, 0)), r = len3(X - 104, y - P(ombro_y) - 38, z + 38); f += tb(T_prega_braco, a + (x > 0 ? .13f : -.09f) + .10f * lento) * sst(70, 118, X) * sst(8, 60, r); }
  /* the toga: a second, heavy cloth over his left shoulder, across the breast and under the other arm. Its upper edge is one loop round the trunk (a leaning plane that sags in front); behind
     the edge one thick roll, then pleats that part from the shoulder */
  F toga = 0; if (P(toga_h) > 0) { F ax = x - P(toga_x), ay = y - P(toga_y), t = -.896f * ax - .444f * ay, s = .444f * ax - .896f * ay, r = len3(ax, ay, .5f * (z + 30)); F v = cl(t / 230, 0, 1); s += P(toga_barriga) * 4 * v * (1 - v) * (frente - .45f) + 5.f * lento; F larg = .42f + .58f * sst(10, 170, r); F u = s / larg, cobre = sst(-2.f, 2.4f, s); toga = cobre * (P(toga_h) + pregas(1, u, v) * (.3f + .7f * sst(6, 70, r)) - 1.4f + 2.4f * expf(-(s - 4.2f) * (s - 4.2f) / 9.f)) * sst(-6, 13, E); f *= 1 - cobre; }
  F hem = 2.4f * expf(-(E - 3.9f) * (E - 3.9f) / 9.f) - 1.0f * expf(-(E - 9.2f) * (E - 9.2f) / 5.f);
  hem *= 1 - sst(0, 4, toga); F d = p - P(pano_e) - f - hem - toga; return smax(d, -E, 2.4f);
}
/* the bust ends in one clean line, that sinks before the breast and climbs to the arms; under it, it is hollowed like a marble */
static F corte_do_busto(F x, F y, F z, F d, F dentro) { F u = x / 200, yc = P(busto_y) + P(busto_sobe) * u * u + .10f * mx(-z - 20, 0), c = (yc - y) * .86f; d = smax(d, c, 4.5f); F h = smax(dentro + 11, y - P(busto_y) - 78, 22); return smax(d, -h, 4.5f); }

static F torce(F *x, F *y, F *z) { /* no face is the same on both sides: a slow bend of the whole */
  F X = *x, Y = *y; *x = X - P(torto_x) * sinf((Y + 20) / 48.f) * sst(-10, 60, *z) ; *y = Y - P(torto_y) * tanhf(X / 40.f) * sst(0, 60, *z); return 0;
}

static F campo_(F x, F y, F z, int *mat) {
  F e = P(escala), ox; x /= e; y /= e; z /= e; F o[3] = {x, y, z}; torce(&x, &y, &z);
  /* the head is turned on the trunk and leans a little: the trunk goes the other way, more and more down the neck */
  { F u = sst(-66, -176, y); if (u > 0) { F a = P(giro) * u, c = cosf(a), s = sinf(a), X = x, Z = z + 30; x = X * c + Z * s; z = -X * s + Z * c - 30; a = P(tomba) * u; c = cosf(a); s = sinf(a); X = x; F Y = y + 118; x = X * c - Y * s; y = X * s + Y * c - 118; } }
y -= P(ombros_sobem) * sst(-112, -166, y);   /* the shoulders lifted, the neck shortened */
  int m; F d = pele(x, y, z, o, &m, &ox);
  F h = 1e3f; if (P(calvo) < .5f) h = smin(smin(mechas_na_borda(o[0], o[1], o[2], ox), casaco(o[0], o[1], o[2], ox), 1.4f), manto(o[0], o[1], o[2], ox), 1.2f); if (h < d) m = CABELO; d = smin(d, h, P(cabelo_junta)); if (y < -112) { F de, co; h = pano(x, y, z, &de, &co); if (co > 5) d = mx(d, mn(de + 1.2f, d + .5f * (co - 5) * (1 - sst(9, 20, de)) * sst(-116, -134, y)));   /* (under the cloth nothing comes through; a chin over the breast is not under it) */ if (h < d) m = PANO; d = smin(d, h, 1.6f); d = corte_do_busto(x, y, z, d, de); } if (mat) *mat = m; return d * e;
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
#define DE(i, j, k, e) (V[ID(i, j, k)] + ((W[ID(i, j, k)] >> 2 * (e)) & 3))  /* the point of a cell on the wall that crosses its edge e */
  long bx = (nx + B - 1) / B, by = (ny + B - 1) / B, bz = (nz + B - 1) / B;
#pragma omp parallel for collapse(3) schedule(dynamic, 16) num_threads(2)
  for (long c = 0; c < bz; c++) for (long b = 0; b < by; b++) for (long a = 0; a < bx; a++) {
    long i0 = a * B, j0 = b * B, k0 = c * B, i1 = i0 + B < nx ? i0 + B : nx, j1 = j0 + B < ny ? j0 + B : ny, k1 = k0 + B < nz ? k0 + B : nz; F X = (gx[i0] + gx[i1 - 1]) / 2, Y = (gy[j0] + gy[j1 - 1]) / 2, Z = (gz[k0] + gz[k1 - 1]) / 2, r = len3(gx[i1 - 1] - X, gy[j1 - 1] - Y, gz[k1 - 1] - Z), d = campo_(X, Y, Z, 0);
    int fora = fabsf(d) > 1.7f * r + 2.5f; for (long k = k0; k < k1; k++) for (long j = j0; j < j1; j++) for (long i = i0; i < i1; i++) D[ID(i, j, k)] = fora ? d : campo_(gx[i], gy[j], gz[k], 0); }
  int *V = malloc(sizeof(int) * N), *W = calloc(N, sizeof(int)); memset(V, -1, sizeof(int) * N); long cap_ = 1 << 20, nv = 0; free(RV); free(RF); free(RM); RV = malloc(cap_ * 3 * sizeof(F));
  for (long k = 0; k < nz - 1; k++) for (long j = 0; j < ny - 1; j++) for (long i = 0; i < nx - 1; i++) {
    F c[8]; int s = 0; for (int q = 0; q < 8; q++) { c[q] = D[ID(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; s |= (c[q] < 0) << q; } if (s == 0 || s == 255) continue;
    static const int E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}}, K[6][4] = {{0,1,3,2},{4,5,7,6},{0,1,5,4},{2,3,7,6},{0,2,6,4},{1,3,7,5}}, KE[6][4] = {{0,5,1,4},{2,7,3,6},{0,9,2,8},{1,11,3,10},{4,10,6,8},{5,11,7,9}};
    /* two walls that pass through one cell have a point each (with one for both they stood glued along an edge, and no weaving unfolds that): the crossings are strung face by face, and where a face
       is crossed four times the field at its middle says which of the two goes through, the clay or the air */
    int g[12]; for (int e = 0; e < 12; e++) g[e] = e;
    for (int h = 0; h < 6; h++) { const int *o = K[h], *u = KE[h]; int cr = 0; for (int t = 0; t < 4; t++) cr += (c[o[t]] < 0) != (c[o[(t + 1) & 3]] < 0); if (!cr) continue; int meio = 0;
      if (cr == 4) { F x = 0, y = 0, z = 0; for (int t = 0; t < 4; t++) { x += gx[i + (o[t] & 1)]; y += gy[j + ((o[t] >> 1) & 1)]; z += gz[k + (o[t] >> 2)]; } meio = campo_(x / 4, y / 4, z / 4, 0) < 0; }
      int q0 = -1; for (int t = 0; t < 4; t++) { int A, Q; if (cr == 4) { if ((c[o[t]] < 0) == meio) continue; A = u[(t + 3) & 3]; Q = u[t]; } else { if ((c[o[t]] < 0) == (c[o[(t + 1) & 3]] < 0)) continue; if (q0 < 0) { q0 = u[t]; continue; } A = q0; Q = u[t]; } A = g[A]; Q = g[Q]; for (int e = 0; e < 12; e++) if (g[e] == Q) g[e] = A; } }
    int nc = 0; V[ID(i, j, k)] = nv;
    for (int r = 0; r < 12; r++) { F p[3] = {0, 0, 0}; int m = 0;
      for (int e = 0; e < 12; e++) { int A = E[e][0], Q = E[e][1]; if (g[e] != r || (c[A] < 0) == (c[Q] < 0)) continue; F t = c[A] / (c[A] - c[Q]); p[0] += (A & 1) + t * ((Q & 1) - (A & 1)); p[1] += ((A >> 1) & 1) + t * (((Q >> 1) & 1) - ((A >> 1) & 1)); p[2] += (A >> 2) + t * ((Q >> 2) - (A >> 2)); m++; if (nc) W[ID(i, j, k)] |= nc << 2 * e; }
      if (!m) continue; if (nv >= cap_) { cap_ *= 2; RV = realloc(RV, cap_ * 3 * sizeof(F)); } RV[3 * nv] = gx[i] + (gx[i + 1] - gx[i]) * p[0] / m; RV[3 * nv + 1] = gy[j] + (gy[j + 1] - gy[j]) * p[1] / m; RV[3 * nv + 2] = gz[k] + (gz[k + 1] - gz[k]) * p[2] / m; nv++; nc++; } }
  long cf = nv * 2 + 16, f = 0; RF = malloc(cf * 4 * sizeof(int));
  for (long k = 1; k < nz - 1; k++) for (long j = 1; j < ny - 1; j++) for (long i = 1; i < nx - 1; i++) { F a = D[ID(i, j, k)];
    for (int e = 0; e < 3; e++) { F b = D[ID(i + (e == 0), j + (e == 1), k + (e == 2))]; if ((a < 0) == (b < 0)) continue; int q[4];
      if (e == 0) { q[0] = DE(i, j - 1, k - 1, 3); q[1] = DE(i, j, k - 1, 2); q[2] = DE(i, j, k, 0); q[3] = DE(i, j - 1, k, 1); } else if (e == 1) { q[0] = DE(i - 1, j, k - 1, 7); q[1] = DE(i - 1, j, k, 5); q[2] = DE(i, j, k, 4); q[3] = DE(i, j, k - 1, 6); } else { q[0] = DE(i - 1, j - 1, k, 11); q[1] = DE(i, j - 1, k, 10); q[2] = DE(i, j, k, 8); q[3] = DE(i - 1, j, k, 9); }
      if (q[0] < 0 || q[1] < 0 || q[2] < 0 || q[3] < 0) continue; if (f >= cf) { cf *= 2; RF = realloc(RF, cf * 4 * sizeof(int)); } if (a < 0) { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[u]; } else { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[3 - u]; } f++; } }
  free(D); free(V); free(W); RNV = nv; RNF = f; *nf = f; return nv;
}
/* the points onto the true skin (a crease is found, not rounded), their way out and what they are */
void toma(F *v, F *n, int *m, int *f, F passo, long voltas) {
  memcpy(f, RF, RNF * 4 * sizeof(int));
  /* the net drawn tight: each point toward the middle of its neighbours and back on the skin, so that an edge runs smooth and not in steps */
  { F *S = malloc(RNV * 3 * sizeof(F)); int *C = malloc(RNV * sizeof(int)); F *O = malloc(RNV * 3 * sizeof(F)); memcpy(O, RV, RNV * 3 * sizeof(F));
    for (int it = 0; it < voltas; it++) { memset(S, 0, RNV * 3 * sizeof(F)); memset(C, 0, RNV * sizeof(int)); for (long i = 0; i < RNF; i++) for (int e = 0; e < 4; e++) { int a = RF[4 * i + e], b = RF[4 * i + ((e + 1) & 3)]; for (int u = 0; u < 3; u++) { S[3 * a + u] += RV[3 * b + u]; S[3 * b + u] += RV[3 * a + u]; } C[a]++; C[b]++; }
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
      for (long i = 0; i < RNV; i++) { F p[3], g[3]; if (!C[i]) continue; for (int u = 0; u < 3; u++) p[u] = RV[3 * i + u] + .5f * (S[3 * i + u] / C[i] - RV[3 * i + u]); grad(p, .3f, g); F l2 = mx(g[0] * g[0] + g[1] * g[1] + g[2] * g[2], .4f), s = cl(campo_(p[0], p[1], p[2], 0) / l2, -passo, passo); for (int u = 0; u < 3; u++) RV[3 * i + u] = O[3 * i + u] + cl(p[u] - s * g[u] - O[3 * i + u], -1.3f * passo, 1.3f * passo); } }
    free(S); free(C); free(O); }
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
  for (long i = 0; i < RNV; i++) { F *q = RV + 3 * i, p[3] = {q[0], q[1], q[2]}, g[3]; for (int k = 0; k < 1; k++) { grad(p, .22f, g); F l2 = mx(g[0] * g[0] + g[1] * g[1] + g[2] * g[2], .3f), s = cl(campo_(p[0], p[1], p[2], 0) / l2, -passo, passo); for (int u = 0; u < 3; u++) p[u] -= s * g[u]; } for (int u = 0; u < 3; u++) p[u] = q[u] + cl(p[u] - q[u], -passo, passo);
    grad(p, .3f, g); F l = mx(len3(g[0], g[1], g[2]), 1e-6f); for (int u = 0; u < 3; u++) { v[3 * i + u] = p[u]; n[3 * i + u] = g[u] / l; } campo_(p[0], p[1], p[2], m + i); }
  free(RV); free(RF); RV = 0; RF = 0;
}
