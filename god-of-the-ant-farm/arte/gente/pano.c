/* pano.c: the wool settling on a body (pano.py calls it): two sheets of particles held by their threads. Every thread is a chain and is solved
   WHOLE, end to end (a tridiagonal system: from the hem in front, over the shoulder, to the hem behind), so that a long tunic hangs without
   stretching however many points it has; the bending of each thread is solved whole too (five diagonals). What lies on the body lies there: it
   holds its thread, and lets go when it is pulled more than it rubs. One processor, sixteen threads of cloth side by side. Metres. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float F;
enum { LN = 16 };
typedef F V[LN] __attribute__((aligned(64)));
#define L16 _Pragma("omp simd") for (int l = 0; l < LN; l++)
static inline F mn(F a, F b) { return a < b ? a : b; }
static inline F mx(F a, F b) { return a > b ? a : b; }
static inline F cl(F x, F a, F b) { return x < a ? a : x > b ? b : x; }
static inline F smin(F a, F b, F k) { F h = mx(k - fabsf(a - b), 0) / k; return mn(a, b) - h * h * k * .25f; }
static void *guarda(size_t n) { void *p = 0; if (posix_memalign(&p, 64, n + 64)) abort(); memset(p, 0, n + 64); return p; }

/* ------------------------------ the body: a grid of distances, and two arms that come down ------------------------------ */
static const F *G = 0; static long GX, GY, GZ; static F G0[3], GS; static F BR[2][3][3], BA[2][3][3], RR[5]; static int BRON = 1;
void corpo(const F *g, const long *n, const F *g0, F gs) { G = g; GX = n[0]; GY = n[1]; GZ = n[2]; for (int k = 0; k < 3; k++) G0[k] = g0[k]; GS = gs; }
static void lados(void); void bracos(const F *b, const F *a, const F *r, int on) { memcpy(BR, b, sizeof BR); memcpy(BA, a, sizeof BA); memcpy(RR, r, sizeof RR); BRON = on; lados(); }
static inline F grade(const F *p, F *n) {
  F u = (p[0] - G0[0]) / GS, v = (p[1] - G0[1]) / GS, w = (p[2] - G0[2]) / GS, fora = 0; { F a = cl(u, 0, GX - 1.001f), b = cl(v, 0, GY - 1.001f), c = cl(w, 0, GZ - 1.001f); fora = fabsf(u - a) + fabsf(v - b) + fabsf(w - c); u = a; v = b; w = c; }
  long i = (long)u, j = (long)v, k = (long)w; F a = u - i, b = v - j, c = w - k; const F *q = G + (i * GY + j) * GZ + k; long X = GY * GZ, Y = GZ; F q0 = q[0], q1 = q[1], q2 = q[Y], q3 = q[Y + 1], q4 = q[X], q5 = q[X + 1], q6 = q[X + Y], q7 = q[X + Y + 1];
  F e0 = q0 + c * (q1 - q0), e1 = q2 + c * (q3 - q2), e2 = q4 + c * (q5 - q4), e3 = q6 + c * (q7 - q6), f0 = e0 + b * (e1 - e0), f1 = e2 + b * (e3 - e2);
  if (n) { n[0] = f1 - f0; n[1] = (e1 - e0) * (1 - a) + (e3 - e2) * a; n[2] = ((q1 - q0) * (1 - b) + (q3 - q2) * b) * (1 - a) + ((q5 - q4) * (1 - b) + (q7 - q6) * b) * a; F l = 1 / sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2] + 1e-14f); n[0] *= l; n[1] *= l; n[2] *= l; }
  return f0 + a * (f1 - f0) + fora * GS;
}
/* one bone of an arm: how far, the way out, where along it */
static inline F osso(const F *p, const F *a, const F *b, F r0, F r1, F *n, F *t_) { F u[3], d[3], uu = 0, ud = 0; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; d[k] = p[k] - a[k]; uu += u[k] * u[k]; ud += u[k] * d[k]; } F t = cl(ud / uu, 0, 1), s = 0; for (int k = 0; k < 3; k++) { n[k] = d[k] - t * u[k]; s += n[k] * n[k]; } s = sqrtf(s) + 1e-9f; for (int k = 0; k < 3; k++) n[k] /= s; *t_ = t; return s - (r0 + (r1 - r0) * t); }
/* the same bone for the cloth that belongs to the trunk: it has one side only, the one that looks at the trunk. Cloth that finds itself in front of an arm that comes down, or beyond it, is swept in: no skirt is caught round a wrist */
static F DEN[2][2][3], LADO[2][2][3];
static void lados(void) { for (int s = 0; s < 2; s++) for (int o = 0; o < 2; o++) { const F *a = BR[s][o], *b = BR[s][o + 1]; F u[3], g[3] = {0, 1.0f, -.01f}, l = 0, q = 0; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; l += u[k] * u[k]; g[k] -= .5f * (a[k] + b[k]); } l = 1 / sqrtf(l); for (int k = 0; k < 3; k++) { u[k] *= l; q += u[k] * g[k]; } l = 0; for (int k = 0; k < 3; k++) { g[k] -= q * u[k]; l += g[k] * g[k]; } l = 1 / sqrtf(l + 1e-12f); for (int k = 0; k < 3; k++) DEN[s][o][k] = g[k] * l; for (int k = 0; k < 3; k++) LADO[s][o][k] = u[(k + 1) % 3] * DEN[s][o][(k + 2) % 3] - u[(k + 2) % 3] * DEN[s][o][(k + 1) % 3]; } }
static inline F parede(const F *p, int s, int o, F r0, F r1, F *n, F *t_) {
  const F *a = BR[s][o], *b = BR[s][o + 1], *g = DEN[s][o], *v = LADO[s][o]; F uu = 0, ud = 0, d[3]; for (int k = 0; k < 3; k++) { F u = b[k] - a[k]; d[k] = p[k] - a[k]; uu += u * u; ud += u * d[k]; } F t = ud / uu, fim = o ? .14f / sqrtf(uu) : 0; if (t < 0 || t >= 1 + fim) return osso(p, a, b, r0, r1, n, t_);
  F r = r0 + (r1 - r0) * mn(t, 1), x = 0, y = 0; if (t > 1) r *= 1 - (t - 1) / fim; /* (and a palm past the fingers it narrows to nothing: no cloth is hooked by the end of a hand) */ for (int k = 0; k < 3; k++) { x += d[k] * g[k]; y += d[k] * v[k]; } if (fabsf(y) >= r || x > 0 || x < -.16f) return osso(p, a, b, r0, r1, n, t_);
  F c = sqrtf(r * r - y * y), m = mx(c, .6f * r), l = 1 / sqrtf(m * m + y * y); for (int k = 0; k < 3; k++) n[k] = (g[k] * m + v[k] * y) * l; *t_ = mn(t, 1); return mx((x - c) * m * l, -.0035f);
}
/* the whole body: how far, the way out, and how far that place of it walked in this step (only the arms walk) */
static inline F corpo_(const F *p, F *n, F *anda, int tronco) {
  F m[3] = {0, 0, 0}, d = grade(p, n), k = RR[4], d0_ = d; for (int e = 0; e < 3; e++) anda[e] = 0; if (!BRON) return d;
  if (p[1] > .85f && (fabsf(p[0]) > .06f || p[2] > .10f)) for (int s = 0; s < 2; s++) for (int o = 0; o < 2; o++) { if (o == 0 && (s ? p[0] < .08f : p[0] > -.08f)) continue; F t, e = tronco ? parede(p, s, o, RR[o == 0 ? 0 : 2], RR[o == 0 ? 1 : 3], m, &t) : osso(p, BR[s][o], BR[s][o + 1], RR[o == 0 ? 0 : 2], RR[o == 0 ? 1 : 3], m, &t); if (e > d + k && e > .05f) continue;
    if (tronco) { if (d0_ < .010f || e >= d) continue; for (int q = 0; q < 3; q++) { n[q] = m[q]; anda[q] = (1 - t) * (BR[s][o][q] - BA[s][o][q]) + t * (BR[s][o + 1][q] - BA[s][o + 1][q]); } d = e; continue; }   /* (the cloth between an arm and the trunk: the trunk has it. An arm that rests against the side pushes it that far and no farther, and neither pins it there) */
    F h = mx(k - fabsf(d - e), 0) / k, w = d < e ? h * .5f : 1 - h * .5f; if (w > 0) { F l = 0; for (int q = 0; q < 3; q++) { n[q] = n[q] * (1 - w) + m[q] * w; l += n[q] * n[q]; anda[q] = anda[q] * (1 - w) + w * ((1 - t) * (BR[s][o][q] - BA[s][o][q]) + t * (BR[s][o + 1][q] - BA[s][o + 1][q])); } l = 1 / sqrtf(l + 1e-14f); for (int q = 0; q < 3; q++) n[q] *= l; } d = smin(d, e, k); }
  return d;
}
void distancia(const F *p, long n, F *d, F *g) { for (long i = 0; i < n; i++) { F m[3], a[3]; d[i] = corpo_(p + 3 * i, m, a, 0); if (g) for (int k = 0; k < 3; k++) g[3 * i + k] = m[k]; } }
void solido(const F *p, long n, F *d, F *g) { for (long i = 0; i < n; i++) { F m[3]; d[i] = grade(p + 3 * i, m); if (g) for (int k = 0; k < 3; k++) g[3 * i + k] = m[k]; } }

