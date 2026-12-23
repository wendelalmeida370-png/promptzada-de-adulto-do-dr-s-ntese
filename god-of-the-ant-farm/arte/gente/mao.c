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

/* a length of flesh round a bone (its own frame): at each place a half width, a back and a belly; the ends are rounded. s0: the tables' place at its start */
static F carne(const F *q, F L, F Lx, int tw, int td, int tp, F b, F s0, F n, F c0, F c1) {
  F y = cl(q[1], 0, Lx), s = s0 + (Lx < L ? smin(mx(q[1], 0), Lx, 9) : y) / L, w = b * tb(tw, s), h = b * (q[2] > 0 ? tb(td, s) : tb(tp, s)), yy = q[1] - y, c = yy < 0 ? c0 : c1; w = mx(w, .5f); h = mx(h, .5f);
  F a = fabsf(q[0]) / w, e = fabsf(q[2]) / h, g = yy / c, k; a = mx(a, 1e-4f); e = mx(e, 1e-4f); F r2 = powf(powf(a, n) + powf(e, n), 2 / n); k = sqrtf(r2 + g * g);
  F k1 = len3(a / w, yy / (c * c), e / h); return k1 < 1e-5f ? -mn(w, h) : k * (k - 1) / k1;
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
  { F g[3]; lo(A, x, y, z, g); F fx = g[0] + P(olec_x), fy = g[1] + P(olec_y), fz = g[2] - P(olec_z); d = smin(d, elip(fx, fy, fz, 15, 19, 12), P(olec_k)); (void)r; }
  { F g[3]; lo(B, x, y, z, g); g[1] -= B->L; d = smin(d, elip(g[0] + P(epi_m), g[1] + 4, g[2] + 2, 9, 11, 10), 13); d = smin(d, elip(g[0] - P(epi_l), g[1] + 4, g[2] + 1, 9, 13, 11), 15); }
  /* it ends as a sculptor cuts it: one clean plane at the middle of the upper arm */
  return smax(d, B->L * P(corte) - p[1], 3);
}

