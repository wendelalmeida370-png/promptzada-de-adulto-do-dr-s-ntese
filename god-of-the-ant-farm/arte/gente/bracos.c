/* bracos.c: what the mesh of the arms asks of mao.c beyond what malha.c asks of any sculpture (bracos.py builds it after mao.c). Millimetres, from the wrist. */

/* from a place inside a finger out to that finger's own skin, its neighbours away: two fingers pressed together are one body to the field, and a way out of one went on through the other */
void raios_dedo(long f, const F *p, const F *u, long n, F ate, F *t) {
  for (long i = 0; i < n; i++) { const F *a = p + 3 * i, *w = u + 3 * i; Dedo D; F s = 0, a0 = 0; t[i] = -1; dedo((int)f, a[0], a[1], a[2], &D); if (D.d > 0) { t[i] = 0; continue; }
    F d0 = D.d; while (s < ate) { F s1 = s + mx(mn(-d0 * .7f, 3), .12f); dedo((int)f, a[0] + s1 * w[0], a[1] + s1 * w[1], a[2] + s1 * w[2], &D); if (D.d > 0) { F lo = s, hi = s1; for (int k = 0; k < 14; k++) { F m = .5f * (lo + hi); dedo((int)f, a[0] + m * w[0], a[1] + m * w[1], a[2] + m * w[2], &D); if (D.d > 0) hi = m; else lo = m; } t[i] = .5f * (lo + hi); break; } s = s1; d0 = D.d; } (void)a0; }
}
/* the free edge of the skin from the thumb to the index, as the python set it; the last: the place in the hand it all comes from */
void le_teia(F *t) { memcpy(t, TEIA, sizeof TEIA); }
