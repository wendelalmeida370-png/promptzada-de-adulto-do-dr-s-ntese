/* forno.c: the oven behind forno.py — a tree of boxes over a mesh's triangles and the rays that bake a light piece from its high one:
   the relief in the frame the game itself uses (three.js takes it from the uv's slopes: getTangentFrame), the place, the masks, and the
   shades (a cosine-weighted sky of short rays). Built by forno.py; threads by pthread. All in one piece's own metres, about its middle. */
#include <math.h>
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
typedef float f;
typedef struct { f lo[3]; int a; f hi[3]; int n; } no; /* a box: n > 0 a leaf, its triangles from a on; n == 0 its two children are a and a + 1 */
typedef struct { no *N; int nn; int *I; f *T; long nt; double c[3]; } arv; /* T: 9 floats a triangle, in the tree's order: a corner and two edges */
#define MN(a, b) ((a) < (b) ? (a) : (b))
#define MX(a, b) ((a) > (b) ? (a) : (b))
#define CX 14

static f area(const f *l, const f *h) { f x = h[0] - l[0], y = h[1] - l[1], z = h[2] - l[2]; return x < 0 ? 0 : x * y + y * z + z * x; }

void solta(arv *A) { if (A) { free(A->N); free(A->I); free(A->T); free(A); } }

arv *faz(const double *V, long nv, const long *F, long nt) {
  arv *A = calloc(1, sizeof(arv)); double lo[3] = {1e30, 1e30, 1e30}, hi[3] = {-1e30, -1e30, -1e30};
  for (long i = 0; i < nv; i++) for (int k = 0; k < 3; k++) { lo[k] = MN(lo[k], V[3 * i + k]); hi[k] = MX(hi[k], V[3 * i + k]); }
  for (int k = 0; k < 3; k++) A->c[k] = nv ? (lo[k] + hi[k]) / 2 : 0;
  A->nt = nt; A->N = malloc(sizeof(no) * MX(2 * nt, 2)); A->I = malloc(sizeof(int) * MX(nt, 1)); A->T = malloc(sizeof(f) * 9 * MX(nt, 1));
  f *B = malloc(sizeof(f) * 6 * MX(nt, 1)), *C = malloc(sizeof(f) * 3 * MX(nt, 1));
  for (long t = 0; t < nt; t++) { A->I[t] = t; for (int k = 0; k < 3; k++) { f a = V[3 * F[3 * t] + k] - A->c[k], b = V[3 * F[3 * t + 1] + k] - A->c[k], c = V[3 * F[3 * t + 2] + k] - A->c[k]; B[6 * t + k] = MN(a, MN(b, c)); B[6 * t + 3 + k] = MX(a, MX(b, c)); C[3 * t + k] = (B[6 * t + k] + B[6 * t + 3 + k]) / 2; } }
  struct { int k, a, n; } P[128]; int sp = 0; A->nn = 1; P[sp].k = 0; P[sp].a = 0; P[sp++].n = nt;
  while (sp) {
    sp--; int k = P[sp].k, a = P[sp].a, n = P[sp].n; no *q = &A->N[k]; f cl[3] = {1e30, 1e30, 1e30}, ch[3] = {-1e30, -1e30, -1e30};
    for (int d = 0; d < 3; d++) { q->lo[d] = 1e30; q->hi[d] = -1e30; }
    for (int i = a; i < a + n; i++) { const f *b = B + 6 * A->I[i], *c = C + 3 * A->I[i]; for (int d = 0; d < 3; d++) { q->lo[d] = MN(q->lo[d], b[d]); q->hi[d] = MX(q->hi[d], b[d + 3]); cl[d] = MN(cl[d], c[d]); ch[d] = MX(ch[d], c[d]); } }
    q->a = a; q->n = n; if (n <= 4 || sp > 120) continue;
    int me = -1, mc = 0; f mv = 1e30;
    for (int d = 0; d < 3; d++) {
      f w = ch[d] - cl[d]; if (!(w > 1e-9f)) continue;
      f l[CX][3], h[CX][3]; int m[CX] = {0}; for (int i = 0; i < CX; i++) for (int e = 0; e < 3; e++) { l[i][e] = 1e30; h[i][e] = -1e30; }
      for (int i = a; i < a + n; i++) { int t = A->I[i], b = (C[3 * t + d] - cl[d]) / w * (CX * .9999f); m[b]++; for (int e = 0; e < 3; e++) { l[b][e] = MN(l[b][e], B[6 * t + e]); h[b][e] = MX(h[b][e], B[6 * t + 3 + e]); } }
      f ar[CX], L[3] = {1e30, 1e30, 1e30}, H[3] = {-1e30, -1e30, -1e30}; int c = 0;
      for (int i = CX - 1; i > 0; i--) { c += m[i]; for (int e = 0; e < 3; e++) { L[e] = MN(L[e], l[i][e]); H[e] = MX(H[e], h[i][e]); } ar[i] = area(L, H) * c; }
      for (int e = 0; e < 3; e++) { L[e] = 1e30; H[e] = -1e30; } c = 0;
      for (int i = 0; i < CX - 1; i++) { c += m[i]; for (int e = 0; e < 3; e++) { L[e] = MN(L[e], l[i][e]); H[e] = MX(H[e], h[i][e]); } f v = area(L, H) * c + ar[i + 1]; if (c && c < n && v < mv) { mv = v; me = d; mc = i; } }
    }
    int i = a, j = a + n - 1;
    if (me >= 0) { f w = ch[me] - cl[me]; while (i <= j) { int t = A->I[i], b = (C[3 * t + me] - cl[me]) / w * (CX * .9999f); if (b <= mc) i++; else { A->I[i] = A->I[j]; A->I[j--] = t; } } }
    if (me < 0 || i == a || i == a + n) { if (n <= 16) continue; i = a + n / 2; } /* (all in one place: halves) */
    q->a = A->nn; q->n = 0; A->nn += 2; P[sp].k = q->a; P[sp].a = a; P[sp++].n = i - a; P[sp].k = q->a + 1; P[sp].a = i; P[sp++].n = a + n - i;
  }
  for (long t = 0; t < nt; t++) { const long *g = F + 3 * A->I[t]; f *o = A->T + 9 * t; for (int k = 0; k < 3; k++) { double v = V[3 * g[0] + k]; o[k] = v - A->c[k]; o[3 + k] = V[3 * g[1] + k] - v; o[6 + k] = V[3 * g[2] + k] - v; } }
  free(B); free(C); return A;
}

