/* pano.c: the wool settling on a body (pano.py calls it): a sheet of particles held by its threads — XPBD in small steps (Macklin, Müller), every
   family of threads swept by colours so that no way of the cloth is preferred: the ribs of the first trial came from one sweep in one order —,
   the bending as a real sheet's (the second difference, from the first instant, not a strut that buckles), and the pictures of the sky. Metres. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef float F;
#ifndef FIOS
#define FIOS 2
#endif
static inline F mn(F a, F b) { return a < b ? a : b; }
static inline F mx(F a, F b) { return a > b ? a : b; }
static inline F cl(F x, F a, F b) { return x < a ? a : x > b ? b : x; }
static inline F smin(F a, F b, F k) { F h = mx(k - fabsf(a - b), 0) / k; return mn(a, b) - h * h * k * .25f; }

/* ------------------------------ the body: a grid of distances (the bust of the sculpture and a plain trunk) and two arms that come down ------------------------------ */
static const F *G = 0; static long GX, GY, GZ; static F G0[3], GS; static F BR[2][3][3], RR[4];
void corpo(const F *g, const long *n, const F *g0, F gs) { G = g; GX = n[0]; GY = n[1]; GZ = n[2]; for (int k = 0; k < 3; k++) G0[k] = g0[k]; GS = gs; }
void bracos(const F *b, const F *r) { memcpy(BR, b, sizeof BR); memcpy(RR, r, sizeof RR); }
static inline F grade(F x, F y, F z) {
  F u = (x - G0[0]) / GS, v = (y - G0[1]) / GS, w = (z - G0[2]) / GS; u = cl(u, 0, GX - 1.001f); v = cl(v, 0, GY - 1.001f); w = cl(w, 0, GZ - 1.001f);
  long i = (long)u, j = (long)v, k = (long)w; F a = u - i, b = v - j, c = w - k; const F *q = G + (i * GY + j) * GZ + k; long X = GY * GZ, Y = GZ;
  return (1 - a) * ((1 - b) * ((1 - c) * q[0] + c * q[1]) + b * ((1 - c) * q[Y] + c * q[Y + 1])) + a * ((1 - b) * ((1 - c) * q[X] + c * q[X + 1]) + b * ((1 - c) * q[X + Y] + c * q[X + Y + 1]));
}
static inline F cap(const F *p, const F *a, const F *b, F r0, F r1) { F u[3], d[3], uu = 0, ud = 0; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; d[k] = p[k] - a[k]; uu += u[k] * u[k]; ud += u[k] * d[k]; } F t = cl(ud / uu, 0, 1), s = 0; for (int k = 0; k < 3; k++) { F e = d[k] - t * u[k]; s += e * e; } return sqrtf(s) - (r0 + (r1 - r0) * t); }
static inline F corpo_(const F *p) {
  F d = grade(p[0], p[1], p[2]); int s = p[0] > 0; F e = smin(cap(p, BR[s][0], BR[s][1], RR[0], RR[1]), cap(p, BR[s][1], BR[s][2], RR[1], RR[2]), .012f); return smin(d, e, RR[3]);
}
static inline F normal(const F *p, F *n) {
  F e = .0025f, q[3] = {p[0], p[1], p[2]}, l = 0; for (int k = 0; k < 3; k++) { F a = q[k]; q[k] = a + e; n[k] = corpo_(q); q[k] = a - e; n[k] -= corpo_(q); q[k] = a; l += n[k] * n[k]; }
  l = l > 1e-14f ? 1 / sqrtf(l) : 0; for (int k = 0; k < 3; k++) n[k] *= l; return l;
}
void distancia(const F *p, long n, F *d, F *g) { for (long i = 0; i < n; i++) { d[i] = corpo_(p + 3 * i); if (g) normal(p + 3 * i, g + 3 * i); } }

