/* malha.c: what the mesh of the game asks of the sculpture (malha.py builds it after cabeca.c, so the field is the very same one): the skin
   alone — without hair, cloth or globe —, the bent frame where the eye, the mouth and the ear are written, rays, and the bakes. Millimetres. */

/* where a point falls in the frame of the numbers (the head unturned, unbent, of the size of the master) */
void dobra(const F *p, long n, F *o) { for (long i = 0; i < n; i++) { DOBRA = o + 3 * i; campo_(p[3 * i], p[3 * i + 1], p[3 * i + 2], 0); } DOBRA = 0; }
void modos(long so_pele, long sem_globo) { SO_PELE = so_pele; SEM_GLOBO = sem_globo; }
void tabela(long i, const F *x, long n, F *y) { for (long k = 0; k < n; k++) y[k] = tb(i, x[k]); }

/* along a way from each point: the first place where the field turns from out to in (sinal 1) or from in to out (-1); -1 when it never does */
void raios(const F *p, const F *u, long n, F ate, F passo, long sinal, F *t) {
#pragma omp parallel for schedule(dynamic, 64) num_threads(2)
  for (long i = 0; i < n; i++) { const F *a = p + 3 * i, *w = u + 3 * i; F s = 0, d0 = sinal * campo_(a[0], a[1], a[2], 0), r = -1; if (d0 < 0) { t[i] = 0; continue; }
    while (s < ate) { F h = mx(mn(d0 * .6f, 3), passo), s1 = s + h, d1 = sinal * campo_(a[0] + s1 * w[0], a[1] + s1 * w[1], a[2] + s1 * w[2], 0);
      if (d1 < 0) { F lo = s, hi = s1; for (int k = 0; k < 14; k++) { F m = (lo + hi) / 2; if (sinal * campo_(a[0] + m * w[0], a[1] + m * w[1], a[2] + m * w[2], 0) < 0) hi = m; else lo = m; } r = (lo + hi) / 2; break; }
      s = s1; d0 = d1; } t[i] = r; }
}

/* a point laid on the skin along its own way out (so that it keeps its place over the mesh): the bakes look there. ate: how far it may go */
void prumo(F *p, const F *n, long np, F ate, F *g) {
#pragma omp parallel for schedule(dynamic, 256) num_threads(2)
  for (long i = 0; i < np; i++) { F *q = p + 3 * i; const F *w = n + 3 * i; F s = 0, d = campo_(q[0], q[1], q[2], 0); 
    F lo = 0, hi = 0, dl = d, dh = d; F dir = d > 0 ? -1 : 1; int ok = 0; for (F h = .06f; h < ate; h *= 1.5f) { hi = dir * h; dh = campo_(q[0] + hi * w[0], q[1] + hi * w[1], q[2] + hi * w[2], 0); if ((dh > 0) != (d > 0)) { ok = 1; break; } lo = hi; dl = dh; }
    if (ok) { for (int k = 0; k < 7; k++) { F m = lo + (hi - lo) * cl(dl / (dl - dh), .1f, .9f), dm = campo_(q[0] + m * w[0], q[1] + m * w[1], q[2] + m * w[2], 0); if ((dm > 0) == (dl > 0)) { lo = m; dl = dm; } else { hi = m; dh = dm; } } s = lo + (hi - lo) * cl(dl / (dl - dh), 0, 1); }
    for (int k = 0; k < 3; k++) q[k] += s * w[k]; grad(q, .16f, g + 3 * i); if (!ok) g[3 * i] = NAN; }
}