/* the first triangle met (qualquer: any at all) between 0 and tm; its place in the tree's order, or -1 */
static long raio(const arv *A, const f *O, const f *D, f tm, int qualquer, f *rt, f *ru, f *rv) {
  f iv[3]; for (int k = 0; k < 3; k++) iv[k] = 1 / (fabsf(D[k]) > 1e-12f ? D[k] : copysignf(1e-12f, D[k]));
  int st[128], sp = 0, k = 0; long bom = -1; const no *N = A->N;
  for (;;) {
    const no *q = N + k;
    if (q->n) {
      for (int i = q->a; i < q->a + q->n; i++) {
        const f *o = A->T + 9 * i, *a = o + 3, *b = o + 6; f px = D[1] * b[2] - D[2] * b[1], py = D[2] * b[0] - D[0] * b[2], pz = D[0] * b[1] - D[1] * b[0], det = a[0] * px + a[1] * py + a[2] * pz; if (fabsf(det) < 1e-22f) continue;
        f id = 1 / det, tx = O[0] - o[0], ty = O[1] - o[1], tz = O[2] - o[2], u = (tx * px + ty * py + tz * pz) * id; if (u < -1e-5f || u > 1.00001f) continue;
        f qx = ty * a[2] - tz * a[1], qy = tz * a[0] - tx * a[2], qz = tx * a[1] - ty * a[0], v = (D[0] * qx + D[1] * qy + D[2] * qz) * id; if (v < -1e-5f || u + v > 1.00001f) continue;
        f t = (b[0] * qx + b[1] * qy + b[2] * qz) * id; if (t <= 0 || t >= tm) continue;
        tm = t; bom = i; if (rt) { *rt = t; *ru = u; *rv = v; } if (qualquer) return i;
      }
    } else {
      f d[2]; for (int c = 0; c < 2; c++) { const no *w = N + q->a + c; f a = 0, b = tm; for (int e = 0; e < 3; e++) { f x = (w->lo[e] - O[e]) * iv[e], y = (w->hi[e] - O[e]) * iv[e]; a = MX(a, MN(x, y)); b = MN(b, MX(x, y) * 1.0000004f); } d[c] = a <= b ? a : 1e30f; }
      int c = d[1] < d[0]; if (d[c] < 1e29f) { if (d[!c] < 1e29f) st[sp++] = q->a + !c; k = q->a + c; continue; }
    }
    if (!sp) return bom; k = st[--sp];
  }
}