/* ------------------------------ the cloth ------------------------------ */
/* two sheets (0 the front, 1 the back) of W by H points, sp apart; i across, j down from the shoulder. K: see pano.py (PASSO) */
enum { K_h, K_grav, K_damp, K_mass, K_est, K_cis, K_dob, K_gap, K_mu, K_auto, K_cinto_y, K_cinto_r, K_cinto_l, K_cinto_tilt, K_sela, K_cola, K_vmax, K_muc, K_cinto_z, K_quente };
#define ID(s, i, j) (((s) * H + (j)) * W + (i))
/* (L: what this thread carried in the last step, in the same measure: it starts from there. Without it one sweep a step lets a hanging cloth stretch by a tenth) */
static inline void liga(F *x, long a, long b, F r, F w, F al, F *L) {
  F d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[3 * a + k] - x[3 * b + k]; l += d[k] * d[k]; } l = sqrtf(l); if (l < 1e-9f) return; F g = (l - r - al * *L) / (2 * w + al); *L += g; g *= w / l; for (int k = 0; k < 3; k++) { x[3 * a + k] -= g * d[k]; x[3 * b + k] += g * d[k]; }
}
static inline void traz(F *x, long a, long b, F w, F *L, F f, F tem) { F d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[3 * a + k] - x[3 * b + k]; l += d[k] * d[k]; } l = sqrtf(l); *L = cl(*L * f, -.1f * tem, tem); if (l < 1e-9f) return; F g = *L * w / l; for (int k = 0; k < 3; k++) { x[3 * a + k] -= g * d[k]; x[3 * b + k] += g * d[k]; } }
static inline void dobra3(F *x, long a, long b, long c, F w, F al) { for (int k = 0; k < 3; k++) { F d = x[3 * a + k] - 2 * x[3 * b + k] + x[3 * c + k], g = d * w / (6 * w + al); x[3 * a + k] -= g; x[3 * b + k] += 2 * g; x[3 * c + k] -= g; } }
static inline void torce(F *x, long a, long b, long c, long d_, F w, F al) { for (int k = 0; k < 3; k++) { F d = x[3 * a + k] - x[3 * b + k] - x[3 * c + k] + x[3 * d_ + k], g = d * w / (4 * w + al); x[3 * a + k] -= g; x[3 * b + k] += g; x[3 * c + k] += g; x[3 * d_ + k] -= g; } }
#define HB (1 << 19)
static int *cab = 0; static int *prox = 0; static long nprox = 0;
static inline unsigned hh(int X, int Y, int Z) { return ((unsigned)X * 73856093u ^ (unsigned)Y * 19349663u ^ (unsigned)Z * 83492791u) & (HB - 1); }

