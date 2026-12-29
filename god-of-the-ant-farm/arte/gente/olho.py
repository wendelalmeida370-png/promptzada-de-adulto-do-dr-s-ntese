# olho: what of the eye is made before the game — a true eye, traced, to measure the game's against; how a light gathers on the iris behind the
# cornea; the figure of the iris, the figure of the white, and the numbers of the points round the opening of the lids.
#   python arte/gente/olho.py MESA [pai|filha] [--para PASTA] [--folha]      reads MESA/pele-<quem>.js, MESA/linhas-<quem>.json, MESA/gaiola.npz (malha.py wrote
#                                                              them) and writes PASTA/olho-<quem>.js (≈ 0.9 MB, 40 s; PASTA: the table itself, if none is
#                                                              said); --folha: PASTA/olho-folha.png, the figures to look at
#   python arte/gente/olho.py MESA [pai|filha] [--para PASTA] --verdade      PASTA/verdade-<quem>.png: that eye between the lids of the table at 0, 20, 40, 60 and
#                                                              75 degrees, by a lamp, under a wide sky and by a flame at the side and low; and its numbers
# The globe itself, the cornea, the light in them and the wet are prova/olho.js: here only what a painter does with a brush, and what he goes to look
# at before. Nothing drawn from a photograph: the iris is what an iris is — threads of tissue hung between the edge of the pupil and the root, over a
# dark ground; where they part there are the dark lozenges; two thirds of them stop at a wavy crest, a third of the way out, and the light gathers there.
import base64, ctypes, io, json, math, os, subprocess, sys, tempfile, time
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t
srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
LADO = 512; PUP = .30      # the side of a figure; where the edge of the pupil lies in it (the shader opens and closes the pupil by pulling the threads)
# the eye itself, in millimetres: the radius of the cornea; how far behind the foot of the cornea the iris is rooted, and how much of a cone it is; the water; how wide the cornea's cloudy edge is
CORNEA = dict(rc=7.8, fundo=.10, cone=.35, agua=1.336, borda=.70)

# A person's eye. Colours are of paint (linear light, 0 to 1); lengths in millimetres.
#   fundo — what is seen between the threads —, fora, dentro — the threads of the outer and of the inner ring —, claro — the crest —, aro — the dark rim;
#   branco, fogo, canto, beira — the white, what a flame makes of it, the wet grain of the corner, the edge of the lids —; teia: how loose the threads hang (a pale eye is a web, a brown one a nap)
PESSOAS = {
    'pai': dict(semente=62, fundo=(.024, .032, .042), fora=(.172, .193, .207), dentro=(.208, .184, .140), claro=(.330, .345, .345), aro=(.030, .038, .048), crista=.47, fios=.80, teia=1., criptas=9, sulcos=.55,
                branco=(.625, .595, .545), fogo=(1.065, .885, .755), canto=(.66, .37, .31), beira=(.560, .318, .252), veias=1.25, ambar=.34, arco=.55, agua=1.35, pupila=.86, iris=6.05, olhar=(.6, -.9)),
    'filha': dict(semente=30, fundo=(.030, .017, .009), fora=(.113, .061, .031), dentro=(.194, .086, .034), claro=(.268, .147, .074), aro=(.014, .011, .009), crista=.50, fios=1., teia=0., criptas=6, sulcos=.40,
                  branco=(.785, .757, .715), fogo=(.91, .75, .645), canto=(.72, .42, .37), beira=(.700, .430, .395), veias=.85, ambar=.12, arco=0., agua=1., pupila=1., iris=6.15, olhar=(-.4, -1.0)),
}