/* ---- the palm: four bones and what lies on them ---- */
static F palma(F x, F y, F z) {
  /* (on the back the bones are told apart; on the inside one flesh lies over them all) */
  F d = 1e3f, q[3], M_[3]; const Osso *M = OS + MAO; lo(M, x, y, z, M_); F kp = P(palma_junta) + (P(palma_carne) - P(palma_junta)) * sst(4, -8, M_[2]);
  for (int f = 1; f < 5; f++) { const Osso *B = OS + 4 * f; lo(B, x, y, z, q); F v = carne(q, B->L, B->L, T_mc_w, T_mc_d, T_mc_p, BF[f], 0, 2.3f, 9, BF[f] * P(cabeca_mc)); d = smin(d, v, kp); }

  memcpy(q, M_, 12);
  d = smin(d, elip(q[0] - P(carpo_x), q[1] - P(carpo_y), q[2] - P(carpo_z), P(carpo_a), P(carpo_b), P(carpo_c)), P(carpo_k));
  d = smin(d, elip(q[0] - P(hipo_x) - .10f * (q[1] - P(hipo_y)), q[1] - P(hipo_y), q[2] - P(hipo_z), P(hipo_a), P(hipo_b), P(hipo_c)), P(hipo_k));
  return d;
}
/* the thumb's bone in the palm with its mound, and the skin between it and the index */
static F tenar(F x, F y, F z, F d) {
  F q[3]; const Osso *B = OS; lo(B, x, y, z, q); F v = carne(q, B->L, B->L, T_pol_w, T_pol_d, T_pol_p, BF[0], 0, 2.2f, 10, BF[0] * .95f);
  F a = P(tenar_a), b = P(tenar_b), c = P(tenar_c);
  F t[3] = {q[0] + P(tenar_x), q[1] - B->L * P(tenar_y), q[2] + P(tenar_z)}; F e = elip(t[0], t[1], t[2], a, b, c);
  v = smin(v, e, P(tenar_k)); return smin(d, v, P(tenar_junta));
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

/* ---- a finger ---- */
typedef struct { F d, base; F q[4][3]; } Dedo;
static void dedo(int f, F x, F y, F z, Dedo *D) {
  int n = f ? 3 : 2, tw = f ? T_ded_w : T_pol_w, td = f ? T_ded_d : T_pol_d, tp = f ? T_ded_p : T_pol_p; F b = BF[f], d = 1e3f, kj = P(junta_k) * b;
  for (int j = 1; j <= n; j++) { const Osso *B = OS + 4 * f + j; F *q = D->q[j]; lo(B, x, y, z, q); F s0 = f ? j - 1 : j, c1 = j == n ? b * (f ? P(ponta_c) : P(polegar_c)) : b * tb(td, s0 + 1), Lx = j == n ? B->L - c1 : B->L, v = carne(q, B->L, Lx, tw, td, tp, b, s0, j == n ? 2.15f : 2.35f, b * tb(td, s0), c1); if (j == 1) D->base = v; d = smin(d, v, kj); }
  D->d = d;
}
/* the folds of a joint: on the back a nest of short bows that the bending pulls out flat, on the belly the crease the finger closes on. q, r: the point in the bone before and after */
static F pregas(int f, int j, const F *q, const F *r, F L) {
  F b = BF[f], th = DOBRA[4 * f + j], y0 = q[1] - L, y1 = r[1], zz = .5f * (q[2] + r[2]), xx = r[0], s, g = 0; if (fabsf(y0) > 16 && fabsf(y1) > 16) return 0;
  F rr = b * .8f, fim = f ? j == 3 : j == 2;
  if (zz > -.35f * b) {
    if (y1 > 0) s = y1 + rr * th * .5f; else if (y0 < 0) s = y0 - rr * th * .5f; else s = rr * (atan2f(mx(y0, 0), mx(q[2], .5f)) - th * .5f);
    F S0 = b * (fim ? .5f : .72f), m = s / (1 + rr * th / (2 * S0)), quieto = 1 - .8f * cl(th / 1.2f, 0, 1), nx = xx / b, no = sst(-.30f, .25f, zz / b) * sst(1.05f, .55f, fabsf(nx));
    int k = fim ? 2 : 4; F passo = 2 * S0 / k, borda = expf(-m * m / (S0 * S0 * .9f));
    F w = m + .5f * grao(.33f * xx + 7 * f, .3f * m + 3 * j, f + .5f) , c = w / passo; F curva = (c > 0 ? -1 : 1) * .10f * passo * nx * nx * 6 * cl(fabsf(c), 0, 1.5f); c = (w - curva) / passo; F i = floorf(c + .5f), e = c - i; F forca = .65f + .35f * grao(i * 1.7f + 4 * f, 3 * j, .2f * xx); if (fabsf(i) > k / 2) forca = 0;
    g -= P(nos_prega) * quieto * borda * no * forca * expf(-e * e * passo * passo / (P(nos_larga) * P(nos_larga)));
    /* the bone under it: two heads side by side when it is bent, a loose cushion when it is straight */
    g += P(nos_fofo) * (1 - cl(th / .9f, 0, 1)) * borda * no * .8f;
  } else {
    s = .5f * (y0 + y1); F pw = sst(-.35f, -.72f, zz / b), raso = 1 - .55f * cl(th / 1.0f, 0, 1), v = s + .05f * xx + .9f * (xx / b) * (xx / b) + .5f * grao(.25f * xx + 3 * f, j, 2.5f);
    if (fim) g -= P(prega_dedo) * raso * pw * (expf(-v * v / .9f) + .3f * expf(-(v - 2.4f) * (v - 2.4f) / .8f)); else g -= P(prega_dedo) * raso * pw * (expf(-v * v / 1.3f) + .45f * expf(-(v + 2.8f + .5f * xx / b) * (v + 2.8f + .5f * xx / b) / .7f));
  }
  return g;
}
/* the nail: a plate bent across, set in its folds, its free edge over the flesh. q: the point in the last bone. In d the flesh; out the flesh with its nail */
static F unha(int f, const F *q, F L, F d, int *mat) {
  F b = BF[f], w = b * P(unha_l) * (f ? 1 : P(unha_pol)), y1 = L + P(unha_sai), len = b * P(unha_c) * (f ? 1 : P(unha_pol)), y0 = y1 - len, x = q[0], y = q[1], z = q[2]; if (z < -.22f * b || y < y0 - 6 || d > 4) return d;
  F yb = y - y0, u = yb / len, R = w * P(unha_r), zs = b * tb(f ? T_ded_d : T_pol_d, 2 + cl((y0 + 1.5f) / L, 0, 1)) - P(unha_funda) * b, xr = mn(fabsf(x), R * .98f);
  /* its height: at the root and down its sides it is laid on the flesh, a hair under the skin; toward the free edge it is a bent plate that goes on where the flesh rounds away */
  F N = zs - P(unha_desce) * yb - P(unha_arco) * yb * yb / len - (R - sqrtf(R * R - xr * xr)), s = sst(.35f, .95f, u) * sst(-.10f * b, .25f * b, z), h = (d + P(unha_baixa)) * (1 - s) + (z - N) * s - 3 * sst(.08f * b, -.2f * b, z);
  /* its outline: round at the root, the sides nearly straight, the free edge a bow */
  F wl = w * (.90f + .10f * sst(0, .5f, u) - .12f * sst(.6f, 1.f, u)), pl = P(unha_oval), fora = yb < len * .5f ? elip(x, mn(yb - len * .42f, 0), 0, wl, len * .42f, 1e3f) : elip(x, mx(yb - len * (1 - pl), 0), 0, wl, len * pl + 1e-3f, 1e3f);
  F lado = sst(len * 1.0f, len * .66f, yb) * sst(-.2f * b, 0, z), t = (fora - .7f) / (fora < .7f ? .55f : 1.2f); d -= P(unha_dobra) * (.75f + .25f * sst(.3f, 0, u)) * expf(-t * t) * lado * sst(5, 1.2f, fabsf(h));   /* the folds: a soft roll of flesh all round but at the free edge */
  F esp = P(unha_e) + .35f * sst(.75f, 1.f, u), risc = P(unha_risca) * grao(1.7f * x + 9 * f, .05f * y, 3 * f) + P(unha_onda) * grao(.4f * x + 5 * f, .12f * y, 7);
  if (fora < 1 && h > -5) d = smax(d, -smax(mx(fora + .10f, .02f * b - z), -h - .5f * esp, .2f), .15f);      /* the bed */
  d = smin(d, smax(smax(fora + .15f, fabsf(h + esp + 1.3f) - 1.3f, .4f), mx(yb - len * P(unha_livre), .02f * b - z), .6f), .8f);   /* the flesh that holds it from below, nearly to its edge */
  F placa = smax(smax(fora, -.06f * b - z, .5f), fabsf(h + esp * .5f - risc) - esp * .5f, .25f);
  { F lua = elip(x, yb - len * .02f, 0, w * .60f, len * .24f, 1e3f); placa -= .04f * sst(.35f, -.35f, lua) * sst(1, 0, fabsf(h)); if (placa < d) *mat = lua < 0 ? 2 : 1; }
  return smin(d, placa, .30f);
}

/* the lumps, the lines and the grain of the skin: before the nail, that lies over them */
static F miudo(F x, F y, F z, F d) { F q[3]; lo(OS + MAO, x, y, z, q); F fino = sst(150, 95, len3(q[0], q[1] - 70, q[2] + 20)); if (fabsf(d) < 14) d -= bolas(x, y, z) + linhas(x, y, z) + P(pele_larga) * grao(.09f * x, .09f * y, .09f * z) + P(pele_fina) * fino * grao(.55f * x, .55f * y, .55f * z); return d; }
static F pele(F x, F y, F z, int *mat) {
  *mat = 0; F q[3]; const Osso *M = OS + MAO; lo(M, x, y, z, q); F r = len3(q[0], q[1] - 95, q[2] + 25), A = 1e3f; int perto = r < 190;
  if (q[1] < 70) A = braco(x, y, z);
  if (!perto) return miudo(x, y, z, A);
  A = smin(A, palma(x, y, z), P(pulso_k)); A = tenar(x, y, z, A); A = smin(A, teia(x, y, z), P(teia_k));
  Dedo D[5]; F best = 1e3f; int bf = -1;
  for (int f = 0; f < 5; f++) { const F *c = BOLA_F[f]; F e = len3(x - c[0], y - c[1], z - c[2]) - c[3]; if (e > 6 && e > A + 3) { D[f].d = 1e3f; continue; } if (e > 14) { D[f].d = D[f].base = e; continue; }
    dedo(f, x, y, z, D + f); F v = D[f].q[1][1], k = f ? .5f + P(raiz_k) * sst(P(raiz_ate), P(raiz_de), v) : .5f + 11 * sst(16, 0, v); A = smin(A, D[f].base, k); if (D[f].d < best) { best = D[f].d; bf = f; } }
  /* the webs: a fold of skin from finger to finger, low toward the palm */
  for (int f = 1; f < 4; f++) { const Osso *a = OS + 4 * f + 1, *b = OS + 4 * f + 5; F u[3], w[3]; mundo(a, 0, P(teia_y) * a->L, P(teia_z), u); mundo(b, 0, P(teia_y) * b->L * (f == 3 ? 1.12f : 1), P(teia_z), w); A = smin(A, cap(x, y, z, u[0], u[1], u[2], w[0], w[1], w[2], P(teia_r), P(teia_r)), P(teia_kk)); }
  F d = A;
  for (int f = 0; f < 5; f++) { if (D[f].d > 900) continue; d = smin(d, D[f].d, .001f + P(encosta_k) * sst(0, 9, D[f].q[2][1])); }
  if (bf >= 0 && fabsf(d) < 6) { Dedo *E = D + bf; int n = bf ? 3 : 2; F g = 0; for (int j = 2; j <= n; j++) g += pregas(bf, j, E->q[j - 1], E->q[j], OS[4 * bf + j - 1].L); d -= g * sst(2.2f, .6f, best - d); d = miudo(x, y, z, d); if (E->q[n][1] > 0) d = unha(bf, E->q[n], OS[4 * bf + n].L, d, mat); } else d = miudo(x, y, z, d);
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
