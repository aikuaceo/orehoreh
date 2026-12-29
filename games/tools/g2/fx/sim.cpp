// 효과 그림용 유체 모의실험 + 부피 렌더러 (「저격수」 전용, 직접 작성)
//   g++ -O3 -march=native -ffast-math -fopenmp sim.cpp -o sim
//   ./sim <장면> <출력 폴더> [--res 1.0] [--budget 50] [--seed 1] [--only 장] [--W 그림 폭] [--장면 변수 값 …]
// 기체: 칸 가운데 격자, MacCormack 이류, 다중격자 압력, 소용돌이 보강, 연소(연료→열·그을음·팽창)
// 흙·물·눈: 항력과 관성을 가진 알갱이 수백만 개(기체와 서로 민다)
// 그리기: 직교 카메라 광선 적분. 여섯 방향 빛(오른쪽 왼쪽 위 아래 앞 뒤)과 불빛, 투명도, 화면 속도를 따로 낸다.
// 장마다 <출력>/f###.raw (float32, [10][H][W]: R L T F K A E U V B). 시간이 budget 을 넘으면 state.bin 을 남기고 코드 3 으로 끝난다.
#include <immintrin.h>
#include <omp.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <functional>
#include <string>
#include <vector>
using namespace std;
typedef __m128 f4;
#define SI static inline
SI f4 V4(float a, float b, float c, float d) { return _mm_setr_ps(a, b, c, d); }
SI f4 S1(float a) { return _mm_set1_ps(a); }
SI f4 lp(f4 a, f4 b, f4 t) { return _mm_fmadd_ps(t, _mm_sub_ps(b, a), a); }
SI float g0(f4 a) { return _mm_cvtss_f32(a); }
struct U4 { union { f4 v; float f[4]; }; };
SI float ge(f4 a, int i) { U4 u; u.v = a; return u.f[i]; }
SI float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
SI float smooth(float a, float b, float x) { x = clampf((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }

// ------------------------------------------------------------------ 난수와 잡음
struct Rng { uint64_t s; Rng(uint64_t x = 1) : s(x * 0x9E3779B97F4A7C15ull + 77) {} uint64_t n() { uint64_t z = (s += 0x9E3779B97F4A7C15ull); z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull; z = (z ^ (z >> 27)) * 0x94D049BB133111EBull; return z ^ (z >> 31); } float u() { return (n() >> 40) * (1.f / 16777216.f); } float r(float a, float b) { return a + (b - a) * u(); } float g() { float a = max(u(), 1e-7f), b = u(); return sqrtf(-2 * logf(a)) * cosf(6.2831853f * b); } };
SI uint32_t hsh(int x, int y, int z, int s) { uint32_t h = x * 374761393u + y * 668265263u + z * 2147483647u + s * 1274126177u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2654435761u; return h ^ (h >> 15); }
SI float vnoise(float x, float y, float z, int s) { int i = floorf(x), j = floorf(y), k = floorf(z); float a = x - i, b = y - j, c = z - k; a = a * a * a * (a * (a * 6 - 15) + 10); b = b * b * b * (b * (b * 6 - 15) + 10); c = c * c * c * (c * (c * 6 - 15) + 10); auto h = [&](int q, int w, int e) { return hsh(i + q, j + w, k + e, s) * (2.f / 4294967296.f) - 1.f; }; float x00 = h(0, 0, 0) + (h(1, 0, 0) - h(0, 0, 0)) * a, x10 = h(0, 1, 0) + (h(1, 1, 0) - h(0, 1, 0)) * a, x01 = h(0, 0, 1) + (h(1, 0, 1) - h(0, 0, 1)) * a, x11 = h(0, 1, 1) + (h(1, 1, 1) - h(0, 1, 1)) * a; float y0 = x00 + (x10 - x00) * b, y1 = x01 + (x11 - x01) * b; return y0 + (y1 - y0) * c; }
SI float fbm(float x, float y, float z, int s, int o = 5, float g = .5f) { float a = 1, t = 0, n = 0; for (int i = 0; i < o; i++) { t += a * vnoise(x, y, z, s + i * 17); n += a; a *= g; x = x * 2.03f + 1.3f; y = y * 2.03f + 2.1f; z = z * 2.03f + 3.7f; } return t / n * 1.6f; }

// ------------------------------------------------------------------ 격자
int NX, NY, NZ, NXY, N; float H; // 칸 크기(m). 세계 x∈[-LX/2,LX/2], y∈[0,LY], z∈[-LZ/2,LZ/2]
float LX, LY, LZ; f4 *V, *Va, *Vb, *S, *Sa, *Sb; float *P, *RHS, *SRC;
template <class T> T *al(size_t n) { T *p = (T *)aligned_alloc(64, ((n * sizeof(T) + 63) / 64) * 64); memset((void *)p, 0, n * sizeof(T)); return p; }
SI int id(int i, int j, int k) { return i + NX * j + NXY * k; }
SI f4 samp(const f4 *F, float x, float y, float z) { x = clampf(x, 0, NX - 1.001f); y = clampf(y, 0, NY - 1.001f); z = clampf(z, 0, NZ - 1.001f); int i = (int)x, j = (int)y, k = (int)z; const f4 *q = F + id(i, j, k); f4 a = S1(x - i), b = S1(y - j), c = S1(z - k); return lp(lp(lp(q[0], q[1], a), lp(q[NX], q[NX + 1], a), b), lp(lp(q[NXY], q[NXY + 1], a), lp(q[NXY + NX], q[NXY + NX + 1], a), b), c); }
SI void mm(const f4 *F, float x, float y, float z, f4 &lo, f4 &hi) { x = clampf(x, 0, NX - 1.001f); y = clampf(y, 0, NY - 1.001f); z = clampf(z, 0, NZ - 1.001f); int i = (int)x, j = (int)y, k = (int)z; const f4 *q = F + id(i, j, k); lo = hi = q[0]; const int o[7] = {1, NX, NX + 1, NXY, NXY + 1, NXY + NX, NXY + NX + 1}; for (int n = 0; n < 7; n++) { lo = _mm_min_ps(lo, q[o[n]]); hi = _mm_max_ps(hi, q[o[n]]); } }
SI bool outside(float x, float y, float z) { return x < -.5f || x > NX - .5f || z < -.5f || z > NZ - .5f || y > NY - .5f; }
void grid(float lx, float ly, float lz, int nx) { H = lx / nx; auto r8 = [](float v) { return max(16, (int)roundf(v / 8) * 8); }; NX = r8(nx); NY = r8(ly / H); NZ = r8(lz / H); NXY = NX * NY; N = NXY * NZ; LX = NX * H; LY = NY * H; LZ = NZ * H; V = al<f4>(N); Va = al<f4>(N); Vb = al<f4>(N); S = al<f4>(N); Sa = al<f4>(N); Sb = al<f4>(N); P = al<float>(N); RHS = al<float>(N); SRC = al<float>(N); }


// V = (u,v,w,온도)  S = (그을음, 연료, 먼지(기체에 실린 것), 물김)
void advect(float dt) {
  const float k = dt / H; const f4 K = S1(k), HK = S1(.5f * k), h5 = S1(.5f);
#pragma omp parallel for schedule(dynamic, 4)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) {
    int c = id(x, y, z); f4 p = V4(x, y, z, 0), v = V[c]; U4 q; q.v = _mm_fnmadd_ps(HK, v, p); f4 v1 = samp(V, q.f[0], q.f[1], q.f[2]); q.v = _mm_fnmadd_ps(K, v1, p);
    if (outside(q.f[0], q.f[1], q.f[2])) { Va[c] = _mm_mul_ps(samp(V, q.f[0], q.f[1], q.f[2]), V4(.9f, .9f, .9f, 0)); Sa[c] = _mm_setzero_ps(); } else { Va[c] = samp(V, q.f[0], q.f[1], q.f[2]); Sa[c] = samp(S, q.f[0], q.f[1], q.f[2]); }
  }
#pragma omp parallel for schedule(dynamic, 4)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) {
    int c = id(x, y, z); f4 a = Va[c], b = Sa[c];
    if (x > 1 && y > 0 && z > 1 && x < NX - 2 && y < NY - 2 && z < NZ - 2) { f4 p = V4(x, y, z, 0), v = V[c]; U4 q, r; q.v = _mm_fnmadd_ps(HK, v, p); f4 v1 = samp(V, q.f[0], q.f[1], q.f[2]); q.v = _mm_fnmadd_ps(K, v1, p); r.v = _mm_fmadd_ps(K, v1, p);
      if (!outside(q.f[0], q.f[1], q.f[2]) && !outside(r.f[0], r.f[1], r.f[2])) { f4 lo, hi; f4 na = _mm_fmadd_ps(h5, _mm_sub_ps(V[c], samp(Va, r.f[0], r.f[1], r.f[2])), a); mm(V, q.f[0], q.f[1], q.f[2], lo, hi); a = _mm_min_ps(_mm_max_ps(na, lo), hi); f4 nb = _mm_fmadd_ps(h5, _mm_sub_ps(S[c], samp(Sa, r.f[0], r.f[1], r.f[2])), b); mm(S, q.f[0], q.f[1], q.f[2], lo, hi); b = _mm_min_ps(_mm_max_ps(nb, lo), hi); } }
    Vb[c] = a; Sb[c] = b;
  }
  swap(V, Vb); swap(S, Sb);
}
// ------------------------------------------------------------------ 압력: 다중격자. 옆과 위는 열려 있고(압력 0) 바닥은 막혀 있다
struct Lev { int nx, ny, nz; float h2; float *p, *b, *r; }; vector<Lev> ML;
void mgInit() { int a = NX, b = NY, c = NZ; float h = H; while (true) { Lev l{a, b, c, h * h, al<float>((size_t)a * b * c), al<float>((size_t)a * b * c), al<float>((size_t)a * b * c)}; ML.push_back(l); if (min(a, min(b, c)) <= 6 || (a & 1) || (b & 1) || (c & 1)) break; a /= 2; b /= 2; c /= 2; h *= 2; } }
SI float nb(const Lev &l, const float *p, int x, int y, int z, int c) { const int sx = l.nx, sz = l.nx * l.ny; float s = 0; s += x > 0 ? p[c - 1] : -p[c]; s += x < l.nx - 1 ? p[c + 1] : -p[c]; s += y > 0 ? p[c - sx] : p[c]; s += y < l.ny - 1 ? p[c + sx] : -p[c]; s += z > 0 ? p[c - sz] : -p[c]; s += z < l.nz - 1 ? p[c + sz] : -p[c]; return s; }
void relax(Lev &l, int it, bool rev) { for (int n = 0; n < it; n++) for (int cc = 0; cc < 2; cc++) { int col = rev ? 1 - cc : cc;
#pragma omp parallel for schedule(static)
    for (int z = 0; z < l.nz; z++) for (int y = 0; y < l.ny; y++) { int o = l.nx * (y + l.ny * z), s = (y + z + col) & 1; bool in = y > 0 && y < l.ny - 1 && z > 0 && z < l.nz - 1; if (in) { const int sx = l.nx, sz = l.nx * l.ny; float *p = l.p + o; const float *b = l.b + o; int x = s; if (x == 0) { p[0] = (nb(l, l.p, 0, y, z, o) - l.h2 * b[0]) / 6.f; x = 2; } for (; x < l.nx - 1; x += 2) p[x] = (p[x - 1] + p[x + 1] + p[x - sx] + p[x + sx] + p[x - sz] + p[x + sz] - l.h2 * b[x]) * (1.f / 6.f); if (x == l.nx - 1) p[x] = (nb(l, l.p, x, y, z, o + x) - l.h2 * b[x]) / 6.f; } else for (int x = s; x < l.nx; x += 2) l.p[o + x] = (nb(l, l.p, x, y, z, o + x) - l.h2 * l.b[o + x]) / 6.f; } } }