# ------------------------------------------------------------------ a true eye ------------------------------------------------------------------
# Everything in the socket's frame (the globe's middle at the origin, x to the person's left, y up, z out of the face); the eye's own frame is that one turned by the gaze.
C = r'''
#include <math.h>
#include <stdlib.h>
typedef float F; typedef struct { F x, y, z; } V;
#define PI 3.14159265f
#define NB 160
static V v3(F x, F y, F z) { V r = {x, y, z}; return r; }
static V ad(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static V su(V a, V b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static V mu(V a, F k) { return v3(a.x * k, a.y * k, a.z * k); }
static V me(V a, V b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
static F dt(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cr(V a, V b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static V un(V a) { return mu(a, 1 / sqrtf(dt(a, a) + 1e-20f)); }
static F sst(F a, F b, F x) { F t = (x - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
static unsigned long long S = 88172645463325252ull;
static F rnd(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return (S >> 40) / 16777216.f; }

// ---- the eye: the globe's radius, the iris', the cornea's; the height of the cornea's foot and of its middle; the root of the iris and how much its cone rises; the pupil; the water; the cloudy edge; the gaze (rows, eye to socket) ----
static F R, RI, RC, ZL, ZC, ZI, HI, PU, NW, BO, G[9];
void olho(const F *g, const F *a) {
	R = a[0]; RI = a[1]; RC = a[2]; ZL = sqrtf(R * R - RI * RI); ZC = ZL - sqrtf(RC * RC - RI * RI); ZI = ZL - a[3]; HI = a[4]; PU = a[5]; NW = a[6]; BO = a[7]; for (int i = 0; i < 9; i++) G[i] = g[i];
	S = 88172645463325252ull;   // (the same eye throws the same dice, whoever was traced before it)
}
static V dentro(V p) { return v3(G[0] * p.x + G[3] * p.y + G[6] * p.z, G[1] * p.x + G[4] * p.y + G[7] * p.z, G[2] * p.x + G[5] * p.y + G[8] * p.z); }
static V fora(V p) { return v3(G[0] * p.x + G[1] * p.y + G[2] * p.z, G[3] * p.x + G[4] * p.y + G[5] * p.z, G[6] * p.x + G[7] * p.y + G[8] * p.z); }
// (from outside, in the eye's frame. 1: the globe, 2: the cornea)
static int bola(V o, V d, F tm, F *t, V *n) {
	int q = 0; F b = dt(o, d), D = b * b - dt(o, o) + R * R; *t = tm;
	if (D > 0) { F a = -b - sqrtf(D); if (a > 1e-3f && a < *t) { V p = ad(o, mu(d, a)); if (p.z < ZL || p.x * p.x + p.y * p.y > RI * RI) { *t = a; *n = mu(p, 1 / R); q = 1; } } }
	V c = v3(o.x, o.y, o.z - ZC); b = dt(c, d); D = b * b - dt(c, c) + RC * RC;
	if (D > 0) { F a = -b - sqrtf(D); if (a > 1e-3f && a < *t) { V p = ad(o, mu(d, a)); if (p.z >= ZL) { *t = a; *n = mu(v3(p.x, p.y, p.z - ZC), 1 / RC); q = 2; } } }
	return q;
}
static F fres(F c, F n) { F g = sqrtf(n * n - 1 + c * c), a = (g - c) / (g + c), b = (c * (g + c) - 1) / (c * (g - c) + 1); return .5f * a * a * (1 + b * b); }
static V dobra(V d, V n, F e) { F c = -dt(d, n), k = 1 - e * e * (1 - c * c); return un(ad(mu(d, e), mu(n, e * c - sqrtf(k)))); }
// (in the water, down to the cone of the iris)
static V iris(V p, V d) {
	F z = ZI; V q = p;
	for (int i = 0; i < 6; i++) { F t = (z - p.z) / (d.z < -.02f ? d.z : -.02f); q = ad(p, mu(d, t)); F r = sqrtf(q.x * q.x + q.y * q.y) / RI; z = ZI + HI * (r < 1 ? 1 - r : 0); }
	return q;
}
// (a place of the cornea, any as likely as any other)
static V nacornea(F *r) { F z = ZL + rnd() * (ZC + RC - ZL), f = 2 * PI * rnd(); *r = sqrtf(fmaxf(RC * RC - (z - ZC) * (z - ZC), 0)); return v3(*r * cosf(f), *r * sinf(f), z); }
// how a beam from t off the axis, one of light across it, lies on the iris; the side it comes from at +x; the half over the axis, for the other is its mirror
void gota(F t, F abre, long n, int w, int h, F *sai) {
	F A = 2 * PI * RC * (ZC + RC - ZL), cel = 2 * RI / w * RI / h * 2; for (int i = 0; i < w * h; i++) sai[i] = 0;
	for (long i = 0; i < n; i++) {
		F r, tt, f = 2 * PI * rnd(), m = abre * sqrtf(rnd()), a = t + m * cosf(f); V nn, e = un(v3(sinf(a), m * sinf(f), cosf(a))), p = nacornea(&r), q = mu(v3(p.x, p.y, p.z - ZC), 1 / RC); F k = dt(q, e);
		if (k <= 0 || bola(ad(p, mu(q, 1e-2f)), e, 1e6f, &tt, &nn)) continue;
		V o = iris(p, dobra(mu(e, -1), q, 1 / NW)); if (o.x * o.x + o.y * o.y >= RI * RI) continue;
		int x = (o.x / RI * .5f + .5f) * w, y = fabsf(o.y) / RI * h; if (x >= 0 && x < w && y < h) sai[y * w + x] += k * (1 - fres(k, NW)) * (1 - sst(RI - BO, RI, r)) * A / cel / n;
	}
}

// ---- the skin: triangles in a tree of boxes ----
typedef struct { V a, b; int i, n; } No;
static No *no; static int nn, *ord, nt, eixo, *T; static V *P, *E, *AL; static F *cen;
static F co(V p, int k) { return k == 0 ? p.x : k == 1 ? p.y : p.z; }
static int cmp(const void *a, const void *b) { F x = cen[*(int *)a * 3 + eixo], y = cen[*(int *)b * 3 + eixo]; return x < y ? -1 : x > y; }
static int faz(int i, int n) {
	int m = nn++; V a = v3(1e9, 1e9, 1e9), b = v3(-1e9, -1e9, -1e9);
	for (int k = 0; k < n; k++) for (int j = 0; j < 3; j++) { V p = P[T[ord[i + k] * 3 + j]]; a = v3(fminf(a.x, p.x), fminf(a.y, p.y), fminf(a.z, p.z)); b = v3(fmaxf(b.x, p.x), fmaxf(b.y, p.y), fmaxf(b.z, p.z)); }
	no[m].a = a; no[m].b = b; no[m].i = i; no[m].n = n; if (n <= 4) return m;
	V l = su(b, a); eixo = l.x > l.y && l.x > l.z ? 0 : l.y > l.z ? 1 : 2; qsort(ord + i, n, sizeof(int), cmp); int h = n / 2; faz(i, h); no[m].i = faz(i + h, n - h); no[m].n = 0; return m;
}
void pele(const F *v, long nv, const int *f, long nf, const F *al) {
	P = malloc(nv * sizeof(V)); E = calloc(nv, sizeof(V)); AL = malloc(nv * sizeof(V)); T = malloc(nf * 12 + 4); no = malloc((2 * nf + 2) * sizeof(No)); ord = malloc(nf * 4 + 4); cen = malloc(nf * 12 + 4); nt = nf; nn = 0;
	for (long i = 0; i < nv; i++) { P[i] = v3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2]); AL[i] = v3(al[i * 3], al[i * 3 + 1], al[i * 3 + 2]); }
	for (long i = 0; i < nf * 3; i++) T[i] = f[i];
	for (long i = 0; i < nf; i++) { ord[i] = i; for (int k = 0; k < 3; k++) cen[i * 3 + k] = co(P[T[i * 3]], k) + co(P[T[i * 3 + 1]], k) + co(P[T[i * 3 + 2]], k); }
	if (nf) faz(0, nf);
}
static int raio(V o, V d, F tm, int qualquer, F *t, int *tri, F *u, F *v) {
	int pi[64], n = 0, k = 0, ac = 0; V id = v3(1 / d.x, 1 / d.y, 1 / d.z); *t = tm; if (!nt) return 0;
	for (;;) {
		No *q = no + k; F x0 = (q->a.x - o.x) * id.x, x1 = (q->b.x - o.x) * id.x, y0 = (q->a.y - o.y) * id.y, y1 = (q->b.y - o.y) * id.y, z0 = (q->a.z - o.z) * id.z, z1 = (q->b.z - o.z) * id.z;
		F a = fmaxf(fmaxf(fminf(x0, x1), fminf(y0, y1)), fmaxf(fminf(z0, z1), 0)), b = fminf(fminf(fmaxf(x0, x1), fmaxf(y0, y1)), fminf(fmaxf(z0, z1), *t));
		if (a <= b && !q->n) { pi[n++] = q->i; k++; continue; }
		if (a <= b) for (int i = 0; i < q->n; i++) {
			int f = ord[q->i + i]; V A = P[T[f * 3]], e1 = su(P[T[f * 3 + 1]], A), e2 = su(P[T[f * 3 + 2]], A), h = cr(d, e2), s = su(o, A), w = cr(s, e1); F D = dt(e1, h); if (fabsf(D) < 1e-12f) continue;
			F uu = dt(s, h) / D, vv = dt(d, w) / D, tt = dt(e2, w) / D; if (uu < 0 || vv < 0 || uu + vv > 1 || tt < 2e-2f || tt >= *t) continue; *t = tt; *tri = f; *u = uu; *v = vv; ac = 1; if (qualquer) return 1;
		}
		if (!n) return ac;
		k = pi[--n];
	}
}
static V dapele(int f, F u, F v, V *al) { int *w = T + f * 3; *al = AL[w[0]]; return ad(ad(mu(E[w[0]], 1 - u - v), mu(E[w[1]], u)), mu(E[w[2]], v)); }

// ---- the lights: a lamp (its way, its half width and height, what it gives a face turned to it; a flame or a disc), and the sky over the ground with the line between them ----
static V LD, LX, LY, LC, CE, CH; static F LH, LV, HO, HS, AR; static int chama;
static F larga(F y) { return y * y >= 1 ? 0 : !chama ? sqrtf(1 - y * y) : y < -.35f ? sqrtf(1 - (y + .35f) * (y + .35f) / .4225f) : powf(1 - (y + .35f) / 1.35f, .75f); }
void luz(const F *l, const F *c) {
	LD = un(v3(l[0], l[1], l[2])); LX = un(cr(v3(0, 1, 0), LD)); LY = cr(LD, LX); LH = l[3]; LV = l[4]; chama = l[5] > .5f; LC = v3(l[6], l[7], l[8]); CE = v3(c[0], c[1], c[2]); CH = v3(c[3], c[4], c[5]); HO = c[6]; HS = c[7];
	AR = 0; for (int i = 0; i < 200; i++) AR += larga(-1 + (i + .5f) / 100) * .02f;
}
static V ceu(V d) { F k = sst(HO - HS, HO + HS, d.y); return ad(mu(CH, 1 - k), mu(CE, k)); }
static int naLampada(V d) { F z = dt(d, LD); return z > .1f && fabsf(dt(d, LX) / z / LH) < larga(dt(d, LY) / z / LV); }
static V paraLampada(void) { F x, y; do { x = 2 * rnd() - 1; y = 2 * rnd() - 1; } while (fabsf(x) > larga(y)); return un(ad(LD, ad(mu(LX, x * LH), mu(LY, y * LV)))); }
static int livre(V p, V d) { F t, u, v; int q; V n; return !raio(p, d, 1e6f, 1, &t, &q, &u, &v) && !bola(dentro(p), dentro(d), 1e6f, &t, &n); }

// ---- what reaches the skin and the white, gathered twice: the second time with what each threw on the other ----
static V EB[NB * NB], EI[NB * NB], AB; static int volta;
static V le(const V *m, F x, F y) {
	x = fminf(fmaxf((x * .5f + .5f) * NB - .5f, 0), NB - 1.001f); y = fminf(fmaxf((y * .5f + .5f) * NB - .5f, 0), NB - 1.001f); int i = x, j = y; F u = x - i, v = y - j; const V *q = m + j * NB + i;
	return ad(mu(ad(mu(q[0], 1 - u), mu(q[1], u)), 1 - v), mu(ad(mu(q[NB], 1 - u), mu(q[NB + 1], u)), v));
}
static V junta(V p, V n, int m, int l) {
	V x = un(fabsf(n.y) < .9f ? cr(n, v3(0, 1, 0)) : cr(n, v3(1, 0, 0))), y = cr(n, x), s = v3(0, 0, 0); p = ad(p, mu(n, 2e-2f)); F r0 = rnd(), e = 0;
	for (int i = 0; i < m; i++) {
		F a = (i + rnd()) / m, f = 2 * PI * (i * .61803399f + r0), q = sqrtf(a), t, u, v, tb; V nb, al, d = ad(ad(mu(x, q * cosf(f)), mu(y, q * sinf(f))), mu(n, sqrtf(1 - a))); int k, h = raio(p, d, 1e6f, 0, &t, &k, &u, &v), b = bola(dentro(p), dentro(d), h ? t : 1e6f, &tb, &nb);
		if (b && volta) { V z = dentro(ad(p, mu(d, tb))); s = ad(s, mu(me(AB, le(EB, z.x / R, z.y / R)), b == 1 ? 1 : .15f)); } else if (h && !b && volta) { V c = dapele(k, u, v, &al); s = ad(s, me(al, c)); } else if (!b && !h) s = ad(s, mu(ceu(d), PI));
	}
	for (int i = 0; i < l; i++) { V d = paraLampada(); F c = dt(d, n); if (c > 0 && livre(p, d)) e += c; }
	return ad(mu(s, 1.f / m), mu(LC, e / l));
}
void acende(const F *nv, long n, const F *ab, F perto, int m, int l, F *branco) {
	V *A = malloc(n * sizeof(V) + 1); static V B[NB * NB]; F px = 2 * R / NB; int k = 1.8f / px + 1; AB = v3(ab[0], ab[1], ab[2]);
	for (volta = 0; volta < 2; volta++) {
		for (long i = 0; i < n; i++) { int longe = dt(P[i], P[i]) > perto * perto; A[i] = junta(P[i], v3(nv[i * 3], nv[i * 3 + 1], nv[i * 3 + 2]), longe ? m / 8 : m, longe ? 4 : l); }
		for (int j = 0; j < NB; j++) for (int i = 0; i < NB; i++) { F x = ((i + .5f) / NB * 2 - 1) * R, y = ((j + .5f) / NB * 2 - 1) * R, z = R * R - x * x - y * y; V p = fora(v3(x, y, sqrtf(fmaxf(z, 0)))); B[j * NB + i] = z < 1 || p.z < 0 ? v3(-1, 0, 0) : junta(p, mu(p, 1 / R), m, l); }
		for (long i = 0; i < n; i++) E[i] = A[i];
		// (the white is a wet cloud a millimetre deep: the light walks in it)
		for (int j = 0; j < NB; j++) for (int i = 0; i < NB; i++) { V s = v3(0, 0, 0); F w = 1e-9f; for (int b = -k; b <= k; b++) for (int a = -k; a <= k; a++) { int x = i + a, y = j + b; if (x < 0 || y < 0 || x >= NB || y >= NB || B[y * NB + x].x < 0) continue; F q = expf(-(a * a + b * b) * px * px * 1.02f); s = ad(s, mu(B[y * NB + x], q)); w += q; } EB[j * NB + i] = mu(s, 1 / w); }
	}
	for (long i = 0; i < NB * NB; i++) { branco[i * 3] = EB[i].x; branco[i * 3 + 1] = EB[i].y; branco[i * 3 + 2] = EB[i].z; }
	free(A);
}
// ---- and the iris: sent, a grain at a time, from the lamp and from all the sky, through the cornea ----
static void grao(V d, V c, F w) {
	F r, t, u, v; int q; V e = dentro(d), p = nacornea(&r), n = mu(v3(p.x, p.y, p.z - ZC), 1 / RC); F k = dt(n, e); if (k <= 0 || raio(ad(fora(p), mu(fora(n), 1e-2f)), d, 1e6f, 1, &t, &q, &u, &v)) return;
	V i = iris(p, dobra(mu(e, -1), n, 1 / NW)); if (i.x * i.x + i.y * i.y >= RI * RI) return;
	int a = (i.x / RI * .5f + .5f) * NB, b = (i.y / RI * .5f + .5f) * NB; if (a >= 0 && b >= 0 && a < NB && b < NB) EI[b * NB + a] = ad(EI[b * NB + a], mu(c, w * k * (1 - fres(k, NW)) * (1 - sst(RI - BO, RI, r))));
}
void naIris(long nl, long nc, F *sai) {
	static V B[NB * NB]; F A = 2 * PI * RC * (ZC + RC - ZL), cel = (2 * RI / NB) * (2 * RI / NB); for (int i = 0; i < NB * NB; i++) EI[i] = v3(0, 0, 0);
	for (long i = 0; i < nl; i++) grao(paraLampada(), LC, A / cel / nl);
	for (long i = 0; i < nc; i++) { F y = 2 * rnd() - 1, f = 2 * PI * rnd(), q = sqrtf(1 - y * y); V d = v3(q * cosf(f), y, q * sinf(f)); grao(d, ceu(d), 4 * PI * A / cel / nc); }
	for (int j = 0; j < NB; j++) for (int i = 0; i < NB; i++) { V s = v3(0, 0, 0); F w = 1e-9f; for (int b = -2; b <= 2; b++) for (int a = -2; a <= 2; a++) { int x = i + a, y = j + b; if (x < 0 || y < 0 || x >= NB || y >= NB) continue; F X = (x + .5f) / NB * 2 - 1, Y = (y + .5f) / NB * 2 - 1, q = X * X + Y * Y > .985f ? 0 : expf(-(a * a + b * b) / 2.6f); s = ad(s, mu(EI[y * NB + x], q)); w += q; } B[j * NB + i] = mu(s, 1 / w); }
	for (int i = 0; i < NB * NB; i++) { EI[i] = B[i]; sai[i * 3] = B[i].x; sai[i * 3 + 1] = B[i].y; sai[i * 3 + 2] = B[i].z; }
}

// ---- the picture: the colour of each point, and what it is (0 nothing, 1 skin, 2 white, 3 iris, 4 pupil). fig: the iris as it is painted, linear; pup: where the pupil's edge lies in it ----
static V cor(V o, V d, const F *fig, int lado, F pup, F *id) {
	F t, u, v, tb, u2, v2, t2; int k, k2; V n, al, s, oo = dentro(o), dd = dentro(d); int h = raio(o, d, 1e6f, 0, &t, &k, &u, &v), b = bola(oo, dd, h ? t : 1e6f, &tb, &n); *id = 0; if (!b && !h) return ceu(d);
	if (!b) { *id = 1; V e = dapele(k, u, v, &al); return mu(me(al, e), 1 / PI); }
	V p = ad(oo, mu(dd, tb)), nf = fora(n), pf = ad(fora(p), mu(nf, 1e-2f)); F c = -dt(d, nf), f = fres(c, NW); V r = ad(d, mu(nf, 2 * c));
	if (raio(pf, r, 1e6f, 0, &t2, &k2, &u2, &v2)) { V e = dapele(k2, u2, v2, &al); s = mu(me(al, e), 1 / PI); } else s = naLampada(r) ? mu(LC, 1 / (AR * LH * LV)) : ceu(r);
	V x = mu(me(AB, le(EB, p.x / R, p.y / R)), 1 / PI); *id = 2;
	if (b == 2) {
		V q = iris(p, dobra(dd, n, 1 / NW)), a = v3(0, 0, 0); F m = sqrtf(q.x * q.x + q.y * q.y) / RI, w = sst(RI - BO, RI, sqrtf(p.x * p.x + p.y * p.y)); *id = w > .5f ? 2 : m < PU / RI ? 4 : 3;
		if (m >= PU / RI && m < 1) { F z = (pup + (1 - pup) * (m - PU / RI) / (1 - PU / RI)) * .48f / m / RI; int i = (q.x * z + .5f) * lado, j = (q.y * z + .5f) * lado; const F *e = fig + 3 * (j * lado + i); a = mu(me(v3(e[0], e[1], e[2]), le(EI, q.x / RI, q.y / RI)), .97f / PI); }
		x = ad(mu(a, 1 - w), mu(x, w));
	}
	return ad(mu(x, 1 - f), mu(s, f));
}
void foto(const F *cam, F foco, int w, int h, int ss, const F *fig, int lado, F pup, F *sai, F *ids) {
	V o = v3(cam[0], cam[1], cam[2]), X = v3(cam[3], cam[4], cam[5]), Y = v3(cam[6], cam[7], cam[8]), Z = v3(cam[9], cam[10], cam[11]);
	for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) {
		V s = v3(0, 0, 0); F id = 0; for (int k = 0; k < ss * ss; k++) { F x = (i + (k % ss + .5f) / ss - w * .5f) / foco, y = -(j + (k / ss + .5f) / ss - h * .5f) / foco; V c = cor(o, un(su(ad(mu(X, x), mu(Y, y)), Z)), fig, lado, pup, &id); s = ad(s, c); if (k == ss * ss / 2) ids[j * w + i] = id; }
		F *q = sai + 3 * (j * w + i); q[0] = s.x / (ss * ss); q[1] = s.y / (ss * ss); q[2] = s.z / (ss * ss);
	}
}
'''
_lib = None
def lib():
    """The tracer, made from the text above by cc, once a run."""
    global _lib
    if _lib is None:
        d = tempfile.mkdtemp(prefix='olho-'); a = os.path.join(d, 'olho'); open(a + '.c', 'w').write(C); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', a + '.c', '-o', a + '.so', '-lm'], check=True); _lib = ctypes.CDLL(a + '.so')
        for x in ('.c', '.so'): os.unlink(a + x)
        os.rmdir(d)
    return _lib