/* the work shared out by rows */
typedef struct { void (*fn)(void *, long); void *q; long n; long i; } roda;
static void *gira(void *p) { roda *r = p; for (;;) { long i = __sync_fetch_and_add(&r->i, 1); if (i >= r->n) return 0; r->fn(r->q, i); } }
static void reparte(void (*fn)(void *, long), void *q, long n, int fios) { roda r = {fn, q, n, 0}; pthread_t t[64]; fios = MN(fios, 64); for (int k = 1; k < fios; k++) pthread_create(&t[k], 0, gira, &r); gira(&r); for (int k = 1; k < fios; k++) pthread_join(t[k], 0); }

/* the light triangles in the picture: each sample's triangle and where in it (row 0 the top) */
void risca(const double *UV, const long *F, long nt, long G, int *T, f *B1, f *B2) {
  for (long t = 0; t < nt; t++) {
    double x[3], y[3]; for (int k = 0; k < 3; k++) { x[k] = UV[2 * F[3 * t + k]] * G; y[k] = (1 - UV[2 * F[3 * t + k] + 1]) * G; }
    double ax = x[1] - x[0], ay = y[1] - y[0], bx = x[2] - x[0], by = y[2] - y[0], q = ax * by - ay * bx; if (!(fabs(q) > 1e-12)) continue;
    long i0 = MX(0, (long)MN(x[0], MN(x[1], x[2]))), i1 = MN(G - 1, (long)MX(x[0], MX(x[1], x[2]))), j0 = MX(0, (long)MN(y[0], MN(y[1], y[2]))), j1 = MN(G - 1, (long)MX(y[0], MX(y[1], y[2])));
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { double dx = i + .5 - x[0], dy = j + .5 - y[0], a = (dx * by - dy * bx) / q, b = (ax * dy - ay * dx) / q; if (a < -1e-6 || b < -1e-6 || a + b > 1.000001) continue; long k = j * G + i; T[k] = t; B1[k] = a; B2[k] = b; }
  }
}

