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
static F BOLA_F[5][4];
void poe_ossos(const F *o, const F *b, const F *dobra) {
  for (int i = 0; i < 23; i++) { memcpy(OS[i].o, o + 13 * i, 12); memcpy(OS[i].m, o + 13 * i + 3, 36); OS[i].L = o[13 * i + 12]; } memcpy(BF, b, 20); memcpy(DOBRA, dobra, 80);
  for (int f = 0; f < 5; f++) { F c[3] = {0, 0, 0}, q[4][3]; int j0 = 1, n = f ? 3 : 2; for (int j = 0; j <= n; j++) { const Osso *B = OS + 4 * f + j0 + (j < n ? j : n - 1); F l = j < n ? 0 : B->L; for (int k = 0; k < 3; k++) { q[j][k] = B->o[k] + l * B->m[3 + k]; c[k] += q[j][k] / (n + 1); } }
    F r = 0; for (int j = 0; j <= n; j++) r = mx(r, len3(q[j][0] - c[0], q[j][1] - c[1], q[j][2] - c[2])); for (int k = 0; k < 3; k++) BOLA_F[f][k] = c[k]; BOLA_F[f][3] = r + 15; }
}
static inline void lo(const Osso *b, F x, F y, F z, F *q) { x -= b->o[0]; y -= b->o[1]; z -= b->o[2]; const F *m = b->m; q[0] = m[0] * x + m[1] * y + m[2] * z; q[1] = m[3] * x + m[4] * y + m[5] * z; q[2] = m[6] * x + m[7] * y + m[8] * z; }
static inline void mundo(const Osso *b, F x, F y, F z, F *q) { const F *m = b->m; for (int k = 0; k < 3; k++) q[k] = b->o[k] + m[k] * x + m[3 + k] * y + m[6 + k] * z; }