f_, l_, i_ = ctypes.c_float, ctypes.c_long, ctypes.c_int
_fp = lambda a: np.ascontiguousarray(a, np.float32).ctypes.data_as(ctypes.POINTER(f_)); _ip = lambda a: np.ascontiguousarray(a, np.int32).ctypes.data_as(ctypes.POINTER(i_))


def gotas(r, ri, n=1500000, W=128):
    """How a beam lies on the iris, for sixteen angles off its axis, seven degrees apart: 16 × W × W, a half of the disc each (rows: across the plane of the light, from the middle out; columns: from the far side to the lamp's)."""
    lib().olho(_fp(np.eye(3)), _fp([r, ri, CORNEA['rc'], CORNEA['fundo'], CORNEA['cone'], 1.9, CORNEA['agua'], CORNEA['borda']])); T = []; y, x = np.mgrid[0:2 * W, 0:W]; d = (((x + .5) / W * 2 - 1) ** 2 + ((y + .5) / W - 1) ** 2 < .985).astype(float); s = (5., 2.5)
    for i in range(16): o = np.zeros((W, W), np.float32); lib().gota(f_(math.radians(7 * i)), f_(.10), l_(n), i_(W), i_(W), _fp_(o)); m = np.concatenate([o[::-1], o]) * d; T.append((gaussian_filter(m, s) / np.maximum(gaussian_filter(d, s), .08))[W:])
    return np.stack(T)
