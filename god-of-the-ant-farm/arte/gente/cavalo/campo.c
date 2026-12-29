/* campo.c: the skin of a beast as one solid — a field of signed distances made of its masses (cavalo.py writes them), and the net that is
   drawn over it. Plain C, no library. A mass is one of: a loft (stations along an axis, each with a closed section given by its radius at
   every angle), an ellipsoid, a cord (a chain of round cones), a relief (a soft ridge or furrow along a line). They are taken in order: a
   mass joins what is there (k: how wide the joint is filled), or is cut from it, or raises it; a bracket [ ] makes a body of its own first. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
typedef float f;
enum { LOFT, OVO, CORDA, RELEVO, ABRE, FECHA };
/* I (6 a mass): kind, sign (1 joins, -1 cuts), where its numbers begin in D, stations, angles, group · K: the joint · B: its box, the joint already in it */
typedef struct { const int *I; const f *K, *B, *D; long n; } Campo;

static inline f junta(f a, f b, f k) { f h = k - fabsf(a - b); if (h <= 0) return a < b ? a : b; h /= k; return (a < b ? a : b) - h*h*h*k*(1.f/6.f); }
static inline f cr(f a, f b, f c, f d, f t) { return b + .5f*t*(c - a + t*(2*a - 5*b + 4*c - d + t*(3*(b - c) + d - a))); }

/* how far outside a loft's section a point stands, in that section's own plane: the section t of the way from station j to the next */
static inline f corte(const f *D, int m, int q, int j, f t, const f *p) { const f *R = D + 12*m, *A = D + 12*j, *C = A + 12, *Z = j ? A-12 : A, *W = j+2 < m ? C+12 : C; f c[3], u[3], v[3];
  for (int k = 0; k < 3; k++) { c[k] = cr(Z[k], A[k], C[k], W[k], t); u[k] = cr(Z[6+k], A[6+k], C[6+k], W[6+k], t); v[k] = cr(Z[9+k], A[9+k], C[9+k], W[9+k], t); }  /* (a line broken at each station would be seen on the skin as steps, a hair high, one behind another) */
  f d[3] = { p[0]-c[0], p[1]-c[1], p[2]-c[2] }, x = d[0]*u[0]+d[1]*u[1]+d[2]*u[2], y = d[0]*v[0]+d[1]*v[1]+d[2]*v[2], r = sqrtf(x*x + y*y);
  f g = atan2f(x, y)/6.2831853f; if (g < 0) g += 1; g *= q; int e = (int)g; f w = g - e; if (e >= q) { e = 0; w = 0; } int e0 = (e+q-1)%q, e1 = (e+1)%q, e2 = (e+2)%q;
  f L[4]; for (int k = 0; k < 4; k++) { int o = j-1+k; if (o < 0) o = 0; if (o > m-1) o = m-1; const f *T = R + (long)q*o; L[k] = cr(T[e0], T[e], T[e1], T[e2], w); }
  f rr = cr(L[0], L[1], L[2], L[3], t), rt = 0; for (int k = 0; k < 2; k++) { const f *T = R + (long)q*(j+k); rt += (k ? t : 1-t)*((1-w)*(T[e1]-T[e0]) + w*(T[e2]-T[e]))*.5f; } rt *= q/6.2831853f/fmaxf(rr, .002f); rt = fmaxf(-3.f, fminf(3.f, rt));
  return (r - rr)/sqrtf(1 + rt*rt); }  /* (only the slope round the section is counted: the one along the axis is gentle, and would step from station to station) */