/* sub steps. dur: how much stiffer the bending is at each point (the hems); enc: how much each thread across was drawn in (the nape); atr: how much more it clings to the body there; pes: how much heavier it is there (a hem turned in, a border sewn on); LT: what each thread carries (kept from call to call). pin: n points held softly at a place (id, x, y, z, weight). costura: j where the side seam begins; pesc: half the slit, in points */
void passo(long W, long H, F sp, F *x, F *v, long sub, const F *K, const F *dur, const F *enc, const F *atr, const F *pes, F *LT, const int *pin, const F *pinx, long np, long manga, long pesc, F *forca) {
  long N = 2 * W * H; F h = K[K_h], ih2 = 1 / (h * h), m = K[K_mass] * sp * sp, w = 1 / m, aE = ih2 / K[K_est], aC = ih2 / K[K_cis], aD = sp * sp / K[K_dob] * ih2; F *q = malloc(3 * N * sizeof(F)), *c = malloc(3 * N * sizeof(F)), *longe = calloc(N, sizeof(F)); if (!cab) cab = malloc(HB * sizeof(int)); if (nprox < N) { prox = realloc(prox, N * sizeof(int)); nprox = N; }
  long meio = W / 2;
#pragma omp parallel num_threads(FIOS)
  for (long s_ = 0; s_ < sub; s_++) {
    F dm = expf(-K[K_damp] * h);
#pragma omp for schedule(static)
    for (long k = 0; k < N; k++) { F l = 0; for (int e = 0; e < 3; e++) { q[3 * k + e] = x[3 * k + e]; } v[3 * k + 1] -= K[K_grav] * pes[k] * h; for (int e = 0; e < 3; e++) { v[3 * k + e] *= dm; l += v[3 * k + e] * v[3 * k + e]; } l = sqrtf(l); F f = l > K[K_vmax] ? K[K_vmax] / l : 1; for (int e = 0; e < 3; e++) { v[3 * k + e] *= f; x[3 * k + e] += h * v[3 * k + e]; } }
    for (int cor = 0; cor < 2; cor++) {
#pragma omp for schedule(static)
      for (long r = 0; r < 2 * H; r++) for (long i = cor; i < W - 1; i += 2) traz(x, r * W + i, r * W + i + 1, w, LT + 2 * (r * W + i), K[K_quente], sp / (2 * w)); }
    for (int cor = 0; cor < 2; cor++) {
#pragma omp for schedule(static)
      for (long t = 0; t < H; t++) { long s = t & 1, j = cor + (t / 2) * 2; if (j < H - 1) for (long i = 0; i < W; i++) traz(x, ID(s, i, j), ID(s, i, j + 1), w, LT + 2 * ID(s, i, j) + 1, K[K_quente], sp / (2 * w)); } }
    /* the threads, a colour at a time; no way of the cloth first */
    for (int fam = 0; fam < 5; fam++) { int fa = (fam + 2) % 5; /* (always in one order, the lengths last: an order that turned made it tremble) */
      if (fa == 0) { for (int cor = 0; cor < 2; cor++) {
#pragma omp for schedule(static)
        for (long r = 0; r < 2 * H; r++) for (long i = cor; i < W - 1; i += 2) liga(x, r * W + i, r * W + i + 1, sp * enc[r * W + i], w, aE, LT + 2 * (r * W + i)); } }
      else if (fa == 1) { for (int cor = 0; cor < 2; cor++) {
#pragma omp for schedule(static)
        for (long t = 0; t < H; t++) { long s = t & 1 ? 1 : 0; for (long j = cor + (t / 2) * 2; j < cor + (t / 2) * 2 + 1 && j < H - 1; j++) for (long i = 0; i < W; i++) liga(x, ID(s, i, j), ID(s, i, j + 1), sp, w, aE, LT + 2 * ID(s, i, j) + 1); } } }
      else if (fa == 2) { for (int cor = 0; cor < 4; cor++) {
#pragma omp for schedule(static)
        for (long t = 0; t < H; t++) { long s = t & 1, j = (cor & 1) + (t / 2) * 2; if (j >= H - 1) continue; for (long i = cor >> 1; i < W - 1; i += 2) { F z0 = 0, z1 = 0, r_ = enc[ID(s, i, j)]; r_ = sp * sqrtf(1 + r_ * r_); liga(x, ID(s, i, j), ID(s, i + 1, j + 1), r_, w, aC, &z0); liga(x, ID(s, i + 1, j), ID(s, i, j + 1), r_, w, aC, &z1); } } } }
      else if (fa == 3) { for (int cor = 0; cor < 3; cor++) {
#pragma omp for schedule(static)
        for (long r = 0; r < 2 * H; r++) for (long i = cor + 1; i < W - 1; i += 3) { long k = r * W + i; dobra3(x, k - 1, k, k + 1, w, aD / dur[k]); } }
        for (int cor = 0; cor < 3; cor++) {
#pragma omp for schedule(static)
        for (long t = 0; t < 2 * ((H + 2) / 3); t++) { long s = t & 1, j = cor + 1 + (t / 2) * 3; if (j >= H - 1) continue; for (long i = 0; i < W; i++) { long k = ID(s, i, j); dobra3(x, k - W, k, k + W, w, aD / dur[k]); } } } }
      else { for (int cor = 0; cor < 4; cor++) {
#pragma omp for schedule(static)
        for (long t = 0; t < H; t++) { long s = t & 1, j = (cor & 1) + (t / 2) * 2; if (j >= H - 1) continue; for (long i = cor >> 1; i < W - 1; i += 2) { long k = ID(s, i, j); torce(x, k, k + 1, k + W, k + W + 1, w, .5f * aD / dur[k]); } } } }
    }
    /* cloth against cloth: every other step, each point moved by the mean of what its neighbours ask */
    if (s_ % 2 == 0 && K[K_auto] > 0) { F R = K[K_auto], cs = 1 / R;
#pragma omp single
      { memset(cab, -1, HB * sizeof(int)); for (long k = 0; k < N; k++) { unsigned u = hh((int)floorf(x[3 * k] * cs), (int)floorf(x[3 * k + 1] * cs), (int)floorf(x[3 * k + 2] * cs)); prox[k] = cab[u]; cab[u] = k; } }
#pragma omp for schedule(dynamic, 512)
      for (long k = 0; k < N; k++) { F s[3] = {0, 0, 0}, nn = 0; int X = (int)floorf(x[3 * k] * cs), Y = (int)floorf(x[3 * k + 1] * cs), Z = (int)floorf(x[3 * k + 2] * cs); long f = k / (W * H), i = k % W, j = (k / W) % H;
        for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int e = -1; e <= 1; e++) for (int o = cab[hh(X + a, Y + b, Z + e)]; o >= 0; o = prox[o]) { if (o == k) continue; F d[3], l = 0; for (int t = 0; t < 3; t++) { d[t] = x[3 * k + t] - x[3 * o + t]; l += d[t] * d[t]; } if (l >= R * R || l < 1e-14f) continue;
          long g = o / (W * H), di = labs(o % W - i), dj = labs((o / W) % H - j); if (di <= 2 && dj <= 2 && (f == g || j < 4 || i < 4 || i > W - 5)) { if (f == g || di + dj < 4) continue; }
          l = sqrtf(l); F r = .3f * (R - l) / l; F fr[3], tn = 0; for (int t = 0; t < 3; t++) { fr[t] = (x[3 * k + t] - q[3 * k + t]) - (x[3 * o + t] - q[3 * o + t]); tn += fr[t] * d[t] / (l * l); }
          F ft = 0; for (int t = 0; t < 3; t++) { fr[t] -= tn * d[t]; ft += fr[t] * fr[t]; } ft = sqrtf(ft) + 1e-12f; F lim = mn(.5f, K[K_muc] * .5f * (R - l) / ft); for (int t = 0; t < 3; t++) s[t] += r * d[t] - lim * fr[t]; nn += 1; }
        nn = nn > 1 ? 1 / sqrtf(nn) : 1; for (int t = 0; t < 3; t++) c[3 * k + t] = s[t] * nn; }
#pragma omp for schedule(static)
      for (long k = 0; k < 3 * N; k++) x[k] += c[k];
    }
    /* the seams: the shoulder (but for the slit), the sides below the sleeve */
#pragma omp for schedule(static)
    for (long i = 0; i < W; i++) { if (labs(i - meio) <= pesc) continue; long a = ID(0, i, 0), b = ID(1, i, 0); for (int k = 0; k < 3; k++) x[3 * a + k] = x[3 * b + k] = .5f * (x[3 * a + k] + x[3 * b + k]); }
#pragma omp for schedule(static)
    for (long j = manga; j < H; j++) for (int l = 0; l < 2; l++) { long a = ID(0, l ? W - 1 : 0, j), b = ID(1, l ? W - 1 : 0, j); for (int k = 0; k < 3; k++) x[3 * a + k] = x[3 * b + k] = .5f * (x[3 * a + k] + x[3 * b + k]); }
#pragma omp single
    for (long k = 0; k < np; k++) for (int e = 0; e < 3; e++) x[3 * pin[k] + e] += pinx[4 * k + 3] * (pinx[4 * k + e] - x[3 * pin[k] + e]);
    /* the body, with its friction; and the cord: a ring that closes on the body and holds what it holds */
#pragma omp for schedule(dynamic, 1024)
    for (long k = 0; k < N; k++) { F *p = x + 3 * k, *o = q + 3 * k, n[3], d = 9;
      if (K[K_cinto_r] < .2f && fabsf(p[0]) < .30f) { F yc = K[K_cinto_y] + K[K_cinto_tilt] * p[2] - K[K_cinto_z] * p[0] * p[0], dy = fabsf(p[1] - yc); if (dy < K[K_cinto_l] * 1.2f) { F dt = grade(p[0], p[1], p[2]); if (dy < K[K_cinto_l] && dt > K[K_cinto_r]) { F e = .0025f, g[3], l = 0; F t[3] = {p[0], p[1], p[2]}; for (int a = 0; a < 3; a += 2) { F z = t[a]; t[a] = z + e; g[a] = grade(t[0], t[1], t[2]); t[a] = z - e; g[a] -= grade(t[0], t[1], t[2]); t[a] = z; l += g[a] * g[a]; } l = 1 / sqrtf(l + 1e-14f); F z = mn(dt - K[K_cinto_r], .004f); p[0] -= z * g[0] * l; p[2] -= z * g[2] * l; { F vr = -((p[0] - o[0]) * g[0] + (p[2] - o[2]) * g[2]) * l; if (vr > 0) { o[0] -= vr * g[0] * l * .95f; o[2] -= vr * g[2] * l * .95f; } } }
        if (dy < K[K_cinto_l] * 1.2f && K[K_sela] > 0 && dt < K[K_cinto_r] + .004f) { /* held by the cord: goes where it goes */ F s = K[K_sela]; p[0] += s * (o[0] - p[0]) * .6f; p[2] += s * (o[2] - p[2]) * .6f; p[1] += mn(s * 2, 1) * (o[1] + K[K_cola] * h - p[1]); } } }
      { F an = sqrtf((p[0] - o[0]) * (p[0] - o[0]) + (p[1] - o[1]) * (p[1] - o[1]) + (p[2] - o[2]) * (p[2] - o[2])); longe[k] -= 1.05f * an + 2e-5f; if (longe[k] < K[K_gap]) { d = corpo_(p); longe[k] = d; } } /* (far from the body: not asked again until it has walked that far) */
      if (d < K[K_gap]) { normal(p, n); F z = K[K_gap] - d, mv[3], vn = 0, l = 0; for (int e = 0; e < 3; e++) { p[e] += z * n[e]; mv[e] = p[e] - o[e]; /* (put out, not thrown out) */ vn += mv[e] * n[e]; } for (int e = 0; e < 3; e++) { mv[e] -= vn * n[e]; l += mv[e] * mv[e]; } l = sqrtf(l) + 1e-12f; F t = mn(1, K[K_mu] * atr[k] * z / l); for (int e = 0; e < 3; e++) { p[e] -= t * mv[e]; if (vn > 0) o[e] += .97f * vn * n[e]; } }
    }
#pragma omp for schedule(static)
    for (long k = 0; k < 3 * N; k++) v[k] = (x[k] - q[k]) / h;
  }
  /* how much the threads are pulled: the mean and the worst, in parts */
  double a = 0; F pior = 0; long nl = 0; for (long r = 0; r < 2 * H; r++) for (long i = 0; i < W - 1; i++) for (int t = 0; t < 2; t++) { long k = r * W + i, o = t ? k + W : k + 1; if (t && r % H == H - 1) continue; F l = 0; for (int e = 0; e < 3; e++) { F d = x[3 * k + e] - x[3 * o + e]; l += d * d; } l = sqrtf(l) / (t ? sp : sp * enc[k]) - 1; a += fabsf(l); nl++; if (l > pior) pior = l; } forca[0] = a / nl; forca[1] = pior; { double e = 0; for (long k = 0; k < 3 * N; k++) e += v[k] * v[k]; forca[2] = sqrt(e / N); }
  free(q); free(c); free(longe);
}