/* a cut across a limb: a flat round of half width w, a back hb and a belly hp (n: how square); the way to its edge, by its own slope */
static inline F fatia(F x, F z, F w, F hb, F hp, F nb, F np, F *kk) {
  F h = z > 0 ? hb : hp, n = z > 0 ? nb : np, a = mx(fabsf(x) / w, 1e-3f), e = mx(fabsf(z) / h, 1e-3f), an = powf(a, n - 1), en = powf(e, n - 1), k = powf(an * a + en * e, 1 / n), g = powf(k, 1 - n) * sqrtf(an * an / (w * w) + en * en / (h * h));
  if (kk) *kk = k; return (k - 1) / mx(g, 1e-3f);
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
typedef struct { F *g, o[3], h, mole; int n[3]; } Toque;
static Toque TQ[4]; static int NTQ;
void tira_toques(void) { for (int i = 0; i < NTQ; i++) free(TQ[i].g); NTQ = 0; }
void poe_toque(const F *g, F ox, F oy, F oz, F h, long nx, long ny, long nz, F mole) { Toque *t = TQ + NTQ++; t->g = malloc(nx * ny * nz * sizeof(F)); memcpy(t->g, g, nx * ny * nz * sizeof(F)); t->o[0] = ox; t->o[1] = oy; t->o[2] = oz; t->h = h; t->n[0] = nx; t->n[1] = ny; t->n[2] = nz; t->mole = mole; }
static F toque(const Toque *t, F x, F y, F z) { F q[3] = {(x - t->o[0]) / t->h, (y - t->o[1]) / t->h, (z - t->o[2]) / t->h}; int i[3]; for (int k = 0; k < 3; k++) { if (q[k] < 0 || q[k] >= t->n[k] - 1) return 99; i[k] = (int)q[k]; q[k] -= i[k]; }
  F r = 0; for (int c = 0; c < 8; c++) r += t->g[((long)(i[2] + (c >> 2)) * t->n[1] + i[1] + (c >> 1 & 1)) * t->n[0] + i[0] + (c & 1)] * ((c & 1) ? q[0] : 1 - q[0]) * ((c >> 1 & 1) ? q[1] : 1 - q[1]) * ((c >> 2) ? q[2] : 1 - q[2]); return r; }

/* ---- the forearm that turns, the elbow, the upper arm ---- */
static F braco(F x, F y, F z) {
  F q[3], d; const Osso *A = OS + ANTE, *B = OS + BRACO; lo(A, x, y, z, q); F L = A->L, s = q[1] / L, u = cl(s, -.25f, 1.12f);
  /* the frame turns from the elbow to the wrist, late: the radius goes round the ulna */
  F a = P(giro) * tb(T_giro, u), c = cosf(a), e = sinf(a), X = q[0] * c + q[2] * e, Z = -q[0] * e + q[2] * c;
  d = torno(X, Z, u, T_ante_r, T_ante_u, T_ante_d, T_ante_v, 2.15f); F e0 = -q[1] - .06f * L, e1 = q[1] - L * 1.11f; if (e0 > -20) d = smax(d, e0, 22); if (e1 > -20) d = smax(d, e1, 20);
  F p[3]; lo(B, x, y, z, p); F t = cl(p[1] / B->L, 0, 1.12f), b = torno(p[0], p[2], t, T_braco_l, T_braco_m, T_braco_f, T_braco_t, 2.1f); b = smax(b, p[1] - B->L * 1.03f, 24);
  d = smin(d, b, P(cotovelo_junta));
  /* the point of the elbow, and the bone's two sides */
  mundo(A, 0, 0, 0, q); F r[3] = {x - B->o[0] - B->L * B->m[3], y - B->o[1] - B->L * B->m[4], z - B->o[2] - B->L * B->m[5]}; (void)q;
  { F g[3]; lo(A, x, y, z, g); F fx = g[0] + P(olec_x), fy = g[1] + P(olec_y), fz = g[2] - P(olec_z); d = smin(d, elip(fx, fy, fz, 21, 23, 14), P(olec_k)); (void)r; }
  { F g[3]; lo(B, x, y, z, g); g[1] -= B->L; d = smin(d, elip(g[0] + P(epi_m), g[1] + 4, g[2] + 2, 9, 11, 10), 13); d = smin(d, elip(g[0] - P(epi_l), g[1] + 4, g[2] + 1, 9, 13, 11), 15); }
  /* it ends as a sculptor cuts it: one clean plane at the middle of the upper arm */
  return smax(d, B->L * P(corte) - p[1], 3);
}

/* ---- a finger, from its bone in the palm to its tip, is ONE tube along a bent line: at a joint the back goes round it as a wheel goes round its axle, the belly meets itself in a crease.
   (Lengths of flesh laid end to end swelled into a ring wherever two of them met.) ---- */
typedef struct { F d, y, raiz; F q[4][3]; } Dedo;       /* its field; how far past its knuckle the place is (mm) */
/* the back of a bent joint: between the end of one length (q) and the start of the next (r) the section goes round, as on a wheel */
static F roda(const F *q, const F *r, F L, F b, F s, int tw, int td, int tp) { F e = q[1] - L, t = e / mx(e - r[1], 1e-4f), xx = q[0] + (r[0] - q[0]) * t, zz = q[2] + (r[2] - q[2]) * t, g = len3(q[0], e, q[2]) / mx(sqrtf(xx * xx + zz * zz), 1e-3f); return fatia(xx * g, zz * g, b * tb(tw, s), b * tb(td, s), b * tb(tp, s), P(costas_n), P(barriga_n), 0); }
static F alem(F u, F z, F b) { return u < 0 ? -u * (.8f + 5 * sst(0, .4f * b, z)) : 0; }      /* (a length's flesh fades past its end: softly at the belly, at once on the back) */
static void dedo(int f, F x, F y, F z, Dedo *D) {
  int n = f ? 3 : 2, tw = f ? T_ded_w : T_pol_w, td = f ? T_ded_d : T_pol_d, tp = f ? T_ded_p : T_pol_p; F b = BF[f], s0 = f ? -1 : 0, d = 1e3f, v; const F nb = P(costas_n), np = P(barriga_n);
  for (int j = 0; j <= n; j++) lo(OS + 4 * f + j, x, y, z, D->q[j]);
  for (int j = 0; j <= n; j++) { const F *q = D->q[j]; F L = OS[4 * f + j].L, c = b * (f ? P(ponta_c) : P(polegar_c)), Lx = j == n ? L - c : L, yy = q[1];
    F reto = j ? 1 - sst(.12f, .34f, DOBRA[4 * f + j]) : 0, adiante = j < n ? 1 - sst(.12f, .34f, DOBRA[4 * f + j + 1]) : 0, m = P(junta_m);
    if (yy > L + m && j < n) continue; if (yy < -m && j) continue; (void)adiante;
    F s = s0 + j + (yy < 0 ? (j ? yy / OS[4 * f + j - 1].L : 0) : yy > L && j < n ? 1 + (yy - L) / OS[4 * f + j + 1].L : yy / L), w = b * tb(tw, s), hb = b * tb(td, s), hp = b * tb(tp, s), k;
    if (j == n && yy > Lx) { F t = (yy - Lx) / c; F ta = mn(t, 1); s = s0 + j + (Lx + c * (ta - .225f * ta * ta)) / L; w = b * tb(tw, s); hb = b * tb(td, s); hp = b * tb(tp, s); v = fatia(q[0], q[2], w, hb, hp, nb, np, &k); F m = P(ponta_n), g = powf(powf(k, m) + powf(t, m), 1 / m), e = powf(g, 1 - m) * sqrtf(powf(k, 2 * m - 2) * 1.f / (mn(w, hb) * mn(w, hp)) + powf(t, 2 * m - 2) / (c * c)); v += ((g - 1) / mx(e, 1e-3f) - v) * sst(0, .4f, t); }      /* (the tube's measure becomes the cap's little by little: off the skin they differ, and the nail is made off the skin) */
    else { v = fatia(q[0], q[2], w, hb, hp, nb, np, 0); if (yy < 0) v = smax(v, -yy - 6, 8); }
    if (d > 900) { d = v; continue; }
    /* a little bent, one length passes into the next over a few millimetres; much bent, they press on each other */
    /* (at a finger's root the fold lies in the palm's own cushion, and is soft) */
    F e = OS[4 * f + j - 1].L - D->q[j - 1][1], ov = mn(e, yy), passa = e < -m ? mn(d, v) : d + (v - d) * sst(0, 1, (yy + m) / mx(yy + e + 2 * m, 1e-3f)), aperta = yy < 0 && e < 0 ? roda(D->q[j - 1], q, OS[4 * f + j - 1].L, b, s0 + j, tw, td, tp) : smin(d + alem(e, D->q[j - 1][2], b), v + alem(yy, q[2], b), .02f + P(junta_k) * b * sst(0, .7f * b, ov) + (f && j == 1 ? 4.5f * sst(0, 1.8f, ov) * sst(-.2f * b, -.8f * b, .5f * (q[2] + D->q[0][2])) : 0)); d = passa * reto + aperta * (1 - reto); }
  for (int j = 0; j < n; j++) { const F *q = D->q[j], *r = D->q[j + 1]; if (q[1] > OS[4 * f + j].L && r[1] < 0) { v = roda(q, r, OS[4 * f + j].L, b, s0 + j + 1, tw, td, tp); d = d > 900 ? v : mn(d, v); } }
  D->d = d; F y1 = D->q[1][1], y0 = D->q[0][1] - OS[4 * f].L; D->y = y1 <= 0 ? mn(y0, 0) : y0 < 0 ? mn(y1, mx(y0 + 14, 0) / mx(-y0 / 14, .02f)) : y1;
}

/* ---- the palm: what lies on the four bones ---- */
static F palma(F x, F y, F z, F d) {
  F q[3]; lo(OS + MAO, x, y, z, q);
  d = smin(d, elip(q[0] - P(carpo_x), q[1] - P(carpo_y), q[2] - P(carpo_z), P(carpo_a), P(carpo_b), P(carpo_c)), P(carpo_k));
  d = smin(d, elip(q[0] - P(hipo_x) - .10f * (q[1] - P(hipo_y)), q[1] - P(hipo_y), q[2] - P(hipo_z), P(hipo_a), P(hipo_b), P(hipo_c)), P(hipo_k));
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
  if (u < 0) { F t = cl(((p[0]-b[0])*(c[0]-b[0])+(p[1]-b[1])*(c[1]-b[1])+(p[2]-b[2])*(c[2]-b[2])) / mx((c[0]-b[0])*(c[0]-b[0])+(c[1]-b[1])*(c[1]-b[1])+(c[2]-b[2])*(c[2]-b[2]), 1e-6f), 0, 1); u = 0; v = 1 - t; w = t; if (v < 0 || w < 0) {} }
  else if (v < 0) { F t = cl(d21 / d11, 0, 1); v = 0; w = t; u = 1 - t; } else if (w < 0) { F t = cl(d20 / d00, 0, 1); w = 0; v = t; u = 1 - t; }
  F s = 0; for (int k = 0; k < 3; k++) { F e = p[k] - u * a[k] - v * b[k] - w * c[k]; s += e * e; } return sqrtf(s) - (u * ra + v * rb + w * rc);
}
#define NT_ 7
static F TEIA[NT_ + 2][4];                              /* the free edge of the skin between thumb and index, from the thumb to the index; then the place in the hand it all comes from */
void poe_teia(const F *t) { memcpy(TEIA, t, sizeof TEIA); }
static F teia(F x, F y, F z) { F p[3] = {x, y, z}, d = 1e3f; const F *c = TEIA[NT_ + 1]; for (int i = 0; i < NT_; i++) d = mn(d, tri3(p, c, TEIA[i], TEIA[i + 1], c[3], TEIA[i][3], TEIA[i + 1][3])); return d; }

/* the folds of a joint: on the back a few short wrinkles, no two alike, that the bending pulls out flat, on a loose cushion; on the belly the crease the finger closes on, dying before the sides.
   q, r: the point in the bone before and after */
static inline F acaso(int a, int b) { return canto_(a * 7 + 3, b * 5 + 1, a + 11 * b); }
static F pregas(int f, int j, const F *q, const F *r, F L) {
  F b = BF[f], th = DOBRA[4 * f + j], y0 = q[1] - L, y1 = r[1], zz = .5f * (q[2] + r[2]), xx = r[0], s, g = 0; if (fabsf(y0) > 16 && fabsf(y1) > 16) return 0;
  int fim = f ? j == 3 : j == 2, id = 5 * f + j; F rr = b * .8f, nx = xx / b;
  if (zz > -.30f * b) {
    if (y1 > 0) s = y1 + rr * th * .5f; else if (y0 < 0) s = y0 - rr * th * .5f; else s = rr * (atan2f(mx(y0, 0), mx(q[2], .5f)) - th * .5f);
    F S0 = b * (fim ? .42f : .74f), m = s / (1 + rr * th / (2 * S0)), quieto = 1 - .88f * sst(.15f, .95f, th), no = sst(-.30f, .20f, zz / b); int k = fim ? 3 : 5; F w = m + .55f * grao(.30f * xx + 7 * f, .25f * m + 3 * j, f + .5f);
    for (int i = 0; i < k; i++) { F c = ((i + .5f) / k * 2 - 1) * S0 * .92f + .16f * S0 * acaso(id, i), lado = .16f * acaso(id + 40, i), meia = (.92f + .16f * acaso(id + 80, i)) * (1 - .22f * fabsf(c) / S0), forca = .62f + .38f * acaso(id + 120, i), lg = P(nos_larga) * (1.25f + .35f * acaso(id + 160, i));
      F cur = c * (1 - .30f * nx * nx) + .5f * acaso(id + 200, i) * nx, e = (w - cur) / lg, a = (nx - lado) / meia; if (fabsf(e) > 3) continue; g -= P(nos_prega) * quieto * no * forca * expf(-e * e) * sst(1.f, .25f, fabsf(a)); }
    F u = m / (S0 * 1.05f), t = nx / .85f; g += P(nos_fofo) * (1 - .8f * cl(th / .8f, 0, 1)) * no * expf(-u * u - t * t);
  } else {
    s = .5f * (y0 + y1); F pw = sst(-.38f, -.80f, zz / b) * sst(1.02f, .55f, fabsf(nx)), raso = 1 - .55f * cl(th / 1.0f, 0, 1), v = s + (.05f + .05f * acaso(id, 9)) * xx + .8f * nx * nx + .5f * grao(.22f * xx + 3 * f, j, 2.5f), l = P(prega_larga);
    F o = v + (fim ? -2.4f : 3.0f + .4f * acaso(id, 7)) + .7f * nx * acaso(id, 5); g -= P(prega_dedo) * raso * pw * (expf(-v * v / (l * l)) + (fim ? .18f : .42f) * expf(-o * o / (l * l * .7f)));
  }
  return g;
}
/* the nail: the flesh's own back carried straight on toward the tip as a thin plate; its root and its sides go under the skin without a step, a low roll of flesh round them, and only its free edge
   stands on its own. All of it a smooth rise or fall of the skin, so that no hole can open at its border. q: the point in the last bone */
static F unha(int f, const F *q, F L, F d, int *mat) {
  F b = BF[f], w = b * P(unha_l) * (f ? 1 : P(unha_pol)), y1 = L - P(unha_sai) * b, len = b * P(unha_c) * (f ? 1 : P(unha_pol)), y0 = y1 - len, x = q[0], y = q[1], z = q[2]; if (z < -.42f * b || y < y0 - 6 || d > 4 || y > y1 + 6) return d;
  int tw = f ? T_ded_w : T_pol_w, td = f ? T_ded_d : T_pol_d; F ym = y0 + .42f * len, sm = 2 + ym / L, H = b * tb(td, sm), W = b * tb(tw, sm), n = P(costas_n), yb = y - y0, u = yb / len, inc = b * (tb(td, sm + .06f) - tb(td, sm - .06f)) / (.12f * L), ax = mn(fabsf(x) / W, .93f), alto = H * powf(1 - powf(ax, n), 1 / n), dx = -H / W * powf(ax, n - 1) * powf(1 - powf(ax, n), 1 / n - 1);
  F N = alto + inc * (y - ym) - P(unha_arco) * (y - ym) * (y - ym) / len, c = 1 / sqrtf(1 + dx * dx + inc * inc), pl = (z - N) * c;
  /* its outline: round at the root, nearly straight sides, the free edge a bow */
  F wl = w * (.93f + .07f * sst(0, .45f, u) - .10f * sst(.65f, 1.f, u)), ov = P(unha_oval), fora = yb < len * .45f ? elip(x, mn(yb - len * .40f, 0), 0, wl, len * .40f, 1e3f) : elip(x, mx(yb - len * (1 - ov), 0), 0, wl, len * ov + 1e-3f, 1e3f);
  F s = sst(.25f, .75f, u), livre = sst(.45f, .95f, u), bem = sst(-.42f * b, -.12f * b, z), risc = P(unha_risca) * grao(1.5f * x + 9 * f, .04f * y, 3 * f) + P(unha_onda) * grao(.35f * x + 5 * f, .10f * y, 7);
  F Pn = (d + P(unha_baixa) * (.55f + .45f * sst(.4f * w, .9f * w, fabsf(x)))) * (1 - s) + (pl + .12f) * s - risc;
  F t = (fora - 1.15f) / (fora < 1.15f ? .75f : 1.25f), g = fora / .42f; d += (P(unha_sulco) * expf(-g * g) * (1 - s * .5f) - P(unha_dobra) * (.85f - .25f * sst(.25f, 0, u)) * expf(-t * t)) * (1 - livre) * bem;
  F dentro = sst(.40f, -.40f, fora) * bem; F r = d + dentro * cl(Pn - d, -.55f, 2.5f);
  F esp = P(unha_e), Pf = Pn + 1.6f * sst(.80f, .45f, u), placa = smax(fora + .12f, smax(Pf, -Pf - esp, .12f), .22f); r = smin(r, placa + 1.5f * sst(.05f * b, -.35f * b, z), .28f);
  if (dentro > .5f && fabsf(Pn) < 1.2f) { F lua = elip(x, yb - len * .05f, 0, w * .62f, len * .22f, 1e3f); *mat = lua < 0 ? 2 : 1; } return r;
}

/* the lumps, the lines and the grain of the skin: before the nail, that lies over them */
static F miudo(F x, F y, F z, F d) { F q[3]; lo(OS + MAO, x, y, z, q); F fino = sst(150, 95, len3(q[0], q[1] - 70, q[2] + 20)); if (fabsf(d) < 14) d -= bolas(x, y, z) + linhas(x, y, z) + P(pele_larga) * (.3f + .7f * fino) * grao(.09f * x, .09f * y, .09f * z) + P(pele_fina) * fino * grao(.55f * x, .55f * y, .55f * z); return d; }
static F pele(F x, F y, F z, int *mat) {
  *mat = 0; F q[3]; const Osso *M = OS + MAO; lo(M, x, y, z, q); F r = len3(q[0], q[1] - 95, q[2] + 25), A = 1e3f; int perto = r < 190;
  if (q[1] < 70) A = braco(x, y, z);
  if (!perto) return miudo(x, y, z, A);
  Dedo D[5]; F best = 1e3f, seg = 1e3f, d = 1e3f; int bf = -1;
  for (int f = 0; f < 5; f++) { dedo(f, x, y, z, D + f); if (D[f].d < best) { seg = best; best = D[f].d; bf = f; } else seg = mn(seg, D[f].d); }
  /* four tubes under one skin: apart on the back but for the skin between, one flesh on the inside; past the webs each goes its own way */
  F kp = P(palma_junta) + (P(palma_carne) - P(palma_junta)) * sst(4, -8, q[2]);
  for (int f = 1; f < 5; f++) { F s = f > 1 ? mn(D[f].y, D[f - 1].y) : 99, k = .001f + P(encosta_k) * sst(0, 9, s) + kp * sst(P(raiz_ate), P(raiz_de), s); d = f == 1 ? D[1].d : smin(d, D[f].d, k); }
  F ym = mn(mn(D[1].y, D[2].y), mn(D[3].y, D[4].y)), solo = sst(P(raiz_ate) + 6, P(raiz_de), ym);   /* (1 in the palm, 0 where the fingers are alone) */
  if (solo > 0) { d = palma(x, y, z, d);
    for (int f = 1; f < 4; f++) { const Osso *a = OS + 4 * f + 1, *b = OS + 4 * f + 5; F u[3], w[3]; mundo(a, 0, P(teia_y) * a->L, P(teia_z), u); mundo(b, 0, P(teia_y) * b->L * (f == 3 ? 1.12f : 1), P(teia_z), w); d = smin(d, cap(x, y, z, u[0], u[1], u[2], w[0], w[1], w[2], P(teia_r), P(teia_r)), P(teia_kk) * solo + .01f); } }
  if (A < 900) d = smin(d, A, P(pulso_k));
  { F t = tenar(D, x, y, z), k = .001f + P(encosta_k) * sst(0, 9, D[0].y) + P(tenar_junta) * sst(16, 0, D[0].y) * (solo * .9f + .1f); d = smin(d, t, k); F te = teia(x, y, z); d = smin(d, te, P(teia_k)); }
  if (bf >= 0 && fabsf(d) < 6 && D[bf].y > 4) { Dedo *E = D + bf; int n = bf ? 3 : 2; F g = 0; for (int j = 2; j <= n; j++) g += pregas(bf, j, E->q[j - 1], E->q[j], OS[4 * bf + j - 1].L); d -= g * sst(.2f, 1.8f, seg - best); d = miudo(x, y, z, d); if (E->q[n][1] > 0) d = unha(bf, E->q[n], OS[4 * bf + n].L, d, mat); } else d = miudo(x, y, z, d);
  return d;
}

static F campo_(F x, F y, F z, int *mat) {
  int m; F d = pele(x, y, z, &m);
  for (int i = 0; i < NTQ; i++) { F o = toque(TQ + i, x, y, z); if (o > 12) continue; F s = TQ[i].mole; if (s <= 0) { d -= P(incha) * sst(3.5f, 0, fabsf(d)) * sst(5, .3f, o); d = smax(d, -o - P(aperta), .5f); } else d = smax(d, d * s - o * (1 - s), .8f); }
  if (mat) *mat = m; return d;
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