def _fp_(a): return a.ctypes.data_as(ctypes.POINTER(f_))


# ------------------------------------------------------------------ the iris ------------------------------------------------------------------
def iris(D):
    """→ (colour, height), LADO × LADO: drawn unrolled — a row a turn, a column a step out — and rolled up at the end."""
    g = np.random.default_rng(D['semente']); A, R = 2048, 384; r = np.linspace(0, 1, R)[None]; a = np.arange(A)[:, None] / A * 2 * np.pi; W = D['teia']  # (r: 0 the pupil's edge, 1 the root)
    onda = lambda n, amp, r0: sum(amp / k ** .8 * np.cos(k * a[:, 0] + g.uniform(0, 7)) for k in range(r0, r0 + n)) if n else 0
    dente = np.abs(np.sin(9.5 * a[:, 0] + 1.6 * np.sin(3 * a[:, 0] + 1) + g.uniform(0, 7))) ** .7; crista = (D['crista'] * .62 + onda(7, .045, 2) + onda(8, .016, 11) + .035 * (dente - .6))[:, None]   # the wavy crest: arches that meet in points
    cr = lambda x: np.interp(x % (2 * np.pi), a[:, 0], crista[:, 0])
    # the lozenges, just out of the crest: the threads part round them and close again
    furos = [(x, cr(x) + g.uniform(.09, .30), g.uniform(.012, .055) * (1 + .6 * W), g.uniform(.05, .17)) for x in ((i + g.uniform(-.4, .4)) / D['criptas'] * 2 * np.pi for i in range(D['criptas']))]
    alt = np.zeros((A, R)); quem = np.zeros((A, R))
    def fio(a0, r0, r1, larg, forca, torce, cor):
        """One thread: a soft ridge that wanders, thins at its ends and lies over what is under it."""
        k = np.arange(int(r0 * (R - 1)), int(r1 * (R - 1)) + 1); t = (k - k[0]) / max(len(k) - 1, 1); c = a0 + torce[0] * np.sin(t * 3.1 * torce[2] + torce[3]) + torce[1] * (t - .5); rr = k / (R - 1)
        for x, rc, la, lr in furos: dx = (c - x + np.pi) % (2 * np.pi) - np.pi; c = c + np.where(dx < 0, -1, 1) * la * np.exp(-((rr - rc) / lr) ** 2) * np.exp(-(dx / (2.4 * la)) ** 2)
        c = c / (2 * np.pi) * A
        w = larg * (1 + .45 * t) * A / (2 * np.pi) / 60; h = forca * np.sin(np.pi * np.clip(t * .92 + .06, 0, 1)) ** .45; n = int(w.max() * 2.6) + 2; o = np.arange(-n, n + 1)[:, None]
        q = (np.floor(c)[None].astype(int) + o); d = (q - c[None]) / w[None]; v = h[None] * np.exp(-d * d); q %= A; kk = np.broadcast_to(k[None], q.shape); m = v > alt[q, kk] + .02
        quem[q[m], kk[m]] = cor; alt[q, kk] = np.maximum(alt[q, kk], v)
    # behind, a fine nap (of a pale eye less: its ground is seen); then the threads of the outer ring in bundles that part and meet; then the straight ones round the pupil
    n = int(520 * D['fios'] * (1 - .55 * W))
    for i in range(n): fio(g.uniform(0, 7), g.uniform(.25, .5), g.uniform(.8, 1.), g.uniform(.35, .6), g.uniform(.25, .5), (g.normal(0, .012), g.normal(0, .03), 1, g.uniform(0, 6)), g.uniform(0, 1))
    n = int(150 * D['fios'] * (1 - .12 * W))
    for i in range(n):
        a0 = (i + g.uniform(-.45, .45)) / n * 2 * np.pi; f = g.uniform(.6, 1.)
        for s in (-1, 1): fio(a0 + s * .004, cr(a0) - .04, g.uniform(.90, 1.), g.uniform(.55, 1.05) * (1 - .2 * W), f, (s * g.uniform(.006, .02) * (1 + 1.3 * W), g.normal(0, .02) * (1 + W), g.choice([1, 1, 2]), 0), g.uniform(0, 1))
    n = int(230 * D['fios'])
    for i in range(n): a0 = (i + g.uniform(-.4, .4)) / n * 2 * np.pi; fio(a0, 0., cr(a0) + g.uniform(-.05, .03), g.uniform(.45, .75), g.uniform(.45, .85), (g.normal(0, .004), g.normal(0, .01), 1, 0), 2 + g.uniform(0, 1))
    furo = np.zeros((A, R))
    for x, rc, la, lr in furos: da = (a - x + np.pi) % (2 * np.pi) - np.pi; q = np.abs(da / la) * 1. + ((r - rc) / lr) ** 2; furo = np.maximum(furo, sst(1.15, .35, q))
    volta3 = lambda m, s: gaussian_filter(np.concatenate([m] * 3), s)[A:2 * A]
    forte = gaussian_filter1d(np.concatenate([g.normal(0, 1, (A, 1))] * 3), 26, axis=0)[A:2 * A]; forte = np.clip(.52 + .42 * forte / forte.std(), .05, 1.15)
    alt = alt * (1 - .85 * furo); topo = np.exp(-((r - crista) / .034) ** 2) * forte; alt = np.maximum(alt, topo * (.34 + .52 * alt) * (1 - furo))   # (the crest is the threads grown thick, not a line across them)
    # the rings the pupil leaves when it opens; the root falls away; the ruff at the pupil's edge
    for c in (.70, .80, .885): alt = alt * (1 - .30 * D['sulcos'] * np.exp(-((r - c - .012 * np.sin(a * 2 + 9 * c) - .008 * np.sin(5 * a + c * 40)) / .012) ** 2) * (.4 + .6 * np.cos(a * 1.5 + 11 * c) ** 2))
    alt = volta3(alt, (1.2, .8)); alt *= 1 - .7 * sst(.90, 1., r); alt = np.maximum(alt, .75 * sst(.030, .008, r) * (.7 + .3 * np.cos(a * 61)))
    cor3 = lambda k: np.array(D[k])[None, None]; manchado = volta3(g.normal(0, 1, (A, R)), (90, 40)); manchado /= manchado.std()
    # (the warm ring round the pupil goes out into the rest by tongues, along the threads)
    lingua = volta3(g.normal(0, 1, (A, R)), (7, 60)); lingua /= lingua.std(); dentro = sst(.05, -.06, r - crista + .030 * lingua); dentro = np.clip(dentro + .55 * sst(.32, .0, r - crista + .05 * manchado) * (1 - dentro), 0, 1)
    fio_ = mix(cor3('fora'), cor3('dentro'), dentro[..., None]) * (1 + .26 * (quem % 1 - .5) + .20 * np.clip(manchado, -1.5, 1.5))[..., None]
    luz = np.clip(alt, 0, 1)[..., None]; cor = mix(cor3('fundo') * (1 + 1.2 * dentro[..., None]), fio_, luz ** (.8 + .5 * W)); cor = mix(cor, cor3('claro'), (.55 * sst(.62, 1., alt) * np.exp(-((r - crista) / .16) ** 2))[..., None])
    # the rim: soft and not even, an eighth of the radius — it is the root seen through the cloudy edge of the cornea
    aro = sst(.775 + .025 * np.sin(a * 2 + 1) + .012 * np.sin(a * 7) + .010 * np.sin(a * 23 + 2), .99, r)[..., None]; cor = mix(cor, cor3('aro') + .22 * cor, .92 * aro); cor = mix(cor, np.array([.020, .011, .007]), sst(.028, .004, r)[..., None])
    # rolled up
    y, x = np.mgrid[0:LADO * 2, 0:LADO * 2]; x = (x + .5) / LADO - 1; y = (y + .5) / LADO - 1; q = np.hypot(x, y) / .96; th = (np.arctan2(y, x) % (2 * np.pi)) / (2 * np.pi) * A; k = np.clip((q - PUP) / (1 - PUP), 0, 1) * (R - 1)
    pega = lambda m: map_coordinates(np.concatenate([m, m[:2]]), [th.ravel(), k.ravel()], order=1).reshape(q.shape); red = lambda m: m.reshape(LADO, 2, LADO, 2, *m.shape[2:]).mean((1, 3))
    return red(np.stack([pega(cor[..., i]) for i in range(3)], -1)), red(pega(alt))