/* (the same at a station itself: one row of the table) */
static inline f corte0(const f *D, int m, int q, int i, const f *p) { const f *A = D + 12*i, *T = D + 12*m + (long)q*i; f d[3] = { p[0]-A[0], p[1]-A[1], p[2]-A[2] }, x = d[0]*A[6]+d[1]*A[7]+d[2]*A[8], y = d[0]*A[9]+d[1]*A[10]+d[2]*A[11], r = sqrtf(x*x + y*y), g = atan2f(x, y)/6.2831853f; if (g < 0) g += 1; g *= q; int e = (int)g; f w = g - e; if (e >= q) { e = 0; w = 0; } int e0 = (e+q-1)%q, e1 = (e+1)%q, e2 = (e+2)%q;
  f rr = cr(T[e0], T[e], T[e1], T[e2], w), rt = ((1-w)*(T[e1]-T[e0]) + w*(T[e2]-T[e]))*.5f*q/6.2831853f/fmaxf(rr, .002f); rt = fmaxf(-3.f, fminf(3.f, rt)); return (r - rr)/sqrtf(1 + rt*rt); }

/* a loft: 12 numbers a station (centre, the plane's normal, the two axes of the section), then the table of radii; k: its joint */
static f loft(const f *D, int m, int q, const f *p, f k) { f best = 1e9f, prev = 0, a0 = 0;
  for (int i = 0; i < m; i++) { const f *s = D + 12*i; f a = (p[0]-s[0])*s[3] + (p[1]-s[1])*s[4] + (p[2]-s[2])*s[5], z;
    if (!i) a0 = a; int j;
    if (i == 0 && a < 0) { z = corte(D, m, q, 0, 0, p); z = z > 0 ? sqrtf(z*z + a*a) : -a; }
    else if (i == m-1 && a >= 0) { z = corte(D, m, q, m-2, 1, p); z = z > 0 ? sqrtf(z*z + a*a) : a; }
    else if (i > 0 && prev >= 0 && a < 0) { j = i-1; z = corte(D, m, q, j, prev/(prev - a), p);
      if (j < 5) z = fmaxf(z, -a0); if (j > m-7) { const f *e = D + 12*(m-1); z = fmaxf(z, (p[0]-e[0])*e[3] + (p[1]-e[1])*e[4] + (p[2]-e[2])*e[5]); } }  /* (toward its ends the mass is no deeper than the end is near) */
    else { prev = a; continue; }
    prev = a; if (z < best) best = z; }
  /* where the axis bends (its ends dive into the flesh) the planes cross one another beside it, and there one section takes a far point from another at a leap: the distance to the end's sections themselves carries over from one to the other, or a wide joint would show the leap as a dent on the skin */
  if (k >= .02f && best > .004f) for (int i = 0; i < m; i++) { if (i == 7 && m > 14) i = m-7; const f *s = D + 12*i; f a = fabsf((p[0]-s[0])*s[3] + (p[1]-s[1])*s[4] + (p[2]-s[2])*s[5]); if (a >= best) continue; f z = corte0(D, m, q, i, p); z = z > 0 ? sqrtf(z*z + a*a) : a; if (z < best) best = z; }
  return best; }

static f ovo(const f *D, const f *p) { f d[3] = { p[0]-D[0], p[1]-D[1], p[2]-D[2] }, a = 0, b = 0; for (int k = 0; k < 3; k++) { const f *e = D + 3 + 4*k; f q = (d[0]*e[0]+d[1]*e[1]+d[2]*e[2])/e[3]; a += q*q; q /= e[3]; b += q*q; } a = sqrtf(a); b = sqrtf(b); return b < 1e-9f ? -D[6] : a*(a-1)/b; }

/* the nearest point of a line: its distance, and the numbers carried there */
static f linha(const f *D, int m, const f *p, f *c1, f *c2) { f best = 1e9f; for (int i = 0; i+1 < m; i++) { const f *a = D + 5*i, *b = a + 5; f u[3] = { b[0]-a[0], b[1]-a[1], b[2]-a[2] }, w[3] = { p[0]-a[0], p[1]-a[1], p[2]-a[2] }; f l = u[0]*u[0]+u[1]*u[1]+u[2]*u[2], t = l > 0 ? (w[0]*u[0]+w[1]*u[1]+w[2]*u[2])/l : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
    f x = w[0]-t*u[0], y = w[1]-t*u[1], z = w[2]-t*u[2], d = x*x+y*y+z*z; if (d < best) { best = d; *c1 = a[3] + t*(b[3]-a[3]); *c2 = a[4] + t*(b[4]-a[4]); } } return sqrtf(best); }