/* ------------------------------ the cloth ------------------------------ */
/* two sheets (0 the front, 1 the back) of W by H points; i across, j down from the shoulder; a row is kept WP long. est: 0 free, 1 lies on the body and slides, 2 lies and rubs (still), 3 held by the cord, 4 not cloth */
enum { K_h, K_grav, K_damp, K_est, K_comp, K_cis, K_dob, K_gap, K_mu, K_auto, K_muc, K_vmax, K_cinto_y, K_cinto_r, K_cinto_l, K_cinto_tilt, K_cinto_z, K_sela, K_cola, K_corda, K_chao, K_dens, K_colax, K_FIM };
static long W, WP, H, N; static F sp; static F *X[3], *Q[3], *U[3], *C[3], *R[3], *ww, *wt, *pes, *ru, *rv, *rd, *tu, *tv, *dur, *gru, *longe, *d0; static int TEIMA = 90; void teima(int n) { TEIMA = n; }
static unsigned char *est, *rot = 0, *emb = 0; static int *cos_, *jb, *perto_; static int *sol, *irm; static long nsol; static V *fu, *fv0, *fv1, *fv2; static F fator_k = -1, FIRME = 2.5f, FILTRO = .5f; static int DBG = 0; void dbg(int m, F f, F g) { DBG = m; FIRME = f; FILTRO = g; }
static int *lista = 0; static long lcap = 0, *lini; static F lfolga = -1; static int *cab, *prx; enum { HB = 1 << 18 };
#define ID(s, i, j) (((s) * H + (j)) * WP + (i))
void larga(void) { if (!N) return; for (int e = 0; e < 3; e++) { free(X[e]); free(Q[e]); free(U[e]); free(C[e]); free(R[e]); } free(ww); free(wt); free(pes); free(ru); free(rv); free(rd); free(tu); free(tv); free(dur); free(gru); free(longe); free(d0); free(est); free(cos_); free(jb); free(perto_); free(sol); free(irm); free(fu); free(fv0); free(fv1); free(fv2); free(lini); free(cab); free(prx); free(emb); emb = 0; N = 0; lfolga = -1; fator_k = -1; }
/* jb_: the last thread of each column that is cloth; cose: the columns sewn on the shoulder; ru_, rv_: the length of each thread to the right and down (0: none); m_: kilos a point as they resist (the threads that carry the rest are given more, or they tremble); pes_: how much of g they weigh; dur_: how much stiffer; gru_: how much more it clings; pares: the points sewn two by two; perto: how many threads to the nearest seam */
void novo(long W_, long H_, F sp_, const int *jb_, const int *cose, const F *ru_, const F *rv_, const F *m_, const F *pes_, const F *dur_, const F *gru_, const int *pares, long npar, const int *perto) {
  larga(); W = W_; H = H_; sp = sp_; WP = (W + LN - 1) / LN * LN; N = 2 * WP * H; for (int e = 0; e < 3; e++) { X[e] = guarda(N * 4); Q[e] = guarda(N * 4); U[e] = guarda(N * 4); C[e] = guarda(N * 4); R[e] = guarda(N * 4); }
  ww = guarda(N * 4); wt = guarda(N * 4); pes = guarda(N * 4); ru = guarda(N * 4); rv = guarda(N * 4); rd = guarda(N * 4); tu = guarda(N * 4); tv = guarda(N * 4); dur = guarda(N * 4); gru = guarda(N * 4); longe = guarda(N * 4); d0 = guarda(N * 4); est = guarda(N); cos_ = guarda(WP * 4); jb = guarda(WP * 4); perto_ = guarda(N * 4); sol = guarda(npar * 8); nsol = npar; irm = guarda(N * 4); for (long k = 0; k < N; k++) irm[k] = -1; fu = guarda((2 * H / LN + 1) * WP * 3 * sizeof(V)); fv0 = guarda((WP / LN) * 2 * H * 3 * sizeof(V)); fv1 = guarda((WP / LN) * H * 3 * sizeof(V)); fv2 = guarda((WP / LN) * H * 3 * sizeof(V)); lini = guarda((N + 1) * 8); cab = guarda(HB * 4); prx = guarda(N * 4);
  for (long i = 0; i < WP; i++) { jb[i] = i < W ? jb_[i] : -1; cos_[i] = i < W ? cose[i] : 0; }
  for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < WP; i++) { long k = ID(s, i, j), o = (s * H + j) * W + i; int c = i < W && j <= jb[i]; est[k] = c ? 0 : 4; if (!c) continue; ru[k] = ru_[o]; rv[k] = rv_[o]; wt[k] = 1 / m_[o]; pes[k] = pes_[o]; dur[k] = dur_[o]; gru[k] = gru_[o]; perto_[k] = perto[o]; }
  for (int s = 0; s < 2; s++) for (long j = 0; j < H - 1; j++) for (long i = 0; i < W - 1; i++) { long k = ID(s, i, j); if (est[k] == 4 || est[k + 1] == 4 || est[k + WP] == 4 || est[k + WP + 1] == 4) continue; F a = .5f * (ru[k] + ru[k + WP]), b = .5f * (rv[k] + rv[k + 1]); rd[k] = sqrtf(a * a + b * b); }
  for (long k = 0; k < npar; k++) for (int e = 0; e < 2; e++) { long o = pares[2 * k + e], s = o / (W * H), j = (o / W) % H, i = o % W; sol[2 * k + e] = ID(s, i, j); }
  for (long k = 0; k < npar; k++) { int a = sol[2 * k], b = sol[2 * k + 1]; if (a > b) { sol[2 * k] = b; sol[2 * k + 1] = a; a = sol[2 * k]; b = sol[2 * k + 1]; } irm[a] = b; irm[b] = a; }
}
/* which points belong to the trunk */
void rotulo(const unsigned char *r) { free(rot); rot = guarda(N); for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < W; i++) rot[ID(s, i, j)] = r[(s * H + j) * W + i]; }
void entra(const F *x, const F *v) { for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < W; i++) { long k = ID(s, i, j), o = (s * H + j) * W + i; for (int e = 0; e < 3; e++) { X[e][k] = x[3 * o + e]; U[e][k] = v ? v[3 * o + e] : 0; } } lfolga = -1; memset(longe, 0, N * 4); }
void sai(F *x, F *v, unsigned char *s_) { for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < W; i++) { long k = ID(s, i, j), o = (s * H + j) * W + i; for (int e = 0; e < 3; e++) { x[3 * o + e] = X[e][k]; if (v) v[3 * o + e] = U[e][k]; } if (s_) s_[o] = est[k]; } }

enum { NM = 4096 }; static V px[NM], py[NM], pz[NM], pw[NM], pt[NM], cx[NM], cy[NM], cz[NM], pr[NM], rx[NM], ry[NM], rz[NM], nx[NM], ny[NM], nz[NM], ld[NM], dd[NM], yy[NM], tt[NM], qx[NM], qy[NM], qz[NM], cp[NM];
/* sixteen chains of n points: their lengths given back to them, all at once. pw: how light each point is (0: it is held); pt: how light it truly is; c: the way out of the body it lies on (it may slide, not sink); pr: the length (0: no thread);
   at, ac: how much a thread gives when it is pulled, when it is pushed. r: what the threads asked of each point */
