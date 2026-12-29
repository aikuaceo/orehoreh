// ao.c — 빛 가림: 텍스처 칸마다 반구로 광선을 쏘아 dist 안에서 막히는 비율을 잰다(상자 나무 BVH). 블렌더 없이 한 대에 셈 몇 초.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o ../../art/vehicles/cache/ao.so ao.c -lm
#include <math.h>
#include <stdlib.h>
typedef struct { float lo[3], hi[3]; int a, n; } Node;
typedef struct { float v[3], e[3], f[3]; } Tri;
static float *CE; static const float *TT; static int *ID; static Node *ND; static int NN;
static void bounds(int a, int n, float *lo, float *hi) {
  for (int k = 0; k < 3; k++) lo[k] = 1e30f, hi[k] = -1e30f;
  for (int i = a; i < a + n; i++) { const float *t = TT + 9 * ID[i]; for (int j = 0; j < 9; j++) { int k = j % 3; if (t[j] < lo[k]) lo[k] = t[j]; if (t[j] > hi[k]) hi[k] = t[j]; } }
}
static float area(const float *lo, const float *hi) { float x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2]; return x < 0 ? 0 : x * y + y * z + z * x; }
static void build(int me, int a, int n, int depth) {
  Node *q = ND + me; bounds(a, n, q->lo, q->hi); q->a = a; q->n = n; if (n <= 4 || depth > 40) return;
  float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
  for (int i = a; i < a + n; i++) for (int k = 0; k < 3; k++) { float c = CE[3 * ID[i] + k]; if (c < cl[k]) cl[k] = c; if (c > ch[k]) ch[k] = c; }
  float best = 1e30f; int bx = -1, bb = 0; enum { B = 12 };
  for (int k = 0; k < 3; k++) {
    if (ch[k] - cl[k] < 1e-6f) continue;
    float bl[B][3], bh[B][3]; int bn[B] = {0}; for (int b = 0; b < B; b++) for (int j = 0; j < 3; j++) bl[b][j] = 1e30f, bh[b][j] = -1e30f;
    float s = B * .9999f / (ch[k] - cl[k]);
    for (int i = a; i < a + n; i++) { int b = (CE[3 * ID[i] + k] - cl[k]) * s; const float *t = TT + 9 * ID[i]; bn[b]++; for (int j = 0; j < 9; j++) { int c = j % 3; if (t[j] < bl[b][c]) bl[b][c] = t[j]; if (t[j] > bh[b][c]) bh[b][c] = t[j]; } }
    float ra[B]; int rn[B]; float lo[3] = {1e30f, 1e30f, 1e30f}, hi[3] = {-1e30f, -1e30f, -1e30f}; int c = 0;
    for (int b = B - 1; b > 0; b--) { c += bn[b]; for (int j = 0; j < 3; j++) { if (bl[b][j] < lo[j]) lo[j] = bl[b][j]; if (bh[b][j] > hi[j]) hi[j] = bh[b][j]; } ra[b] = area(lo, hi); rn[b] = c; }
    for (int j = 0; j < 3; j++) lo[j] = 1e30f, hi[j] = -1e30f; c = 0;
    for (int b = 0; b < B - 1; b++) { c += bn[b]; for (int j = 0; j < 3; j++) { if (bl[b][j] < lo[j]) lo[j] = bl[b][j]; if (bh[b][j] > hi[j]) hi[j] = bh[b][j]; } if (!c || !rn[b + 1]) continue; float h = area(lo, hi) * c + ra[b + 1] * rn[b + 1]; if (h < best) best = h, bx = k, bb = b; }
  }
  if (bx < 0) return;
  float s = B * .9999f / (ch[bx] - cl[bx]); int i = a, j = a + n - 1;
  while (i <= j) { if ((int)((CE[3 * ID[i] + bx] - cl[bx]) * s) <= bb) i++; else { int t = ID[i]; ID[i] = ID[j]; ID[j] = t; j--; } }
  int m = i - a; if (m == 0 || m == n) return;
  int c = NN; NN += 2; ND[me].a = c; ND[me].n = 0; build(c, a, m, depth + 1); build(c + 1, a + m, n - m, depth + 1);
}
static int hit(const Tri *T, const float *o, const float *d, float far) {
  float iv[3]; for (int k = 0; k < 3; k++) iv[k] = 1.f / (fabsf(d[k]) < 1e-7f ? 1e-7f : d[k]);
  int st[96], sp = 0, i = 0;
  for (;;) {
    const Node *q = ND + i; float t0 = 0, t1 = far;
    for (int k = 0; k < 3; k++) { float a = (q->lo[k] - o[k]) * iv[k], b = (q->hi[k] - o[k]) * iv[k]; float l = a < b ? a : b, h = a < b ? b : a; if (l > t0) t0 = l; if (h < t1) t1 = h; }
    if (t0 <= t1 * 1.00001f) {
      if (q->n) for (int j = q->a; j < q->a + q->n; j++) {
        const Tri *t = T + j; float px = d[1] * t->f[2] - d[2] * t->f[1], py = d[2] * t->f[0] - d[0] * t->f[2], pz = d[0] * t->f[1] - d[1] * t->f[0], det = t->e[0] * px + t->e[1] * py + t->e[2] * pz;
        if (fabsf(det) < 1e-12f) continue; float w = 1.f / det, sx = o[0] - t->v[0], sy = o[1] - t->v[1], sz = o[2] - t->v[2], u = (sx * px + sy * py + sz * pz) * w; if (u < 0 || u > 1) continue;
        float qx = sy * t->e[2] - sz * t->e[1], qy = sz * t->e[0] - sx * t->e[2], qz = sx * t->e[1] - sy * t->e[0], v = (d[0] * qx + d[1] * qy + d[2] * qz) * w; if (v < 0 || u + v > 1) continue;
        float tt = (t->f[0] * qx + t->f[1] * qy + t->f[2] * qz) * w; if (tt > 1e-5f && tt < far) return 1;
      } else { st[sp++] = q->a + 1; i = q->a; continue; }
    }
    if (!sp) return 0; i = st[--sp];
  }
}
// tri(nt*9) 막는 면들, P 위치, N 매끈한 법선, G 면의 법선, X 칸 번호(가로 R), ns 칸마다 광선 수(이웃 3x3 칸이 서로 다른 방향을 나눠 맡는다)
void ao(const float *tri, int nt, const float *P, const float *N, const float *G, const int *X, int R, int np, int ns, float dist, int ground, float *out) {
  TT = tri; ID = malloc(nt * sizeof(int)); CE = malloc(nt * 12); ND = malloc((2 * nt + 2) * sizeof(Node)); NN = 1;
  for (int i = 0; i < nt; i++) { ID[i] = i; for (int k = 0; k < 3; k++) CE[3 * i + k] = (tri[9 * i + k] + tri[9 * i + 3 + k] + tri[9 * i + 6 + k]) / 3; }
  build(0, 0, nt, 0); Tri *T = malloc(nt * sizeof(Tri));
  for (int i = 0; i < nt; i++) { const float *t = tri + 9 * ID[i]; for (int k = 0; k < 3; k++) T[i].v[k] = t[k], T[i].e[k] = t[3 + k] - t[k], T[i].f[k] = t[6 + k] - t[k]; }
  int tot = ns * 9; float *D = malloc(tot * 12);
  for (int i = 0; i < tot; i++) { float u = (i + .5f) / tot, f = i * 2.39996323f, r = sqrtf(u); D[3 * i] = r * cosf(f); D[3 * i + 1] = r * sinf(f); D[3 * i + 2] = sqrtf(1 - u); }   // 고른 나선, 코사인 비중
  static const int OF[9] = {0, 5, 7, 3, 8, 1, 6, 2, 4};
  #pragma omp parallel for schedule(dynamic, 4096) num_threads(2)
  for (int i = 0; i < np; i++) {
    const float *n = N + 3 * i, *g = G + 3 * i, *p = P + 3 * i; float o[3] = {p[0] + g[0] * .002f, p[1] + g[1] * .002f, p[2] + g[2] * .002f};
    float s = n[2] >= 0 ? 1.f : -1.f, a = -1.f / (s + n[2]), b = n[0] * n[1] * a, t1[3] = {1 + s * n[0] * n[0] * a, s * b, -s * n[0]}, t2[3] = {b, s + n[1] * n[1] * a, -n[1]};
    int x = X[i] % R, y = X[i] / R, of = OF[(x % 3) + 3 * (y % 3)], open = 0;
    for (int k = 0; k < ns; k++) {
      const float *c = D + 3 * (k * 9 + of); float d[3]; for (int j = 0; j < 3; j++) d[j] = t1[j] * c[0] + t2[j] * c[1] + n[j] * c[2];
      float w = d[0] * g[0] + d[1] * g[1] + d[2] * g[2]; if (w < .01f) { w = 2 * w - .02f; for (int j = 0; j < 3; j++) d[j] -= w * g[j]; }
      if (ground && d[1] < 0 && o[1] > -.005f && (o[1] + .005f) < -d[1] * dist) continue;
      open += !hit(T, o, d, dist);
    }
    out[i] = (float)open / ns;
  }
  free(ID); free(CE); free(ND); free(T); free(D);
}
// 가려진 면 찾기: 면마다 표본점들에서 여러 방향으로 광선을 쏘아 하나라도 dist 밖으로 나가면 보이는 면. S(ns*3) 표본점, F 표본의 면 번호(차례대로), N 면의 법선(면마다)
void seen(const float *tri, int nt, const float *S, const int *F, int ns, const float *N, const float *D, int nd, float dist, unsigned char *vis) {
  TT = tri; ID = malloc(nt * sizeof(int)); CE = malloc(nt * 12); ND = malloc((2 * nt + 2) * sizeof(Node)); NN = 1;
  for (int i = 0; i < nt; i++) { ID[i] = i; for (int k = 0; k < 3; k++) CE[3 * i + k] = (tri[9 * i + k] + tri[9 * i + 3 + k] + tri[9 * i + 6 + k]) / 3; }
  build(0, 0, nt, 0); Tri *T = malloc(nt * sizeof(Tri));
  for (int i = 0; i < nt; i++) { const float *t = tri + 9 * ID[i]; for (int k = 0; k < 3; k++) T[i].v[k] = t[k], T[i].e[k] = t[3 + k] - t[k], T[i].f[k] = t[6 + k] - t[k]; }
  for (int i = 0; i < ns; i++) {
    int f = F[i]; if (vis[f]) continue; const float *n = N + 3 * f; float o[3]; for (int k = 0; k < 3; k++) o[k] = S[3 * i + k] + n[k] * .0015f;
    for (int j = 0; j < nd; j++) { const float *d = D + 3 * j; if (d[0] * n[0] + d[1] * n[1] + d[2] * n[2] <= .06f) continue; if (!hit(T, o, d, dist)) { vis[f] = 1; break; } }
  }
  free(ID); free(CE); free(ND); free(T);
}