static f corda(const f *D, int m, const f *p) { f best = 1e9f; for (int i = 0; i+1 < m; i++) { const f *a = D + 5*i, *b = a + 5; f u[3] = { b[0]-a[0], b[1]-a[1], b[2]-a[2] }, w[3] = { p[0]-a[0], p[1]-a[1], p[2]-a[2] }; f l = u[0]*u[0]+u[1]*u[1]+u[2]*u[2], t = l > 0 ? (w[0]*u[0]+w[1]*u[1]+w[2]*u[2])/l : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
    f x = w[0]-t*u[0], y = w[1]-t*u[1], z = w[2]-t*u[2], d = sqrtf(x*x+y*y+z*z) - (a[3] + t*(b[3]-a[3])); if (d < best) best = d; } return best; }

static f mede(const Campo *C, const int *L, int nl, const f *p) { f pilha[8]; int s = 0; f d = 1e6f;
  for (int i = 0; i < nl; i++) { int g = L[i]; const int *I = C->I + 6*g; const f *D = C->D + I[2]; f k = C->K[g];
    if (I[0] == ABRE) { pilha[s++] = d; d = 1e6f; continue; }
    if (I[0] == FECHA) { f a = pilha[--s]; d = I[1] > 0 ? junta(a, d, k) : -junta(-a, d, k); continue; }
    if (I[0] == RELEVO) { f h = 0, w = 1; f r = linha(D, I[3], p, &h, &w); r /= w; if (r < 3) d -= h*(expf(-r*r) - 1.234e-4f); continue; }
    f e = I[0] == LOFT ? loft(D, I[3], I[4], p, k) : I[0] == OVO ? ovo(D, p) : corda(D, I[3], p);
    const f *B = C->B + 6*g; f x = fmaxf(B[0]+k-p[0], p[0]-B[3]+k), y = fmaxf(B[1]+k-p[1], p[1]-B[4]+k), z = fmaxf(B[2]+k-p[2], p[2]-B[5]+k), c = fmaxf(x, fmaxf(y, z)); if (e < c) e = c;  /* (never nearer than its box: outside it a mass has no say) */
    d = I[1] > 0 ? junta(d, e, k) : -junta(-d, e, k); }
  return d; }

/* the masses that can touch a box: a bracket stays when anything in it does */
static int perto(const Campo *C, const f *a, const f *b, int *L) { int n = 0; for (int g = 0; g < C->n; g++) { const f *B = C->B + 6*g; int t = C->I[6*g]; if (B[0] > b[0] || B[1] > b[1] || B[2] > b[2] || B[3] < a[0] || B[4] < a[1] || B[5] < a[2]) continue; L[n++] = g; } return n; }

/* of a list, those that can touch a smaller box */
static int destes(const Campo *C, const int *L, int nl, const f *a, const f *b, int *M) { int n = 0; for (int i = 0; i < nl; i++) { int g = L[i]; const f *B = C->B + 6*g; if (B[0] > b[0] || B[1] > b[1] || B[2] > b[2] || B[3] < a[0] || B[4] < a[1] || B[5] < a[2]) continue; M[n++] = g; } return n; }

void mede_pontos(const int*I, const f*K, const f*B, const f*D, long n, const f *P, long np, f *O) { Campo C = { I, K, B, D, n };
  #pragma omp parallel num_threads(2)
  { int *L = malloc(sizeof(int)*(n+1));
    #pragma omp for schedule(dynamic, 256)
    for (long i = 0; i < np; i++) { int nl = perto(&C, P+3*i, P+3*i, L); O[i] = mede(&C, L, nl, P+3*i); }
    free(L); } }

