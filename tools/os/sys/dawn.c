/* The picture that's cut while the machine wakes, straight onto the screen. dawn NAME [START] : runs until it's told to stop, and leaves how far it got in /run/sovnet/awake */
#include "../art/strokes.h"
#include <stdio.h>
#include <fcntl.h>
#include <unistd.h>
#include <signal.h>
#include <time.h>
#include <sys/ioctl.h>
#include <linux/fb.h>
static volatile int stop; static void enough(int s) { stop = 1; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_BOOTTIME, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static int megabytes(void) { FILE *f = fopen("/proc/meminfo", "r"); long k = 4 << 20; if (f) { if (fscanf(f, "MemTotal: %ld", &k) != 1) k = 4 << 20; fclose(f); } return k / 1024; }
static const uint32_t COL[4][3] = {{0xffe9dfca, 0xff0b0806, 0xffff3d14}, {0xffff3d14, 0xff0b0806, 0xfff6ecd8}, {0xff0b0806, 0xffff3d14, 0xfff6ecd8}, {0xff0b0806, 0xfff6ecd8, 0xffff3d14}};
static const char *NAME[4] = {"head", "face", "moon", "two"};
int main(int argc, char **argv) {
  if (argc < 3) return 2; argv[0][0] = '@'; signal(SIGTERM, enough); signal(SIGINT, enough); int which = 0; for (int i = 0; i < 4; i++) if (!strcmp(argv[1], NAME[i])) which = i;
  char p[200]; snprintf(p, 200, "%s/%s.map", argv[2], NAME[which]); static uint8_t map[MW * MH]; int m = open(p, O_RDONLY); if (m < 0 || read(m, map, sizeof map) != sizeof map) return 3; close(m);
  int dev = open("/dev", O_RDONLY | O_DIRECTORY), run = open("/run/sovnet", O_RDONLY | O_DIRECTORY);   /* held open, because the ground is about to move under us when the real system takes over */
  double start = argc > 3 ? atof(argv[3]) : 0, t0 = now(); int mb = megabytes(), w = 0, h = 0, drawn = -1; Field *F = 0; uint32_t *px = 0; unsigned char *row = 0; char id[17] = ""; double last = 0;
  while (!stop) {
    int awake = start + (1000 - start) * (1 - exp(-(now() - t0) / 9)); if (awake > 995) awake = 1000; int fd = openat(dev, "fb0", O_RDWR | O_CLOEXEC);
    if (fd >= 0) { struct fb_var_screeninfo v; struct fb_fix_screeninfo x; if (!ioctl(fd, FBIOGET_VSCREENINFO, &v) && !ioctl(fd, FBIOGET_FSCREENINFO, &x) && (v.bits_per_pixel == 32 || v.bits_per_pixel == 16)) {
        if (strncmp(x.id, id, 16)) { memcpy(id, x.id, 16); v.activate = FB_ACTIVATE_NOW | FB_ACTIVATE_FORCE; ioctl(fd, FBIOPUT_VSCREENINFO, &v); ioctl(fd, FBIOBLANK, FB_BLANK_UNBLANK); drawn = -1; } /* a new screen has to be switched on, since there's no text console to do it */
        if ((int)v.xres != w || (int)v.yres != h) { w = v.xres; h = v.yres; F = field(w, h, mb, map, 7); free(px); free(row); px = malloc(4L * w * h); row = malloc(4L * w); drawn = -1; }
        if (awake != drawn || now() - last > 1.5) { last = now(); draw(F, px, w, 0, 0, w, h, COL[which][0], COL[which][1], COL[which][2], awake, 0, 0, -1, -1, 0);
          if (v.bits_per_pixel == 32 && (int)x.line_length == w * 4) { if (pwrite(fd, px, 4L * w * h, 0)) {} } else for (int y = 0; y < h; y++) { const void *s = px + (long)y * w; int n = w * 4; if (v.bits_per_pixel == 16) { uint16_t *d = (uint16_t *)row; for (int i = 0; i < w; i++) { uint32_t c = px[(long)y * w + i]; d[i] = (c >> 8 & 0xf800) | (c >> 5 & 0x7e0) | (c >> 3 & 31); } s = row; n = w * 2; }
            if (pwrite(fd, s, n, (long)y * x.line_length) < 0) break; }
          v.activate = FB_ACTIVATE_NOW | FB_ACTIVATE_FORCE; ioctl(fd, FBIOPUT_VSCREENINFO, &v); drawn = awake; } } close(fd); }
    usleep(drawn >= 1000 ? 400000 : 70000); }
  int o = openat(run, "awake", O_WRONLY | O_CREAT | O_TRUNC, 0644); if (o >= 0) dprintf(o, "%d\n", drawn < 0 ? (int)start : drawn); return 0; }