void vcyc(int i) { Lev &l = ML[i]; if (i == (int)ML.size() - 1) { relax(l, 24, false); return; } relax(l, 2, false);
#pragma omp parallel for schedule(static)
  for (int z = 0; z < l.nz; z++) for (int y = 0; y < l.ny; y++) for (int x = 0; x < l.nx; x++) { int c = x + l.nx * (y + l.ny * z); l.r[c] = l.b[c] - (nb(l, l.p, x, y, z, c) - 6 * l.p[c]) / l.h2; }
  Lev &m = ML[i + 1];
#pragma omp parallel for schedule(static)
  for (int z = 0; z < m.nz; z++) for (int y = 0; y < m.ny; y++) for (int x = 0; x < m.nx; x++) { int c = 2 * x + l.nx * (2 * y + l.ny * 2 * z), sx = l.nx, sz = l.nx * l.ny; float *r = l.r + c; int d = x + m.nx * (y + m.ny * z); m.b[d] = (r[0] + r[1] + r[sx] + r[sx + 1] + r[sz] + r[sz + 1] + r[sz + sx] + r[sz + sx + 1]) * .125f; m.p[d] = 0; }
  vcyc(i + 1);
#pragma omp parallel for schedule(static)
  for (int z = 0; z < l.nz; z++) { int Z = z / 2, oz = (z & 1) ? 1 : -1; int Z2 = Z + oz; if (Z2 < 0 || Z2 >= m.nz) Z2 = Z; for (int y = 0; y < l.ny; y++) { int Y = y / 2, Y2 = Y + ((y & 1) ? 1 : -1); if (Y2 < 0 || Y2 >= m.ny) Y2 = Y; const float *A = m.p + m.nx * (Y + m.ny * Z), *B = m.p + m.nx * (Y2 + m.ny * Z), *C = m.p + m.nx * (Y + m.ny * Z2), *D = m.p + m.nx * (Y2 + m.ny * Z2); for (int x = 0; x < l.nx; x++) { int X = x / 2, X2 = X + ((x & 1) ? 1 : -1); if (X2 < 0 || X2 >= m.nx) X2 = X; float a = .75f * A[X] + .25f * A[X2], b = .75f * B[X] + .25f * B[X2], c = .75f * C[X] + .25f * C[X2], d = .75f * D[X] + .25f * D[X2]; l.p[x + l.nx * (y + l.ny * z)] += .5625f * a + .1875f * (b + c) + .0625f * d; } } }
  relax(l, 2, true); }