/* the net: one point in every cell the skin crosses, one quad on every edge it crosses. Layers of eight, so that no more than nine are ever held. Returns the points; two calls (V null counts). */
long rede(const int*I, const f*K, const f*B, const f*D, long n, const f *lo, const f *hi, f h, f *V, long maxv, int *F, long maxf, long *nf) { Campo C = { I, K, B, D, n };
  long nx = (long)((hi[0]-lo[0])/h)+2, ny = (long)((hi[1]-lo[1])/h)+2, nz = (long)((hi[2]-lo[2])/h)+2; long X = (nx+7)/8*8+1, Y = (ny+7)/8*8+1, Z = (nz+7)/8; long S = X*Y;
  f *G = malloc(sizeof(f)*S*9); int *A = malloc(sizeof(int)*S), *Q = malloc(sizeof(int)*S); for (long i = 0; i < S; i++) A[i] = -1; long nv = 0, q = 0; f fora = 1e3f;
  for (long i = 0; i < S; i++) G[8*S+i] = fora;
  for (long zb = 0; zb < Z; zb++) { memcpy(G, G + 8*S, sizeof(f)*S);
    #pragma omp parallel num_threads(2)
    { int *L = malloc(sizeof(int)*(n+1)), *L4 = malloc(sizeof(int)*(n+1));
      #pragma omp for schedule(dynamic, 4) collapse(2)
      for (long yb = 0; yb < (Y-1)/8; yb++) for (long xb = 0; xb < (X-1)/8; xb++) {
        f a[3] = { lo[0]+xb*8*h, lo[1]+yb*8*h, lo[2]+zb*8*h }, b[3] = { a[0]+8*h, a[1]+8*h, a[2]+8*h }, m[3] = { a[0]+4*h, a[1]+4*h, a[2]+4*h }; int nl = perto(&C, a, b, L); f val = fora; int cheio = 0;
        if (nl) { f c = mede(&C, L, nl, m); if (fabsf(c) < 13*h + .008f) cheio = 1; else val = c; }
        long base = (yb*8)*X + xb*8;
        #define CADA(n, I0, J0, K0) for (long k = K0 ? K0+1 : (zb ? 1 : 0); k <= K0+n; k++) for (long j = J0 ? J0+1 : (yb ? 1 : 0); j <= J0+n; j++) for (long i = I0 ? I0+1 : (xb ? 1 : 0); i <= I0+n; i++)
        if (!cheio) { CADA(8, 0, 0, 0) G[base + k*S + j*X + i] = val; continue; }
        /* (the block again in eights, and these in eights: only what is near the skin is measured point by point, and by the masses that reach it) */
        for (int e = 0; e < 8; e++) { long x4 = (e&1)*4, y4 = ((e>>1)&1)*4, z4 = (e>>2)*4; f p4[3] = { a[0]+x4*h, a[1]+y4*h, a[2]+z4*h }, q4[3] = { p4[0]+4*h, p4[1]+4*h, p4[2]+4*h }, m4[3] = { p4[0]+2*h, p4[1]+2*h, p4[2]+2*h }; int n4 = destes(&C, L, nl, p4, q4, L4); f c4 = n4 ? mede(&C, L4, n4, m4) : fora;
          if (fabsf(c4) >= 6.5f*h + .008f) { CADA(4, x4, y4, z4) G[base + k*S + j*X + i] = c4; continue; }
          for (int u = 0; u < 8; u++) { long x2 = x4+(u&1)*2, y2 = y4+((u>>1)&1)*2, z2 = z4+(u>>2)*2; f m2[3] = { a[0]+(x2+1)*h, a[1]+(y2+1)*h, a[2]+(z2+1)*h }, c2 = mede(&C, L4, n4, m2);
            if (fabsf(c2) >= 3.25f*h + .008f) { CADA(2, x2, y2, z2) G[base + k*S + j*X + i] = c2; continue; }
            CADA(2, x2, y2, z2) { f p[3] = { a[0]+i*h, a[1]+j*h, a[2]+k*h }; G[base + k*S + j*X + i] = mede(&C, L4, n4, p); } } } }
      free(L4);
      free(L); }
    /* a corner alone against its neighbours is a jump of the field (a point changes the bit of a mass it is nearest to), not a form: it takes their mean, or the net would tie a knot there */
    for (int vez = 0; vez < 3; vez++) for (long k = zb ? 1 : 0; k <= 8; k++) for (long j = 1; j+1 < Y; j++) for (long i = 1; i+1 < X; i++) { long o = k*S+j*X+i; f x = G[o]; if (fabsf(x) > .8f*h) continue; long N6[6] = { o-1, o+1, o-X, o+X, o-S, o+S }; int m = k == 0 || k == 8 ? 4 : 6, d = 0; f t = 0; for (int e = 0; e < m; e++) { d += (G[N6[e]] < 0) != (x < 0); t += G[N6[e]]; } if (d >= m-1 && fabsf(t) < 6*h) G[o] = t/m; }
    /* a square of the lattice whose corners are in and out by turns: the net would pass through itself there (one edge of four quads, a dark speck in the middle of the shoulder). The corner nearest the skin changes sides */
    for (int vez = 0, mexeu = 1; vez < 6 && mexeu; vez++) { mexeu = 0; const long P[3][2] = {{1,X},{1,S},{X,S}}; for (long k = 0; k <= 8; k++) for (long j = 0; j+1 < Y; j++) for (long i = 0; i+1 < X; i++) for (int e = 0; e < (k < 8 ? 3 : 1); e++) {
      long o = k*S+j*X+i, c[4] = { o, o+P[e][0], o+P[e][0]+P[e][1], o+P[e][1] }; int s = G[o] < 0, m = -1; if (s != (G[c[2]] < 0) || s == (G[c[1]] < 0) || s == (G[c[3]] < 0)) continue;
      for (int t = 0; t < 4; t++) if ((c[t] >= S || !zb) && (m < 0 || fabsf(G[c[t]]) < fabsf(G[c[m]]))) m = t; if (m >= 0) { G[c[m]] = G[c[m]] < 0 ? 1e-6f : -1e-6f; mexeu = 1; } } }
    for (long k = 0; k < 8; k++) { for (long i = 0; i < S; i++) Q[i] = -1;
      for (long j = 0; j+1 < Y; j++) for (long i = 0; i+1 < X; i++) { long o = k*S+j*X+i; f c[8]; int s = 0; for (int e = 0; e < 8; e++) { c[e] = G[o + (e&1) + ((e>>1)&1)*X + (e>>2)*S]; if (c[e] < 0) s |= 1<<e; } if (s == 0 || s == 255) continue;
        f P[3] = {0,0,0}; int m = 0; static const int E[12][2] = {{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};
        for (int e = 0; e < 12; e++) { int u = E[e][0], v = E[e][1]; if (((s>>u)&1) == ((s>>v)&1)) continue; f t = c[u]/(c[u]-c[v]); P[0] += (u&1) + t*((v&1)-(u&1)); P[1] += ((u>>1)&1) + t*(((v>>1)&1)-((u>>1)&1)); P[2] += (u>>2) + t*((v>>2)-(u>>2)); m++; }
        if (nv < maxv && V) { V[3*nv] = lo[0] + (i + P[0]/m)*h; V[3*nv+1] = lo[1] + (j + P[1]/m)*h; V[3*nv+2] = lo[2] + (zb*8+k + P[2]/m)*h; } Q[j*X+i] = (int)nv++; }
      #define FACE(a,b,c,d,s) { if (F && q < maxf) { int *r = F+4*q; if (s) { r[0]=a; r[1]=b; r[2]=c; r[3]=d; } else { r[0]=a; r[1]=d; r[2]=c; r[3]=b; } } q++; }
      for (long j = 1; j+1 < Y; j++) for (long i = 1; i+1 < X; i++) { long o = k*S+j*X+i; int s = G[o] < 0;
        if (s != (G[o+1] < 0)) { if (A[j*X+i] >= 0 && A[(j-1)*X+i] >= 0 && Q[j*X+i] >= 0) FACE(A[(j-1)*X+i], A[j*X+i], Q[j*X+i], Q[(j-1)*X+i], !s) }
        if (s != (G[o+X] < 0)) { if (A[j*X+i] >= 0 && A[j*X+i-1] >= 0 && Q[j*X+i] >= 0) FACE(A[j*X+i-1], Q[j*X+i-1], Q[j*X+i], A[j*X+i], !s) }
        if (s != (G[o+S] < 0)) FACE(Q[(j-1)*X+i-1], Q[(j-1)*X+i], Q[j*X+i], Q[j*X+i-1], !s) }
      int *t = A; A = Q; Q = t; } }
  free(G); free(A); free(Q); *nf = q; return nv; }

/* the points drawn exactly onto the skin, and the skin's own normals (the field's slope) */
void assenta(const int*I, const f*K, const f*B, const f*D, long n, f *V, f *N, long nv, f h, f e, int voltas) { Campo C = { I, K, B, D, n };
  #pragma omp parallel num_threads(2)
  { int *L = malloc(sizeof(int)*(n+1));
    #pragma omp for schedule(dynamic, 128)
    for (long i = 0; i < nv; i++) { f *p = V+3*i, o[3] = { p[0], p[1], p[2] }, a[3] = { p[0]-2*h, p[1]-2*h, p[2]-2*h }, b[3] = { p[0]+2*h, p[1]+2*h, p[2]+2*h }, g[3]; int nl = perto(&C, a, b, L);
      for (int w = 0; w <= voltas; w++) { static const f T[4][3] = {{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}}; g[0] = g[1] = g[2] = 0; f m = 0; for (int t = 0; t < 4; t++) { f q[3] = { p[0]+e*T[t][0], p[1]+e*T[t][1], p[2]+e*T[t][2] }; f d = mede(&C, L, nl, q); m += d*.25f; for (int k = 0; k < 3; k++) g[k] += T[t][k]*d; }
        f l = sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2]) + 1e-12f; if (w == voltas) { for (int k = 0; k < 3; k++) N[3*i+k] = g[k]/l; break; }
        f passo = m/fmaxf(l/(4*e), .4f); for (int k = 0; k < 3; k++) { p[k] -= passo*g[k]/l; f x = p[k]-o[k]; p[k] = o[k] + fmaxf(-.6f*h, fminf(.6f*h, x)); } } }
    free(L); } }
