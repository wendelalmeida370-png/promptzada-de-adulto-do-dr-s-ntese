/* mao.c: an arm and its hand as a solid field, evaluated for mao.py — negative inside, millimetres. The python poses a skeleton (nineteen bones
   of the hand, the forearm, the upper arm) and hands over a frame for each bone; everything here is flesh round those frames, so the same arm
   closes on a mug or lies open on a table. From the inside out: the lengths of flesh round each bone, the mounds of the palm, the webs, the
   forearm that turns; then the skin's lines (tendons, veins, folds), the folds of the joints, the nails; last what the arm touches. A left
   arm: the right one is the same in a mirror. mao.py writes before this file the names of the numbers (P_…) and of the tables (T_…). */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
#define P(n) PAR[P_##n]
static F PAR[1024];
typedef struct { F x0, dx; int n; F *v; } Tab;
static Tab TAB[96];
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

/* unequal like a hand's work: a smooth noise over a lattice of hashed heights, -1..1 (a product of sines shows its weave in a low light) */
static F canto_(int i, int j, int k) { unsigned h = (unsigned)i * 374761393u + (unsigned)j * 668265263u + (unsigned)k * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 65535) / 32767.5f - 1; }
static F grao(F x, F y, F z) {
  int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z); F u = x - i, v = y - j, w = z - k; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); F r = 0;
  for (int c = 0; c < 8; c++) r += canto_(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2)) * ((c & 1) ? u : 1 - u) * ((c >> 1 & 1) ? v : 1 - v) * ((c >> 2) ? w : 1 - w);
  return r;
}

/* ---- the skeleton ---- */
typedef struct { F o[3], m[9], L; } Osso;              /* where it starts; its axes, a row each: across (toward the thumb), along, out of the back; its length */
static Osso OS[24];                                    /* 4 f + j: finger f (0 the thumb … 4 the little one), bone j from the wrist out; then the hand, the forearm, the upper arm */
enum { MAO = 20, ANTE, BRACO };
static F ES[4][3], BF[5], DOBRA[20];                   /* a ball round each finger (centre, radius); half the breadth of each at its middle joint; how far each joint is bent */
static F BOLA_F[5][4], RETO;                             /* RETO: 1 the arm hangs straight, 0 it is bent */
/* how each joint bends: the finger's middle line goes round on an arc some millimetres long, so that its back is one skin over a rounded bone and never two planes that meet in an edge.
   th: how far; l: the arc's length; R: its radius (negative: bent backward); t: where on each bone it begins */