static void cadeia(long n, F at, F ac) {
  for (long k = 0; k < n - 1; k++) { F *restrict a = nx[k], *restrict b = ny[k], *restrict c = nz[k]; const F *a_ = nx[k ? k - 1 : 0], *b_ = ny[k ? k - 1 : 0], *c_ = nz[k ? k - 1 : 0], *d_ = dd[k ? k - 1 : 0], *y_ = yy[k ? k - 1 : 0], *r_ = pr[k ? k - 1 : 0]; F um = k ? 1 : 0;
    L16 { F ax = px[k + 1][l] - px[k][l], ay = py[k + 1][l] - py[k][l], az = pz[k + 1][l] - pz[k][l], q = ax * ax + ay * ay + az * az + 1e-13f, il = 1 / sqrtf(q), L = q * il; ax *= il; ay *= il; az *= il; F g = pr[k][l] > 0 ? 1.f : 0.f, Cc = L - pr[k][l], al = Cc > 0 ? at : ac;
      F na = ax * cx[k][l] + ay * cy[k][l] + az * cz[k][l], nb = ax * cx[k + 1][l] + ay * cy[k + 1][l] + az * cz[k + 1][l]; F dg = g * (pw[k][l] * (1 - na * na) + pw[k + 1][l] * (1 - nb * nb) + al) + (1 - g);
      F nn = ax * a_[l] + ay * b_[l] + az * c_[l], no = a_[l] * cx[k][l] + b_[l] * cy[k][l] + c_[l] * cz[k][l]; F of = -um * g * (r_[l] > 0 ? 1.f : 0.f) * pw[k][l] * (nn - na * no), ll = um * of / (um > 0 ? d_[l] : 1.f);
      a[l] = ax; b[l] = ay; c[l] = az; ld[k][l] = ll; dd[k][l] = dg - ll * of; yy[k][l] = -g * Cc - ll * um * y_[l]; } }
  for (long k = 0; k < n - 1; k++) L16 { F r = pr[k][l]; tt[k][l] = r > 0 ? r : 0.f; }
  { V lm = {0}; for (long k = n - 1; k >= 0; k--) { V l0; if (k) { const F *lp = ld[k]; int ha = k < n - 1; L16 l0[l] = yy[k - 1][l] / dd[k - 1][l] - (ha ? lp[l] * lm[l] : 0.f); } else L16 l0[l] = 0; const F *a = nx[k ? k - 1 : 0], *b = ny[k ? k - 1 : 0], *c = nz[k ? k - 1 : 0]; int ha = k < n - 1;
    L16 { F i1 = ha ? lm[l] : 0.f, qx = a[l] * l0[l] - nx[k][l] * i1, qy = b[l] * l0[l] - ny[k][l] * i1, qz = c[l] * l0[l] - nz[k][l] * i1, s = qx * cx[k][l] + qy * cy[k][l] + qz * cz[k][l]; rx[k][l] = pt[k][l] * qx; ry[k][l] = pt[k][l] * qy; rz[k][l] = pt[k][l] * qz; F w = pw[k][l]; px[k][l] += w * (qx - s * cx[k][l]); py[k][l] += w * (qy - s * cy[k][l]); pz[k][l] += w * (qz - s * cz[k][l]); }
    if (k) L16 { F r = tt[k - 1][l]; tt[k - 1][l] = r > 0 ? mx(-l0[l], 0.f) / r : 0.f; } L16 lm[l] = l0[l]; } }
}
/* a taut thread does not swing: what each point walked in this step is shared with its neighbours by the tension of the step before (without it the threads that carry the rest leap from side to side, a step to the left, a step to the right) */
static void firme(long n, F c) {
  for (long t = 0; t < n; t++) { const F *a_ = tt[t ? t - 1 : 0], *cp_ = cp[t ? t - 1 : 0]; F ha = t ? c : 0, hc = t < n - 1 ? c : 0; F *dx = qx[t], *dy = qy[t], *dz = qz[t]; const F *ex = qx[t ? t - 1 : 0], *ey = qy[t ? t - 1 : 0], *ez = qz[t ? t - 1 : 0];
    L16 { F w = pw[t][l], a = -ha * w * a_[l], q = -hc * w * tt[t][l], d = 1 / (1 - a - q - a * (t ? cp_[l] : 0.f)); cp[t][l] = q * d; dx[l] = (px[t][l] - dx[l] - a * (t ? ex[l] : 0.f)) * d; dy[l] = (py[t][l] - dy[l] - a * (t ? ey[l] : 0.f)) * d; dz[l] = (pz[t][l] - dz[l] - a * (t ? ez[l] : 0.f)) * d; } }
  for (long t = n - 2; t >= 0; t--) { const F *q = cp[t]; L16 { qx[t][l] -= q[l] * qx[t + 1][l]; qy[t][l] -= q[l] * qy[t + 1][l]; qz[t][l] -= q[l] * qz[t + 1][l]; } }
}
/* the same chains, bent: (1 + k D'D) x = x. f: what was made ready once (three numbers a point) */
static void prepara(long n, F k, const V *b, V *f) { /* b: the stiffness at each inner point (0: none) */
  for (long t = 0; t < n; t++) L16 { F b0 = t > 0 ? b[t - 1][l] : 0, b1 = b[t][l], b2 = t < n - 1 ? b[t + 1][l] : 0; F a = 1 + k * (b0 + 4 * b1 + b2), e1 = t > 0 ? -2 * k * (b0 + b1) : 0, e2 = t > 1 ? k * b0 : 0; F di1 = t > 0 ? f[3 * (t - 1)][l] : 0, di2 = t > 1 ? f[3 * (t - 2)][l] : 0; F l2 = e2 * di2; if (t > 1) e1 -= l2 * f[3 * (t - 1) + 1][l] / mx(di2, 1e-20f); F l1 = e1 * di1; F d = a - l1 * e1 - l2 * e2; f[3 * t][l] = 1 / d; f[3 * t + 1][l] = l1; f[3 * t + 2][l] = l2; }
}
static void dobra(long n, V *restrict p, const V *f) {
  for (long t = 1; t < n; t++) { const F *l1 = f[3 * t + 1], *l2 = f[3 * t + 2]; if (t > 1) L16 p[t][l] -= l1[l] * p[t - 1][l] + l2[l] * p[t - 2][l]; else L16 p[t][l] -= l1[l] * p[t - 1][l]; }
  for (long t = n - 1; t >= 0; t--) { const F *di = f[3 * t]; if (t < n - 2) L16 p[t][l] = p[t][l] * di[l] - f[3 * (t + 1) + 1][l] * p[t + 1][l] - f[3 * (t + 2) + 2][l] * p[t + 2][l]; else if (t < n - 1) L16 p[t][l] = p[t][l] * di[l] - f[3 * (t + 1) + 1][l] * p[t + 1][l]; else L16 p[t][l] *= di[l]; }
}
/* a row of the warp's chain. how: 0 the columns sewn on the shoulder (from the hem in front to the hem behind), 1 the front ones of the neck, 2 the back ones */
static inline long fila(int como, long t) { return como == 0 ? (t < H ? H - 1 - t : t + 1) : como == 1 ? t : H + t; }
static inline F *elo_(F *r, int como, long t) { return como == 0 ? (t < H - 1 ? r + (H - 2 - t) * WP : r + (t + 1) * WP) : r + ((como == 2 ? H : 0) + t) * WP; }
#define elo(como, t) elo_(rv, como, t)
static void solda(void) { for (long k = 0; k < nsol; k++) { int a = sol[2 * k], b = sol[2 * k + 1]; F wa = ww[a], wb = ww[b], s = wa + wb, f = s > 0 ? wa / s : .5f; for (int e = 0; e < 3; e++) { F m = X[e][a] + f * (X[e][b] - X[e][a]); X[e][a] = X[e][b] = m; } } }
static void prontos(F k) { /* the bending made ready, once for each step's length */
  static V b[NM]; for (int como = 0; como < 3; como++) for (long c = 0; c < WP / LN; c++) { long n = como ? H : 2 * H - 1; V *f = como == 0 ? fv0 + c * 2 * H * 3 : (como == 1 ? fv1 : fv2) + c * H * 3; for (long t = 0; t < n; t++) { const F *a = t ? elo(como, t - 1) + c * LN : 0, *o = t < n - 1 ? elo(como, t) + c * LN : 0, *d = dur + fila(como, t) * WP + c * LN; for (int l = 0; l < LN; l++) b[t][l] = a && o && a[l] > 0 && o[l] > 0 && (cos_[c * LN + l] ? como == 0 : como > 0) ? d[l] : 0; } prepara(n, k, b, f); }
  for (long r = 0; r < 2 * H; r += LN) { V *f = fu + (r / LN) * WP * 3; for (long i = 0; i < W; i++) for (int l = 0; l < LN; l++) { long q = r + l; F v = 0; if (q < 2 * H && i > 0 && i < W - 1 && ru[q * WP + i - 1] > 0 && ru[q * WP + i] > 0) v = dur[q * WP + i]; b[i][l] = v; } prepara(W, k, b, f); }
  fator_k = k;
}
static void urdume(int como, F at, F ac, int so_dobra) {
  long n = como ? H : 2 * H - 1; for (long c = 0; c < WP / LN; c++) { long i0 = c * LN; int m[LN], tem = 0; long jm = -1; for (int l = 0; l < LN; l++) { m[l] = i0 + l < W && (cos_[i0 + l] ? como == 0 : como > 0); tem |= m[l]; if (m[l] && jb[i0 + l] > jm) jm = jb[i0 + l]; } if (!tem) continue;
    long t0 = como ? 0 : H - 1 - jm, t1 = como ? jm + 1 : H + jm, k = t1 - t0; V *f = (como == 0 ? fv0 + c * 2 * H * 3 : (como == 1 ? fv1 : fv2) + c * H * 3) + 3 * t0;
    for (long t = 0; t < k; t++) { long o = fila(como, t0 + t) * WP + i0; memcpy(px[t], X[0] + o, 64); memcpy(py[t], X[1] + o, 64); memcpy(pz[t], X[2] + o, 64); }
    if (so_dobra) { dobra(k, px, f); dobra(k, py, f); dobra(k, pz, f);
      for (long t = 0; t < k; t++) { long o = fila(como, t0 + t) * WP + i0; memcpy(qx[t], Q[0] + o, 64); memcpy(qy[t], Q[1] + o, 64); memcpy(qz[t], Q[2] + o, 64); memcpy(pw[t], ww + o, 64); L16 pw[t][l] = m[l] ? pw[t][l] : 0.f; if (t < k - 1) { const F *e = elo_(tv, como, t0 + t) + i0; L16 tt[t][l] = e[l]; } else memset(tt[t], 0, 64); }
      firme(k, FIRME); for (long t = 0; t < k; t++) { long o = fila(como, t0 + t) * WP + i0; for (int e = 0; e < 3; e++) { F *x = X[e] + o, *q = Q[e] + o, *p = e == 0 ? qx[t] : e == 1 ? qy[t] : qz[t]; const F *w = ww + o; L16 x[l] = m[l] && w[l] > 0 ? q[l] + p[l] : x[l]; } } }
    else {
      for (long t = 0; t < k; t++) { long o = fila(como, t0 + t) * WP + i0; memcpy(cx[t], C[0] + o, 64); memcpy(cy[t], C[1] + o, 64); memcpy(cz[t], C[2] + o, 64); memcpy(pw[t], ww + o, 64); memcpy(pt[t], wt + o, 64); if (t < k - 1) { const F *e = elo(como, t0 + t) + i0; L16 pr[t][l] = m[l] ? e[l] : 0.f; } }
      if (como == 0) { long t = H - 1 - t0; const F *wb = ww + H * WP + i0, *tb = wt + H * WP + i0; L16 { F a = pw[t][l], b = wb[l]; pw[t][l] = a > 0 && b > 0 ? a * b / (a + b) : 0.f; a = pt[t][l]; b = tb[l]; pt[t][l] = a > 0 && b > 0 ? a * b / (a + b) : 0.f; } }
      cadeia(k, at, ac); for (long t = 0; t < k - 1; t++) { F *e = elo_(tv, como, t0 + t) + i0; L16 e[l] = m[l] ? .5f * (e[l] + tt[t][l]) : e[l]; } for (long t = 0; t < k; t++) { long o = fila(como, t0 + t) * WP + i0; F *a = X[0] + o, *b = X[1] + o, *d = X[2] + o, *ra = R[0] + o, *rb = R[1] + o, *rc = R[2] + o; L16 { a[l] = m[l] ? px[t][l] : a[l]; b[l] = m[l] ? py[t][l] : b[l]; d[l] = m[l] ? pz[t][l] : d[l]; ra[l] += m[l] ? rx[t][l] : 0.f; rb[l] += m[l] ? ry[t][l] : 0.f; rc[l] += m[l] ? rz[t][l] : 0.f; } }
    }
    if (como == 0) for (int e = 0; e < 3; e++) { F *a = X[e] + i0, *b = X[e] + H * WP + i0, *ra = R[e] + i0, *rb = R[e] + H * WP + i0; for (int l = 0; l < LN; l++) if (m[l]) { b[l] = a[l]; if (!so_dobra) rb[l] = ra[l]; } } }
}
static void trama(F at, F ac, int so_dobra) {
  for (long r = 0; r < 2 * H; r += LN) { int nl = 2 * H - r < LN ? 2 * H - r : LN; long a0 = W, b0 = -1; for (int l = 0; l < nl; l++) { long j = (r + l) % H; long a = 0; while (a < W && jb[a] < j) a++; long b = W - 1; while (b >= 0 && jb[b] < j) b--; if (a < a0) a0 = a; if (b > b0) b0 = b; } long n = b0 - a0 + 1; if (n < 3) continue; V *f = fu + (r / LN) * WP * 3 + 3 * a0;
#define PEGA(D, S) for (long i = 0; i < n; i++) for (int l = 0; l < LN; l++) D[i][l] = l < nl ? (S)[(r + l) * WP + a0 + i] : 0;
#define DEIXA(D, S) for (long i = 0; i < n; i++) for (int l = 0; l < nl; l++) (S)[(r + l) * WP + a0 + i] = D[i][l];
    PEGA(px, X[0]) PEGA(py, X[1]) PEGA(pz, X[2]) PEGA(pw, ww)
    if (so_dobra) { static V bx[NM], by[NM], bz[NM]; memcpy(bx, px, n * sizeof(V)); memcpy(by, py, n * sizeof(V)); memcpy(bz, pz, n * sizeof(V)); dobra(n, px, f); dobra(n, py, f); dobra(n, pz, f); static V sx[NM], sy[NM], sz[NM]; PEGA(qx, Q[0]) PEGA(qy, Q[1]) PEGA(qz, Q[2]) PEGA(tt, tu) memset(tt[n - 1], 0, 64); memcpy(sx, qx, n * sizeof(V)); memcpy(sy, qy, n * sizeof(V)); memcpy(sz, qz, n * sizeof(V)); firme(n, FIRME);
      for (long i = 0; i < n; i++) L16 { int g = pw[i][l] > 0; px[i][l] = g ? sx[i][l] + qx[i][l] : bx[i][l]; py[i][l] = g ? sy[i][l] + qy[i][l] : by[i][l]; pz[i][l] = g ? sz[i][l] + qz[i][l] : bz[i][l]; } }
    else { PEGA(cx, C[0]) PEGA(cy, C[1]) PEGA(cz, C[2]) PEGA(pt, wt) PEGA(pr, ru) cadeia(n, at, ac); for (long i = 0; i < n; i++) for (int l = 0; l < nl; l++) { long o = (r + l) * WP + a0 + i; if (i < n - 1) tu[o] = .5f * (tu[o] + tt[i][l]); R[0][o] += rx[i][l]; R[1][o] += ry[i][l]; R[2][o] += rz[i][l]; } }
    DEIXA(px, X[0]) DEIXA(py, X[1]) DEIXA(pz, X[2]) }
}
/* the cloth pulled askew: the two ways across each square, a row at a time, each point moved by half of what they ask */
static void vies(F al) {
  static F g1[3][NM * 2], g2[3][NM * 2]; for (int s = 0; s < 2; s++) for (int par = 0; par < 2; par++) for (long j = par; j < H - 1; j += 2) { long a = ID(s, 0, j), b = a + WP; F *x0 = X[0] + a, *y0 = X[1] + a, *z0 = X[2] + a, *x1 = X[0] + b, *y1 = X[1] + b, *z1 = X[2] + b, *w0 = ww + a, *w1 = ww + b, *r = rd + a;
#pragma omp simd
    for (long i = 0; i < W - 1; i++) { F g = r[i] > 0 ? .5f : 0.f; { F dx = x1[i + 1] - x0[i], dy = y1[i + 1] - y0[i], dz = z1[i + 1] - z0[i], q = dx * dx + dy * dy + dz * dz + 1e-13f, il = 1 / sqrtf(q), f = g * (q * il - r[i]) * il / (w0[i] + w1[i + 1] + al); g1[0][i] = f * dx; g1[1][i] = f * dy; g1[2][i] = f * dz; }
      { F dx = x1[i] - x0[i + 1], dy = y1[i] - y0[i + 1], dz = z1[i] - z0[i + 1], q = dx * dx + dy * dy + dz * dz + 1e-13f, il = 1 / sqrtf(q), f = g * (q * il - r[i]) * il / (w0[i + 1] + w1[i] + al); g2[0][i] = f * dx; g2[1][i] = f * dy; g2[2][i] = f * dz; } }
    for (int e = 0; e < 3; e++) { F *p0 = X[e] + a, *p1 = X[e] + b, *u = g1[e], *v = g2[e]; u[W - 1] = v[W - 1] = 0; p0[0] += w0[0] * u[0]; p1[0] -= w1[0] * v[0];
#pragma omp simd
      for (long i = 1; i < W; i++) { p0[i] += w0[i] * (u[i] + v[i - 1]); p1[i] -= w1[i] * (u[i - 1] + v[i]); } } }
}
/* cloth against cloth: who is near whom is asked again only when somebody has walked far enough */
static inline unsigned hh(int a, int b, int c) { return ((unsigned)a * 73856093u ^ (unsigned)b * 19349663u ^ (unsigned)c * 83492791u) & (HB - 1); }
static F *L0[3] = {0}; static long L0n = 0; static F *S_[3] = {0}; static long Sn = 0;
/* the way each point is turned (which of the two ways out does not matter here, only that it stays the same) */
static F *Nn[3] = {0, 0, 0}; static long Nnn = 0; static signed char *lado = 0;
static void viradas(void) {
  if (Nnn < N) { for (int e = 0; e < 3; e++) Nn[e] = realloc(Nn[e], (N + 64) * 4); Nnn = N; } const F *restrict x = X[0], *restrict y = X[1], *restrict z = X[2]; F *restrict nx_ = Nn[0], *restrict ny_ = Nn[1], *restrict nz_ = Nn[2];
  for (long k = 0; k < N; k++) { long i = k % WP; long d = ru[k] > 0 ? k + 1 : k, e = i > 0 && ru[k - 1] > 0 ? k - 1 : k, b = rv[k] > 0 ? k + WP : k, c = k >= WP && rv[k - WP] > 0 ? k - WP : k; F u0 = x[d] - x[e], u1 = y[d] - y[e], u2 = z[d] - z[e], v0 = x[b] - x[c], v1 = y[b] - y[c], v2 = z[b] - z[c], a0 = u1 * v2 - u2 * v1, a1 = u2 * v0 - u0 * v2, a2 = u0 * v1 - u1 * v0, l = 1 / sqrtf(a0 * a0 + a1 * a1 + a2 * a2 + 1e-24f); nx_[k] = a0 * l; ny_[k] = a1 * l; nz_[k] = a2 * l; }
}
/* who is near whom, and on which side of whom: what was over another thread is remembered as over it while the two stay one above the other, however hard it is pressed — so no cloth goes through cloth. T: how thick the cloth */
static void vizinhos(F Rl, F T) {
  static int *velha = 0; static signed char *vlado = 0; static long *vini = 0, vcap = 0, vn = 0; int tem = lfolga >= 0 && vn == N && lcap; if (tem) { if (vcap < lcap) { velha = realloc(velha, lcap * 4); vlado = realloc(vlado, lcap); vcap = lcap; } memcpy(velha, lista, lini[N] * 4); memcpy(vlado, lado, lini[N]); memcpy(vini, lini, (N + 1) * sizeof(long)); } else { vini = realloc(vini, (N + 1) * sizeof(long)); vn = N; }
  F cs = 1 / Rl; memset(cab, -1, HB * 4); for (long k = 0; k < N; k++) { if (est[k] == 4) continue; unsigned u = hh((int)floorf(X[0][k] * cs), (int)floorf(X[1][k] * cs), (int)floorf(X[2][k] * cs)); prx[k] = cab[u]; cab[u] = k; } long n = 0; F R2 = Rl * Rl, L2 = 1.35f * sp * 1.35f * sp;
  for (long k = 0; k < N; k++) { lini[k] = n; if (est[k] == 4) continue; if (n + 512 > lcap) { lcap = lcap ? lcap * 2 : 1 << 20; lista = realloc(lista, lcap * 4); lado = realloc(lado, lcap); } F a = X[0][k], b = X[1][k], c = X[2][k]; int A = (int)floorf(a * cs), B = (int)floorf(b * cs), D = (int)floorf(c * cs); long f = k / (WP * H), i = k % WP, j = (k / WP) % H; long n0 = n;
    for (int u = -1; u <= 1; u++) for (int v = -1; v <= 1; v++) for (int w = -1; w <= 1; w++) for (int o = cab[hh(A + u, B + v, D + w)]; o >= 0; o = prx[o]) { if (o == k) continue; F dx = a - X[0][o], dy = b - X[1][o], dz = c - X[2][o], l2 = dx * dx + dy * dy + dz * dz; if (l2 > R2) continue; long g = o / (WP * H), di = labs(o % WP - i), dj = labs((o / WP) % H - j); if (f == g ? di <= 2 && dj <= 2 : (di <= 2 && dj <= 2 && perto_[k] + perto_[o] <= 1)) continue; if (n - n0 >= 500) continue;
      F h = dx * Nn[0][o] + dy * Nn[1][o] + dz * Nn[2][o]; int q = fabsf(h) > .3f * T ? (h > 0 ? 1 : -1) : 0; if (tem && !(emb && (emb[k] > TEIMA || emb[o] > TEIMA)) && l2 - h * h < L2) for (long t = vini[k]; t < vini[k + 1]; t++) if (velha[t] == o) { if (vlado[t]) q = vlado[t]; break; }
      lado[n] = q; lista[n++] = o; } }
  lini[N] = n; if (L0n < N) { for (int e = 0; e < 3; e++) { L0[e] = realloc(L0[e], N * 4); } L0n = N; } for (int e = 0; e < 3; e++) memcpy(L0[e], X[e], N * 4);
}
static F FORTE = .42f; static int TODO = 1; void contato(F f, int t) { FORTE = f; TODO = t; }
/* fin: how much of its thickness each point keeps (under the cord the gathers lie pressed) */
static F *fin = 0; static long finN = 0;
static void contra(F T_, F mu) {
  static int idade = 0; F alc = .80f * sp, Rc = sqrtf(alc * alc + T_ * T_), pele = mx(.0035f, .5f * sp), m2 = pele * pele * .25f; long fora = 0; idade++; viradas();
  if (lfolga >= 0) { const F *restrict a = X[0], *restrict b = X[1], *restrict c = X[2], *restrict a0 = L0[0], *restrict b0 = L0[1], *restrict c0 = L0[2]; for (long k = 0; k < N; k++) { F u = a[k] - a0[k], v = b[k] - b0[k], w = c[k] - c0[k]; fora += u * u + v * v + w * w > m2; } }
  if (lfolga < 0 || lfolga > 1 || fora > N / 150 || idade > 20) { vizinhos(Rc + pele, T_); lfolga = 1; idade = 0; }
  if (Sn < N) { for (int e = 0; e < 3; e++) S_[e] = realloc(S_[e], N * 4); Sn = N; } for (int e = 0; e < 3; e++) memset(S_[e], 0, N * 4); F a2 = alc * alc;
  for (long k = 0; k < N; k++) { long a = lini[k], b = lini[k + 1]; if (a == b || ww[k] == 0) continue; F s[3] = {0, 0, 0}, nn = 0, x = X[0][k], y = X[1][k], z = X[2][k]; if (emb && emb[k] > TEIMA) continue; for (long t = a; t < b; t++) { int o = lista[t]; if (emb && emb[o] > TEIMA) continue; F d[3] = {x - X[0][o], y - X[1][o], z - X[2][o]}, l = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], fal; int q = lado[t], pp = perto_[k] + perto_[o]; F T = T_ * mn(fin[k], fin[o]); if (pp < 5 && labs(o % WP - k % WP) < 4) T = mn(T, .30f * sp * pp); F T2 = T * T;
      if (q) { F h = q * (d[0] * Nn[0][o] + d[1] * Nn[1][o] + d[2] * Nn[2][o]); if (h >= T || l - h * h >= a2) continue; fal = mn(T - h, .35f * sp) * mn(1, 2.5f * (1 - (l - h * h) / a2)); for (int e = 0; e < 3; e++) d[e] = q * Nn[e][o]; }
      else { if (l >= T2 || l < 1e-14f) continue; l = sqrtf(l); fal = T - l; for (int e = 0; e < 3; e++) d[e] /= l; }
      F r = (ww[o] > 0 ? FORTE : 2 * FORTE) * fal, fr[3], tn = 0; for (int e = 0; e < 3; e++) { fr[e] = (X[e][k] - Q[e][k]) - (X[e][o] - Q[e][o]); tn += fr[e] * d[e]; } F ft = 0; for (int e = 0; e < 3; e++) { fr[e] -= tn * d[e]; ft += fr[e] * fr[e]; } ft = sqrtf(ft) + 1e-12f; F lim = mn(.5f, mu * .5f * fal / ft); for (int e = 0; e < 3; e++) s[e] += r * d[e] - lim * fr[e]; nn += 1; }
    if (nn > 0) { nn = nn > 1 ? 1 / sqrtf(nn) : 1; for (int e = 0; e < 3; e++) S_[e][k] = s[e] * nn; } }
  /* (what one thread is pushed its neighbours are pushed too, a little: two nets that lie on each other do not leave the print of their squares) */
  for (int e = 0; e < 3; e++) { F *restrict x = X[e]; const F *restrict s = S_[e]; for (long k = WP; k < N - WP; k++) { F c = s[k], a = ru[k - 1] > 0 ? s[k - 1] : c, b = ru[k] > 0 ? s[k + 1] : c, d = rv[k - WP] > 0 ? s[k - WP] : c, f = rv[k] > 0 ? s[k + WP] : c; x[k] += ww[k] > 0 ? .40f * c + .15f * (a + b + d + f) : 0; } for (long k = 0; k < WP; k++) { x[k] += s[k]; x[N - 1 - k] += s[N - 1 - k]; } }
}
/* cloth that went through cloth is untangled: each thread that crosses a piece of cloth, and that piece, are moved the way that makes the crossing shorter (its line shrinks to nothing), and until it is gone nothing there pushes anything. v: how many times; passo_: how far at most each time. Gives back how many threads still cross */
typedef struct { int a, b, w[2]; } Fio; static Fio *fios_ = 0; static long nfios = 0, nfN = 0; static int *tri = 0; static long ntri = 0;
static inline int can(int k) { return irm[k] >= 0 && irm[k] < k ? irm[k] : k; }
static void tece(void) { /* the threads and the pieces of the net, once */
  if (nfN == N && fios_) return; nfN = N; nfios = ntri = 0; free(fios_); free(tri); fios_ = malloc(N * 3 * sizeof(Fio)); tri = malloc(N * 6 * 4);
#define TEM(s, i, j) ((i) >= 0 && (j) >= 0 && (i) < W - 1 && (j) < H - 1 && rd[ID(s, i, j)] > 0)
  for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < W; i++) { int A = ID(s, i, j), B = A + 1, C = A + WP, D = C + 1; int aq = TEM(s, i, j); if (aq) { int t[6] = {A, C, B, B, C, D}; memcpy(tri + 3 * ntri, t, 24); ntri += 2; fios_[nfios++] = (Fio){B, C, {A, D}}; }
    int ci = TEM(s, i, j - 1), es = TEM(s, i - 1, j); if (aq || ci) fios_[nfios++] = (Fio){A, B, {aq ? C : -1, ci ? B - WP : -1}}; if (aq || es) fios_[nfios++] = (Fio){A, C, {aq ? B : -1, es ? C - 1 : -1}}; }
}
long desata(long v, F passo_, F g0) {
  static int *px_ = 0, *cab2 = 0; static long cp_ = 0; static F *D_[3] = {0}, *peso_ = 0; static long Dn = 0; tece(); if (Dn < N) { for (int e = 0; e < 3; e++) D_[e] = realloc(D_[e], N * 4); peso_ = realloc(peso_, N * 4); Dn = N; } if (!cab2) cab2 = malloc(HB * 4); if (!emb) emb = guarda(N); F cel = 1.25f * sp, ic = 1 / cel; long tot = 0; static unsigned char *ha = 0; static long hn = 0; if (hn < N) { ha = realloc(ha, N); hn = N; } if (lfolga < 0) memset(ha, 1, N); else for (long k = 0; k < N; k++) ha[k] = lini[k + 1] > lini[k] || emb[k]; /* (only where there is cloth near cloth) */
  for (long vez = 0; vez < v; vez++) {
    memset(cab2, 255, HB * 4); long np = 0; if (cp_ < ntri * 14) { cp_ = ntri * 14; px_ = realloc(px_, cp_ * 8); } int *de = px_ + cp_; memset(peso_, 0, N * 4); for (int e = 0; e < 3; e++) memset(D_[e], 0, N * 4); tot = 0;
    for (long t = 0; t < ntri; t++) { const int *q = tri + 3 * t; if (!(ha[q[0]] | ha[q[1]] | ha[q[2]])) continue; int i0[3], i1[3]; for (int e = 0; e < 3; e++) { F a = X[e][q[0]], b = X[e][q[1]], c = X[e][q[2]]; i0[e] = (int)floorf(mn(a, mn(b, c)) * ic); i1[e] = (int)floorf(mx(a, mx(b, c)) * ic); } for (int i = i0[0]; i <= i1[0]; i++) for (int j = i0[1]; j <= i1[1]; j++) for (int k = i0[2]; k <= i1[2]; k++) { if (np >= cp_) break; unsigned u = hh(i, j, k); de[np] = t; px_[np] = cab2[u]; cab2[u] = np++; } }
    for (long f = 0; f < nfios; f++) { int a = fios_[f].a, b = fios_[f].b; if (!(ha[a] | ha[b])) continue; int ca = can(a), cb = can(b); F p[3], q[3], E[3], lE = 0; for (int e = 0; e < 3; e++) { p[e] = X[e][a]; q[e] = X[e][b]; E[e] = q[e] - p[e]; lE += E[e] * E[e]; } lE = sqrtf(lE) + 1e-9f; int i0[3], i1[3]; for (int e = 0; e < 3; e++) { i0[e] = (int)floorf(mn(p[e], q[e]) * ic); i1[e] = (int)floorf(mx(p[e], q[e]) * ic); } int visto[16], nv = 0;
      for (int i = i0[0]; i <= i1[0]; i++) for (int j = i0[1]; j <= i1[1]; j++) for (int k = i0[2]; k <= i1[2]; k++) for (int c = cab2[hh(i, j, k)]; c >= 0; c = px_[c]) { int t = de[c]; const int *g = tri + 3 * t; int g0_ = can(g[0]), g1_ = can(g[1]), g2_ = can(g[2]); if (g0_ == ca || g1_ == ca || g2_ == ca || g0_ == cb || g1_ == cb || g2_ == cb) continue;
        F A[3], e1[3], e2[3], s[3], h[3], r[3]; for (int e = 0; e < 3; e++) { A[e] = X[e][g[0]]; e1[e] = X[e][g[1]] - A[e]; e2[e] = X[e][g[2]] - A[e]; s[e] = p[e] - A[e]; } h[0] = E[1] * e2[2] - E[2] * e2[1]; h[1] = E[2] * e2[0] - E[0] * e2[2]; h[2] = E[0] * e2[1] - E[1] * e2[0]; F det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (fabsf(det) < 1e-12f) continue; F inv = 1 / det, u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) * inv; if (!(u >= 0 && u <= 1)) continue; r[0] = s[1] * e1[2] - s[2] * e1[1]; r[1] = s[2] * e1[0] - s[0] * e1[2]; r[2] = s[0] * e1[1] - s[1] * e1[0]; F w = (E[0] * r[0] + E[1] * r[1] + E[2] * r[2]) * inv; if (!(w >= 0 && u + w <= 1)) continue; F z = (e2[0] * r[0] + e2[1] * r[1] + e2[2] * r[2]) * inv; if (!(z > 0 && z < 1)) continue;
        int ja = 0; for (int y = 0; y < nv; y++) ja |= visto[y] == t; if (ja) continue; if (nv < 16) visto[nv++] = t; tot++;
        F Nn_[3] = {e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]}, l = 0, eN = 0; for (int e = 0; e < 3; e++) l += Nn_[e] * Nn_[e]; l = 1 / sqrtf(l + 1e-24f); for (int e = 0; e < 3; e++) { Nn_[e] *= l; eN += Nn_[e] * E[e] / lE; } eN = fabsf(eN) < .15f ? (eN < 0 ? -.15f : .15f) : eN; F G_[3] = {0, 0, 0};
        for (int y = 0; y < 2; y++) { int o = fios_[f].w[y]; if (o < 0) continue; F d[3], M[3], R_[3], pe = 0, m = 0, sg = 0, eR = 0; for (int e = 0; e < 3; e++) { d[e] = X[e][o] - p[e]; pe += d[e] * E[e] / lE; } for (int e = 0; e < 3; e++) d[e] -= pe * E[e] / lE; M[0] = E[1] * d[2] - E[2] * d[1]; M[1] = E[2] * d[0] - E[0] * d[2]; M[2] = E[0] * d[1] - E[1] * d[0]; R_[0] = M[1] * Nn_[2] - M[2] * Nn_[1]; R_[1] = M[2] * Nn_[0] - M[0] * Nn_[2]; R_[2] = M[0] * Nn_[1] - M[1] * Nn_[0]; for (int e = 0; e < 3; e++) { m += R_[e] * R_[e]; sg += R_[e] * d[e]; } m = (sg < 0 ? -1 : 1) / sqrtf(m + 1e-24f); for (int e = 0; e < 3; e++) { R_[e] *= m; eR += R_[e] * E[e] / lE; } for (int e = 0; e < 3; e++) G_[e] += R_[e] - 2 * eR / eN * Nn_[e]; }
        F m = passo_ / sqrtf(G_[0] * G_[0] + G_[1] * G_[1] + G_[2] * G_[2] + g0 * g0); int quem[5] = {a, b, g[0], g[1], g[2]}; F pe[5] = {1 - z, z, -(1 - u - w), -u, -w}; for (int y = 0; y < 5; y++) { int o = quem[y]; F q_ = fabsf(pe[y]); peso_[o] += q_; for (int e = 0; e < 3; e++) D_[e][o] += pe[y] * m * G_[e]; } } }
    for (long k = 0; k < N; k++) emb[k] = peso_[k] > 0 ? (emb[k] < 250 ? emb[k] + 1 : 250) : (emb[k] > 2 ? emb[k] - 2 : 0);   /* (for how long it has been so) */
    if (!tot) break; for (long k = 0; k < N; k++) if (peso_[k] > 0 && est[k] < 3) { F l = 1 / mx(peso_[k], .5f); for (int e = 0; e < 3; e++) { F d = D_[e][k] * l; X[e][k] += d; Q[e][k] += d; } } solda(); }
  if (!tot) memset(emb, 0, N); memset(longe, 0, N * 4); lfolga = lfolga < 0 ? lfolga : 2; return tot;
}
/* which points are still in a tangle (and that is forgotten); and the cloth let go of by everything that held it */
void enleio(unsigned char *o) { for (int s = 0; s < 2; s++) for (long j = 0; j < H; j++) for (long i = 0; i < W; i++) o[(s * H + j) * W + i] = emb && emb[ID(s, i, j)] > 0; if (emb) memset(emb, 0, N); }
void solta(void) { for (long k = 0; k < N; k++) if (est[k] < 4) est[k] = 0; lfolga = -1; if (emb) memset(emb, 0, N); }
/* the steps. K: see the names above; pin: n points held softly (id; x, y, z; weight) */
void passo(long sub, const F *K, const int *pin, const F *pinx, long np, F *diz) {
  F h = K[K_h], ih2 = 1 / (h * h), at = ih2 / K[K_est] , ac = ih2 / K[K_comp], as = ih2 / K[K_cis], g = K[K_grav]; F kd = h * h * K[K_dob] / (K[K_dens] * sp * sp * sp * sp); if (fabsf(kd - fator_k) > 1e-6f * kd) prontos(kd); static long volta = 0;
  for (long s_ = 0; s_ < sub; s_++, volta++) {
    if (finN < N) { fin = realloc(fin, N * 4); finN = N; } if (volta % 8 == 0) for (long k = 0; k < N; k++) { F e = (X[1][k] - K[K_cinto_y]) / .028f; fin[k] = K[K_cinto_r] < .15f ? 1 - .60f * expf(-e * e) : 1; }
    F dm = expf(-K[K_damp] * h), vm = K[K_vmax]; for (int e = 0; e < 3; e++) memcpy(Q[e], X[e], N * 4); memset(R[0], 0, N * 4); memset(R[1], 0, N * 4); memset(R[2], 0, N * 4);
    for (long k = 0; k < N; k++) { ww[k] = est[k] < 2 ? wt[k] : 0; F m = est[k] < 2 ? 1 : 0, a = U[0][k] * dm * m, b = (U[1][k] * dm - g * h * pes[k]) * m, c = U[2][k] * dm * m, l = sqrtf(a * a + b * b + c * c), f = l > vm ? vm / l : 1; X[0][k] += h * f * a; X[1][k] += h * f * b; X[2][k] += h * f * c; }
    if (!(DBG & 1)) { urdume(0, 0, 0, 1); urdume(1, 0, 0, 1); urdume(2, 0, 0, 1); } if (!(DBG & 2)) trama(0, 0, 1); solda();
    if (!(DBG & 4)) vies(as); solda(); if (!(DBG & 8)) trama(at, ac, 0); solda(); if (!(DBG & 16)) { urdume(0, at, ac, 0); urdume(1, at, ac, 0); urdume(2, at, ac, 0); } solda();
    if (K[K_auto] > 0 && volta % TODO == 0) { contra(K[K_auto], K[K_muc]); solda(); }
    for (long k = 0; k < np; k++) { int o = pin[k]; long f = o / (W * H), j = (o / W) % H, i = o % W; o = ID(f, i, j); if (est[o] > 2) continue; for (int e = 0; e < 3; e++) X[e][o] += pinx[4 * k + 3] * (pinx[4 * k + e] - X[e][o]); }
    /* the cord, and the body with its friction */
    F yc0 = K[K_cinto_y], rc = K[K_cinto_r], lc = K[K_cinto_l], mu = K[K_mu], gap = K[K_gap];
    for (long k = 0; k < N; k++) { if (est[k] == 4) continue; if (irm[k] >= 0) { long b = irm[k]; if (b < k) { est[k] = est[b]; longe[k] = longe[b]; d0[k] = d0[b]; for (int e = 0; e < 3; e++) { X[e][k] = X[e][b]; Q[e][k] = Q[e][b]; C[e][k] = C[e][b]; } continue; } F f = wt[b] / (wt[k] + wt[b]); for (int e = 0; e < 3; e++) R[e][k] = f * R[e][k] + (1 - f) * R[e][b]; }
      F p[3] = {X[0][k], X[1][k], X[2][k]}, o[3] = {Q[0][k], Q[1][k], Q[2][k]}, n[3], an[3], d;
      if (rc < .3f && fabsf(p[1] - yc0) < .10f && (est[k] == 3 || fabsf(p[0]) < .32f)) { F yc = yc0 + K[K_cinto_tilt] * p[2] - K[K_cinto_z] * p[0] * p[0], dy = p[1] - yc; F m[3];
        if (est[k] == 3) { if (K[K_sela] <= 0 || fabsf(dy) > lc + .002f) est[k] = 0; else { p[1] = o[1] + K[K_cola] * h * (1 + K[K_colax] * p[0] * p[0]); F dt = grade(p, m), l = m[0] * m[0] + m[2] * m[2] + 1e-9f, z = cl(dt - d0[k], -.004f, .004f); p[0] = o[0] - z * m[0] / l; p[2] = o[2] - z * m[2] / l; for (int e = 0; e < 3; e++) X[e][k] = p[e]; continue; } }
        else if (fabsf(dy) < lc) { F dt = grade(p, m); if (dt > rc) { F l = 1 / sqrtf(m[0] * m[0] + m[2] * m[2] + 1e-9f), z = mn(dt - rc, .004f); p[0] -= z * m[0] * l; p[2] -= z * m[2] * l; F vr = -((p[0] - o[0]) * m[0] + (p[2] - o[2]) * m[2]) * l; if (vr > 0) { o[0] -= vr * m[0] * l * .95f; o[2] -= vr * m[2] * l * .95f; } longe[k] = 0; } if (K[K_sela] > 0 && dt < rc + .004f) { est[k] = 3; d0[k] = mn(dt, rc); lfolga = -1; for (int e = 0; e < 3; e++) { X[e][k] = p[e]; Q[e][k] = p[e]; } continue; } }
        else if (K[K_corda] > 0 && fabsf(dy) < .03f) { /* (the rope itself, in the way of the cloth that falls over it) */ F dt = grade(p, m), rr = K[K_corda], a = dt - (rc + rr * .8f), l = sqrtf(a * a + dy * dy) + 1e-9f, z = rr + .002f - l; if (z > 0) { F q = 1 / sqrtf(m[0] * m[0] + m[2] * m[2] + 1e-9f); p[0] += z * a / l * m[0] * q; p[2] += z * a / l * m[2] * q; p[1] += z * dy / l; } } }
      { F a = sqrtf((p[0] - o[0]) * (p[0] - o[0]) + (p[1] - o[1]) * (p[1] - o[1]) + (p[2] - o[2]) * (p[2] - o[2])); longe[k] -= 1.05f * a + 4e-5f + (BRON ? h * 1.2f : 0); }
      if (longe[k] < gap || est[k]) { d = corpo_(p, n, an, rot[k]); longe[k] = d; F q[3] = {R[0][k], R[1][k], R[2][k]}; int s = est[k];
        if (s == 2) { q[1] -= g * h * h * pes[k]; F rn = -(q[0] * n[0] + q[1] * n[1] + q[2] * n[2]), a = q[0] + rn * n[0], b = q[1] + rn * n[1], c = q[2] + rn * n[2], rt = sqrtf(a * a + b * b + c * c); s = rn <= 0 ? 0 : rt > mu * gru[k] * rn ? 1 : 2; for (int e = 0; e < 3; e++) p[e] = o[e] + an[e]; if (d < gap) for (int e = 0; e < 3; e++) p[e] += mn(gap - d, .002f) * n[e]; }
        else { F z = mx(gap - d, 0), rn = s == 1 ? -(q[0] * n[0] + q[1] * n[1] + q[2] * n[2]) : 0; if (z > 0 || (s == 1 && rn > 0 && d < gap + .0015f)) { F pr_ = z + mx(rn, 0), mv[3], vn = 0, l = 0; for (int e = 0; e < 3; e++) { p[e] += z * n[e]; mv[e] = p[e] - o[e] - an[e]; vn += mv[e] * n[e]; } for (int e = 0; e < 3; e++) { mv[e] -= vn * n[e]; l += mv[e] * mv[e]; } l = sqrtf(l) + 1e-12f; F lim = mu * gru[k] * pr_, t = l <= lim ? 1 : lim / l; for (int e = 0; e < 3; e++) { p[e] -= t * mv[e]; if (vn > 0) o[e] += .97f * vn * n[e]; } s = t >= 1 ? 2 : 1; } else s = 0; }
        est[k] = s; for (int e = 0; e < 3; e++) C[e][k] = s == 1 ? n[e] : 0; }
      if (K[K_chao] > -1 && p[1] < K[K_chao] + gap) { p[1] = K[K_chao] + gap; o[0] += .6f * (p[0] - o[0]); o[2] += .6f * (p[2] - o[2]); }
      for (int e = 0; e < 3; e++) { X[e][k] = p[e]; Q[e][k] = o[e]; } }
    solda(); { F ih = 1 / h; for (int e = 0; e < 3; e++) { F *u = U[e], *x = X[e], *q = Q[e]; for (long k = 0; k < N; k++) u[k] = (1 - FILTRO) * (x[k] - q[k]) * ih + FILTRO * u[k]; } }
  }
  { double a = 0, e2 = 0; F pior = 0; long nl = 0, n2 = 0; for (long k = 0; k < N; k++) { if (est[k] == 4) continue; e2 += U[0][k] * U[0][k] + U[1][k] * U[1][k] + U[2][k] * U[2][k]; n2++; for (int t = 0; t < 2; t++) { F r = t ? rv[k] : ru[k]; if (r <= 0) continue; long o = t ? k + WP : k + 1; F l = 0; for (int e = 0; e < 3; e++) { F d = X[e][k] - X[e][o]; l += d * d; } l = sqrtf(l) / r - 1; a += fabsf(l); nl++; if (l > pior) pior = l; } } diz[0] = a / nl; diz[1] = pior; diz[2] = sqrt(e2 / n2); }
}