/* The smooth normals of a net, by the angles (as barro.normais, for the frames of a film: a hundredth of its time). */
void normais(const double *V, long nv, const int *F, long nf, double *N) {
  memset(N, 0, sizeof(double)*3*nv);
  for (long t = 0; t < nf; t++) { const int *g = F+3*t; double e[3][3], l[3], n[3];
    for (int k = 0; k < 3; k++) { const double *p = V+3*(long)g[k], *q = V+3*(long)g[(k+1)%3]; for (int c = 0; c < 3; c++) e[k][c] = q[c]-p[c]; l[k] = sqrt(e[k][0]*e[k][0]+e[k][1]*e[k][1]+e[k][2]*e[k][2]) + 1e-15; }
    for (int c = 0; c < 3; c++) n[c] = e[2][(c+1)%3]*e[0][(c+2)%3] - e[2][(c+2)%3]*e[0][(c+1)%3]; double a = sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); if (!(a > 1e-18)) continue;
    for (int k = 0; k < 3; k++) { int j = (k+2)%3; double c = -(e[k][0]*e[j][0]+e[k][1]*e[j][1]+e[k][2]*e[j][2])/(l[k]*l[j]), w = acos(c < -1 ? -1 : c > 1 ? 1 : c)/a, *o = N+3*(long)g[k]; for (int m = 0; m < 3; m++) o[m] += w*n[m]; } }
  for (long i = 0; i < nv; i++) { double *o = N+3*i, a = sqrt(o[0]*o[0]+o[1]*o[1]+o[2]*o[2]); a = a > 1e-12 ? 1/a : 0; o[0] *= a; o[1] *= a; o[2] *= a; } }