/* the skin's own numbers at a point: the mean curvature (1/mm, + where it swells), the fine hollow (0..1), how much flesh there is behind (mm) */
void medidas(const F *p, const F *n, long np, F *o) {
#pragma omp parallel for schedule(dynamic, 128) num_threads(2)
  for (long i = 0; i < np; i++) { const F *q = p + 3 * i, *w = n + 3 * i; F h = .8f, d0 = campo_(q[0], q[1], q[2], 0), L = 0, G = 0;
    for (int k = 0; k < 3; k++) { F a[3] = {q[0], q[1], q[2]}, b[3] = {q[0], q[1], q[2]}; a[k] += h; b[k] -= h; F da = campo_(a[0], a[1], a[2], 0), db = campo_(b[0], b[1], b[2], 0); L += (da + db - 2 * d0) / (h * h); G += (da - db) * (da - db) / (4 * h * h); }
    G = sqrtf(mx(G, 1e-4f)); /* (the field's own second way along the normal is not curvature: taken out) */
    { F a = campo_(q[0] + h * w[0], q[1] + h * w[1], q[2] + h * w[2], 0), b = campo_(q[0] - h * w[0], q[1] - h * w[1], q[2] - h * w[2], 0); L -= (a + b - 2 * d0) / (h * h); }
    o[3 * i] = .5f * L / G;
    F c = 0, pe = 0; static const F H[4] = {.5f, 1.f, 2.f, 3.5f}, W[4] = {.8f, 1.f, .8f, .5f}; for (int k = 0; k < 4; k++) { F d = campo_(q[0] + H[k] * w[0], q[1] + H[k] * w[1], q[2] + H[k] * w[2], 0) / mx(G, .3f); c += W[k] * cl(1 - d / H[k], 0, 1); pe += W[k]; } o[3 * i + 1] = c / pe;
    /* the flesh: straight in and four ways leaning, the harmonic middle (light goes out by the thinnest) */
    F u[3] = {fabsf(w[1]) > .8f ? 1.f : 0.f, fabsf(w[1]) > .8f ? 0.f : 1.f, 0}, a[3] = {w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]}; F l = len3(a[0], a[1], a[2]); for (int k = 0; k < 3; k++) a[k] /= l; F b[3] = {w[1] * a[2] - w[2] * a[1], w[2] * a[0] - w[0] * a[2], w[0] * a[1] - w[1] * a[0]}, soma = 0;
    for (int k = 0; k < 7; k++) { F t = k ? .62f : 0, f = k * 1.0472f, v[3]; for (int j = 0; j < 3; j++) v[j] = -w[j] * cosf(t) + sinf(t) * (cosf(f) * a[j] + sinf(f) * b[j]); F s = .8f; for (int it = 0; it < 60 && s < 40; it++) { F d = campo_(q[0] + s * v[0], q[1] + s * v[1], q[2] + s * v[2], 0); if (d > -.02f) break; s += mx(-d * .7f, .25f); } soma += 1 / mn(s, 40); }
    o[3 * i + 2] = 7 / soma; }
}