# ------------------------------------------------------------------ the white ------------------------------------------------------------------
def branco(D):
    """→ LADO × LADO × 3: R the veins, G the amber and the blotches, B the unevenness of the wet. The middle is the pupil, the edge 80 degrees off it (a globe unrolled by the angle)."""
    g = np.random.default_rng(D['semente'] + 7); L = LADO * 2; im = np.zeros((L, L)); cx = L / 2; esc = cx / 80.
    def risca(p, w, f):
        n = Image.new('L', (L, L), 0); d = ImageDraw.Draw(n)
        for i in range(len(p) - 1): d.line([tuple(p[i]), tuple(p[i + 1])], fill=int(255 * f * (1 - .55 * i / len(p))), width=max(1, int(round(w * (1 - .6 * i / len(p))))))
        return np.asarray(n, float) / 255
    def veia(ang, r0, passo, w, f, fundo=0):
        nonlocal im
        # it comes from the back of the globe toward the iris, winding, and stops well short of it; on the way it forks
        p, a, r = [], ang, r0; torto = 0.; fim = 33 + g.uniform(0, 9)
        while r > fim and len(p) < 110:
            p.append((cx + np.cos(a) * r * esc, cx + np.sin(a) * r * esc)); torto = .80 * torto + g.normal(0, .42); r -= passo * (.75 + .25 * np.cos(torto)); a += np.sin(torto) * passo / r * 1.25
            if fundo < 3 and g.uniform() < .10 and len(p) > 3: veia(a + g.normal(0, .02), r, passo * .85, w * .66, f * .72, fundo + 1)
        if len(p) > 3: im = np.maximum(im, risca(p, w, f))
    for lado in (0, np.pi):  # (most of them in the two corners, hardly any above and below)
        for i in range(6): veia(lado + g.normal(0, .34), g.uniform(60, 78), 1.35, g.uniform(1.2, 2.6), g.uniform(.45, 1.))
    for i in range(4): veia(g.uniform(0, 7), g.uniform(60, 80), 1.6, 1.2, g.uniform(.2, .4))
    y, x = np.mgrid[0:L, 0:L]; x = (x - cx) / esc; y = (y - cx) / esc; q = np.hypot(x, y); nuv = lambda s: (lambda m: m / m.std())(gaussian_filter(g.normal(0, 1, (L, L)), s, mode='wrap'))
    v = .80 * im + .55 * gaussian_filter(im, 2.) + 1.2 * gaussian_filter(im, 11); amb = sst(26, 50, q) * (.42 + .16 * nuv(46)) + .60 * np.exp(-(((np.abs(x) - 34) / 5.5) ** 2 + ((y + 1.5) / 4.6) ** 2)) * (.85 + .15 * nuv(9)); molhado = .5 + .13 * nuv(26) + .05 * nuv(9)
    o = np.clip(np.stack([v * .85, np.clip(amb, 0, 1), molhado], -1), 0, 1); return o.reshape(LADO, 2, LADO, 2, 3).mean((1, 3))
