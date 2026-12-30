/* SPDX-License-Identifier: GPL-2.0-or-later (links Hatari)
 * The website's Atari ST: machine.c behind a few functions that site/atarist/play.js calls. */
#include "machine.h"
#include <stdio.h>
#include <sys/stat.h>
static float mono[8192]; static uint32_t rgba[ST_MAXW * ST_MAXH];
static uint32_t sysbase;                  /* TOS's header, as seen while the program ran */
static const char *save(const char *path, const void *d, int n) {
	FILE *f = fopen(path, "wb"); if (!f || fwrite(d, 1, (size_t)n, f) != (size_t)n) return "cannot store the program"; fclose(f); return NULL;
}
/* a cold start with this ROM and this program; NULL, or what is wrong */
const char *web_start(const void *tos, int ntos, const void *prg, int nprg, int rate) {
	const uint8_t *p = prg; if (nprg < 28 || p[0] != 0x60 || p[1] != 0x1A) return "this is not an Atari program";
	mkdir("/st", 0777); mkdir("/st/c", 0777);
	const char *bad = save("/st/tos.img", tos, ntos); if (!bad) bad = save("/st/c/DEMO.PRG", prg, nprg);
	sysbase = 0;
	return bad ? bad : st_open("/st", rate);
}
int web_frame(void) {                      /* one frame; returns the number of sound samples */
	st_frame();
	for (int i = 0; i < st_w * st_h; i++) { uint32_t c = st_pix[i]; rgba[i] = 0xFF000000u | (c & 255) << 16 | (c & 0xFF00) | (c >> 16 & 255); }
	for (int i = 0; i < st_nsnd; i++) mono[i] = st_snd[2 * i] / 32768.0f;
	return st_nsnd;
}
/* Has the program started, and not yet ended? Only TOS's own tables can tell. A demo may take the machine over and write
 * over them: then nothing shows an end, and it counts as running. It has ended when TOS is there and runs another process. */
int web_running(int tlen) {
	if (st_text((uint32_t)tlen)) { sysbase = st_long(0x4F2); return 1; }
	if (!sysbase) return 0;                                     /* not started yet */
	if (st_long(0x4F2) != sysbase) return 1;
	uint32_t bp = st_long(st_long(st_long(sysbase + 8) + 0x28));
	return !(bp && !(bp & 1) && bp < ST_RAM - 256 && st_long(bp) == bp);
}
int web_width(void) { return st_w; }
int web_height(void) { return st_h; }
const uint32_t *web_pixels(void) { return rgba; }
const float *web_audio(void) { return mono; }
void web_key(int scancode, int down) { st_key(scancode, down != 0); }