/* the sky each point sees: a pile of pictures of depth, one a direction, of the mesh itself (barro.c's way). O: seen part, weighted by the cosine; B: the way most of it comes from */
static void risca(const F *S, const int *f, long nf, long r, F *Z) {
  for (long t = 0; t < nf; t++) { const F *a = S + 3 * f[3 * t], *b = S + 3 * f[3 * t + 1], *c = S + 3 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (!(fabsf(q) > 1e-7f)) continue; q = 1 / q;
    F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > r - 1 ? r - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > r - 1 ? r - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-5f || v < -1e-5f || u + v > 1.00001f) continue; F z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]); long k = j * r + i; if (z < Z[k]) Z[k] = z; } }
}
void ceu(const F *V, long nv, const int *f, long nf, const F *P_, const F *N, long np, const F *D, long nd, long res, const F *centro, F R, F folga, F *O) {
  memset(O, 0, np * sizeof(F)); F *W = calloc(np, sizeof(F));
#pragma omp parallel num_threads(2)
  { F *S = malloc(3 * nv * sizeof(F)), *Z = malloc(res * res * sizeof(F)), *o = calloc(np, sizeof(F)), *wt = calloc(np, sizeof(F));
#pragma omp for schedule(dynamic, 4)
    for (long d = 0; d < nd; d++) { const F *L = D + 3 * d; F ux = fabsf(L[1]) > .9f ? 1 : 0, uy = ux ? 0 : 1, a[3] = {uy * L[2], -ux * L[2], ux * L[1] - uy * L[0]}, l = 1 / len3(a[0], a[1], a[2]); a[0] *= l; a[1] *= l; a[2] *= l; F b[3] = {L[1] * a[2] - L[2] * a[1], L[2] * a[0] - L[0] * a[2], L[0] * a[1] - L[1] * a[0]}, e = res * .5f / R;
      for (long k = 0; k < res * res; k++) Z[k] = 1e30f;
#define PX(p, S) { F x = (p)[0] - centro[0], y = (p)[1] - centro[1], z = (p)[2] - centro[2]; (S)[0] = (x * a[0] + y * a[1] + z * a[2]) * e + res * .5f; (S)[1] = (x * b[0] + y * b[1] + z * b[2]) * e + res * .5f; (S)[2] = -(x * L[0] + y * L[1] + z * L[2]); }
      for (long i = 0; i < nv; i++) PX(V + 3 * i, S + 3 * i) risca(S, f, nf, res, Z);
      for (long i = 0; i < np; i++) { const F *n = N + 3 * i; F c = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]; if (c <= .01f) continue; wt[i] += c; F q[3], k = folga * (1.3f - c) * 1.5f, p[3] = {P_[3 * i] + n[0] * k, P_[3 * i + 1] + n[1] * k, P_[3 * i + 2] + n[2] * k}; PX(p, q) q[0] -= .5f; q[1] -= .5f; F z = q[2] - folga * .5f; long X = (long)floorf(q[0]), Y = (long)floorf(q[1]); F fx = q[0] - X, fy = q[1] - Y, m = 0;
        for (int g = 0; g < 4; g++) { long xx = X + (g & 1), yy = Y + (g >> 1); F w = ((g & 1) ? fx : 1 - fx) * ((g >> 1) ? fy : 1 - fy); m += w * ((xx < 0 || yy < 0 || xx >= res || yy >= res || Z[yy * res + xx] >= z) ? 1 : 0); } o[i] += c * m; } }
#pragma omp critical
    { for (long i = 0; i < np; i++) { O[i] += o[i]; W[i] += wt[i]; } } free(S); free(Z); free(o); free(wt); }
  for (long i = 0; i < np; i++) O[i] /= mx(W[i], 1e-6f); free(W);
}
/* the triangles of the uv into a picture: which triangle and where in it (u, v); a point outside all is -1 */
void tinta(const F *uv, const int *f, long nf, long r, int *T, F *B) {
  for (long k = 0; k < r * r; k++) T[k] = -1;
  for (long t = 0; t < nf; t++) { const F *a = uv + 2 * f[3 * t], *b = uv + 2 * f[3 * t + 1], *c = uv + 2 * f[3 * t + 2]; F bx = b[0] - a[0], by = b[1] - a[1], cx = c[0] - a[0], cy = c[1] - a[1], q = bx * cy - by * cx; if (fabsf(q) < 1e-9f) continue; q = 1 / q; F x0 = mn(a[0], mn(b[0], c[0])), x1 = mx(a[0], mx(b[0], c[0])), y0 = mn(a[1], mn(b[1], c[1])), y1 = mx(a[1], mx(b[1], c[1])); long i0 = x0 < 0 ? 0 : (long)x0, i1 = x1 > r - 1 ? r - 1 : (long)x1, j0 = y0 < 0 ? 0 : (long)y0, j1 = y1 > r - 1 ? r - 1 : (long)y1;
    for (long j = j0; j <= j1; j++) for (long i = i0; i <= i1; i++) { F dx = i + .5f - a[0], dy = j + .5f - a[1], u = (dx * cy - dy * cx) * q, v = (bx * dy - by * dx) * q; if (u < -1e-4f || v < -1e-4f || u + v > 1.0001f) continue; long k = j * r + i; T[k] = t; B[2 * k] = u; B[2 * k + 1] = v; } }
}