void project(int cyc = 2) {
  Lev &l = ML[0]; const float ih = .5f / H;
#pragma omp parallel for schedule(static)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { int c = id(x, y, z); float d = ge(V[x < NX - 1 ? c + 1 : c], 0) - ge(V[x > 0 ? c - 1 : c], 0) + ge(V[y < NY - 1 ? c + NX : c], 1) - (y > 0 ? ge(V[c - NX], 1) : -ge(V[c], 1)) + ge(V[z < NZ - 1 ? c + NXY : c], 2) - ge(V[z > 0 ? c - NXY : c], 2); l.b[c] = d * ih - SRC[c]; }
  for (int i = 0; i < cyc; i++) vcyc(0); const float *p = l.p;
#pragma omp parallel for schedule(static)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { int c = id(x, y, z); float q = p[c]; float gx = (x < NX - 1 ? p[c + 1] : -q) - (x > 0 ? p[c - 1] : -q), gy = (y < NY - 1 ? p[c + NX] : -q) - (y > 0 ? p[c - NX] : q), gz = (z < NZ - 1 ? p[c + NXY] : -q) - (z > 0 ? p[c - NXY] : -q); V[c] = _mm_sub_ps(V[c], V4(gx * ih, gy * ih, gz * ih, 0)); }
}
// ------------------------------------------------------------------ 힘: 부력, 소용돌이 보강, 잔 흔들림
struct Prm { float buoy = 9, sink = 0, conf = .3f, cool = 0, cool4 = 0, burn = 0, heat = 1, soot = .5f, expand = 0, Tign = .2f, dissT = 0, noise = 0, nscale = 1, windx = 0, drag = 0, fv = .45f, fs = .10f; } prm;
void forces(float dt, float t) {
#pragma omp parallel for schedule(static)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { int c = id(x, y, z); if (x == 0 || y == 0 || z == 0 || x == NX - 1 || y == NY - 1 || z == NZ - 1) { Va[c] = _mm_setzero_ps(); continue; } U4 a, b, d, e, f, g; a.v = V[c + 1]; b.v = V[c - 1]; d.v = V[c + NX]; e.v = V[c - NX]; f.v = V[c + NXY]; g.v = V[c - NXY]; float k = .5f / H, wx = (d.f[2] - e.f[2] - f.f[1] + g.f[1]) * k, wy = (f.f[0] - g.f[0] - a.f[2] + b.f[2]) * k, wz = (a.f[1] - b.f[1] - d.f[0] + e.f[0]) * k; Va[c] = V4(wx, wy, wz, sqrtf(wx * wx + wy * wy + wz * wz)); }
#pragma omp parallel for schedule(static)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { int c = id(x, y, z); U4 v, s; v.v = V[c]; s.v = S[c]; float T = v.f[3]; float fx = 0, fy = prm.buoy * T - prm.sink * (s.f[0] + s.f[2] + s.f[3]), fz = 0; float dens = s.f[0] + s.f[1] + s.f[2] + s.f[3] + T;
    if (prm.conf > 0 && dens > .002f && x > 1 && y > 1 && z > 1 && x < NX - 2 && y < NY - 2 && z < NZ - 2) { float gx = ge(Va[c + 1], 3) - ge(Va[c - 1], 3), gy = ge(Va[c + NX], 3) - ge(Va[c - NX], 3), gz = ge(Va[c + NXY], 3) - ge(Va[c - NXY], 3), l = sqrtf(gx * gx + gy * gy + gz * gz) + 1e-6f; gx /= l; gy /= l; gz /= l; U4 w; w.v = Va[c]; float e = prm.conf * H * min(1.f, dens * 6) / dt * .02f * 1.f; e = prm.conf * H; fx += e * (gy * w.f[2] - gz * w.f[1]) * 10; fy += e * (gz * w.f[0] - gx * w.f[2]) * 10; fz += e * (gx * w.f[1] - gy * w.f[0]) * 10; }
    if (prm.noise > 0 && dens > .02f) { float q = prm.nscale, X = x * H * q, Y = y * H * q - t * 1.3f, Z = z * H * q; float a = min(1.f, dens) * prm.noise; fx += a * vnoise(X, Y, Z, 11); fy += a * .6f * vnoise(X, Y, Z, 23); fz += a * vnoise(X, Y, Z, 37); }
    const float dg = 1 / (1 + prm.drag * dt); v.f[0] = (v.f[0] + fx * dt) * dg; v.f[1] = (v.f[1] + fy * dt) * dg; v.f[2] = (v.f[2] + fz * dt) * dg; V[c] = v.v; }
}
// 격자 칸 크기의 톱니 무늬만 골라 지우는 거르개(4차). 큰 소용돌이는 건드리지 않는다
void filt(float cv, float cs) {
  const f4 KV = V4(-cv / 16, -cv / 16, -cv / 16, -cs / 16), KS = S1(-cs / 16), F = S1(4), X = S1(6); const int st[3] = {1, NX, NXY};
#pragma omp parallel for schedule(static)
  for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { int c = id(x, y, z); f4 v = V[c], s = S[c]; const int q[3] = {x, y, z}, m[3] = {NX, NY, NZ}; f4 a = _mm_setzero_ps(), b = a; for (int d = 0; d < 3; d++) { if (q[d] < 2 || q[d] > m[d] - 3) continue; const int o = st[d]; a = _mm_add_ps(a, _mm_add_ps(_mm_sub_ps(_mm_add_ps(V[c - 2 * o], V[c + 2 * o]), _mm_mul_ps(F, _mm_add_ps(V[c - o], V[c + o]))), _mm_mul_ps(X, v))); b = _mm_add_ps(b, _mm_add_ps(_mm_sub_ps(_mm_add_ps(S[c - 2 * o], S[c + 2 * o]), _mm_mul_ps(F, _mm_add_ps(S[c - o], S[c + o]))), _mm_mul_ps(X, s))); } Va[c] = _mm_fmadd_ps(KV, a, v); Sa[c] = _mm_fmadd_ps(KS, b, s); }
  swap(V, Va); swap(S, Sa);
}
void react(float dt) { // 연소와 식음
#pragma omp parallel for schedule(static)
  for (int c = 0; c < N; c++) { U4 v, s; v.v = V[c]; s.v = S[c]; float T = max(v.f[3], 0.f), src = 0; for (int i = 0; i < 4; i++) s.f[i] = max(s.f[i], 0.f); if (prm.burn > 0 && s.f[1] > 1e-4f && T > prm.Tign) { float rich = 1.f / (1.f + s.f[1] * 1.2f); float b = min(s.f[1], prm.burn * dt * (.35f + .65f * rich) * min(1.f, T * 1.6f)); s.f[1] -= b; T += b * prm.heat * (1.6f - min(T, 1.6f)); s.f[0] += b * prm.soot; src += b * prm.expand / dt; } T -= dt * (prm.cool * T + prm.cool4 * T * T * T); T = max(T, 0.f); s.f[0] *= 1 - prm.dissT * dt; s.f[3] *= 1 - prm.dissT * dt; v.f[3] = T; V[c] = v.v; S[c] = s.v; SRC[c] = src; }
}
// ------------------------------------------------------------------ 알갱이: pos=(x,y,z,관성 시간 tau)  vel=(vx,vy,vz,질량)
size_t PN = 0, PCAP = 0; f4 *PP, *PV; uint8_t *PK; float *PR; f4 *PF[8]; float tauFine = .06f; // PR = 덩어리에서 떨어져 나와 먼지가 되는 시각
 // PK 0 고운 먼지, 1 굵은 알, 2 물, 3 눈
