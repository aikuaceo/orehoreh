/* Small XPBD cloth solver for garments on a body given as a signed distance grid. gcc -O3 -march=native -shared -fPIC -o libsim.so sim.c -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int nx, ny, nz; double o[3], h; const float *d; } Grid;   /* distance (m), index x + nx*(y + ny*z) */
static double sdf(const Grid *g, const double *p, double *n) {
  double f[3]; int i[3]; const int N[3] = {g->nx, g->ny, g->nz};
  for (int k = 0; k < 3; k++) { double a = (p[k] - g->o[k]) / g->h; if (a < 0) a = 0; if (a > N[k] - 1.001) a = N[k] - 1.001; i[k] = (int)a; f[k] = a - i[k]; }
  double c[8]; for (int q = 0; q < 8; q++) c[q] = g->d[(i[0] + (q & 1)) + (long)g->nx * ((i[1] + ((q >> 1) & 1)) + (long)g->ny * (i[2] + (q >> 2)))];
  double x = f[0], y = f[1], z = f[2];
  double a00 = c[0] + (c[1] - c[0]) * x, a10 = c[2] + (c[3] - c[2]) * x, a01 = c[4] + (c[5] - c[4]) * x, a11 = c[6] + (c[7] - c[6]) * x, b0 = a00 + (a10 - a00) * y, b1 = a01 + (a11 - a01) * y;
  if (n) {
    double gx = ((c[1] - c[0]) * (1 - y) + (c[3] - c[2]) * y) * (1 - z) + ((c[5] - c[4]) * (1 - y) + (c[7] - c[6]) * y) * z, gy = (a10 - a00) * (1 - z) + (a11 - a01) * z, gz = b1 - b0, l = sqrt(gx * gx + gy * gy + gz * gz) + 1e-12;
    n[0] = gx / l; n[1] = gy / l; n[2] = gz / l; }
  return b0 + (b1 - b0) * z;
}
/* x (n,3) in/out; w inverse mass; edges (m,2), rest, comp (compliance), low = share of the stiffness against being pushed together; tri (k,3) for nothing but air drag is left out */
int drape(int n, double *x, const double *w, int m, const int *e, const double *rest, const double *comp, const double *low, int nx, int ny, int nz, const double *go, double gh, const float *gd, double skin, double mu,
          double grav, int frames, int sub, double damp, double thick, const double *target, const double *tw, unsigned seed) {
  Grid g = {nx, ny, nz, {go[0], go[1], go[2]}, gh, gd}; double *v = calloc(3 * n, 8), *p = malloc(24 * n), dt = 1. / 60 / sub; int H = 1 << 17, *head = malloc(4 * H), *next = malloc(4 * n);
  for (int fr = 0; fr < frames; fr++) for (int s = 0; s < sub; s++) {
    memcpy(p, x, 24 * n); double kd = exp(-damp * dt);
    for (int i = 0; i < n; i++) if (w[i] > 0) { for (int k = 0; k < 3; k++) { v[3*i+k] *= kd; if (k == 1) v[3*i+1] -= grav * dt; x[3*i+k] += v[3*i+k] * dt; } }
    for (int c0 = 0; c0 < m; c0++) { int c = (fr * sub + s) & 1 ? m - 1 - c0 : c0; int a = e[2*c], b = e[2*c+1]; double W = w[a] + w[b]; if (W <= 0) continue; double d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[3*a+k] - x[3*b+k]; l += d[k] * d[k]; } l = sqrt(l) + 1e-12; double C = l - rest[c], al = comp[c] / (dt * dt); if (C < 0) al = al / low[c]; double q = -C / (W + al) / l; for (int k = 0; k < 3; k++) { x[3*a+k] += w[a] * q * d[k]; x[3*b+k] -= w[b] * q * d[k]; } }
    if (thick > 0 && (s & 1)) {      /* cloth against itself */
      double ih = 1 / (thick * 1.02); for (int i = 0; i < H; i++) head[i] = -1;
      for (int i = 0; i < n; i++) { long a = floor(x[3*i] * ih), b = floor(x[3*i+1] * ih), c = floor(x[3*i+2] * ih); unsigned h = (unsigned)(a * 73856093L ^ b * 19349663L ^ c * 83492791L) & (H - 1); next[i] = head[h]; head[h] = i; }
      for (int i = 0; i < n; i++) { long a = floor(x[3*i] * ih), b = floor(x[3*i+1] * ih), c = floor(x[3*i+2] * ih);
        for (int q = 0; q < 27; q++) { unsigned h = (unsigned)((a + q % 3 - 1) * 73856093L ^ (b + (q / 3) % 3 - 1) * 19349663L ^ (c + q / 9 - 1) * 83492791L) & (H - 1);
          for (int j = head[h]; j >= 0; j = next[j]) if (j > i) { double W = w[i] + w[j]; if (W <= 0) continue; double d[3], l = 0; for (int k = 0; k < 3; k++) { d[k] = x[3*i+k] - x[3*j+k]; l += d[k] * d[k]; } if (l > thick * thick || l < 1e-14) continue;
            double r = 0; for (int k = 0; k < 3; k++) { double u = target[3*i+k] - target[3*j+k]; r += u * u; } if (r < 4 * thick * thick) continue;      /* neighbours in the cloth */
            l = sqrt(l); double z = .5 * (thick - l) / W / l; for (int k = 0; k < 3; k++) { x[3*i+k] += w[i] * z * d[k]; x[3*j+k] -= w[j] * z * d[k]; } } } } }
    for (int i = 0; i < n; i++) if (w[i] > 0) {
      if (tw[i] > 0) for (int k = 0; k < 3; k++) x[3*i+k] += (target[3*i+k] - x[3*i+k]) * (1 - exp(-tw[i] * dt));
      double nn[3], d = sdf(&g, x + 3 * i, nn); if (d < skin) { double c = skin - d; if (c > .02) c = .02; for (int k = 0; k < 3; k++) x[3*i+k] += nn[k] * c; double t[3], dn = 0; for (int k = 0; k < 3; k++) { t[k] = x[3*i+k] - p[3*i+k]; dn += t[k] * nn[k]; } double tl = 0; for (int k = 0; k < 3; k++) { t[k] -= dn * nn[k]; tl += t[k] * t[k]; } tl = sqrt(tl) + 1e-12; double f = mu * c / tl; if (f > 1) f = 1; f = f * .7 + .3 * mu; if (f > 1) f = 1; for (int k = 0; k < 3; k++) x[3*i+k] -= t[k] * f; } }
    for (int i = 0; i < 3 * n; i++) { v[i] = (x[i] - p[i]) / dt; double vm = 3.; if (v[i] > vm) v[i] = vm; if (v[i] < -vm) v[i] = -vm; }
  }
  free(v); free(p); free(head); free(next); return 0;
}