/* ------------------------------ pictures ------------------------------ */
static void risca(const F *S, const int *f, long nf, long rx, long ry, F *Z, int *T) {
  for (long t = 0; t < nf; t++) { const F *a = S + 3 * f[3 * t], *b = S + 3 * f[3 * t + 1], *c = S + 3 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (!(fabsf(q) > 1e-7f)) continue; q = 1 / q;
    F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > rx - 1 ? rx - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > ry - 1 ? ry - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-5f || v < -1e-5f || u + v > 1.00001f) continue; F z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); long k = j * rx + i; if (z < Z[k]) { Z[k] = z; if (T) T[k] = t; } } }
}
static void base(const F *L, F *a, F *b) { F ux = fabsf(L[1]) > .95f ? 1 : 0, uy = ux ? 0 : 1; a[0] = uy * L[2]; a[1] = -ux * L[2]; a[2] = ux * L[1] - uy * L[0]; F l = 1 / sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); a[0] *= l; a[1] *= l; a[2] *= l; b[0] = L[1] * a[2] - L[2] * a[1]; b[1] = L[2] * a[0] - L[0] * a[2]; b[2] = L[0] * a[1] - L[1] * a[0]; }
/* the sky each point sees (0..1, by the cosine), from nd ways: a picture of depth each. mesh V,f (cloth, body, head); the points P with normals N; wd the weight of each way */
void ceu(const F *V_, long nv, const int *f, long nf, const F *P, const F *Nn, long np, const F *D, const F *wd, long nd, long res, const F *centro, F Rr, F folga, F *O) {
  memset(O, 0, np * sizeof(F)); F *w_ = calloc(np, sizeof(F)), *S = malloc(3 * nv * sizeof(F)), *Z = malloc(res * res * sizeof(F));
  for (long d = 0; d < nd; d++) { const F *L = D + 3 * d; F a[3], b[3], e = res * .5f / Rr; base(L, a, b); for (long k = 0; k < res * res; k++) Z[k] = 1e30f;
#define PX(p, S) { F X_ = (p)[0] - centro[0], Y_ = (p)[1] - centro[1], Z_ = (p)[2] - centro[2]; (S)[0] = (X_ * a[0] + Y_ * a[1] + Z_ * a[2]) * e + res * .5f; (S)[1] = (X_ * b[0] + Y_ * b[1] + Z_ * b[2]) * e + res * .5f; (S)[2] = -(X_ * L[0] + Y_ * L[1] + Z_ * L[2]); }
    for (long i = 0; i < nv; i++) PX(V_ + 3 * i, S + 3 * i) risca(S, f, nf, res, res, Z, 0);
    for (long i = 0; i < np; i++) { const F *n = Nn + 3 * i; F c = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]; if (c <= .02f) continue; c *= wd[d]; w_[i] += c; F q[3], p[3] = {P[3 * i] + n[0] * folga, P[3 * i + 1] + n[1] * folga, P[3 * i + 2] + n[2] * folga}; PX(p, q) q[0] -= .5f; q[1] -= .5f; F z = q[2] - folga * .6f; long xi = (long)floorf(q[0]), yi = (long)floorf(q[1]); F fx = q[0] - xi, fy = q[1] - yi, m = 0;
      for (int g = 0; g < 4; g++) { long xx = xi + (g & 1), yy_ = yi + (g >> 1); F w = ((g & 1) ? fx : 1 - fx) * ((g >> 1) ? fy : 1 - fy); m += w * ((xx < 0 || yy_ < 0 || xx >= res || yy_ >= res || Z[yy_ * res + xx] >= z) ? 1 : 0); } O[i] += c * m; } }
  for (long i = 0; i < np; i++) O[i] /= mx(w_[i], 1e-6f); free(w_); free(S); free(Z);
}
/* a view of the clay: the triangle and the depth of each point of the picture. L: the way to the eye */
void vista(const F *V_, long nv, const int *f, long nf, const F *L, const F *centro, F alto, long rx, long ry, F *Z, int *T, F *S) {
  F a[3], b[3], e = ry / alto; base(L, a, b); for (long k = 0; k < rx * ry; k++) { Z[k] = 1e30f; T[k] = -1; }
  for (long i = 0; i < nv; i++) { F X_ = V_[3 * i] - centro[0], Y_ = V_[3 * i + 1] - centro[1], Z_ = V_[3 * i + 2] - centro[2]; S[3 * i] = (X_ * a[0] + Y_ * a[1] + Z_ * a[2]) * e + rx * .5f; S[3 * i + 1] = ry * .5f - (X_ * b[0] + Y_ * b[1] + Z_ * b[2]) * e; S[3 * i + 2] = -(X_ * L[0] + Y_ * L[1] + Z_ * L[2]); } risca(S, f, nf, rx, ry, Z, T);
}
void triangulos(const F *S, const int *f, long nf, long rx, long ry, F *Z, int *T) { for (long k = 0; k < rx * ry; k++) { Z[k] = 1e30f; T[k] = -1; } risca(S, f, nf, rx, ry, Z, T); }