GOTA = 1.7   # (the brightest a beam can be on the iris, for the picture's eight bits)
def poe_gotas(b, T): return np.concatenate([b, (.12 + .88 * np.sqrt(np.clip(np.concatenate([np.concatenate(list(T[k * 4:k * 4 + 4]), 1) for k in range(4)]) / GOTA, 0, 1)))[..., None]], -1)   # (never nothing in it, or the browser throws the colours away)


# ------------------------------------------------------------------ the lids ------------------------------------------------------------------
def abre(arq):
    t = open(arq).read(); return json.JSONDecoder().raw_decode(t[t.index('{'):])[0]
_b = lambda s, t: np.frombuffer(base64.b64decode(s), t)
def pontos(d): cx = np.array(d['caixa']); return cx[:3] + _b(d['v'], '<u2').reshape(-1, 3) * (cx[3:] - cx[:3]) / 65535


def palpebras(pasta, quem):
    """The six rings of the skin round each opening, as numbers of points of the mesh — one just outside, the row of the lashes, the middle of the edge, the one on the globe, and the
    two behind it: the game reads there where the lids are, at every moment and of whatever clay (the net is one for every head), and lays the wet edge and the corners on them."""
    d = abre(os.path.join(pasta, f'pele-{quem}.js')); L = json.load(open(os.path.join(pasta, f'linhas-{quem}.json'))); dono = np.load(os.path.join(pasta, 'gaiola.npz'), allow_pickle=True)['dono']; n = d['nv']; V = pontos(d)
    um = np.full(dono.max() + 1, -1); um[dono[::-1]] = np.arange(n)[::-1]; P = V[um]; S = {}
    for s in 'ed':
        c = np.array(d['olho'][s]['c']); cima, baixo = (np.array(L[f'cilio_{k}_{s}']['p']) for k in ('cima', 'baixo')); alvo = np.concatenate([baixo, cima[::-1]]); i8 = np.array([np.argmin(((P - p) ** 2).sum(1)) for p in alvo]); erro = np.sqrt(((P[i8] - alvo) ** 2).sum(1)).max(); assert erro < 2e-5, f'the row of the lashes is not in the mesh ({erro * 1000:.2f} mm)'
        # (the cage numbers each ring of an opening after the one before, forty-eight a turn: said, and then checked by the distances to the globe)
        aneis = [i8 + 48 * k for k in range(-1, 5)]; raio = [np.linalg.norm(P[a] - c, axis=1)[9:16].mean() * 1000 for a in aneis]; passo = np.linalg.norm(P[aneis[0]] - P[i8], axis=1).mean() * 1000; assert np.ptp(i8) == 47 and raio[1] - .5 > raio[2] > raio[3] + .5 > raio[4] + .5 and .4 < passo < 2.5, f'the rings of the lid are not where they were: {raio}, {passo:.2f}'
        # (the fourth ring is the one that lies on the globe: on the upper lid it must, or the numbers are another ring's; the lower one may stand off it, and then it is said — a gap is the mesh's to close)
        vao = np.linalg.norm(P[aneis[3]] - c, axis=1) * 1000 - d['olho'][s]['r'] * 1000; assert abs(np.sort(vao[len(baixo):])[:6].mean()) < .25, f'the fourth ring is not on the globe: {vao.round(2)}'
        if (m := vao[9:16].mean()) > .15: print(f'ATENÇÃO {quem} {s}: a pálpebra de baixo está a {m:.2f} mm do globo no meio (era até 0,15)')
        S[s] = [[int(x) for x in um[a]] for a in aneis]
    return dict(aneis=S, nb=len(baixo))