typedef struct { const arv *A; const f *HN, *HM; const long *HF; int nm; const double *V, *N, *UV; const long *F; long t0, t1; const int *T; const f *B1, *B2; long lado, sup; f g, al; f *oN, *oP, *oNO, *oNg, *oM; int *oK; } forma;
static void linha(void *p, long j) {
  forma *c = p; long G = c->lado * c->sup; const double *ce = c->A->c;
  for (long i = 0; i < c->lado; i++) {
    long k = j * c->lado + i; double sn[3] = {0}, sp[3] = {0}, no_[3] = {0}; int m = 0;
    for (long b = 0; b < c->sup; b++) for (long a = 0; a < c->sup; a++) {
      long s = (j * c->sup + b) * G + i * c->sup + a; long t = c->T[s]; if (t < c->t0 || t >= c->t1) continue;
      const long *q = c->F + 3 * t; double b1 = c->B1[s], b2 = c->B2[s], b0 = 1 - b1 - b2, P[3], n[3], e1[3], e2[3], l;
      for (int d = 0; d < 3; d++) { const double x = c->V[3 * q[0] + d]; P[d] = b0 * x + b1 * c->V[3 * q[1] + d] + b2 * c->V[3 * q[2] + d] - ce[d]; n[d] = b0 * c->N[3 * q[0] + d] + b1 * c->N[3 * q[1] + d] + b2 * c->N[3 * q[2] + d]; e1[d] = c->V[3 * q[1] + d] - x; e2[d] = c->V[3 * q[2] + d] - x; }
      l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); if (!(l > 1e-12)) continue; for (int d = 0; d < 3; d++) n[d] /= l;
      f O[3], D[3], rt, ru, rv; for (int d = 0; d < 3; d++) { O[d] = P[d] + n[d] * c->g; D[d] = -n[d]; }
      long h = raio(c->A, O, D, c->al, 0, &rt, &ru, &rv); if (h < 0) continue;
      const long *w = c->HF + 3 * c->A->I[h]; const f *tr = c->A->T + 9 * h; double w0 = 1 - ru - rv, hn[3], gn[3] = {tr[4] * tr[8] - tr[5] * tr[7], tr[5] * tr[6] - tr[3] * tr[8], tr[3] * tr[7] - tr[4] * tr[6]};
      for (int d = 0; d < 3; d++) hn[d] = w0 * c->HN[3 * w[0] + d] + ru * c->HN[3 * w[1] + d] + rv * c->HN[3 * w[2] + d];
      l = sqrt(hn[0] * hn[0] + hn[1] * hn[1] + hn[2] * hn[2]); double lg = sqrt(gn[0] * gn[0] + gn[1] * gn[1] + gn[2] * gn[2]); if (!(lg > 0)) continue; if (!(l > 1e-9)) { for (int d = 0; d < 3; d++) hn[d] = gn[d]; l = lg; }
      double sg = gn[0] * D[0] + gn[1] * D[1] + gn[2] * D[2] > 0 ? -1 : 1; for (int d = 0; d < 3; d++) { hn[d] *= sg / l; gn[d] *= sg / lg; }
      /* the game's own frame: the uv's slopes over the triangle, against the smooth normal */
      double u1 = c->UV[2 * q[1]] - c->UV[2 * q[0]], v1 = c->UV[2 * q[1] + 1] - c->UV[2 * q[0] + 1], u2 = c->UV[2 * q[2]] - c->UV[2 * q[0]], v2 = c->UV[2 * q[2] + 1] - c->UV[2 * q[0] + 1];
      double p2[3] = {e2[1] * n[2] - e2[2] * n[1], e2[2] * n[0] - e2[0] * n[2], e2[0] * n[1] - e2[1] * n[0]}, p1[3] = {n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0]}, Tg[3], Bt[3], tt = 0, bb = 0;
      for (int d = 0; d < 3; d++) { Tg[d] = p2[d] * u1 + p1[d] * u2; Bt[d] = p2[d] * v1 + p1[d] * v2; tt += Tg[d] * Tg[d]; bb += Bt[d] * Bt[d]; }
      double r = sqrt(MX(tt, bb)); if (!(r > 1e-30)) continue; for (int d = 0; d < 3; d++) { Tg[d] /= r; Bt[d] /= r; }
      /* (Tg and Bt lie across n: n's part is the dot, the rest a 2 x 2 to undo) */
      double x = 0, y = 0, z = 0, aa = 0, ab = 0, ac = 0; for (int d = 0; d < 3; d++) { x += hn[d] * Tg[d]; y += hn[d] * Bt[d]; z += hn[d] * n[d]; aa += Tg[d] * Tg[d]; ab += Tg[d] * Bt[d]; ac += Bt[d] * Bt[d]; }
      double de = aa * ac - ab * ab; if (!(de > 1e-9)) continue; double nx = (x * ac - y * ab) / de, ny = (y * aa - x * ab) / de, nz = MX(z, .03), nl = sqrt(nx * nx + ny * ny + nz * nz);
      sn[0] += nx / nl; sn[1] += ny / nl; sn[2] += nz / nl; for (int d = 0; d < 3; d++) { double pp = O[d] + D[d] * (double)rt; sp[d] += pp; no_[d] += hn[d]; if (!m) { c->oNg[3 * k + d] = gn[d]; c->oP[3 * k + d] = pp; } }
      for (int e = 0; e < c->nm; e++) c->oM[(long)e * c->lado * c->lado + k] += w0 * c->HM[c->nm * w[0] + e] + ru * c->HM[c->nm * w[1] + e] + rv * c->HM[c->nm * w[2] + e];
      m++;
    }
    if (!m) continue; c->oK[k] = m; for (int e = 0; e < c->nm; e++) c->oM[(long)e * c->lado * c->lado + k] /= m;
    double l = sqrt(sn[0] * sn[0] + sn[1] * sn[1] + sn[2] * sn[2]), o = sqrt(no_[0] * no_[0] + no_[1] * no_[1] + no_[2] * no_[2]); for (int d = 0; d < 3; d++) { c->oN[3 * k + d] = l > 1e-9 ? sn[d] / l : d == 2; c->oNO[3 * k + d] = o > 1e-9 ? no_[d] / o : c->oNg[3 * k + d]; }
  }
}
/* the high piece A onto the light triangles t0..t1: oN the tangent normal, oP the place (about A's middle), oNO its normal, oNg its true face, oM the masks, oK how many samples met it */
void assa(const arv *A, const f *HN, const long *HF, const f *HM, int nm, const double *V, const double *N, const double *UV, const long *F, long t0, long t1, const int *T, const f *B1, const f *B2, long lado, long sup, double g, double al, f *oN, f *oP, f *oNO, f *oNg, f *oM, int *oK, int fios) {
  forma c = {A, HN, HM, HF, nm, V, N, UV, F, t0, t1, T, B1, B2, lado, sup, g, al, oN, oP, oNO, oNg, oM, oK}; reparte(linha, &c, lado, fios);
}