void pInit(size_t cap) { PCAP = cap; PP = al<f4>(cap); PV = al<f4>(cap); PK = al<uint8_t>(cap); PR = al<float>(cap); for (int i = 0; i < omp_get_max_threads() && i < 8; i++) PF[i] = al<f4>(N); }
SI void pAdd(float x, float y, float z, float tau, float u, float v, float w, float m, int k, float rel = 1e9f) { if (PN >= PCAP) return; PR[PN] = rel; PP[PN] = V4(x, y, z, tau); PV[PN] = V4(u, v, w, m); PK[PN] = k; PN++; }
float pcouple = 1; // 알갱이가 기체를 끄는 세기
void particles(float dt, float t) {
  const float ih = 1 / H, ox = LX * .5f * ih - .5f, oz = LZ * .5f * ih - .5f; int T = 1;
#pragma omp parallel
  { int th = omp_get_thread_num();
#pragma omp single
    T = omp_get_num_threads();
    f4 *F = PF[th]; memset((void *)F, 0, sizeof(f4) * N); Rng rg(th * 7919 + (uint64_t)(t * 1e5));
#pragma omp for schedule(static)
    for (size_t i = 0; i < PN; i++) { U4 p, v; p.v = PP[i]; v.v = PV[i]; if (v.f[3] <= 0) continue; if (t > PR[i]) { p.f[3] = tauFine * (.4f + 1.6f * rg.u() * rg.u()); PR[i] = 1e9f; } float gx = p.f[0] * ih + ox, gy = p.f[1] * ih - .5f, gz = p.f[2] * ih + oz; U4 u; if (outside(gx, gy, gz)) u.v = _mm_setzero_ps(); else u.v = samp(V, gx, gy, gz); float k = dt / p.f[3], d = 1 / (1 + k); float o[3] = {v.f[0], v.f[1], v.f[2]}; v.f[0] = (v.f[0] + k * u.f[0]) * d; v.f[1] = (v.f[1] + k * u.f[1] - 9.81f * dt * (PK[i] == 0 ? .35f : 1.f)) * d; v.f[2] = (v.f[2] + k * u.f[2]) * d; p.f[0] += v.f[0] * dt; p.f[1] += v.f[1] * dt; p.f[2] += v.f[2] * dt;
      if (p.f[1] < .01f) { p.f[1] = .01f; if (PK[i] && v.f[1] < -1.5f) { v.f[3] = 0; } else { v.f[1] = 0; v.f[0] *= .8f; v.f[2] *= .8f; } }
      if (!outside(gx, gy, gz)) { int a = (int)clampf(gx + .5f, 0, NX - 1), b = (int)clampf(gy + .5f, 0, NY - 1), c = (int)clampf(gz + .5f, 0, NZ - 1); float m = v.f[3] * k * d * pcouple; F[id(a, b, c)] = _mm_add_ps(F[id(a, b, c)], V4(m * (o[0] - u.f[0]), m * (o[1] - u.f[1]), m * (o[2] - u.f[2]), m)); }
      PP[i] = p.v; PV[i] = v.v; }
#pragma omp for schedule(static)
    for (int c = 0; c < N; c++) { f4 f = PF[0][c]; for (int q = 1; q < T; q++) f = _mm_add_ps(f, PF[q][c]); float m = ge(f, 3); if (m > 0) V[c] = _mm_add_ps(V[c], _mm_mul_ps(f, V4(1 / (1 + m), 1 / (1 + m), 1 / (1 + m), 0))); }
  }
}
// ------------------------------------------------------------------ 그리기
struct View { int W, Hh; float fw, base, tilt; } vw; // 화면 폭(m), 땅 선 위치(아래에서 비율), 내려다보는 각
struct Look { float sK = 3, sF = 0, sD = 3, sW = 3, sP = 1, eT0 = .25f, eGain = 1, glow = .25f, lK = .38f, fogR = 0; } lk; // 흡수: 그을음, 연료, 먼지, 물김, 알갱이
vector<float> IMG; float GRK = 1; // 굵은 알 크기 배수(화면 폭 256 기준 px)
void render(const char *path) {
  const int W = vw.W, Hh = vw.Hh; IMG.assign((size_t)10 * W * Hh, 0); float *D = al<float>(N), *E = al<float>(N); f4 *L1 = al<f4>(N), *L2 = al<f4>(N), *M = al<f4>(N); const float ih = 1 / H, ox = LX * .5f * ih - .5f, oz = LZ * .5f * ih - .5f; const float cell = H * H * H;
#pragma omp parallel for schedule(static)
  for (int c = 0; c < N; c++) { U4 v, s; v.v = V[c]; s.v = S[c]; D[c] = lk.sK * s.f[0] + lk.sF * s.f[1] + lk.sD * s.f[2] + lk.sW * s.f[3]; float T = max(0.f, v.f[3] - lk.eT0); E[c] = lk.eGain * T * T * T; M[c] = V4(v.f[0] * D[c], v.f[1] * D[c], v.f[2] * D[c], D[c]); }
  // 알갱이 → 밀도
  if (PN) {
#pragma omp parallel
    { int th = omp_get_thread_num(), TT = omp_get_num_threads(), z0 = (long)NZ * th / TT, z1 = (long)NZ * (th + 1) / TT; for (size_t i = 0; i < PN; i++) { U4 p, v; p.v = PP[i]; v.v = PV[i]; if (v.f[3] <= 0 || PK[i] == 1) continue; float gx = p.f[0] * ih + ox, gy = p.f[1] * ih - .5f, gz = p.f[2] * ih + oz; if (gx < 0 || gy < -.5f || gz < 0 || gx > NX - 1.01f || gy > NY - 1.01f || gz > NZ - 1.01f) continue; if (gy < 0) gy = 0; int a = (int)gx, b = (int)gy, c = (int)gz; if (c + 1 < z0 || c >= z1) continue; float fa = gx - a, fb = gy - b, fc = gz - c, m = v.f[3] * lk.sP / cell; for (int q = 0; q < 8; q++) { int kk = c + (q >> 2); if (kk < z0 || kk >= z1) continue; float w = m * ((q & 1) ? fa : 1 - fa) * ((q & 2) ? fb : 1 - fb) * ((q & 4) ? fc : 1 - fc); int o = id(a + (q & 1), b + ((q >> 1) & 1), kk); D[o] += w; M[o] = _mm_add_ps(M[o], V4(v.f[0] * w, v.f[1] * w, v.f[2] * w, w)); } } }
  }
  // 불빛이 둘레 연기에 번지는 빛: 반씩 줄여 가며 흐린다
  float *Gl = al<float>(N); { vector<vector<float>> lv; vector<array<int, 3>> dm; lv.emplace_back(E, E + N); dm.push_back({NX, NY, NZ}); for (int l = 0; l < 4; l++) { auto [a, b, c] = dm.back(); if (min(a, min(b, c)) < 8) break; int A = a / 2, B = b / 2, C = c / 2; vector<float> q((size_t)A * B * C); auto &s = lv.back(); for (int z = 0; z < C; z++) for (int y = 0; y < B; y++) for (int x = 0; x < A; x++) { float t = 0; for (int i = 0; i < 8; i++) t += s[(2 * x + (i & 1)) + a * ((2 * y + ((i >> 1) & 1)) + (size_t)b * (2 * z + (i >> 2)))]; q[x + A * (y + (size_t)B * z)] = t * .125f; } lv.push_back(q); dm.push_back({A, B, C}); }
#pragma omp parallel for schedule(static)
    for (int z = 0; z < NZ; z++) for (int y = 0; y < NY; y++) for (int x = 0; x < NX; x++) { float t = 0; for (size_t l = 2; l < lv.size(); l++) { auto [a, b, c] = dm[l]; float s = 1.f / (1 << l), X = clampf((x + .5f) * s - .5f, 0, a - 1.001f), Y = clampf((y + .5f) * s - .5f, 0, b - 1.001f), Z = clampf((z + .5f) * s - .5f, 0, c - 1.001f); int i = X, j = Y, k = Z; float u = X - i, v = Y - j, w = Z - k; auto &q = lv[l]; auto at = [&](int p, int o, int r) { return q[i + p + a * ((j + o) + (size_t)b * (k + r))]; }; t += (((at(0, 0, 0) * (1 - u) + at(1, 0, 0) * u) * (1 - v) + (at(0, 1, 0) * (1 - u) + at(1, 1, 0) * u) * v) * (1 - w) + ((at(0, 0, 1) * (1 - u) + at(1, 0, 1) * u) * (1 - v) + (at(0, 1, 1) * (1 - u) + at(1, 1, 1) * u) * v) * w) * (l == 2 ? 1.f : l == 3 ? 1.6f : 2.2f); } Gl[id(x, y, z)] = t; } }
  // 여섯 방향 빛: 한 층씩 나아가며 어두워지고 조금씩 번진다(여러 번 튕긴 빛을 흉내)
  auto sweep = [&](int ax, int dir, int slot) { int d[3] = {NX, NY, NZ}, st[3] = {1, NX, NXY}; int a = (ax + 1) % 3, b = (ax + 2) % 3, na = d[a], nb = d[b], n = d[ax]; vector<float> A(na * nb, 1.f), B(na * nb, 1.f), A2(na * nb), B2(na * nb); const float k = lk.lK * H, k2 = k * .22f, df = .10f; for (int i = 0; i < n; i++) { int s = dir > 0 ? i : n - 1 - i; for (int y = 0; y < nb; y++) for (int x = 0; x < na; x++) { int o = x + na * y, c = s * st[ax] + x * st[a] + y * st[b]; int xm = x ? o - 1 : o, xp = x < na - 1 ? o + 1 : o, ym = y ? o - na : o, yp = y < nb - 1 ? o + na : o; float q = A[o] * (1 - 4 * df) + df * (A[xm] + A[xp] + A[ym] + A[yp]), r = B[o] * (1 - 4 * df) + df * (B[xm] + B[xp] + B[ym] + B[yp]); float e = exp(-k * D[c]), e2 = exp(-k2 * D[c]); A2[o] = q * e; B2[o] = r * e2; float v = .72f * q * (.5f + .5f * e) + .28f * r; ((float *)&(slot < 4 ? L1 : L2)[c])[slot & 3] = v; } swap(A, A2); swap(B, B2); } };
#pragma omp parallel sections
  {
#pragma omp section
    { sweep(0, -1, 0); sweep(1, -1, 2); sweep(2, -1, 4); }
#pragma omp section
    { sweep(0, 1, 1); sweep(1, 1, 3); sweep(2, 1, 5); }
  }
  // slot 0 = 오른쪽(+x)에서 온 빛, 1 왼쪽, 2 위, 3 아래, 4 앞(+z, 카메라 쪽), 5 뒤
#pragma omp parallel for schedule(static)
  for (int c = 0; c < N; c++) { U4 l; l.v = L2[c]; l.f[2] = D[c]; l.f[3] = E[c] + lk.glow * Gl[c] * min(1.f, D[c] * .25f); L2[c] = l.v; }
  const float cs = cosf(vw.tilt), sn = sinf(vw.tilt), px = vw.fw / W; const float dl = .75f * H; const int NZS = 24; vector<float> DT(PN ? (size_t)W * Hh * NZS : 0); const float zN = LZ * .5f + LY * sn;
#pragma omp parallel for schedule(dynamic, 4)
  for (int j = 0; j < Hh; j++) for (int i = 0; i < W; i++) { float u = (i + .5f) * px - vw.fw * .5f, v = (Hh - 1 - j + .5f) * px - vw.base * Hh * px; // 화면 위쪽이 j=0
    float X = u, Y = v * cs, Z = -v * sn; // 카메라 쪽 방향 = (0, sn, cs)
    float Tr = 1; float L[6] = {0, 0, 0, 0, 0, 0}, em = 0, mu = 0, mv = 0, mw = 0; float s0 = zN, s1 = -zN; int slice = 0; for (float s = s0; s > s1; s -= dl) { if (PN) while (slice < NZS && s <= zN - 2 * zN * slice / NZS) DT[((size_t)j * W + i) * NZS + slice++] = Tr; float wx = X, wy = Y + s * sn, wz = Z + s * cs; float gx = wx * ih + ox, gy = wy * ih - .5f, gz = wz * ih + oz; if (gx < 0 || gz < 0 || gx > NX - 1 || gz > NZ - 1 || gy < -.5f || gy > NY - 1) continue; f4 b = samp(L2, gx, gy, gz); U4 B; B.v = b; float ex = B.f[2]; if (B.f[3] > 1e-5f) em += Tr * B.f[3] * dl; if (ex > 1e-4f) { float a = 1 - expf(-ex * dl), w = Tr * a; U4 A, C; A.v = samp(L1, gx, gy, gz); C.v = samp(M, gx, gy, gz); for (int q = 0; q < 4; q++) L[q] += w * A.f[q]; L[4] += w * B.f[0]; L[5] += w * B.f[1]; float iw = 1 / (C.f[3] + 1e-6f); mu += w * C.f[0] * iw; mv += w * (C.f[1] * cs - C.f[2] * sn) * iw; mw += w; Tr *= 1 - a; } if (Tr < .004f) break; }
    if (PN) while (slice < NZS) DT[((size_t)j * W + i) * NZS + slice++] = Tr;
    size_t o = (size_t)j * W + i, Q = (size_t)W * Hh; float *I = IMG.data(); I[o] = L[0]; I[o + Q] = L[1]; I[o + 2 * Q] = L[2]; I[o + 3 * Q] = L[4]; I[o + 4 * Q] = L[5]; I[o + 5 * Q] = 1 - Tr; I[o + 6 * Q] = em; I[o + 7 * Q] = mw > 1e-4f ? mu / mw : 0; I[o + 8 * Q] = mw > 1e-4f ? mv / mw : 0; I[o + 9 * Q] = L[3]; }
  // 굵은 알: 화면에 점으로 찍는다(앞에 있는 먼지에 가린 만큼 옅게)
  if (PN) { size_t Q = (size_t)W * Hh; float *I = IMG.data(); for (size_t i = 0; i < PN; i++) { if (PK[i] != 1) continue; U4 p, v; p.v = PP[i]; v.v = PV[i]; if (v.f[3] <= 0) continue; float x = p.f[0], y = p.f[1], z = p.f[2], u = x, w = y * cs - z * sn, s = y * sn + z * cs; float fi = (u + vw.fw * .5f) / px - .5f, fj = Hh - 1 - ((w + vw.base * Hh * px) / px - .5f); float rad = clampf(v.f[3], .3f, 3.2f) * W * GRK / 256.f, len = clampf(hypotf(v.f[0], v.f[1]) * .006f / px, 0, 5); float dx = 0, dy = 0; float sp = hypotf(v.f[0], v.f[1]) + 1e-5f; dx = v.f[0] / sp; dy = -v.f[1] / sp; int R = (int)(rad + len + 2); float edge = smooth(0, .07f * W, fi) * smooth(W, .93f * W, fi) * smooth(0, .06f * Hh, fj); int sl = (int)clampf((zN - s) / (2 * zN) * NZS, 0, NZS - 1); float gx = x * ih + ox, gy = y * ih - .5f, gz = z * ih + oz; if (outside(gx, gy, gz)) continue; U4 A, B; A.v = samp(L1, gx, gy, gz); B.v = samp(L2, gx, gy, gz); for (int b = -R; b <= R; b++) for (int a = -R; a <= R; a++) { int ii = (int)floorf(fi) + a, jj = (int)floorf(fj) + b; if (ii < 1 || jj < 1 || ii >= W - 1 || jj >= Hh - 1) continue; float qx = ii - fi, qy = jj - fj, al2 = qx * dx + qy * dy; al2 = al2 - clampf(al2, -len, len); float sd = -qx * dy + qy * dx, r = sqrtf(al2 * al2 + sd * sd); float c = clampf(rad - r + .5f, 0, 1) * min(1.f, rad / .7f) * edge; if (c <= 0) continue; size_t o = (size_t)jj * W + ii; float T = DT[o * NZS + sl], k = c * T; if (k <= .003f) continue; float A0 = I[o + 5 * Q], back = max(0.f, 1 - A0); /* 뒤에 있는 것을 가림 */ float keep = 1 - c; float fr = 1 - T; auto put = [&](int pl, float val) { float cur = I[o + pl * Q]; float front = A0 > 1e-4f ? cur * min(1.f, fr / A0) : 0; I[o + pl * Q] = front + (cur - front) * keep + k * val; }; put(0, A.f[0]); put(1, A.f[1]); put(2, A.f[2]); put(3, B.f[0]); put(4, B.f[1]); put(9, A.f[3]); I[o + 5 * Q] = 1 - (1 - A0) * keep; I[o + 6 * Q] *= 1 - c * T; (void)back; } } }
  FILE *f = fopen(path, "wb"); int hd[4] = {W, Hh, 10, 0}; fwrite(hd, 4, 4, f); fwrite(IMG.data(), 4, IMG.size(), f); fclose(f); free(D); free(E); free(L1); free(L2); free(M); free(Gl);
}
// ------------------------------------------------------------------ 상태 저장
double T0; double now() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }
void save(const string &p, float t, int f) { FILE *o = fopen(p.c_str(), "wb"); fwrite(&t, 4, 1, o); fwrite(&f, 4, 1, o); fwrite(&PN, 8, 1, o); fwrite(V, 16, N, o); fwrite(S, 16, N, o); fwrite(ML[0].p, 4, N, o); if (PN) { fwrite(PP, 16, PN, o); fwrite(PV, 16, PN, o); fwrite(PK, 1, PN, o); fwrite(PR, 4, PN, o); } fclose(o); }
bool load(const string &p, float &t, int &f) { FILE *o = fopen(p.c_str(), "rb"); if (!o) return false; size_t r = 0; r += fread(&t, 4, 1, o); r += fread(&f, 4, 1, o); r += fread(&PN, 8, 1, o); r += fread(V, 16, N, o); r += fread(S, 16, N, o); r += fread(ML[0].p, 4, N, o); if (PN) { r += fread(PP, 16, PN, o); r += fread(PV, 16, PN, o); r += fread(PK, 1, PN, o); r += fread(PR, 4, PN, o); } fclose(o); return r > 0; }
#include "scenes.h"
int main(int ac, char **av) {
  T0 = now(); if (ac < 3) { puts("sim <장면> <폴더> [--res r] [--budget s] [--seed n]"); return 1; } string sc = av[1], out = av[2]; filesystem::create_directories(out); float res = 1; double budget = 50; int seed = 1, only = -1; for (int i = 3; i + 1 < ac; i += 2) { string k = av[i]; if (k == "--res") res = atof(av[i + 1]); else if (k == "--budget") budget = atof(av[i + 1]); else if (k == "--seed") seed = atoi(av[i + 1]); else if (k == "--only") only = atoi(av[i + 1]); else setenv(("P_" + k.substr(2)).c_str(), av[i + 1], 1); }
  Scene s = makeScene(sc, res, seed); mgInit(); if (s.pcap) pInit(s.pcap); int n = s.times.size(), f = 0; float t = s.t0; string st = out + "/state.bin"; if (load(st, t, f)) printf("이어서 t=%.3f f=%d\n", t, f); else s.init(); int steps = 0; if (only >= 0) n = min(n, only + 1);
  printf("%s %dx%dx%d h=%.3f 알갱이 %zu\n", sc.c_str(), NX, NY, NZ, H, PN);
  while (f < n) {
    while (t < s.times[f] - 1e-5f) { float vm = 0;
#pragma omp parallel for reduction(max : vm)
      for (int c = 0; c < N; c++) { U4 v; v.v = V[c]; vm = max(vm, max(fabsf(v.f[0]), max(fabsf(v.f[1]), fabsf(v.f[2])))); }
      float dt = min(s.dtmax * (1 + min(t, 3.f) * s.dtgrow), s.cfl * H / max(vm, .01f)); dt = max(dt, s.dtmin); dt = min(dt, s.times[f] - t); s.source(t, dt); react(dt); if (s.pre) s.pre(t, dt); forces(dt, t); if (PN) particles(dt, t); filt(prm.fv, prm.fs); project(s.cyc); advect(dt); t += dt; steps++;
      if (now() - T0 > budget) { save(st, t, f); printf("쉼 t=%.3f f=%d (%d 걸음, %.1fs)\n", t, f, steps, now() - T0); return 3; } }
    char b[64]; snprintf(b, 64, "/f%03d.raw", f); render((out + b).c_str()); f++; fflush(stdout); if (now() - T0 > budget && f < n) { save(st, t, f); printf("쉼 t=%.3f f=%d (%d 걸음, %.1fs)\n", t, f, steps, now() - T0); return 3; }
  }
  remove(st.c_str()); printf("끝 %d 장 %d 걸음 %.1fs\n", n, steps, now() - T0); return 0;
}