def png(m, cor=0):
    m = np.clip(m, 0, 1); m = np.concatenate([srgb(m[..., :3]) if cor else m[..., :3], m[..., 3:]], -1); b = io.BytesIO(); Image.fromarray(np.round(m * 255).astype('u1')).save(b, 'PNG', optimize=True); return b.getvalue()


# ------------------------------------------------------------------ the truth, drawn ------------------------------------------------------------------
# (the lamp of the hall as the game's light has it; a wide sky over a pale ground; and what the critics saw: a flame at the side and low. Height and side in degrees)
LUZES = dict(lampada=dict(lampada=(26, 39, .08, .20, 1, .95, .62, .40), ceu=(.055, .035, .030, .050, .028, .022, .05, .03)), ceu=dict(lampada=(60, 0, .05, .05, 0, 0, 0, 0), ceu=(.30, .33, .38, .13, .11, .09, .05, .03)), baixa=dict(lampada=(4, 80, .08, .20, 1, .95, .60, .36), ceu=(.030, .020, .018, .030, .018, .014, .05, .03)))
def verdade(pasta, quem, fig, angulos=(0, 20, 40, 60, 75), W=480, H=300, esc=12., longe=350.):
    """His left eye at rest, a point a twelfth of a millimetre; and what an eye like that measures from each side: the pupil's outline and the iris', in thousandths of the picture's truth."""
    d = abre(os.path.join(pasta, f'pele-{quem}.js')); D = PESSOAS[quem]; o = d['olho']['e']; r = o['r'] * 1000; V = (pontos(d) - np.array(o['c'])) * 1000; f = _b(d['niveis'][0]['i'], '<u4').reshape(-1, 3); K = lib(); W2 = 1200
    N = np.zeros_like(V); a = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); [np.add.at(N, f[:, k], a) for k in range(3)]; _, u = np.unique(np.round(V * 200).astype(int), axis=0, return_inverse=True); S = np.zeros((u.max() + 1, 3)); np.add.at(S, u.ravel(), N); N = S[u.ravel()]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    al = np.tile(np.array([.42, .27, .19] if quem == 'pai' else [.58, .40, .32]), (len(V), 1)); T = []; olho = lambda pup: K.olho(_fp(np.eye(3)), _fp([r, D['iris'], CORNEA['rc'], CORNEA['fundo'], CORNEA['cone'], pup, CORNEA['agua'], CORNEA['borda']]))
    def foto(g, w, h, e, dist, ss, tomba=0.):
        a = math.radians(g); z = np.array([math.sin(a) * math.cos(tomba), math.sin(tomba), math.cos(a) * math.cos(tomba)]); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); s, q = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); K.foto(_fp(np.concatenate([z * dist, x, np.cross(z, x), z])), f_(e * dist), i_(w), i_(h), i_(ss), _fp(fig), i_(len(fig)), f_(PUP), _fp_(s), _fp_(q)); return s, q
    for luz in LUZES.values():
        olho(2.3 if luz['lampada'][5] else 1.5); K.pele(_fp(V), l_(len(V)), _ip(f), l_(len(f)), _fp(al)); a, b = (math.radians(x) for x in luz['lampada'][:2]); K.luz(_fp([math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a), *luz['lampada'][2:]]), _fp(luz['ceu'])); s = np.zeros((160, 160, 3), np.float32)
        K.acende(_fp(N), l_(len(V)), _fp(D['branco']), f_(45), i_(256), i_(16), _fp_(s)); K.naIris(l_(4000000 if luz['lampada'][5] else 0), l_(6000000), _fp_(s)); T.append(np.concatenate([srgb(np.clip(foto(g, W, H, esc, longe, 3, .03)[0] * 1.5 * math.pi, 0, 1)) for g in angulos], 1))
    # (and bare of lids, from afar: what each side of it measures)
    K.pele(_fp(V), l_(len(V)), _ip(f), l_(0), _fp(al)); olho(1.9); print(f'{quem}: a pupila e a íris de lado, sem pálpebras (0,99·cos(g/1,12): a regra de que me lembrava, sem os 5 graus que são do eixo da vista)')
    for g in angulos:
        q = foto(g, W2, W2, 30., 900., 1)[1]; m = lambda k: (lambda y, x: ((x.min() - W2 / 2) / 30, (x.max() + 1 - W2 / 2) / 30, (y.max() + 1 - y.min()) / 30))(*np.nonzero(np.isin(q, k))); p, i = m((4,)), m((3, 4))
        print(f'  {g:2d} graus: pupila {p[1] - p[0]:.2f} × {p[2]:.2f} mm = {(p[1] - p[0]) / p[2]:.3f} (a regra: {.99 * math.cos(math.radians(g / 1.12)):.3f}); íris {i[1] - i[0]:.2f} × {i[2]:.2f} = {(i[1] - i[0]) / i[2]:.3f}; cor dos dois lados {p[0] - i[0]:.2f} e {i[1] - p[1]:.2f} mm; o meio da pupila a {abs(p[0] + p[1] - i[0] - i[1]) / i[2] * 100:.0f} em cem do raio')
    return np.concatenate(T)