typedef struct { const arv *A[2]; double M[2][12]; const f *P, *N, *G; const int *K; int raios; f al, ep; unsigned se; f *o; long n; } ceu;
static unsigned hs(unsigned x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; return x ^ x >> 16; }
#define LOTE 2048
static void lote(void *p, long b) {
  ceu *c = p;
  for (long k = b * LOTE; k < MN(c->n, (b + 1) * LOTE); k++) {
    if (!c->K[k]) continue; const f *P = c->P + 3 * k, *N = c->N + 3 * k, *g = c->G + 3 * k; f s = copysignf(1, N[2]), a = -1 / (s + N[2]), q = N[0] * N[1] * a, X[3] = {1 + s * N[0] * N[0] * a, s * q, -s * N[0]}, Y[3] = {q, s + N[1] * N[1] * a, -N[1]};
    unsigned h = hs(k * 2654435761u + c->se); f r1 = (h & 0xffff) / 65536.f, r2 = (h >> 16) / 65536.f; int livre = 0, conta = 0;
    for (int i = 0; i < c->raios; i++) {
      double u = r1 + i * .7548776662466927, v = r2 + i * .5698402909980532; u -= floor(u); v -= floor(v); f r = sqrtf(u), z = sqrtf(1 - u), x = r * cosf(6.2831853f * v), y = r * sinf(6.2831853f * v), D[3];
      for (int d = 0; d < 3; d++) D[d] = X[d] * x + Y[d] * y + N[d] * z;
      f dg = D[0] * g[0] + D[1] * g[1] + D[2] * g[2]; if (dg <= .01f) { if (dg < -.05f) continue; } conta++;  /* (under the true face: it is no sky of this point) */
      int bate = 0; for (int e = 0; e < 2 && !bate; e++) if (c->A[e] && c->A[e]->nt) { const double *M = c->M[e]; f Q[3], W[3]; for (int d = 0; d < 3; d++) { Q[d] = M[4 * d] * (P[0] + g[0] * c->ep) + M[4 * d + 1] * (P[1] + g[1] * c->ep) + M[4 * d + 2] * (P[2] + g[2] * c->ep) + M[4 * d + 3]; W[d] = M[4 * d] * D[0] + M[4 * d + 1] * D[1] + M[4 * d + 2] * D[2]; } bate = raio(c->A[e], Q, W, c->al, 1, 0, 0, 0) >= 0; }
      livre += !bate;
    }
    c->o[k] = conta ? (f)livre / conta : 1;
  }
}
/* how much of the sky each point sees within al: against A (its own high) and B (the rest), each with the matrix that takes P into it */
void sombra(const arv *A, const double *MA, const arv *B, const double *MB, const f *P, const f *N, const f *G, const int *K, long n, int raios, double al, double ep, unsigned se, f *o, int fios) {
  ceu c = {{A, B}, {{0}}, P, N, G, K, raios, al, ep, se, o, n}; if (MA) memcpy(c.M[0], MA, sizeof(c.M[0])); if (MB) memcpy(c.M[1], MB, sizeof(c.M[1])); reparte(lote, &c, (n + LOTE - 1) / LOTE, fios);
}
void meio(const arv *A, double *c) { for (int k = 0; k < 3; k++) c[k] = A->c[k]; }
