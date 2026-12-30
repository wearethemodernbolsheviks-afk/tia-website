/* The end of the evening, and the same end if the stick is pulled out: stop every program, wipe what was written, switch off.
   It's locked in memory and needs nothing from the stick, because the stick may be gone. The kernel is started with init_on_free=1, so each page is filled with zeros as it's let go. */
#define _GNU_SOURCE
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/reboot.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>
#include <linux/netlink.h>
static int rq = -1, tmp = -1, drop = -1;
static void empty(int dir, int depth) { if (depth > 60) return; int d2 = openat(dir, ".", O_RDONLY | O_DIRECTORY); if (d2 < 0) return; DIR *d = fdopendir(d2); if (!d) { close(d2); return; } struct dirent *e;
  while ((e = readdir(d))) { if (!strcmp(e->d_name, ".") || !strcmp(e->d_name, "..")) continue; if (unlinkat(dir, e->d_name, 0) == 0) continue;
    int c = openat(dir, e->d_name, O_RDONLY | O_DIRECTORY | O_NOFOLLOW); if (c >= 0) { empty(c, depth + 1); close(c); } unlinkat(dir, e->d_name, AT_REMOVEDIR); } closedir(d); }
/* black, so that the last thing on the screen isn't a picture that's still standing */
static void dark(void) { static char zero[1 << 16]; int f = open("/dev/fb0", O_WRONLY); if (f < 0) return; for (int i = 0; i < 2000; i++) if (write(f, zero, sizeof zero) <= 0) break; close(f); }
static void end(int again) { dark(); for (int i = 0; i < 6; i++) { kill(-1, SIGKILL); usleep(60000); } dark(); if (tmp >= 0) empty(tmp, 0); if (drop >= 0) { if (write(drop, "3", 1)) {} } usleep(150000);
  reboot(again ? RB_AUTOBOOT : RB_POWER_OFF); if (rq >= 0) { if (write(rq, again ? "b" : "o", 1)) {} } for (;;) pause(); }
int main(void) {
  char dev[1024] = "", buf[8192]; int f = open("/run/sovnet/device", O_RDONLY); if (f >= 0) { int n = read(f, dev, sizeof dev - 1); if (n > 0) dev[n] = 0; close(f); } dev[strcspn(dev, "\n")] = 0;
  rq = open("/proc/sysrq-trigger", O_WRONLY); drop = open("/proc/sys/vm/drop_caches", O_WRONLY); tmp = open("/run/sovnet/written", O_RDONLY | O_DIRECTORY); mlockall(MCL_CURRENT | MCL_FUTURE); setsid(); f = open("/proc/self/oom_score_adj", O_WRONLY); if (f >= 0) { if (write(f, "-1000", 5)) {} close(f); }
  mkfifo("/run/sovnet/end", 0620); chmod("/run/sovnet/end", 0620); if (chown("/run/sovnet/end", 0, 1000)) {} struct pollfd p[2]; p[0].fd = open("/run/sovnet/end", O_RDWR | O_NONBLOCK); p[0].events = POLLIN;
  struct sockaddr_nl a = {.nl_family = AF_NETLINK, .nl_pid = getpid(), .nl_groups = 1}; p[1].fd = socket(AF_NETLINK, SOCK_DGRAM, NETLINK_KOBJECT_UEVENT); p[1].events = POLLIN; if (bind(p[1].fd, (void *)&a, sizeof a)) perror("bind");
  struct stat st; for (;;) { int k = poll(p, 2, 2000); if (k == 0) { char s[1100]; snprintf(s, sizeof s, "/sys%s", dev); if (dev[0] && stat(s, &st) && errno == ENOENT) end(0); continue; } if (k < 0) continue;
    if (p[0].revents & POLLIN) { char c = 0; if (read(p[0].fd, &c, 1) == 1 && (c == 'o' || c == 'r')) end(c == 'r'); }
    if (p[1].revents & POLLIN) { struct sockaddr_nl from; socklen_t l = sizeof from; int n = recvfrom(p[1].fd, buf, sizeof buf - 1, 0, (void *)&from, &l); if (n <= 0 || from.nl_pid != 0) continue; buf[n] = 0;
      if (!strncmp(buf, "remove@", 7) && dev[0]) { size_t m = strlen(buf + 7); if (!strncmp(dev, buf + 7, m) && (dev[m] == '/' || dev[m] == 0)) end(0); } } } }