/* ------------------------------ a light mesh: the net made of fewer and fewer points, the point whose loss is least seen going first ------------------------------ */
/* half an edge at a time: a point goes to its neighbour, so that every point left is a thread of the cloth that was there, with its own place on the pattern. A point of a seam or of an edge walks along it only; a triangle may not turn over, neither in the room nor on the pattern */
typedef struct { double a[10]; } Qd;
static inline void qsoma(Qd *q, const Qd *r) { for (int k = 0; k < 10; k++) q->a[k] += r->a[k]; }
static inline void qplano(Qd *q, const double *n, double d, double w) { double v[4] = {n[0], n[1], n[2], d}; int k = 0; for (int i = 0; i < 4; i++) for (int j = i; j < 4; j++) q->a[k++] += w * v[i] * v[j]; }
static inline double qerro(const Qd *q, const F *p) { double v[4] = {p[0], p[1], p[2], 1}, s = 0; int k = 0; for (int i = 0; i < 4; i++) for (int j = i; j < 4; j++) s += (i == j ? 1 : 2) * q->a[k++] * v[i] * v[j]; return s; }
static const F *LP, *LU; static int *LF, *Lnx, *Lhd, *Lal, *Lver, *Lpos, *Lheap; static long Lhn; static double *Lc; static unsigned char *Lft, *Lkd, *Lbo; static F Lbf; static Qd *Lq;
static inline void norma(const F *a, const F *b, const F *c, double *n) { double u[3], v[3]; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; v[k] = c[k] - a[k]; } n[0] = u[1] * v[2] - u[2] * v[1]; n[1] = u[2] * v[0] - u[0] * v[2]; n[2] = u[0] * v[1] - u[1] * v[0]; }
static inline double area2(const F *a, const F *b, const F *c) { return ((double)b[0] - a[0]) * (c[1] - a[1]) - ((double)b[1] - a[1]) * (c[0] - a[0]); }
static void hsobe(long i) { int v = Lheap[i]; while (i > 0) { long p = (i - 1) / 2; if (Lc[Lheap[p]] <= Lc[v]) break; Lheap[i] = Lheap[p]; Lpos[Lheap[i]] = i; i = p; } Lheap[i] = v; Lpos[v] = i; }
static void hdesce(long i) { int v = Lheap[i]; for (;;) { long c = 2 * i + 1; if (c >= Lhn) break; if (c + 1 < Lhn && Lc[Lheap[c + 1]] < Lc[Lheap[c]]) c++; if (Lc[Lheap[c]] >= Lc[v]) break; Lheap[i] = Lheap[c]; Lpos[Lheap[i]] = i; i = c; } Lheap[i] = v; Lpos[v] = i; }
static void hmuda(int v, double c) { double o = Lc[v]; Lc[v] = c; if (c < o) hsobe(Lpos[v]); else hdesce(Lpos[v]); }
enum { VZ = 256 };
static int vizinho(int u, int *viz, int *cont, unsigned char *ft) { int n = 0; for (int c = Lhd[u]; c >= 0; c = Lnx[c]) { int t = c / 3; if (LF[3 * t] < 0) continue; for (int e = 1; e < 3; e++) { int o = LF[3 * t + (c % 3 + e) % 3], k = 0; while (k < n && viz[k] != o) k++; if (k == n && n < VZ) { viz[n] = o; cont[n] = 0; ft[n++] = 0; } if (k < VZ) { cont[k]++; int l = e == 1 ? c % 3 : (c % 3 + 2) % 3; if (Lft[3 * t + l]) ft[k] = 1; } } } return n; }
static double melhor(int u, int *alvo) { /* the neighbour it may go to at the least cost */
  int viz[VZ], cont[VZ], vv[VZ], vc[VZ]; unsigned char ft[VZ], vf[VZ]; int n = vizinho(u, viz, cont, ft); double mc = 1e30; *alvo = -1; if (Lkd[u] == 2) return mc;
  for (int k = 0; k < n; k++) { int v = viz[k]; if (Lkd[u] == 1 && !ft[k]) continue; Qd q = Lq[u]; qsoma(&q, &Lq[v]); double c = qerro(&q, LP + 3 * v); double l2 = 0; for (int e = 0; e < 3; e++) l2 += ((double)LP[3 * u + e] - LP[3 * v + e]) * (LP[3 * u + e] - LP[3 * v + e]); c = (c < 0 ? 0 : c) + 1e-9 * l2 * l2; if (Lbo[u]) c *= Lbf; if (c >= mc) continue;
    int m = vizinho(v, vv, vc, vf), com = 0; for (int a = 0; a < n; a++) for (int b = 0; b < m; b++) if (viz[a] == vv[b]) com++; if (com != cont[k]) continue;
    int ruim = 0; for (int cc = Lhd[u]; cc >= 0 && !ruim; cc = Lnx[cc]) { int t = cc / 3; if (LF[3 * t] < 0) continue; int a = LF[3 * t + (cc % 3 + 1) % 3], b = LF[3 * t + (cc % 3 + 2) % 3]; if (a == v || b == v) continue; double n0[3], n1[3]; norma(LP + 3 * u, LP + 3 * a, LP + 3 * b, n0); norma(LP + 3 * v, LP + 3 * a, LP + 3 * b, n1); double d = n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2], l0 = n0[0] * n0[0] + n0[1] * n0[1] + n0[2] * n0[2], l1 = n1[0] * n1[0] + n1[1] * n1[1] + n1[2] * n1[2]; if (d < .25 * sqrt(l0 * l1)) ruim = 1;
      double s0 = area2(LU + 2 * u, LU + 2 * a, LU + 2 * b), s1 = area2(LU + 2 * v, LU + 2 * a, LU + 2 * b); if (s0 * s1 <= 0 || fabs(s1) < 1e-7) ruim = 1; }
    if (!ruim) { mc = c; *alvo = v; } }
  return mc;
}
/* p: the points; uv: where each is on the pattern; f: the triangles (changed in place); fl: the sheet of each; w: how much each point matters; alvo: how many triangles must stay; barato: how much less a point of an edge is worth (each of them is paid again seven times, by the roll sewn to it). gives how many stayed */
long enxuga(const F *p, const F *uv, long nv, int *f, const unsigned char *fl, long nf, const F *w, long alvo, F borda, F barato) {
  LP = p; LU = uv; LF = f; Lnx = malloc(3 * nf * 4); Lhd = malloc(nv * 4); Lal = malloc(nv * 4); Lpos = malloc(nv * 4); Lheap = malloc(nv * 4); Lc = malloc(nv * 8); Lft = calloc(3 * nf, 1); Lkd = calloc(nv, 1); Lbo = calloc(nv, 1); Lbf = barato; Lq = calloc(nv, sizeof(Qd)); int *nft = calloc(nv, 4); for (long i = 0; i < nv; i++) Lhd[i] = -1;
  for (long c = 3 * nf - 1; c >= 0; c--) { Lnx[c] = Lhd[f[c]]; Lhd[f[c]] = c; }
  /* the edges that are seams (two sheets) or borders (one triangle) */
  for (long t = 0; t < nf; t++) for (int e = 0; e < 3; e++) { int a = f[3 * t + e], b = f[3 * t + (e + 1) % 3], quantos = 0, outra = 0; for (int c = Lhd[a]; c >= 0; c = Lnx[c]) { int s = c / 3; if (f[3 * s] == b || f[3 * s + 1] == b || f[3 * s + 2] == b) { quantos++; if (fl[s] != fl[t]) outra = 1; } } if (quantos == 1 || outra) { Lft[3 * t + e] = quantos == 1 ? 1 : 2; if (quantos == 1) Lbo[a] = Lbo[b] = 1; if (quantos == 1 || fl[t] == 0) { nft[a]++; nft[b]++; } } }
  for (long i = 0; i < nv; i++) Lkd[i] = nft[i] == 0 ? 0 : nft[i] == 2 ? 1 : 2;
  for (long t = 0; t < nf; t++) { int *q = f + 3 * t; double n[3]; norma(p + 3 * q[0], p + 3 * q[1], p + 3 * q[2], n); double l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]) + 1e-20; for (int k = 0; k < 3; k++) n[k] /= l; double d = -(n[0] * p[3 * q[0]] + n[1] * p[3 * q[0] + 1] + n[2] * p[3 * q[0] + 2]); for (int k = 0; k < 3; k++) qplano(&Lq[q[k]], n, d, l * .5 / 3 * w[q[k]]);
    for (int e = 0; e < 3; e++) if (Lft[3 * t + e]) { int a = q[e], b = q[(e + 1) % 3]; double u[3], m[3]; double s = 0; for (int k = 0; k < 3; k++) { u[k] = p[3 * b + k] - p[3 * a + k]; s += u[k] * u[k]; } m[0] = u[1] * n[2] - u[2] * n[1]; m[1] = u[2] * n[0] - u[0] * n[2]; m[2] = u[0] * n[1] - u[1] * n[0]; double lm = sqrt(m[0] * m[0] + m[1] * m[1] + m[2] * m[2]) + 1e-20; for (int k = 0; k < 3; k++) m[k] /= lm; double dd = -(m[0] * p[3 * a] + m[1] * p[3 * a + 1] + m[2] * p[3 * a + 2]); qplano(&Lq[a], m, dd, s * borda * w[a]); qplano(&Lq[b], m, dd, s * borda * w[b]); } }
  Lhn = nv; for (long i = 0; i < nv; i++) { Lc[i] = melhor(i, &Lal[i]); Lheap[i] = i; Lpos[i] = i; } for (long i = nv / 2; i >= 0; i--) hdesce(i);
  long resta = nf; unsigned char *morto = calloc(nv, 1); while (resta > alvo && Lc[Lheap[0]] < 1e29) { int u = Lheap[0], v = Lal[u]; int viz[VZ], cont[VZ], vv[VZ], vc[VZ]; unsigned char ft[VZ], vf[VZ]; int al; double c = melhor(u, &al); if (al != v || c > Lc[u] * 1.0001 + 1e-30) { Lal[u] = al; hmuda(u, c); continue; } (void)cont; (void)ft; (void)vc; (void)vf;
    int n = vizinho(u, viz, cont, ft); for (int cc = Lhd[u]; cc >= 0;) { int prox = Lnx[cc], t = cc / 3; if (f[3 * t] >= 0) { if (f[3 * t] == v || f[3 * t + 1] == v || f[3 * t + 2] == v) { /* the edge that stays takes the seam of the one that goes */ int e1 = cc % 3, o = -1; for (int k = 0; k < 3; k++) if (f[3 * t + k] != u && f[3 * t + k] != v) o = f[3 * t + k]; int uo = 0; for (int k = 0; k < 3; k++) { int a = f[3 * t + k], b = f[3 * t + (k + 1) % 3]; if ((a == u && b == o) || (a == o && b == u)) uo = Lft[3 * t + k]; } if (uo) for (int d = Lhd[v]; d >= 0; d = Lnx[d]) { int s = d / 3; if (s == t || f[3 * s] < 0) continue; for (int k = 0; k < 3; k++) { int a = f[3 * s + k], b = f[3 * s + (k + 1) % 3]; if ((a == v && b == o) || (a == o && b == v)) Lft[3 * s + k] = uo; } } (void)e1; f[3 * t] = -1; resta--; }
        else { f[cc] = v; Lnx[cc] = Lhd[v]; Lhd[v] = cc; } } cc = prox; }
    Lhd[u] = -1; morto[u] = 1; qsoma(&Lq[v], &Lq[u]); hmuda(u, 1e31); { long i = Lpos[u]; Lhn--; if (i != Lhn) { Lheap[i] = Lheap[Lhn]; Lpos[Lheap[i]] = i; hsobe(i); hdesce(Lpos[Lheap[i]]); } } if (Lhn < 4) break;
    n = vizinho(v, vv, vc, vf); Lc[v] = Lc[v]; { int a; double q = melhor(v, &a); Lal[v] = a; hmuda(v, q); } for (int k = 0; k < n; k++) { int a; double q = melhor(vv[k], &a); Lal[vv[k]] = a; hmuda(vv[k], q); } }
  long m = 0; for (long t = 0; t < nf; t++) if (f[3 * t] >= 0) { for (int k = 0; k < 3; k++) f[3 * m + k] = f[3 * t + k]; ((unsigned char *)fl)[m] = fl[t]; m++; }
  free(Lnx); free(Lhd); free(Lal); free(Lpos); free(Lheap); free(Lc); free(Lft); free(Lkd); free(Lbo); free(Lq); free(nft); free(morto); return m;
}