def main(pasta, quens, para, folha=False, so_verdade=False):
    F = []; os.makedirs(para, exist_ok=True)
    for q in quens:
        t0 = time.time(); D = PESSOAS[q]; c, h = iris(D)
        if so_verdade: p = os.path.join(para, f'verdade-{q}.png'); Image.fromarray(np.round(verdade(pasta, q, c) * 255).astype('u1')).save(p); print(f'{p}, {time.time() - t0:.0f} s'); continue
        d = abre(os.path.join(pasta, f'pele-{q}.js')); T = gotas(d['olho']['e']['r'] * 1000, D['iris']); assert T.max() < GOTA, f'a beam on the iris is brighter than the picture can say: {T.max():.2f}'; b = poe_gotas(branco(D), T); url = lambda x: 'data:image/png;base64,' + base64.b64encode(x).decode()
        a = dict(iris=url(png(np.concatenate([c, .12 + .88 * h[..., None]], -1), 1)), branca=url(png(b)), pup=PUP, gota=GOTA, cornea=CORNEA, **palpebras(pasta, q), **{k: D[k] for k in ('branco', 'fogo', 'canto', 'beira', 'veias', 'ambar', 'arco', 'agua', 'pupila', 'olhar')}, iris_r=D['iris']); s = f'window.__GP.pacote({json.dumps("olho:" + q)}, {json.dumps(a)});\n'
        p = os.path.join(para, f'olho-{q}.js'); open(p + '.t', 'w').write(s); os.replace(p + '.t', p); print(f'{p}: {len(s) / 1e6:.2f} MB, {time.time() - t0:.1f} s'); ve = lambda m, cor=0: np.asarray(Image.open(io.BytesIO(png(m, cor))).convert('RGB')); F.append(np.concatenate([ve(c * 2.2, 1), ve(np.repeat(h[..., None], 3, -1)), ve(b[..., :3]), ve(np.repeat(b[..., 3:], 3, -1))], 1))
    if folha and F: Image.fromarray(np.concatenate(F, 0)).save(os.path.join(para, 'olho-folha.png'))


if __name__ == '__main__':
    A = sys.argv[1:]; para = A.pop(A.index('--para') + 1) if '--para' in A else None; N = [x for x in A if not x.startswith('--')]; main(N[0], N[1:] or list(PESSOAS), para or N[0], '--folha' in A, '--verdade' in A)
