// 도트 그림용 작은 렌더러(직교 투영 z-버퍼, 빛 방향 깊이 지도로 그늘과 구석 어둠 계산)
// gcc -O3 -march=native -shared -fPIC -o core.so core.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>

// v: 화면 좌표(x,y,깊이) n개, 깊이가 클수록 앞. id: 삼각형 번호(-1 빈 곳), bary: 무게중심 좌표 2개
void raster(const float *v, const int *tri, int nt, int W, int H, float *z, int *id, float *bary) {
  for (int t = 0; t < nt; t++) {
    const float *a = v + 3 * tri[3 * t], *b = v + 3 * tri[3 * t + 1], *c = v + 3 * tri[3 * t + 2];
    float area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    if (fabsf(area) < 1e-9f) continue;
    float ia = 1.f / area;
    float mnx = fminf(a[0], fminf(b[0], c[0])), mxx = fmaxf(a[0], fmaxf(b[0], c[0]));
    float mny = fminf(a[1], fminf(b[1], c[1])), mxy = fmaxf(a[1], fmaxf(b[1], c[1]));
    int x0 = (int)floorf(mnx - .5f), x1 = (int)ceilf(mxx - .5f), y0 = (int)floorf(mny - .5f), y1 = (int)ceilf(mxy - .5f);
    if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > W - 1) x1 = W - 1; if (y1 > H - 1) y1 = H - 1;
    for (int y = y0; y <= y1; y++) {
      float py = y + .5f;
      for (int x = x0; x <= x1; x++) {
        float px = x + .5f;
        float w0 = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) * ia;
        float w1 = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) * ia;
        float w2 = 1.f - w0 - w1;
        if (w0 < -1e-5f || w1 < -1e-5f || w2 < -1e-5f) continue;
        float d = w0 * a[2] + w1 * b[2] + w2 * c[2];
        int k = y * W + x;
        if (d > z[k]) { z[k] = d; if (id) id[k] = t; if (bary) { bary[2 * k] = w0; bary[2 * k + 1] = w1; } }
      }
    }
  }
}

static void basis(const float *d, float *u, float *w) {
  float a[3] = {0, 0, 1}; if (fabsf(d[2]) > .9f) { a[0] = 1; a[2] = 0; }
  u[0] = a[1] * d[2] - a[2] * d[1]; u[1] = a[2] * d[0] - a[0] * d[2]; u[2] = a[0] * d[1] - a[1] * d[0];
  float l = 1.f / sqrtf(u[0] * u[0] + u[1] * u[1] + u[2] * u[2]); u[0] *= l; u[1] *= l; u[2] *= l;
  w[0] = d[1] * u[2] - d[2] * u[1]; w[1] = d[2] * u[0] - d[0] * u[2]; w[2] = d[0] * u[1] - d[1] * u[0];
}

// 점 P(법선 N)에서 방향마다 하늘이 보이는지 재어 가중 평균을 낸다. cosw=1 이면 법선과의 각으로 가중, 0 이면 그대로
void occl(const float *P, const float *N, int n, const float *dirs, int K, const float *V, int nv, const int *tri, int nt, float res, float bias, int cosw, float *out) {
  float *acc = calloc(n, sizeof(float)), *wt = calloc(n, sizeof(float)), *pv = malloc(sizeof(float) * 3 * nv);
  for (int k = 0; k < K; k++) {
    const float *d = dirs + 3 * k; float u[3], w[3]; basis(d, u, w);
    float mnx = 1e9f, mny = 1e9f, mxx = -1e9f, mxy = -1e9f;
    for (int i = 0; i < nv; i++) { const float *p = V + 3 * i;
      float x = (p[0] * u[0] + p[1] * u[1] + p[2] * u[2]) * res, y = (p[0] * w[0] + p[1] * w[1] + p[2] * w[2]) * res;
      pv[3 * i] = x; pv[3 * i + 1] = y; pv[3 * i + 2] = p[0] * d[0] + p[1] * d[1] + p[2] * d[2];
      if (x < mnx) mnx = x; if (x > mxx) mxx = x; if (y < mny) mny = y; if (y > mxy) mxy = y; }
    int W = (int)ceilf(mxx - mnx) + 4, H = (int)ceilf(mxy - mny) + 4;
    for (int i = 0; i < nv; i++) { pv[3 * i] -= mnx - 2; pv[3 * i + 1] -= mny - 2; }
    float *z = malloc(sizeof(float) * W * H); for (int i = 0; i < W * H; i++) z[i] = -1e9f;
    raster(pv, tri, nt, W, H, z, 0, 0);
    for (int i = 0; i < n; i++) { const float *p = P + 3 * i, *q = N + 3 * i;
      float c = q[0] * d[0] + q[1] * d[1] + q[2] * d[2]; float ww = cosw ? c : 1.f; if (cosw && c <= .02f) continue;
      float a = p[0] + q[0] * bias, b = p[1] + q[1] * bias, e = p[2] + q[2] * bias;
      float x = (a * u[0] + b * u[1] + e * u[2]) * res - mnx + 2, y = (a * w[0] + b * w[1] + e * w[2]) * res - mny + 2, dd = a * d[0] + b * d[1] + e * d[2];
      int ix = (int)floorf(x), iy = (int)floorf(y); wt[i] += ww;
      if (ix < 0 || iy < 0 || ix >= W || iy >= H || z[iy * W + ix] <= dd + bias * .6f) acc[i] += ww; }
    free(z);
  }
  for (int i = 0; i < n; i++) out[i] = wt[i] > 0 ? acc[i] / wt[i] : 1.f;
  free(acc); free(wt); free(pv);
}