static struct { F th, R, t, l, sg; } ARC[20];
static struct { F f[3], Y[3], a[3], m[3], n[3], C[3], W[3], R, t, l, th; } PU;      /* the wrist, that bends the same way: the forearm's flesh goes round with it into the hand */
static inline F ponto(const F *a, const F *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
void poe_ossos(const F *o, const F *b, const F *dobra) {
  for (int i = 0; i < 23; i++) { memcpy(OS[i].o, o + 13 * i, 12); memcpy(OS[i].m, o + 13 * i + 3, 36); OS[i].L = o[13 * i + 12]; } memcpy(BF, b, 20); memcpy(DOBRA, dobra, 80);
  for (int f = 0; f < 5; f++) for (int j = 1; j <= (f ? 3 : 2); j++) { int i = 4 * f + j; F a = mx(fabsf(dobra[i]), .01f), l = b[f] * (j == 1 ? P(arco_raiz) : P(arco_junta)); ARC[i].th = dobra[i]; ARC[i].l = l; ARC[i].sg = dobra[i] < 0 ? -1 : 1; ARC[i].R = ARC[i].sg * l / a; ARC[i].t = l / a * tanf(a / 2); }
  { const F *f = OS[ANTE].m + 3, *Y = OS[MAO].m + 3; F a[3] = {f[1] * Y[2] - f[2] * Y[1], f[2] * Y[0] - f[0] * Y[2], f[0] * Y[1] - f[1] * Y[0]}, e = len3(a[0], a[1], a[2]), th = atan2f(e, ponto(f, Y)); if (e < .01f) { memcpy(a, OS[ANTE].m, 12); e = 1; } PU.th = mx(th, .01f); PU.l = P(arco_pulso); PU.R = PU.l / PU.th; PU.t = PU.R * tanf(PU.th / 2);
    { F c = ponto(OS[ANTE].m + 3, OS[BRACO].m + 3); RETO = sst(cosf(1.05f), cosf(.42f), c); }
    for (int k = 0; k < 3; k++) a[k] /= e; memcpy(PU.a, a, 12); memcpy(PU.f, f, 12); memcpy(PU.Y, Y, 12);
    for (int k = 0; k < 3; k++) { int u = (k + 1) % 3, w = (k + 2) % 3; PU.m[k] = -(a[u] * f[w] - a[w] * f[u]); PU.n[k] = -(a[u] * Y[w] - a[w] * Y[u]); } for (int k = 0; k < 3; k++) { PU.W[k] = OS[ANTE].o[k] + OS[ANTE].L * f[k]; PU.C[k] = PU.W[k] - PU.t * f[k] - PU.R * PU.m[k]; } }
  for (int f = 0; f < 5; f++) { F c[3] = {0, 0, 0}, q[4][3]; int j0 = 1, n = f ? 3 : 2; for (int j = 0; j <= n; j++) { const Osso *B = OS + 4 * f + j0 + (j < n ? j : n - 1); F l = j < n ? 0 : B->L; for (int k = 0; k < 3; k++) { q[j][k] = B->o[k] + l * B->m[3 + k]; c[k] += q[j][k] / (n + 1); } }
    F r = 0; for (int j = 0; j <= n; j++) r = mx(r, len3(q[j][0] - c[0], q[j][1] - c[1], q[j][2] - c[2])); for (int k = 0; k < 3; k++) BOLA_F[f][k] = c[k]; BOLA_F[f][3] = r + 15; }
}
static inline void lo(const Osso *b, F x, F y, F z, F *q) { x -= b->o[0]; y -= b->o[1]; z -= b->o[2]; const F *m = b->m; q[0] = m[0] * x + m[1] * y + m[2] * z; q[1] = m[3] * x + m[4] * y + m[5] * z; q[2] = m[6] * x + m[7] * y + m[8] * z; }
static inline void mundo(const Osso *b, F x, F y, F z, F *q) { const F *m = b->m; for (int k = 0; k < 3; k++) q[k] = b->o[k] + m[k] * x + m[3 + k] * y + m[6 + k] * z; }

/* a cut across a limb: a flat round of half width w, a back hb and a belly hp (n: how square); the way to its edge, by its own slope */
static F FG;      /* (how fast the last cut's measure grows, per mm) */
#pragma omp threadprivate(FG)
static inline F fatia(F x, F z, F w, F hb, F hp, F nb, F np, F *kk) {
  F h = z > 0 ? hb : hp, n = z > 0 ? nb : np, a = mx(fabsf(x) / w, 1e-3f), e = mx(fabsf(z) / h, 1e-3f), an = powf(a, n - 1), en = powf(e, n - 1), k = powf(an * a + en * e, 1 / n), g = powf(k, 1 - n) * sqrtf(an * an / (w * w) + en * en / (h * h));
  if (kk) { *kk = k; FG = mx(g, 1e-3f); } return (k - 1) / mx(g, 1e-3f);
}
/* a round section on a polar plan: four half axes that change along the bone, each quarter its own */
static F torno(F x, F z, F s, int tr, int tu, int td, int tv, F n) { F w = x > 0 ? tb(tr, s) : tb(tu, s), h = z > 0 ? tb(td, s) : tb(tv, s), a = mx(fabsf(x) / w, 1e-4f), e = mx(fabsf(z) / h, 1e-4f); F k = powf(powf(a, n) + powf(e, n), 1 / n), k1 = sqrtf(a * a / (w * w) + e * e / (h * h)); return k1 < 1e-5f ? -mn(w, h) : k * (k - 1) / k1; }

/* ---- lumps and hollows, each with its own frame; and the lines of the skin (tendons and veins stand up, folds go in) ---- */
typedef struct { F c[3], m[9], h; } Bola;
static Bola *BO; static long NBO;
void poe_bolas(const F *v, long n) { free(BO); BO = malloc((n + 1) * sizeof(Bola)); memcpy(BO, v, n * sizeof(Bola)); NBO = n; }
static F bolas(F x, F y, F z) {
  F s = 0; for (long i = 0; i < NBO; i++) { const Bola *b = BO + i; F X = x - b->c[0], Y = y - b->c[1], Z = z - b->c[2]; const F *m = b->m; F u = m[0] * X + m[1] * Y + m[2] * Z, q = u * u; if (q > 7) continue; u = m[3] * X + m[4] * Y + m[5] * Z; q += u * u; if (q > 7) continue; u = m[6] * X + m[7] * Y + m[8] * Z; q += u * u; if (q > 7) continue; s += b->h * (expf(-q) - 9.119e-4f); }
  return s;
}
#define NL 40
typedef struct { F p[NL][3], n[NL][3], a[NL], w[NL], c[3], r, e, alc; int k; } Linha;   /* points, the way out of the skin, how high (or deep, negative) and how wide at each; e: how flat its top; alc: how far from the skin it is felt */
static Linha *LI; static long NLI;
void poe_linhas(long n) { free(LI); LI = calloc(n + 1, sizeof(Linha)); NLI = n; }
void poe_linha(long i, long k, const F *p, const F *n, const F *a, const F *w, F e, F alc) {
  Linha *l = LI + i; l->k = k; l->e = e; l->alc = alc; F c[3] = {0, 0, 0}, wm = 0; for (int j = 0; j < k; j++) { for (int q = 0; q < 3; q++) { l->p[j][q] = p[3 * j + q]; l->n[j][q] = n[3 * j + q]; c[q] += p[3 * j + q] / k; } l->a[j] = a[j]; l->w[j] = w[j]; wm = mx(wm, w[j]); }
  F r = 0; for (int j = 0; j < k; j++) r = mx(r, len3(p[3 * j] - c[0], p[3 * j + 1] - c[1], p[3 * j + 2] - c[2])); memcpy(l->c, c, 12); l->r = r + 3.f * wm + e;
}
static F linhas(F x, F y, F z) {
  F s = 0;
  for (long i = 0; i < NLI; i++) { const Linha *l = LI + i; F dx = x - l->c[0], dy = y - l->c[1], dz = z - l->c[2]; if (dx * dx + dy * dy + dz * dz > l->r * l->r) continue;
    F best = 1e9, bt = 0; int bj = 0;
    for (int j = 0; j < l->k - 1; j++) { const F *A = l->p[j], *B = l->p[j + 1]; F ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = x - A[0], vy = y - A[1], vz = z - A[2], t = cl((ux * vx + uy * vy + uz * vz) / mx(ux * ux + uy * uy + uz * uz, 1e-6f), 0, 1); vx -= t * ux; vy -= t * uy; vz -= t * uz; F d = vx * vx + vy * vy + vz * vz; if (d < best) { best = d; bj = j; bt = t; } }
    F w = l->w[bj] + (l->w[bj + 1] - l->w[bj]) * bt; if (best > 16 * w * w + 9 * l->e * l->e) continue; const F *A = l->p[bj], *B = l->p[bj + 1], *N = l->n[bj], *M = l->n[bj + 1]; F n[3], v[3], h = 0, ln; for (int q = 0; q < 3; q++) n[q] = N[q] + (M[q] - N[q]) * bt; ln = 1 / len3(n[0], n[1], n[2]);
    v[0] = x - A[0] - bt * (B[0] - A[0]); v[1] = y - A[1] - bt * (B[1] - A[1]); v[2] = z - A[2] - bt * (B[2] - A[2]); for (int q = 0; q < 3; q++) h += v[q] * n[q] * ln; F d = sqrtf(mx(best - h * h, 0)), a = l->a[bj] + (l->a[bj + 1] - l->a[bj]) * bt, u = mx(d - l->e, 0) / w; s += a * expf(-u * u) * expf(-h * h / (l->alc * l->alc)); }
  return s;
}

/* ---- what the arm touches: a distance on a net of points (what is hard cuts the flesh; what is soft shares the way with it) ---- */
typedef struct { F *g, *u, o[3], h, mole; int n[3]; } Toque;      /* u: how deep the two are pressed together round each place, on the same net (none: a hard thing) */
static Toque TQ[4]; static int NTQ;
void tira_toques(void) { for (int i = 0; i < NTQ; i++) { free(TQ[i].g); free(TQ[i].u); } NTQ = 0; }
void poe_toque(const F *g, const F *u, F ox, F oy, F oz, F h, long nx, long ny, long nz, F mole) { Toque *t = TQ + NTQ++; long n = nx * ny * nz * sizeof(F); t->g = malloc(n); memcpy(t->g, g, n); t->u = 0; if (u) { t->u = malloc(n); memcpy(t->u, u, n); } t->o[0] = ox; t->o[1] = oy; t->o[2] = oz; t->h = h; t->n[0] = nx; t->n[1] = ny; t->n[2] = nz; t->mole = mole; }
static F toque(const Toque *t, F x, F y, F z, F *fundo) { F q[3] = {(x - t->o[0]) / t->h, (y - t->o[1]) / t->h, (z - t->o[2]) / t->h}; int i[3]; for (int k = 0; k < 3; k++) { if (q[k] < 0 || q[k] >= t->n[k] - 1) return 99; i[k] = (int)q[k]; q[k] -= i[k]; }
  F r = 0, u = 0; for (int c = 0; c < 8; c++) { long l = ((long)(i[2] + (c >> 2)) * t->n[1] + i[1] + (c >> 1 & 1)) * t->n[0] + i[0] + (c & 1); F w = ((c & 1) ? q[0] : 1 - q[0]) * ((c >> 1 & 1) ? q[1] : 1 - q[1]) * ((c >> 2) ? q[2] : 1 - q[2]); r += t->g[l] * w; if (t->u) u += t->u[l] * w; } *fundo = u; return r; }

/* ---- the forearm that turns, the elbow, the upper arm ---- */
/* a place near the wrist or past it, brought back to where it would be if the hand went straight on from the arm */
static void estica(F *p) {
  if (PU.th <= .011f) return;      /* (a straight wrist has no arc to go round) */
  F u[3], e1, e2, va; for (int k = 0; k < 3; k++) u[k] = p[k] - PU.C[k]; e1 = ponto(u, PU.f); if (e1 <= 0) return; e2 = ponto(u, PU.Y); va = ponto(u, PU.a); F r, s;
  if (e2 >= 0) { r = ponto(u, PU.n); s = PU.l + e2; } else { F c = ponto(u, PU.m); r = len3(c, e1, 0); s = atan2f(e1, c) / PU.th * PU.l; }
  for (int k = 0; k < 3; k++) p[k] = PU.C[k] + PU.a[k] * va + PU.m[k] * r + PU.f[k] * s;
}
/* the elbow of an arm that hangs: one limb that passes from the upper arm to the forearm, with the three points of bone that show on it (two capped lengths joined there swelled into a doll's ball) */
static F cotovelo_reto(F da, F db, const F *q, const F *p, F BL) {
  F k = P(reto_k), a = .5f * (p[1] - BL + q[1]), d = db + (da - db) * sst(-40, 34, a), x = p[0] / k, y = (p[1] - BL) / k, z = p[2] / k; if (fabsf(a) > 90) return d;
#define G3(cx, cy, cz, rx, ry, rz) expf(-((x - (cx)) * (x - (cx)) / ((rx) * (rx)) + (y - (cy)) * (y - (cy)) / ((ry) * (ry)) + (z - (cz)) * (z - (cz)) / ((rz) * (rz))))
  F ole = G3(-3, 1, -29, 10, 13, 14), epi = G3(-33, -5, -4, 14, 9, 9);
  d -= 2.2f * ole + 2.8f * epi - 1.6f * G3(-20, 0, -22, 6, 15, 9) - 1.1f * G3(30, -1, -12, 12, 12, 9) + .7f * G3(33, -4, 2, 12, 9, 8) + 2.3f * G3(26, 4, 18, 13, 34, 13) - .5f * G3(0, 4, 30, 8, 11, 14) + 3.0f * G3(2, -30, 26, 26, 32, 18);
  for (int i = 0; i < 2; i++) { F e = (y - (i ? 5.5f : -2.5f) - .012f * (x + 3) * (x + 3) - .8f * grao(.12f * x, i * 3.f, 1)) / 2.0f; d += P(reto_ruga) * (i ? .7f : 1) * expf(-e * e) * sst(13, 4, fabsf(x + 3)) * sst(-8, -20, z); }
  return d;
}
/* a flat strap in the plane of the bend (x goes across it), from one place to another: its half breadths and half thicknesses at the two ends */
static F fita(F x, F y, F z, F ay, F az, F by, F bz, F wa, F wb, F ha, F hb) {
  F u = by - ay, v = bz - az, t = cl(((y - ay) * u + (z - az) * v) / (u * u + v * v), 0, 1), r = len3(y - ay - t * u, z - az - t * v, 0), w = wa + (wb - wa) * t, h = ha + (hb - ha) * t, a = mx(fabsf(x) / w, 1e-4f), e = mx(r / h, 1e-4f), k = powf(powf(a, 2.2f) + powf(e, 2.2f), 1 / 2.2f), g = sqrtf(a * a / (w * w) + e * e / (h * h)); return g < 1e-5f ? -mn(w, h) : k * (k - 1) / g;
}
/* the elbow of a bent arm: the two lengths end in a ball, the end of the upper arm's bone; the flat tendon of the back of the arm comes down over it and takes the point of the elbow, and from the point the
   edge of the ulna runs on under the skin of the forearm. On each side of the point a hollow, above it the knob of the bone. In front the flesh of the two lengths meets on one fold, and the long muscle of
   the thumb's side goes over it from the one to the other. (An egg set under the two tubes was a ball hung on a step.) */
static F cotovelo_dobrado(F da, F db, const F *q, const F *p, F BL) {
  F k = P(reto_k), o = P(cot_osso), c = ponto(OS[ANTE].m + 3, OS[BRACO].m + 3), s = sqrtf(mx(1 - c * c, 1e-4f)), x = q[0] / k, y = q[1] / k, z = q[2] / k, X = p[0] / k, Y = (p[1] - BL) / k, Z = p[2] / k;
  F dentro = (y * (1 - c) - z * s) / sqrtf(mx(2 - 2 * c, 1e-3f)), d = smin(smax(da, -q[1] - 2, 22), smax(db, p[1] - BL + 8, 22), 24 - 11 * sst(10, 34, dentro)); if (len3(x, y, z) > 125) return d;
  d = smin(d, k * elip(x + 1, y, z, 33, 27, 27), 15);
  d = smin(d, k * cap(x, y, z, 17, -52 * c + 1 * s, -52 * s - 1 * c, 26, 44, -3, 7, 13), 18);
  d = smin(d, k * fita(x + 2, y, z, -58 * c - 13 * s, -58 * s + 13 * c, -7, 15.5f, 20, 14, 8, 12), 15);
  d = smin(d, k * fita(x + 3 + .08f * mx(y, 0), y, z, -7, 15.5f, 66, 21, 14, 7, 12, 6), 14);
  d = smin(d, k * elip(X + 25, Y + 4, Z + 1, 9, 10.5f, 9.5f), 14); d = smin(d, k * elip(X - 21.5f, Y + 5, Z - 1, 9, 12, 10), 15);
  return d + k * o * (2.1f * G3(-21, 0, 17, 11, 20, 12) + 1.6f * G3(21, 4, 19, 12, 22, 12));
}
static F braco(F x, F y, F z) {
  F q[3], d; { F p[3] = {x, y, z}; estica(p); x = p[0]; y = p[1]; z = p[2]; } const Osso *A = OS + ANTE, *B = OS + BRACO; lo(A, x, y, z, q); F L = A->L, s = q[1] / L, u = cl(s, -.25f, 1.24f);
  /* the frame turns from the elbow to the wrist, late: the radius goes round the ulna */
  F a = P(giro) * tb(T_giro, u), c = cosf(a), e = sinf(a), X = q[0] * c + q[2] * e, Z = -q[0] * e + q[2] * c;
  F da = torno(X, Z, u, T_ante_r, T_ante_u, T_ante_d, T_ante_v, 2.15f), p[3]; lo(B, x, y, z, p); F t = cl(p[1] / B->L, 0, 1.12f), db = torno(p[0], p[2], t, T_braco_l, T_braco_m, T_braco_f, T_braco_t, 2.1f), e1 = q[1] - L * 1.20f;
  /* two muscles make the upper arm. The one in front swells as the arm bends and runs out in its tendon above the fold; the one behind is full high up and flat toward the elbow. Between them a soft valley
     down each side, that comes forward on its way down */
  { F w = p[0] > 0 ? tb(T_braco_l, t) : tb(T_braco_m, t), h = p[2] > 0 ? tb(T_braco_f, t) : tb(T_braco_t, t), a = p[0] / w, b = p[2] / h, g = (p[2] - (.46f * sst(.45f, 1, t) - .16f) * w) / (.44f * w), i = (t - .67f) / .13f, k = (t - .50f) / .17f;
    db += P(braco_sulco) * expf(-g * g) * sst(.30f, .95f, fabsf(a)) * sst(1.04f, .80f, t);
    db -= P(braco_ventre) * expf(-1.8f * a * a) * (b > 0 ? (1 - .7f * RETO) * expf(-i * i) * sst(.05f, .95f, b) : .5f * expf(-k * k) * sst(.05f, .95f, -b)); }
  d = RETO < 1 ? cotovelo_dobrado(e1 > -20 ? smax(da, e1, 20) : da, db, q, p, B->L) : 0; if (RETO > 0) d += (cotovelo_reto(da, db, q, p, B->L) - d) * RETO;
  /* it ends as a sculptor cuts it: one clean plane at the middle of the upper arm */
  return smax(d, B->L * P(corte) - p[1], 3);
}

/* ---- a finger, from its bone in the palm to its tip, is ONE tube along a line that bends on arcs: the back goes round as one skin; on the belly, where a joint is much bent, the flesh of the two
   lengths meets and presses. (Lengths of flesh laid end to end swelled into a ring wherever two met; a tube on a broken line had an elbow at each joint.) ---- */
typedef struct { F d, y, z; F q[4][3], c[4]; } Dedo;    /* its field; how far past its knuckle the place is (mm); on which side of the finger's own middle line it lies (its back +); the place in each bone; how far along the skin of the back from each joint */
static inline F alem(F u, F z, F b) { return u < 0 ? -u * (.8f + 5 * sst(0, .4f * b, z)) : 0; }      /* (a length's flesh fades past its end: softly at the belly, at once on the back) */
static inline F costas_de(F s) { F n = P(costas_n); return n + (P(costas_ponta) - n) * sst(2.05f, 2.45f, s); }      /* (the back is a flat vault along the finger and a round one under the nail) */
static F perna(int f, int j, const F *q, F x, F yy, F z) {   /* one length, straight, its flesh by the tables: x, z across it, yy along */
  int n = f ? 3 : 2, tw = f ? T_ded_w : T_pol_w, td = f ? T_ded_d : T_pol_d, tp = f ? T_ded_p : T_pol_p; F b = BF[f], s0 = f ? -1 : 0, L = OS[4 * f + j].L, c = b * (f ? P(ponta_c) : P(polegar_c)), Lx = j == n ? L - c : L, np = P(barriga_n), v, k; (void)q;
  F s = s0 + j + (yy < 0 ? (j ? yy / OS[4 * f + j - 1].L : 0) : yy > L && j < n ? 1 + (yy - L) / OS[4 * f + j + 1].L : yy / L), w = b * tb(tw, s), hb = b * tb(td, s), hp = b * tb(tp, s);
  if (j == n && yy > Lx) { F t = (yy - Lx) / c, ta = mn(t, 1); s = s0 + j + (Lx + c * (ta - .225f * ta * ta)) / L; w = b * tb(tw, s); hb = b * tb(td, s); hp = b * tb(tp, s); v = fatia(x, z, w, hb, hp, costas_de(s), np, &k); F m = P(ponta_n) + (P(ponta_nb) - P(ponta_n)) * sst(-.25f * b, .25f * b, z), q1 = powf(mx(1 - powf(ta, m), 1e-6f), 1 / m), rad = v + (1 - q1) / FG, g = powf(powf(k, m) + powf(t, m), 1 / m), e = powf(g, 1 - m) * sqrtf(powf(k, 2 * m - 2) * 1.f / (mn(w, hb) * mn(w, hp)) + powf(t, 2 * m - 2) / (c * c)); return rad + ((g - 1) / mx(e, 1e-3f) - rad) * sst(.30f, .85f, t); }      /* (two ways to measure the way to the same skin, one passing to the other: where they spoke of two skins there was an edge round the finger's end) */
  v = fatia(x, z, w, hb, hp, costas_de(s), np, 0); return yy < 0 ? smax(v, -yy - 6, 8) : v;
}
static void dedo(int f, F x, F y, F z, Dedo *D) {
  int n = f ? 3 : 2, i0 = 4 * f; F b = BF[f], d = 1e3f, reg[4], U[4], wU[4]; const F *bo = BOLA_F[f]; F longe = len3(x - bo[0], y - bo[1], z - bo[2]) - bo[3];
  for (int j = 0; j <= n; j++) { lo(OS + i0 + j, x, y, z, D->q[j]); reg[j] = 1e3f; wU[j] = 0; }
  F y1 = D->q[1][1], y0 = D->q[0][1] - OS[i0].L; D->y = y1 <= 0 ? mn(y0, 0) : y0 < 0 ? mn(y1, mx(y0 + 14, 0) / mx(-y0 / 14, .02f)) : y1;
  D->z = D->q[0][2] + (D->q[1][2] - D->q[0][2]) * sst(-16, 16, y0 + y1);      /* (the two agree on the plane that halves the bend) */
  if (longe > 34) { D->d = mn(perna(f, 0, 0, D->q[0][0], D->q[0][1], D->q[0][2]) + (y0 > 0 ? .5f * y0 : 0), longe + 10); for (int j = 1; j <= n; j++) D->c[j] = 99; return; }
  for (int j = 0; j <= n; j++) { const F *q = D->q[j]; if ((j && q[1] < ARC[i0 + j].t) || (j < n && q[1] > OS[i0 + j].L - ARC[i0 + j + 1].t)) continue; reg[j] = perna(f, j, q, q[0], q[1], q[2]); }
  for (int j = 1; j <= n; j++) { int i = i0 + j; const F *q = D->q[j - 1], *r = D->q[j]; F e1 = q[1] - OS[i - 1].L + ARC[i].t, e2 = ARC[i].t - r[1], th = fabsf(ARC[i].th), l = ARC[i].l, meio = .5f * (l + .8f * b * ARC[i].th), zz = 0, w, fundo = -.5f * (q[2] + r[2]), g = ARC[i].sg > 0 && th > .04f ? mx(sst(.42f, .80f, th), sst(.45f * ARC[i].R, .80f * ARC[i].R, fundo)) : 0;      /* (g: where the belly is as deep as the arc's own middle the arc has nothing to say, however small the bend: there the two lengths meet) */
    F cb = .5f * (e1 - e2), kb = ARC[i].sg > 0 ? sst(.65f * ARC[i].R, .95f * ARC[i].R, fundo) : 0;      /* (deeper than the arc's middle the way along the skin has no arc to pass by: it jumped from one end of it to the other, and tore the palm's skin) */
    if (e1 > 0 && e2 > 0) { F sg = ARC[i].sg, R = ARC[i].R, a1 = mx(sg * (q[2] + R), 1e-3f), a2 = mx(sg * (r[2] + R), 1e-3f), p1 = atan2f(e1, a1), p2 = atan2f(e2, a2), u = p1 / mx(p1 + p2, 1e-6f), xx = q[0] + (r[0] - q[0]) * u * u * (3 - 2 * u), h1 = len3(e1, a1, 0), h2 = len3(e2, a2, 0); zz = sg * (h1 + (h2 - h1) * u) - R;
      F La = OS[i - 1].L, Lb = OS[i].L; F v = u < .5f ? perna(f, j - 1, q, xx, La - ARC[i].t * (1 - 2 * u), zz) : perna(f, j, r, xx, ARC[i].t * (2 * u - 1), zz); (void)Lb; D->c[j] = (2 * u - 1) * meio; D->c[j] += (cb - D->c[j]) * kb;
      if (g > 0 && fundo > 0) { w = g * sst(.02f * b, .45f * b, fundo); F e = -(q[1] - La), k = P(junta_k) * b + (f && j == 1 ? 5.f : 0); v += (smin(perna(f, j - 1, q, q[0], q[1], q[2]) + alem(e, q[2], b), perna(f, j, r, r[0], r[1], r[2]) + alem(r[1], r[2], b), k) - v) * w; } d = mn(d, v); }
    else { D->c[j] = e2 <= 0 ? meio - e2 : -meio + e1; D->c[j] += (cb - D->c[j]) * kb; if (g > 0 && q[1] > OS[i - 1].L - 26 && r[1] < 26 && r[1] > -26) { F e = OS[i - 1].L - q[1], k = P(junta_k) * b + (f && j == 1 ? 5.f : 0); U[j] = smin(perna(f, j - 1, q, q[0], q[1], q[2]) + alem(e, q[2], b), perna(f, j, r, r[0], r[1], r[2]) + alem(r[1], r[2], b), k); wU[j] = g * sst(.02f * b, .45f * b, fundo) * sst(26, 15, -e1 + ARC[i].t) * sst(26, 15, r[1]) * sst(-26, -15, r[1]); } } }      /* (it dies out with the way: cut off, it left a step in the palm) */
  F pe[5] = {0}; for (int j = 0; j <= n; j++) if (reg[j] < 900) { if (j && wU[j] > 0) reg[j] += (U[j] - reg[j]) * wU[j]; if (j < n && wU[j + 1] > 0) reg[j] += (U[j + 1] - reg[j]) * wU[j + 1]; pe[j] = 1e-4f + mn(j ? D->q[j][1] - ARC[i0 + j].t : 99, j < n ? OS[i0 + j].L - ARC[i0 + j + 1].t - D->q[j][1] : 99); }
  /* (beside a finger that also leans to the side two lengths claim one place: each weighs as much as the place is within its own reach. The nearer of the two alone gave way at once to the other, and by the little finger the palm had a step) */
  for (int j = 0; j <= n; j++) if (pe[j] > 0) { if (j && pe[j - 1] > 0) d = mn(d, (reg[j - 1] * pe[j - 1] + reg[j] * pe[j]) / (pe[j - 1] + pe[j])); else if (!(pe[j + 1] > 0)) d = mn(d, reg[j]); }
  D->d = d;
}

/* ---- the palm: what lies on the four bones ---- */
static F palma(F x, F y, F z, F d) {
  F q[3]; lo(OS + MAO, x, y, z, q);
  d = smin(d, elip(q[0] - P(carpo_x), q[1] - P(carpo_y), q[2] - P(carpo_z), P(carpo_a), P(carpo_b), P(carpo_c)), P(carpo_k));
  d = smin(d, elip(q[0] - P(hipo_x) + .035f * (q[1] - P(hipo_y)), q[1] - P(hipo_y), q[2] - P(hipo_z), P(hipo_a), P(hipo_b), P(hipo_c)), P(hipo_k));
  return d;
}
/* the thumb's mound, on its bone; and the muscle that fills the fork between it and the index */
static F tenar(const Dedo *T, F x, F y, F z) {
  const F *q = T->q[0]; F L = OS[0].L, e = elip(q[0] + P(tenar_x), q[1] - L * P(tenar_y), q[2] + P(tenar_z), P(tenar_a), P(tenar_b), P(tenar_c)), v = smin(T->d, e, .1f + P(tenar_k) * sst(18, 0, T->y));
  F a[3], b[3]; mundo(OS, P(garfo_x), L * .50f, P(garfo_z), a); mundo(OS + 4, P(garfo_i), OS[4].L * .52f, P(garfo_j), b); return smin(v, cap(x, y, z, a[0], a[1], a[2], b[0], b[1], b[2], P(garfo_r), P(garfo_r) * .92f), P(garfo_k));
}
static F tri3(const F *p, const F *a, const F *b, const F *c, F ra, F rb, F rc) {   /* a thin skin over three points, each its own thickness */
  F ab[3], ac[3], ap[3], n[3]; for (int k = 0; k < 3; k++) { ab[k] = b[k] - a[k]; ac[k] = c[k] - a[k]; ap[k] = p[k] - a[k]; }
  F d00 = ab[0]*ab[0]+ab[1]*ab[1]+ab[2]*ab[2], d01 = ab[0]*ac[0]+ab[1]*ac[1]+ab[2]*ac[2], d11 = ac[0]*ac[0]+ac[1]*ac[1]+ac[2]*ac[2], d20 = ap[0]*ab[0]+ap[1]*ab[1]+ap[2]*ab[2], d21 = ap[0]*ac[0]+ap[1]*ac[1]+ap[2]*ac[2], den = d00 * d11 - d01 * d01;
  F v = (d11 * d20 - d01 * d21) / den, w = (d00 * d21 - d01 * d20) / den, u = 1 - v - w; (void)n;
  if (u < 0 || v < 0 || w < 0) {      /* (off the triangle: the nearest of its three sides. The first side it lay beyond was not always the nearest, and by the thumb the web's skin had a step) */
    const F *A[3] = {a, b, c}, r[3] = {ra, rb, rc}; F m = 1e3f; for (int i = 0; i < 3; i++) { const F *o = A[i], *e = A[(i + 1) % 3]; F g[3] = {e[0] - o[0], e[1] - o[1], e[2] - o[2]}, h[3] = {p[0] - o[0], p[1] - o[1], p[2] - o[2]}, t = cl((h[0]*g[0]+h[1]*g[1]+h[2]*g[2]) / mx(g[0]*g[0]+g[1]*g[1]+g[2]*g[2], 1e-6f), 0, 1); m = mn(m, len3(h[0] - t * g[0], h[1] - t * g[1], h[2] - t * g[2]) - r[i] - t * (r[(i + 1) % 3] - r[i])); }
    return m; }
  F s = 0; for (int k = 0; k < 3; k++) { F e = p[k] - u * a[k] - v * b[k] - w * c[k]; s += e * e; } return sqrtf(s) - (u * ra + v * rb + w * rc);
}
#define NT_ 20
static F TEIA[NT_ + 2][4];                              /* the free edge of the skin between thumb and index, from the thumb to the index; then the place in the hand it all comes from */
void poe_teia(const F *t) { memcpy(TEIA, t, sizeof TEIA); }
static F teia(F x, F y, F z) {      /* (twenty narrow leaves: with seven the middle fold showed as a seam down the web) */
  F p[3] = {x, y, z}, d = 1e3f; const F *c = TEIA[NT_ + 1], *m = TEIA[NT_ / 2]; F o = len3(x - .5f * (c[0] + m[0]), y - .5f * (c[1] + m[1]), z - .5f * (c[2] + m[2])) - .5f * len3(c[0] - m[0], c[1] - m[1], c[2] - m[2]) - 45; if (o > 30) return o;
  F t[NT_], so = 0, w = 0; for (int i = 0; i < NT_; i++) { t[i] = tri3(p, c, TEIA[i], TEIA[i + 1], c[3], TEIA[i][3], TEIA[i + 1][3]); d = mn(d, t[i]); }
  for (int i = 0; i < NT_; i++) if (t[i] < d + 24) { F e = expf((d - t[i]) / 4.f); so += e * t[i]; w += e; } return so / w - 1.4f; }      /* (their mean, the nearest weighing most: a mean has no ridge where two meet, a join has) */

/* the folds of a joint: on the back a few short wrinkles, no two alike, that the bending pulls out flat, on a loose cushion; on the belly the crease the finger closes on, dying before the sides.
   q, r: the point in the bone before and after */
static inline F acaso(int a, int b) { return canto_(a * 7 + 3, b * 5 + 1, a + 11 * b); }
static F pregas(int f, int j, const F *q, const F *r, F L, F m) {
  F b = BF[f], th = DOBRA[4 * f + j], y0 = q[1] - L, y1 = r[1], zz = .5f * (q[2] + r[2]), xx = r[0], s, g = 0; if (fabsf(y0) > 18 && fabsf(y1) > 18) return 0;
  int fim = f ? j == 3 : j == 2, id = 5 * f + j; F nx = xx / b;
  if (zz > -.30f * b) {   /* (m: how far along the back's own skin from the middle of the joint) */
    F S0 = b * (fim ? .30f : .74f), quieto = 1 - .95f * sst(.12f, .70f, th), no = sst(-.30f, .20f, zz / b); int k = fim ? 2 : 5; F w = m + .55f * grao(.30f * xx + 7 * f, .25f * m + 3 * j, f + .5f);
    for (int i = 0; i < k; i++) { F c = ((i + .5f) / k * 2 - 1) * S0 * .92f + .16f * S0 * acaso(id, i), lado = .16f * acaso(id + 40, i), meia = fim ? .58f + .12f * acaso(id + 80, i) : (.80f + .16f * acaso(id + 80, i)) * (1 - .22f * fabsf(c) / S0), forca = .62f + .38f * acaso(id + 120, i), lg = P(nos_larga) * (1.25f + .35f * acaso(id + 160, i));
      F cur = c * (1 - .30f * nx * nx) + .5f * acaso(id + 200, i) * nx, e = (w - cur) / lg, a = (nx - lado) / meia; if (fabsf(e) > 3) continue; g -= P(nos_prega) * (fim ? .60f : 1) * quieto * no * forca * expf(-e * e) * sst(1.f, .10f, fabsf(a)); }
    F u = m / (b * .78f), t = nx / .85f; g += P(nos_fofo) * (fim ? .5f : 1) * (1 - .8f * cl(th / .8f, 0, 1)) * no * expf(-u * u - t * t);
  } else {
    s = .5f * (y0 + y1); F pw = sst(-.38f, -.80f, zz / b) * sst(.84f, .20f, fabsf(nx)), raso = 1 - .35f * cl(th / 1.0f, 0, 1), v = s + (.05f + .05f * acaso(id, 9)) * xx + (fim ? 2.6f : -2.4f) * nx * nx + .5f * grao(.22f * xx + 3 * f, j, 2.5f), l = P(prega_larga);
    F o = v + (fim ? -2.4f : 3.0f + .4f * acaso(id, 7)) + .7f * nx * acaso(id, 5), i = (fabsf(s) - .48f * b) / (.32f * b); g -= P(prega_dedo) * raso * pw * (expf(-v * v / (l * l)) + (fim ? 0 : .50f) * expf(-o * o / (l * l * .7f)));
    g += P(prega_incha) * sst(.2f, .9f, th) * pw * expf(-i * i);      /* (bent, the flesh of the two lengths swells on each side of the fold) */
  }
  return g;
}
/* the nail: the back of the finger's end itself, a little lower than its folds — its vault is the finger's own, so it is round across and never a disc let into it. At the root and at the sides the skin
   swells softly and turns down onto the plate; at the end no fold: the plate goes straight on where the flesh rounds away, and is cut in one curve. q: the point in the last bone */
static F unha(int f, const F *q, F L, F d, int *mat) {
  F b = BF[f], pol = f ? 1 : P(unha_pol), w = b * P(unha_l) * pol, y1 = L - (f ? P(unha_sai) : .08f) * b, len = b * P(unha_c) * pol, y0 = y1 - len, x = q[0], y = q[1], z = q[2]; if (z < -.35f * b || y < y0 - 7 || d > 4 || y > y1 + 4) return d;
  int j = f ? 3 : 2, tw = f ? T_ded_w : T_pol_w, td = f ? T_ded_d : T_pol_d, tp = f ? T_ded_p : T_pol_p; F yb = y - y0, u = yb / len, s = (f ? 2 : 2) + mn(y, y1 + 1) / L; (void)j;
  F vt = fatia(x, z, b * tb(tw, s), b * tb(td, s), b * tb(tp, s), costas_de(s), P(barriga_n), 0), cima = sst(-.30f * b, .05f * b, z);
  F cai = b * (f ? .15f : .08f) * mx(u - .45f, 0) * mx(u - .45f, 0) / .3f, wl = w * (.93f + .07f * sst(0, .5f, u) - .12f * sst(.60f, 1.f, u)), ov = P(unha_oval) * (f ? 1 : .8f), ra = .42f, fora = yb < len * ra ? elip(x, yb - len * ra, 0, wl, len * ra, 1e3f) : elip(x, mx(yb - len * (1 - ov), 0), 0, wl, len * ov + 1e-3f, 1e3f);
  F livre = sst(.48f, .86f, u), lado = sst(.35f * w, .95f * w, fabsf(x)), t = fora - .95f, g = t < 0 ? t / 1.15f : t / 2.3f, dobra = P(unha_dobra) * (lado * (1 - livre) + (1 - lado) * sst(.45f, .10f, u)) * expf(-g * g) * cima;
  F alto = P(unha_e) * (1 - .55f * lado) * livre + (1 - livre) * (P(unha_meio) * (1 - lado) * sst(0, .4f, u) - P(unha_baixa) * mx(lado, 1 - sst(.02f, .30f, u))), risc = P(unha_risca) * grao(1.1f * x + 9 * f, .03f * y, 3 * f) + P(unha_onda) * grao(.35f * x + 5 * f, .10f * y, 7);
  F Pn = vt - alto - risc + cai, M = sst(.10f + .15f * (1 - livre), -.42f - .45f * (1 - livre), fora) * cima; d -= dobra;
  { F e = (fora - .55f) / .5f; d += .16f * expf(-e * e) * livre * cima; }      /* (under the free edge, the little groove) */
  if (M > .6f && fabsf(Pn) < 1.2f) { F lua = elip(x, yb + len * .03f, 0, w * .60f, len * .24f, 1e3f); *mat = lua < 0 ? 2 : 1; }
  return d + (Pn - d) * M;
}

/* the lumps, the lines and the grain of the skin: before the nail, that lies over them */
static F miudo(F x, F y, F z, F d) { F q[3]; lo(OS + MAO, x, y, z, q); F fino = sst(150, 95, len3(q[0], q[1] - 70, q[2] + 20)); if (fabsf(d) < 14) d -= bolas(x, y, z) + linhas(x, y, z) + P(pele_larga) * (.3f + .7f * fino) * grao(.09f * x, .09f * y, .09f * z) + P(pele_fina) * fino * grao(.55f * x, .55f * y, .55f * z); return d; }
static F pele(F x, F y, F z, int *mat) {
  *mat = 0; F q[3]; const Osso *M = OS + MAO; lo(M, x, y, z, q); F r = len3(q[0], q[1] - 95, q[2] + 25), A = 1e3f; int perto = r < 190;
  if (q[1] < 74) A = braco(x, y, z);
  if (!perto) return miudo(x, y, z, A);
  Dedo D[5]; F best = 1e3f, seg = 1e3f, d = 1e3f; int bf = -1;
  for (int f = 0; f < 5; f++) { dedo(f, x, y, z, D + f); if (D[f].d < best) { seg = best; best = D[f].d; bf = f; } else seg = mn(seg, D[f].d); }
  /* four tubes under one skin: apart on the back but for the skin between, one flesh on the inside; past the webs each goes its own way */
  /* (which side is the back is asked of the two fingers, not of the hand: over a bent knuckle the hand's own frame took the back for the palm, and the two knuckles went under one roll of flesh) */
  F vale = 0;
  for (int f = 1; f < 5; f++) { F s = f > 1 ? mn(D[f].y, D[f - 1].y) : 99, dz = f > 1 ? .5f * (D[f].z + D[f - 1].z) : 0, kc = P(no_junta) + (P(palma_junta) - P(no_junta)) * sst(-6, -34, s), kp = kc + (P(palma_carne) - kc) * sst(4, -8, dz), k = .001f + P(encosta_k) * sst(0, 9, s) + kp * sst(P(raiz_ate), P(raiz_de), s);
    if (f > 1) { F u = (D[f].d - D[f - 1].d) / P(vale_l); vale += (f == 4 ? P(vale_4) : P(vale_f)) * expf(-u * u) * sst(-2, 4, dz) * sst(-32, -5, s) * sst(17, 6, s); }      /* (between two knuckles the skin goes down, wherever the bending has put them) */
    d = f == 1 ? D[1].d : smin(d, D[f].d, k); }
  if (vale > 0) d += vale;
  F ym = mn(mn(D[1].y, D[2].y), mn(D[3].y, D[4].y)), solo = sst(P(raiz_ate) + 6, P(raiz_de), ym);   /* (1 in the palm, 0 where the fingers are alone) */
  if (solo > 0) { d += (palma(x, y, z, d) - d) * sst(0, .3f, solo);
    for (int f = 1; f < 4; f++) { const Osso *a = OS + 4 * f + 1, *b = OS + 4 * f + 5; F u[3], w[3]; mundo(a, 0, P(teia_y) * a->L, P(teia_z), u); mundo(b, 0, P(teia_y) * b->L * (f == 3 ? 1.12f : 1), P(teia_z), w); d = smin(d, cap(x, y, z, u[0], u[1], u[2], w[0], w[1], w[2], P(teia_r), P(teia_r)), P(teia_kk) * solo + .01f); } }
  /* the wrist: on the inside the forearm's flesh dies out under the hand's; on the back there is one skin, the forearm's tube that goes round with the bend and becomes the hand little by little (two
     bodies joined there, however softly, left a rim round the wrist like a glove's) */
  if (A < 900) { F t = mx(q[1] - 7, 0), s = smin(d, A + .0085f * t * t, P(pulso_k)), l = A + (d - A) * sst(P(punho_de), P(punho_ate), q[1]); d = s + (l - s) * sst(-17, 5, q[2]); }
  { F t = tenar(D, x, y, z), k = .001f + P(encosta_k) * sst(0, 9, D[0].y) + P(tenar_junta) * sst(16, 0, D[0].y) * (solo * .9f + .1f); d = smin(d, t, k); F te = teia(x, y, z); d = smin(d, te, P(teia_k)); }
  if (bf >= 0 && fabsf(d) < 6 && D[bf].y > 4) { Dedo *E = D + bf; int n = bf ? 3 : 2; F g = 0; for (int j = 2; j <= n; j++) g += pregas(bf, j, E->q[j - 1], E->q[j], OS[4 * bf + j - 1].L, E->c[j]); d -= g * sst(.2f, 1.8f, seg - best); d = miudo(x, y, z, d); if (E->q[n][1] > 0) { int era = *mat; F u = unha(bf, E->q[n], OS[4 * bf + n].L, d, mat), so = sst(.4f, 2.6f, seg - best); d += (u - d) * so; if (so < .5f) *mat = era; } } else d = miudo(x, y, z, d);
  return d;
}

static F campo_(F x, F y, F z, int *mat) {
  int m; F d = pele(x, y, z, &m);
  for (int i = 0; i < NTQ; i++) { F u, o = toque(TQ + i, x, y, z, &u); if (o > 16) continue; F s = TQ[i].mole;
    if (s <= 0) { d -= P(incha) * sst(3.5f, 0, fabsf(d)) * sst(5, .3f, o); d = smax(d, -o - P(aperta), .5f); }
    else {      /* (flesh on flesh: each gives its share, and the deeper it goes in the further round it the skin goes down with it and the more it stands up beyond. With one rim and one softness for every place, a palm that hardly sinks was drawn round like a stain) */
      F e = (1 - s) * u; d -= P(rebordo) * e * sst(4.f, 0, fabsf(d)) * sst(.2f, 1.6f, o) * sst(7.5f, 2.4f, o); d = smax(d, d * s - o * (1 - s), mx(P(cede) * e, .5f)); } }
  if (mat) *mat = m; return d;
}
void campo(const F *p, long n, F *d, int *m) {
#pragma omp parallel for schedule(dynamic, 256) num_threads(2) if (n > 1500)
  for (long i = 0; i < n; i++) { int k; d[i] = campo_(p[3 * i], p[3 * i + 1], p[3 * i + 2], &k); if (m) m[i] = k; }
}
static void grad(const F *p, F h, F *g) { for (int k = 0; k < 3; k++) { F a[3] = {p[0], p[1], p[2]}, b[3] = {p[0], p[1], p[2]}; a[k] += h; b[k] -= h; g[k] = (campo_(a[0], a[1], a[2], 0) - campo_(b[0], b[1], b[2], 0)) / (2 * h); } }
/* put points on the skin, and the skin's way out there */
void assenta(F *p, long n, F *nn, long voltas, F h) {
#pragma omp parallel for schedule(dynamic, 128) num_threads(2) if (n > 400)
  for (long i = 0; i < n; i++) { F g[3], *q = p + 3 * i; for (int v = 0; v < voltas; v++) { grad(q, h, g); F l2 = g[0] * g[0] + g[1] * g[1] + g[2] * g[2], d = campo_(q[0], q[1], q[2], 0), s = cl(d / mx(l2, .15f), -6, 6); for (int k = 0; k < 3; k++) q[k] -= s * g[k]; } grad(q, h, g); F l = len3(g[0], g[1], g[2]); for (int k = 0; k < 3; k++) nn[3 * i + k] = g[k] / mx(l, 1e-6f); }
}

/* the sheets of skin inside one cell of the grid: which of its twelve edges belong together, for each way its eight corners can lie in or out. One point for a whole cell sewed the two walls of a narrow
   gap (two fingers side by side) into one another: the net crossed itself there and no weaving could open it. Where a side of the cell can be read two ways, the two places outside are kept apart: a slit
   thinner than the grid closes. */
static signed char LAM[256][12], NLAM[256];
static void laminas(void) {
  static const int L[6][4] = {{4, 6, 8, 10}, {5, 7, 9, 11}, {0, 2, 8, 9}, {1, 3, 10, 11}, {0, 1, 4, 5}, {2, 3, 6, 7}}, E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}}; if (NLAM[1]) return;
  for (int s = 1; s < 255; s++) { int p[12], x[12]; for (int e = 0; e < 12; e++) { p[e] = e; x[e] = ((s >> E[e][0]) ^ (s >> E[e][1])) & 1; }
    for (int l = 0; l < 6; l++) { int n = 0; for (int a = 0; a < 4; a++) n += x[L[l][a]];
      for (int a = 0; a < 4; a++) for (int b = a + 1; b < 4; b++) { int u = L[l][a], w = L[l][b]; if (!x[u] || !x[w]) continue; if (n == 4) { int c = E[u][0] == E[w][0] || E[u][0] == E[w][1] ? E[u][0] : E[u][1] == E[w][0] || E[u][1] == E[w][1] ? E[u][1] : -1; if (c < 0 || (s >> c) & 1) continue; }
        int ru = p[u], rw = p[w]; for (int e = 0; e < 12; e++) if (p[e] == rw) p[e] = ru; } }
    int n = 0, de[12]; for (int e = 0; e < 12; e++) de[e] = -1; for (int e = 0; e < 12; e++) { LAM[s][e] = -1; if (x[e]) { if (de[p[e]] < 0) de[p[e]] = n++; LAM[s][e] = de[p[e]]; } } NLAM[s] = n; }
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
  laminas(); unsigned char *S = calloc(N, 1); int *V = malloc(sizeof(int) * N); memset(V, -1, sizeof(int) * N); long cap_ = 1 << 20, nv = 0; free(RV); free(RF); free(RM); RV = malloc(cap_ * 3 * sizeof(F));
  for (long k = 0; k < nz - 1; k++) for (long j = 0; j < ny - 1; j++) for (long i = 0; i < nx - 1; i++) {
    F c[8]; int s = 0; for (int q = 0; q < 8; q++) { c[q] = D[ID(i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2))]; s |= (c[q] < 0) << q; } if (s == 0 || s == 255) continue;
    static const int E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}}; F p[4][3] = {{0}}; int m[4] = {0};
    for (int e = 0; e < 12; e++) { int A = E[e][0], Q = E[e][1], w = LAM[s][e]; if (w < 0) continue; F t = c[A] / (c[A] - c[Q]); p[w][0] += (A & 1) + t * ((Q & 1) - (A & 1)); p[w][1] += ((A >> 1) & 1) + t * (((Q >> 1) & 1) - ((A >> 1) & 1)); p[w][2] += (A >> 2) + t * ((Q >> 2) - (A >> 2)); m[w]++; }
    if (nv + 4 >= cap_) { cap_ *= 2; RV = realloc(RV, cap_ * 3 * sizeof(F)); } V[ID(i, j, k)] = nv; S[ID(i, j, k)] = s;
    for (int w = 0; w < NLAM[s]; w++) { RV[3 * nv] = gx[i] + (gx[i + 1] - gx[i]) * p[w][0] / m[w]; RV[3 * nv + 1] = gy[j] + (gy[j + 1] - gy[j]) * p[w][1] / m[w]; RV[3 * nv + 2] = gz[k] + (gz[k + 1] - gz[k]) * p[w][2] / m[w]; nv++; } }
  long cf = nv * 2 + 16, f = 0; RF = malloc(cf * 4 * sizeof(int));
  for (long k = 1; k < nz - 1; k++) for (long j = 1; j < ny - 1; j++) for (long i = 1; i < nx - 1; i++) { F a = D[ID(i, j, k)];
    for (int e = 0; e < 3; e++) { F b = D[ID(i + (e == 0), j + (e == 1), k + (e == 2))]; if ((a < 0) == (b < 0)) continue; int q[4];
#define PT(I, w) (V[I] < 0 ? -1 : V[I] + LAM[S[I]][w])
      if (e == 0) { q[0] = PT(ID(i, j - 1, k - 1), 3); q[1] = PT(ID(i, j, k - 1), 2); q[2] = PT(ID(i, j, k), 0); q[3] = PT(ID(i, j - 1, k), 1); } else if (e == 1) { q[0] = PT(ID(i - 1, j, k - 1), 7); q[1] = PT(ID(i - 1, j, k), 5); q[2] = PT(ID(i, j, k), 4); q[3] = PT(ID(i, j, k - 1), 6); } else { q[0] = PT(ID(i - 1, j - 1, k), 11); q[1] = PT(ID(i, j - 1, k), 10); q[2] = PT(ID(i, j, k), 8); q[3] = PT(ID(i - 1, j, k), 9); }
      if (q[0] < 0 || q[1] < 0 || q[2] < 0 || q[3] < 0) continue; if (f >= cf) { cf *= 2; RF = realloc(RF, cf * 4 * sizeof(int)); } if (a < 0) { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[u]; } else { for (int u = 0; u < 4; u++) RF[4 * f + u] = q[3 - u]; } f++; } }
  free(D); free(V); free(S); RNV = nv; RNF = f; *nf = f; return nv;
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
