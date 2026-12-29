/* texture baking helpers. gcc -O3 -march=native -ffast-math -shared -fPIC -o libbake.so bake.c -lm */
#include <math.h>
#include <stdlib.h>
/* fills triangles given in texture space (u right, v up, 0..1) with values interpolated from the corners */
void uvfill(int S, int nt, const float *uv, const float *at, int k, float *out, float *cov, float grow) {
  for (int t = 0; t < nt; t++) { const float *p = uv + 6 * t; float x[3], y[3]; for (int i = 0; i < 3; i++) { x[i] = p[2*i] * S - .5f; y[i] = (1 - p[2*i+1]) * S - .5f; }
    float A = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0]); if (fabsf(A) < 1e-9f) continue; float e[3]; for (int i = 0; i < 3; i++) { int a = (i+1)%3, b = (i+2)%3; e[i] = grow * hypotf(x[b]-x[a], y[b]-y[a]) / fabsf(A); }
    int x0 = floorf(fminf(x[0], fminf(x[1], x[2])) - grow), x1 = ceilf(fmaxf(x[0], fmaxf(x[1], x[2])) + grow), y0 = floorf(fminf(y[0], fminf(y[1], y[2])) - grow), y1 = ceilf(fmaxf(y[0], fmaxf(y[1], y[2])) + grow); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > S-1) x1 = S-1; if (y1 > S-1) y1 = S-1;
    for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++) { float b0 = ((x[1]-i)*(y[2]-j) - (x[2]-i)*(y[1]-j)) / A, b1 = ((x[2]-i)*(y[0]-j) - (x[0]-i)*(y[2]-j)) / A, b2 = 1 - b0 - b1; if (b0 < -e[0] || b1 < -e[1] || b2 < -e[2]) continue; float in = fminf(b0, fminf(b1, b2)) >= -1e-5f ? 2 : 1; long q = (long)j * S + i; if (cov[q] >= in) continue; cov[q] = in;
      for (int c = 0; c < k; c++) out[q*k+c] = b0 * at[(3*t)*k+c] + b1 * at[(3*t+1)*k+c] + b2 * at[(3*t+2)*k+c]; } } }
void dilate(int S, int k, float *im, float *cov, int it) { float *c2 = malloc(sizeof(float) * S * S);
  for (int n = 0; n < it; n++) { for (long q = 0; q < (long)S*S; q++) c2[q] = cov[q];
    for (int j = 0; j < S; j++) for (int i = 0; i < S; i++) { long q = (long)j*S+i; if (cov[q] > 0) continue; int m = 0; float a[16] = {0}; for (int d = 0; d < 9; d++) { int x = i + d%3 - 1, y = j + d/3 - 1; if (x < 0 || y < 0 || x >= S || y >= S) continue; long r = (long)y*S+x; if (cov[r] > 0) { m++; for (int c = 0; c < k; c++) a[c] += im[r*k+c]; } } if (m) { for (int c = 0; c < k; c++) im[q*k+c] = a[c] / m; c2[q] = .5; } }
    for (long q = 0; q < (long)S*S; q++) cov[q] = c2[q]; } free(c2); }
/* share of the sky each point sees. dirs = nd directions with weights (x,y,z,w); occluders farther than maxd count less */
void ao(int nv, const float *v, const float *n, int nt, const int *tri, const float *tv, int nd, const float *dirs, int R, float bias, float maxd, float *out) {
  float *ws = calloc(nv, 4), *z = malloc(4L * R * R); for (int i = 0; i < nv; i++) out[i] = 0;
  for (int q = 0; q < nd; q++) { const float *d = dirs + 4*q; float a[3] = {0, 0, 0}, b[3]; a[fabsf(d[0]) < .7f ? 0 : 1] = 1; float s = a[0]*d[0] + a[1]*d[1] + a[2]*d[2]; for (int k = 0; k < 3; k++) a[k] -= s * d[k]; s = sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]); for (int k = 0; k < 3; k++) a[k] /= s; b[0] = d[1]*a[2]-d[2]*a[1]; b[1] = d[2]*a[0]-d[0]*a[2]; b[2] = d[0]*a[1]-d[1]*a[0];
    float lo[2] = {1e9, 1e9}, hi[2] = {-1e9, -1e9}; for (int i = 0; i < nv; i++) { float x = v[3*i]*a[0]+v[3*i+1]*a[1]+v[3*i+2]*a[2], y = v[3*i]*b[0]+v[3*i+1]*b[1]+v[3*i+2]*b[2]; if (x < lo[0]) lo[0] = x; if (x > hi[0]) hi[0] = x; if (y < lo[1]) lo[1] = y; if (y > hi[1]) hi[1] = y; }
    float sc = (R - 4) / fmaxf(hi[0]-lo[0], hi[1]-lo[1]); for (long i = 0; i < (long)R*R; i++) z[i] = -1e9;
    for (int t = 0; t < nt; t++) { float x[3], y[3], w[3]; for (int i = 0; i < 3; i++) { const float *p = tv + 3*tri[3*t+i]; x[i] = ((p[0]*a[0]+p[1]*a[1]+p[2]*a[2]) - lo[0]) * sc + 2; y[i] = ((p[0]*b[0]+p[1]*b[1]+p[2]*b[2]) - lo[1]) * sc + 2; w[i] = p[0]*d[0]+p[1]*d[1]+p[2]*d[2]; }
      float A = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0]); if (fabsf(A) < 1e-9f) continue; int x0 = ceilf(fminf(x[0], fminf(x[1], x[2]))), x1 = floorf(fmaxf(x[0], fmaxf(x[1], x[2]))), y0 = ceilf(fminf(y[0], fminf(y[1], y[2]))), y1 = floorf(fmaxf(y[0], fmaxf(y[1], y[2]))); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > R-1) x1 = R-1; if (y1 > R-1) y1 = R-1;
      for (int j = y0; j <= y1; j++) for (int i = x0; i <= x1; i++) { float b0 = ((x[1]-i)*(y[2]-j) - (x[2]-i)*(y[1]-j)) / A, b1 = ((x[2]-i)*(y[0]-j) - (x[0]-i)*(y[2]-j)) / A, b2 = 1-b0-b1; if (b0 < 0 || b1 < 0 || b2 < 0) continue; float h = b0*w[0]+b1*w[1]+b2*w[2]; if (h > z[(long)j*R+i]) z[(long)j*R+i] = h; } }
    for (int i = 0; i < nv; i++) { float c = n[3*i]*d[0]+n[3*i+1]*d[1]+n[3*i+2]*d[2]; if (c <= 0) continue; float x = ((v[3*i]*a[0]+v[3*i+1]*a[1]+v[3*i+2]*a[2]) - lo[0]) * sc + 2, y = ((v[3*i]*b[0]+v[3*i+1]*b[1]+v[3*i+2]*b[2]) - lo[1]) * sc + 2, h = v[3*i]*d[0]+v[3*i+1]*d[1]+v[3*i+2]*d[2]; int X = x + .5f, Y = y + .5f; if (X < 0 || Y < 0 || X >= R || Y >= R) continue; float g = z[(long)Y*R+X] - h, vis = g < bias ? 1 : g > maxd ? 1 : fminf(1, .0f + (g / maxd) * (g / maxd)); out[i] += c * d[3] * vis; ws[i] += c * d[3]; } }
  for (int i = 0; i < nv; i++) out[i] = ws[i] > 0 ? out[i] / ws[i] : 1; free(ws); free(z); }
