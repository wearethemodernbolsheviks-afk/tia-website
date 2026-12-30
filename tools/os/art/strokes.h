/* One stroke for every megabyte of memory in the machine, laid out so that together they cut a picture.
   The same code draws it before there is a desktop, on the desktop, and while the machine goes dark. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MW 480
#define MH 270
typedef struct { float x, y, a, len, wid; int wake, rank; } Stroke;
typedef struct { int n, w, h; Stroke *s; int *order; float *f; } Field;

static uint32_t rs = 1; static float rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return (rs >> 8) / 16777216.f; }
static float cell(int x, int y) { uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; return ((h ^ (h >> 16)) & 0xffffff) / 16777216.f; }
static float noise(float x, float y) { int i = floorf(x), j = floorf(y); float u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
  return (cell(i, j) * (1 - u) + cell(i + 1, j) * u) * (1 - v) + (cell(i, j + 1) * (1 - u) + cell(i + 1, j + 1) * u) * v; }

/* summed table, so that any rectangle's weight is four look-ups */
static double *sat; static double sum(int x0, int y0, int x1, int y1) { int W = MW + 1; return sat[y1 * W + x1] - sat[y0 * W + x1] - sat[y1 * W + x0] + sat[y0 * W + x0]; }
static void split(Field *F, float x0, float y0, float x1, float y1, int n, int *k);
static double area(float x0, float y0, float x1, float y1) { /* bilinear edges */
  double t = 0; int a = floorf(x0), b = ceilf(x1), c = floorf(y0), d = ceilf(y1); if (b > MW) b = MW; if (d > MH) d = MH; if (a < 0) a = 0; if (c < 0) c = 0;
  if (b - a > 6 && d - c > 6) return sum((int)(x0 + .5f), (int)(y0 + .5f), (int)(x1 + .5f), (int)(y1 + .5f));
  for (int y = c; y < d; y++) for (int x = a; x < b; x++) { float u = fminf(x + 1, x1) - fmaxf(x, x0), v = fminf(y + 1, y1) - fmaxf(y, y0); if (u > 0 && v > 0) t += u * v * sum(x, y, x + 1, y + 1); } return t; }
static void put(Field *F, float x0, float y0, float x1, float y1, int *k) { Stroke *s = &F->s[(*k)++]; float w = x1 - x0, h = y1 - y0;
  s->x = x0 + w * (.5f + (rnd() - .5f) * .5f); s->y = y0 + h * (.5f + (rnd() - .5f) * .5f); s->len = sqrtf(w * h); }
static void split(Field *F, float x0, float y0, float x1, float y1, int n, int *k) {
  if (n <= 0) return; if (n == 1) { put(F, x0, y0, x1, y1, k); return; }
  int a = n / 2; double want = area(x0, y0, x1, y1) * a / n; int wide = (x1 - x0) > (y1 - y0) * (.8f + rnd() * .5f); float lo = 0, hi = 1;
  for (int i = 0; i < 14; i++) { float m = (lo + hi) / 2; double g = wide ? area(x0, y0, x0 + (x1 - x0) * m, y1) : area(x0, y0, x1, y0 + (y1 - y0) * m); if (g < want) lo = m; else hi = m; }
  float m = (lo + hi) / 2; m = m < .15f ? .15f : m > .85f ? .85f : m;
  if (wide) { float c = x0 + (x1 - x0) * m; split(F, x0, y0, c, y1, a, k); split(F, c, y0, x1, y1, n - a, k); } else { float c = y0 + (y1 - y0) * m; split(F, x0, y0, x1, c, a, k); split(F, x0, c, x1, y1, n - a, k); } }

static float at(const float *f, float x, float y) { int i = x, j = y; if (i < 0) i = 0; if (j < 0) j = 0; if (i > MW - 2) i = MW - 2; if (j > MH - 2) j = MH - 2; float u = x - i, v = y - j; const float *p = f + j * MW + i; return (p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[MW] * (1 - u) + p[MW + 1] * u) * v; }
static void blur(float *f, int r) { float *t = malloc(sizeof(float) * MW * MH); for (int pass = 0; pass < 3; pass++) {
    for (int y = 0; y < MH; y++) for (int x = 0; x < MW; x++) { float s = 0; int c = 0; for (int i = -r; i <= r; i++) if (x + i >= 0 && x + i < MW) s += f[y * MW + x + i], c++; t[y * MW + x] = s / c; }
    for (int y = 0; y < MH; y++) for (int x = 0; x < MW; x++) { float s = 0; int c = 0; for (int i = -r; i <= r; i++) if (y + i >= 0 && y + i < MH) s += t[(y + i) * MW + x], c++; f[y * MW + x] = s / c; } } free(t); }
static const float *key; static int by(const void *a, const void *b) { float d = key[*(int *)a] - key[*(int *)b]; return d < 0 ? -1 : d > 0; }