/* ------------------------------ pictures ------------------------------ */
static void risca(const F *S, const int *f, long nf, long rx, long ry, F *Z, int *T) {
  for (long t = 0; t < nf; t++) { const F *a = S + 3 * f[3 * t], *b = S + 3 * f[3 * t + 1], *c = S + 3 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (!(fabsf(q) > 1e-7f)) continue; q = 1 / q;
    F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > rx - 1 ? rx - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > ry - 1 ? ry - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-5f || v < -1e-5f || u + v > 1.00001f) continue; F z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); long k = j * rx + i; if (z < Z[k]) { Z[k] = z; if (T) T[k] = t; } } }
}
static void base(const F *L, F *a, F *b) { F ux = fabsf(L[1]) > .95f ? 1 : 0, uy = ux ? 0 : 1; a[0] = uy * L[2]; a[1] = -ux * L[2]; a[2] = ux * L[1] - uy * L[0]; F l = 1 / sqrtf(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); a[0] *= l; a[1] *= l; a[2] *= l; b[0] = L[1] * a[2] - L[2] * a[1]; b[1] = L[2] * a[0] - L[0] * a[2]; b[2] = L[0] * a[1] - L[1] * a[0]; }
/* the sky each point sees (0..1, by the cosine), from nd ways: a picture of depth each. mesh V,f (cloth, body, head); the points P with normals N. a sky brighter above than below by asked: wd the weight of each way */
void ceu(const F *V, long nv, const int *f, long nf, const F *P, const F *N, long np, const F *D, const F *wd, long nd, long res, const F *centro, F R, F folga, F *O) {
  memset(O, 0, np * sizeof(F)); F *W = calloc(np, sizeof(F));
#pragma omp parallel num_threads(FIOS)
  { F *S = malloc(3 * nv * sizeof(F)), *Z = malloc(res * res * sizeof(F)), *o = calloc(np, sizeof(F)), *wt = calloc(np, sizeof(F));
#pragma omp for schedule(dynamic, 2)
    for (long d = 0; d < nd; d++) { const F *L = D + 3 * d; F a[3], b[3], e = res * .5f / R; base(L, a, b); for (long k = 0; k < res * res; k++) Z[k] = 1e30f;
#define PX(p, S) { F X_ = (p)[0] - centro[0], Y_ = (p)[1] - centro[1], Z_ = (p)[2] - centro[2]; (S)[0] = (X_ * a[0] + Y_ * a[1] + Z_ * a[2]) * e + res * .5f; (S)[1] = (X_ * b[0] + Y_ * b[1] + Z_ * b[2]) * e + res * .5f; (S)[2] = -(X_ * L[0] + Y_ * L[1] + Z_ * L[2]); }
      for (long i = 0; i < nv; i++) PX(V + 3 * i, S + 3 * i) risca(S, f, nf, res, res, Z, 0);
      for (long i = 0; i < np; i++) { const F *n = N + 3 * i; F c = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]; if (c <= .02f) continue; c *= wd[d]; wt[i] += c; F q[3], p[3] = {P[3 * i] + n[0] * folga, P[3 * i + 1] + n[1] * folga, P[3 * i + 2] + n[2] * folga}; PX(p, q) q[0] -= .5f; q[1] -= .5f; F z = q[2] - folga * .6f; long X = (long)floorf(q[0]), Y = (long)floorf(q[1]); F fx = q[0] - X, fy = q[1] - Y, m = 0;
        for (int g = 0; g < 4; g++) { long xx = X + (g & 1), yy = Y + (g >> 1); F w = ((g & 1) ? fx : 1 - fx) * ((g >> 1) ? fy : 1 - fy); m += w * ((xx < 0 || yy < 0 || xx >= res || yy >= res || Z[yy * res + xx] >= z) ? 1 : 0); } o[i] += c * m; } }
#pragma omp critical
    for (long i = 0; i < np; i++) { O[i] += o[i]; W[i] += wt[i]; }
    free(S); free(Z); free(o); free(wt); }
  for (long i = 0; i < np; i++) O[i] /= mx(W[i], 1e-6f); free(W);
}
/* a view of the clay (to judge the folds without the studio): the triangle and the depth of each pixel. L: the way to the eye; the picture centred */
void vista(const F *V, long nv, const int *f, long nf, const F *L, const F *centro, F alto, long rx, long ry, F *Z, int *T, F *S) {
  F a[3], b[3], e = ry / alto; base(L, a, b); for (long k = 0; k < rx * ry; k++) { Z[k] = 1e30f; T[k] = -1; }
  for (long i = 0; i < nv; i++) { F X_ = V[3 * i] - centro[0], Y_ = V[3 * i + 1] - centro[1], Z_ = V[3 * i + 2] - centro[2]; S[3 * i] = (X_ * a[0] + Y_ * a[1] + Z_ * a[2]) * e + rx * .5f; S[3 * i + 1] = ry * .5f - (X_ * b[0] + Y_ * b[1] + Z_ * b[2]) * e; S[3 * i + 2] = -(X_ * L[0] + Y_ * L[1] + Z_ * L[2]); } risca(S, f, nf, rx, ry, Z, T);
}
void triangulos(const F *S, const int *f, long nf, long rx, long ry, F *Z, int *T) { for (long k = 0; k < rx * ry; k++) { Z[k] = 1e30f; T[k] = -1; } risca(S, f, nf, rx, ry, Z, T); }
