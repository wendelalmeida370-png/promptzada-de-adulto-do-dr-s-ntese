/* trama.c: weaves a net again so that its threads are even — a clay is lit at its points, so a ragged net makes a ragged shadow. The net that comes
   in is finer than wanted everywhere: the short threads are drawn together (each place has its own wanted length), the crossed ones turned, and
   between two rounds the python lays the points back on the true skin. */
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef float F;
typedef struct { int n, c, *f; } Roda;
static F *V, *L; static int *T; static Roda *R; static long NV, NT;
static void poe(int v, int f) { Roda *r = R + v; if (r->n == r->c) { r->c = r->c ? r->c * 2 : 8; r->f = realloc(r->f, r->c * sizeof(int)); } r->f[r->n++] = f; }
static void tira(int v, int f) { Roda *r = R + v; for (int i = 0; i < r->n; i++) if (r->f[i] == f) { r->f[i] = r->f[--r->n]; return; } }
static F dist(const F *a, const F *b) { F x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2]; return sqrtf(x * x + y * y + z * z); }
static void normal(const F *a, const F *b, const F *c, F *n) { F u[3], v[3]; for (int k = 0; k < 3; k++) { u[k] = b[k] - a[k]; v[k] = c[k] - a[k]; } n[0] = u[1] * v[2] - u[2] * v[1]; n[1] = u[2] * v[0] - u[0] * v[2]; n[2] = u[0] * v[1] - u[1] * v[0]; }
static F ponto(const F *a, const F *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
void trama_poe(const F *v, const F *l, long nv, const int *t, long nt) {
  V = malloc(nv * 12); memcpy(V, v, nv * 12); L = malloc(nv * 4); memcpy(L, l, nv * 4); T = malloc(nt * 12); memcpy(T, t, nt * 12); R = calloc(nv, sizeof(Roda)); NV = nv; NT = nt;
  for (long f = 0; f < nt; f++) for (int k = 0; k < 3; k++) poe(T[3 * f + k], f);
}
static int viz(int v, int *q) { int n = 0; Roda *r = R + v; for (int i = 0; i < r->n; i++) for (int k = 0; k < 3; k++) { int w = T[3 * r->f[i] + k]; if (w == v) continue; int j = 0; for (; j < n; j++) if (q[j] == w) break; if (j == n && n < 64) q[n++] = w; } return n; }
/* b into a, at the middle. No if the net would fold, tear or leave a thread too long */
static int junta(int a, int b) {
  int qa[64], qb[64], na = viz(a, qa), nb = viz(b, qb), com = 0; if (na >= 60 || nb >= 60) return 0;
  for (int i = 0; i < na; i++) for (int j = 0; j < nb; j++) com += qa[i] == qb[j]; if (com != 2 || na + nb - 4 > 10) return 0;
  F m[3]; for (int k = 0; k < 3; k++) m[k] = .5f * (V[3 * a + k] + V[3 * b + k]);
  for (int i = 0; i < na; i++) if (qa[i] != b && dist(m, V + 3 * qa[i]) > 1.42f * .5f * (L[a] + L[qa[i]])) return 0; for (int i = 0; i < nb; i++) if (qb[i] != a && dist(m, V + 3 * qb[i]) > 1.42f * .5f * (L[b] + L[qb[i]])) return 0;
  for (int s = 0; s < 2; s++) { int v = s ? b : a, o = s ? a : b; Roda *r = R + v; for (int i = 0; i < r->n; i++) { int *t = T + 3 * r->f[i]; if (t[0] == o || t[1] == o || t[2] == o) continue; const F *p[3], *q[3]; for (int k = 0; k < 3; k++) { p[k] = V + 3 * t[k]; q[k] = t[k] == v ? m : p[k]; } F n0[3], n1[3]; normal(p[0], p[1], p[2], n0); normal(q[0], q[1], q[2], n1); F c = ponto(n0, n1), l0 = ponto(n0, n0), l1 = ponto(n1, n1); if (c < .82f * sqrtf(l0 * l1)) return 0; } }
  for (int k = 0; k < 3; k++) V[3 * a + k] = m[k]; L[a] = L[a] < L[b] ? L[a] : L[b];
  Roda *r = R + b; int fs[64], n = r->n; if (n > 64) return 0; memcpy(fs, r->f, n * sizeof(int));
  for (int i = 0; i < n; i++) { int *t = T + 3 * fs[i]; int tem = t[0] == a || t[1] == a || t[2] == a; if (tem) { for (int k = 0; k < 3; k++) tira(t[k], fs[i]); t[0] = t[1] = t[2] = -1; } else { for (int k = 0; k < 3; k++) if (t[k] == b) t[k] = a; poe(a, fs[i]); tira(b, fs[i]); } }
  return 1;
}
static unsigned long S = 88172645463325252UL; static unsigned long sorte(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return S; }
long trama_junta(F k) {
  long n = 0; int *o = malloc(NT * sizeof(int)); for (long i = 0; i < NT; i++) o[i] = i; for (long i = NT - 1; i > 0; i--) { long j = sorte() % (i + 1); int x = o[i]; o[i] = o[j]; o[j] = x; }
  for (long i = 0; i < NT; i++) { int *t = T + 3 * o[i]; if (t[0] < 0) continue; int best = -1; F bl = 1; for (int e = 0; e < 3; e++) { int a = t[e], b = t[(e + 1) % 3]; F l = dist(V + 3 * a, V + 3 * b) / (k * .5f * (L[a] + L[b])); if (l < bl) { bl = l; best = e; } } if (best >= 0) n += junta(t[best], t[(best + 1) % 3]); }
  free(o); return n;
}
long trama_vira(void) {
  long n = 0;
  for (long f = 0; f < NT; f++) for (int e = 0; e < 3; e++) { int *t = T + 3 * f; if (t[0] < 0) break; int a = t[e], b = t[(e + 1) % 3], c = t[(e + 2) % 3], g = -1, d = -1; if (a > b) continue; Roda *r = R + a;
    for (int i = 0; i < r->n; i++) { int h = r->f[i], *u = T + 3 * h; if (h == f) continue; for (int k = 0; k < 3; k++) if (u[k] == b && u[(k + 1) % 3] == a) { g = h; d = u[(k + 2) % 3]; } } if (g < 0 || d == c) continue;
    int q[64], m = viz(c, q), ja = 0; for (int i = 0; i < m; i++) ja |= q[i] == d; if (ja) continue;
#define D2(v, x) ((R[v].n + (x) - 6) * (R[v].n + (x) - 6))
    int antes = D2(a, 0) + D2(b, 0) + D2(c, 0) + D2(d, 0), depois = D2(a, -1) + D2(b, -1) + D2(c, 1) + D2(d, 1); F lab = dist(V + 3 * a, V + 3 * b), lcd = dist(V + 3 * c, V + 3 * d);
    if (!(depois < antes && lcd < 1.25f * lab) && !(depois <= antes + 2 && lcd < .72f * lab)) continue; F n0[3], n1[3], m0[3], m1[3]; normal(V + 3 * a, V + 3 * b, V + 3 * c, n0); normal(V + 3 * b, V + 3 * a, V + 3 * d, n1); normal(V + 3 * a, V + 3 * d, V + 3 * c, m0); normal(V + 3 * d, V + 3 * b, V + 3 * c, m1);
    F l0 = sqrtf(ponto(n0, n0)), l1 = sqrtf(ponto(n1, n1)), k0 = sqrtf(ponto(m0, m0)), k1 = sqrtf(ponto(m1, m1)); if (ponto(n0, n1) < .93f * l0 * l1 || ponto(m0, m1) < .93f * k0 * k1 || ponto(m0, n0) < .8f * k0 * l0 || ponto(m1, n1) < .8f * k1 * l1) continue;
    int *u = T + 3 * g; t[0] = a; t[1] = d; t[2] = c; u[0] = d; u[1] = b; u[2] = c; tira(a, g); tira(b, f); poe(c, g); poe(d, f); n++; break; }
  return n;
}
/* toward the middle of the neighbours, along the skin only (nn: its way out) */
void trama_alisa(const F *nn, F k) {
  F *Q = malloc(NV * 12); memcpy(Q, V, NV * 12);
#pragma omp parallel for schedule(dynamic, 1024) num_threads(2)
  for (long v = 0; v < NV; v++) { int q[64], n = R[v].n ? viz(v, q) : 0; if (n < 3) continue; F c[3] = {0, 0, 0}, w = 0; for (int i = 0; i < n; i++) { F l = dist(V + 3 * v, V + 3 * q[i]) / (L[v] + L[q[i]]); w += l; for (int u = 0; u < 3; u++) c[u] += l * V[3 * q[i] + u]; } for (int u = 0; u < 3; u++) c[u] = c[u] / w - V[3 * v + u]; F h = ponto(c, nn + 3 * v); for (int u = 0; u < 3; u++) Q[3 * v + u] += k * (c[u] - h * nn[3 * v + u]); }
  memcpy(V, Q, NV * 12); free(Q);
}
void trama_troca(F *v, long poe_) { if (poe_) memcpy(V, v, NV * 12); else memcpy(v, V, NV * 12); }
void trama_da(int *t) { memcpy(t, T, NT * 12); for (long i = 0; i < NV; i++) free(R[i].f); free(R); free(V); free(L); free(T); }
void trama_ve(int *t) { memcpy(t, T, NT * 12); }