Field *field(int w, int h, int n, const uint8_t *map, uint32_t seed) {
  Field *F = calloc(1, sizeof *F); F->n = n; F->w = w; F->h = h; F->s = calloc(n, sizeof(Stroke)); F->order = malloc(sizeof(int) * n); rs = seed ? seed : 1; float *f = malloc(sizeof(float) * MW * MH), *g = malloc(sizeof(float) * MW * MH);
  /* keep the picture's shape on any screen: cover it, held to the right-hand side */
  float sc = fmaxf((float)w / MW, (float)h / MH), ox = MW - w / sc, oy = (MH - h / sc) / 2; for (int y = 0; y < MH; y++) for (int x = 0; x < MW; x++) f[y * MW + x] = at((float[]){0}, 0, 0), f[y * MW + x] = map[y * MW + x] / 255.f;
  sat = calloc((MW + 1) * (MH + 1), sizeof(double)); for (int y = 0; y < MH; y++) { double r = 0; for (int x = 0; x < MW; x++) { r += .16 + 1.5 * f[y * MW + x]; sat[(y + 1) * (MW + 1) + x + 1] = sat[y * (MW + 1) + x + 1] + r; } }
  int k = 0; split(F, ox, oy, MW, oy + h / sc, n, &k); free(sat); memcpy(g, f, sizeof(float) * MW * MH); blur(g, 3); float *key1 = malloc(sizeof(float) * n);
  for (int i = 0; i < n; i++) { Stroke *s = &F->s[i]; float d = at(f, s->x, s->y), e = 1.6f, gx = at(g, s->x + e, s->y) - at(g, s->x - e, s->y), gy = at(g, s->x, s->y + e) - at(g, s->x, s->y - e), m = hypotf(gx, gy);
    float wind = -.32f + 1.5f * (noise(s->x / 95, s->y / 70 + 9) - .5f); float a = atan2f(gx, -gy); while (a > wind + M_PI / 2) a -= M_PI; while (a < wind - M_PI / 2) a += M_PI; float t = fminf(1, m * 9); t = t * t * (3 - 2 * t);
    float L = s->len * sc; s->a = wind + (a - wind) * t + (rnd() - .5f) * .12f; s->len = L * (d > .04f ? 1.25f + .5f * d : .62f); s->wid = d > .04f ? L * (.09f + .56f * powf(d, 1.6f)) : L * .075f; if (s->wid < .9f) s->wid = .9f; s->x = (s->x - ox) * sc; s->y = (s->y - oy) * sc;
    float nx = s->x / w, ny = s->y / h; key1[i] = hypotf(nx * 1.3f, (1 - ny)) + .55f * noise(nx * 7 + seed % 97, ny * 4) + .06f * rnd(); s->wake = rnd() * 1000; F->order[i] = i; }
  key = key1; qsort(F->order, n, sizeof(int), by); for (int i = 0; i < n; i++) F->s[F->order[i]].rank = i; free(key1); free(f); free(g); return F; }

void let_go(Field *F) { if (F) { free(F->s); free(F->order); free(F); } }
static inline uint32_t mix(uint32_t a, uint32_t b, int t) { uint32_t rb = ((a & 0xff00ff) * (256 - t) + (b & 0xff00ff) * t) >> 8, g = ((a & 0xff00) * (256 - t) + (b & 0xff00) * t) >> 8; return 0xff000000 | (rb & 0xff00ff) | (g & 0xff00); }
static void line(uint32_t *px, int stride, int X0, int Y0, int X1, int Y1, float x, float y, float a, float len, float wid, uint32_t c) {
  float ux = cosf(a), uy = sinf(a), hl = len / 2, hw = wid / 2, ex = fabsf(ux) * hl + fabsf(uy) * hw + 1, ey = fabsf(uy) * hl + fabsf(ux) * hw + 1; int x0 = x - ex, x1 = x + ex + 1, y0 = y - ey, y1 = y + ey + 1;
  if (x0 < X0) x0 = X0; if (y0 < Y0) y0 = Y0; if (x1 > X1) x1 = X1; if (y1 > Y1) y1 = Y1;
  for (int j = y0; j < y1; j++) for (int i = x0; i < x1; i++) { float dx = i + .5f - x, dy = j + .5f - y, p = fabsf(dx * ux + dy * uy), q = fabsf(-dx * uy + dy * ux); /* a cut from a graver: widest in the middle, nothing at the ends */
      float u = p / hl; float ww = u < 1 ? hw * (1 - u * u * u) : 0; float v = fminf(ww - q + .5f, 1) ; if (p > hl) v = 0; if (v > 0) px[j * stride + i] = mix(px[j * stride + i], c, v * 256); } }

/* awake: 0..1000, how many have been laid down. used: how many are lit. fall: 0..1, going dark. mx,my: the pointer, or -1 */
void draw(const Field *F, uint32_t *px, int stride, int X0, int Y0, int X1, int Y1, uint32_t ground, uint32_t ink, uint32_t lit, int awake, int used, float fall, float mx, float my, float pull) {
  for (int y = Y0; y < Y1; y++) for (int x = X0; x < X1; x++) px[y * stride + x] = ground; float R = F->h * .17f;
  for (int i = 0; i < F->n; i++) { const Stroke *s = &F->s[i]; if (s->wake >= awake) continue; float x = s->x, y = s->y, a = s->a, len = s->len; if (x < X0 - 90 || x > X1 + 90 || y < Y0 - 90 || (y > Y1 + 90)) continue;
    if (fall > 0) { float t = fall * 1.9f - s->wake / 1100.f - .0f; if (t > 0) { if (t >= 1) continue; len *= 1 - t * t; a += (1.57f - a) * fminf(1, t * 2); y += t * t * F->h * .22f; } }
    if (mx >= 0) { float dx = mx - x, dy = my - y, d = hypotf(dx, dy); if (d < R) { float t = (1 - d / R); t = t * t * (3 - 2 * t) * pull; float b = atan2f(dy, dx); while (b > a + M_PI / 2) b -= M_PI; while (b < a - M_PI / 2) b += M_PI; a += (b - a) * t; len *= 1 + .5f * t; } }
    line(px, stride, X0, Y0, X1, Y1, x, y, a, len, s->wid, s->rank < used ? lit : ink); } }
