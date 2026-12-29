/* SPDX-License-Identifier: GPL-2.0-or-later (links Hatari)
 * LatentCapST: deterministic headless capture for Latent's Atari ST productions, on Hatari's cycle-exact core.
 * LatentCapST --dir D --out PREFIX [--frames N] [--shots a,b,...] [--every N] [--sheet COLS] [--dump a,b,...] [--motion]
 *             [--ymlog] [--watch HEXOFFSET:LEN] [--mark HEXOFFSET[,HEXOFFSET...]] [--from F] [--keys FRAME:HEX,FRAME:-HEX,...]
 * D holds tos.img and c/DEMO.PRG. Frames count from the reset. Offsets count from the start of the program's code, as in the map file. */
#include "machine.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "main.h"
#include "configuration.h"
#include "breakcond.h"
#include "debugcpu.h"
#include "psg.h"
#include "video.h"

#define RATE 48000
#define LIST 65536
static uint32_t crc_tab[256];
static uint32_t crc(uint32_t c, const uint8_t *b, size_t n) {
	if (!crc_tab[1]) for (uint32_t i = 0; i < 256; i++) { uint32_t k = i; for (int j = 0; j < 8; j++) k = k & 1 ? 0xEDB88320u ^ k >> 1 : k >> 1; crc_tab[i] = k; }
	while (n--) c = crc_tab[(c ^ *b++) & 255] ^ c >> 8;
	return c;
}
static void be32(uint8_t *p, uint32_t v) { p[0] = v >> 24; p[1] = v >> 16; p[2] = v >> 8; p[3] = v; }
static void chunk(FILE *f, const char *type, const uint8_t *d, size_t n) {
	uint8_t b[4]; be32(b, (uint32_t)n); fwrite(b, 1, 4, f); fwrite(type, 1, 4, f); if (n) fwrite(d, 1, n, f);
	be32(b, ~crc(crc(~0u, (const uint8_t *)type, 4), d, n)); fwrite(b, 1, 4, f);
}
static void die(const char *m, const char *a) { fprintf(stderr, "LatentCapST: %s %s\n", m, a ? a : ""); exit(2); }
static void png(const char *path, const uint32_t *px, int w, int h) {   /* stored, not compressed: ffmpeg does the rest */
	FILE *f = fopen(path, "wb"); if (!f) die("cannot write", path);
	size_t raw = (size_t)h * (1 + 3 * (size_t)w), zn = 6 + raw + 5 * (raw / 65535 + 1); uint8_t *r = malloc(raw), *z = malloc(zn), *q = z; size_t k = 0;
	for (int y = 0; y < h; y++) { r[k++] = 0; for (int x = 0; x < w; x++) { uint32_t c = px[y * w + x]; r[k++] = c >> 16; r[k++] = c >> 8; r[k++] = c; } }
	uint32_t a = 1, b = 0; for (size_t i = 0; i < raw; i++) { a = (a + r[i]) % 65521; b = (b + a) % 65521; }
	*q++ = 0x78; *q++ = 1;
	for (size_t p = 0; p < raw; p += 65535) { size_t n = raw - p < 65535 ? raw - p : 65535; *q++ = p + n == raw; *q++ = n; *q++ = n >> 8; *q++ = ~n; *q++ = ~n >> 8; memcpy(q, r + p, n); q += n; }
	be32(q, b << 16 | a); q += 4;
	uint8_t ih[13] = { 0 }; be32(ih, (uint32_t)w); be32(ih + 4, (uint32_t)h); ih[8] = 8; ih[9] = 2;
	fwrite("\x89PNG\r\n\x1a\n", 1, 8, f); chunk(f, "IHDR", ih, 13); chunk(f, "IDAT", z, (size_t)(q - z)); chunk(f, "IEND", NULL, 0); fclose(f); free(r); free(z);
}
static int list(char *s, long *v, int base) { int n = 0; for (char *t = strtok(s, ","); t && n < LIST; t = strtok(NULL, ",")) v[n++] = strtol(t, NULL, base); return n; }
static bool in(const long *v, int n, long x) { while (n--) if (*v++ == x) return true; return false; }
static FILE *out(const char *prefix, const char *end) { char p[2048]; snprintf(p, sizeof p, "%s%s", prefix, end); FILE *f = fopen(p, "wb"); if (!f) die("cannot write", p); return f; }

int main(int argc, char **argv) {
	static long shots[LIST], dumps[LIST], marks[64], kf[4096]; static int kc[4096]; int ns = 0, nd = 0, nm = 0, nk = 0, cols = 0, wlen = 0;
	long frames = 500, every = 0, from = 0, watch = -1; const char *dir = NULL, *pre = NULL; bool motion = false, ymlog = false;
	for (int i = 1; i < argc; i++) {
		char *a = argv[i]; if (!strcmp(a, "--motion")) { motion = true; continue; } if (!strcmp(a, "--ymlog")) { ymlog = true; continue; }
		if (i + 1 >= argc) die("missing value for", a);
		char *v = argv[++i];
		if (!strcmp(a, "--dir")) dir = v; else if (!strcmp(a, "--out")) pre = v; else if (!strcmp(a, "--frames")) frames = atol(v);
		else if (!strcmp(a, "--every")) every = atol(v); else if (!strcmp(a, "--from")) from = atol(v); else if (!strcmp(a, "--sheet")) cols = atoi(v);
		else if (!strcmp(a, "--shots")) ns = list(v, shots, 10); else if (!strcmp(a, "--dump")) nd = list(v, dumps, 10); else if (!strcmp(a, "--mark")) nm = list(v, marks, 16);
		else if (!strcmp(a, "--watch")) { char *c = strchr(v, ':'); watch = strtol(v, NULL, 16); wlen = c ? atoi(c + 1) : 4; }
		else if (!strcmp(a, "--keys")) for (char *t = strtok(v, ","); t && nk < 4096; t = strtok(NULL, ",")) { char *c = strchr(t, ':'); if (!c) die("bad key", t); kf[nk] = atol(t); kc[nk++] = (int)strtol(c + 1, NULL, 16); }
		else die("unknown argument", a);
	}
	if (!dir || !pre) die("usage: see the top of LatentCapST.c", NULL);
	char path[2048]; snprintf(path, sizeof path, "%s/c/DEMO.PRG", dir);
	FILE *f = fopen(path, "rb"); uint8_t head[28]; if (!f || fread(head, 1, 28, f) != 28 || head[0] != 0x60 || head[1] != 0x1A) die("not a TOS program:", path);
	fclose(f); uint32_t tlen = (uint32_t)head[2] << 24 | (uint32_t)head[3] << 16 | (uint32_t)head[4] << 8 | head[5];
	const char *bad = st_open(dir, RATE); if (bad) die(bad, NULL);

	FILE *wav = out(pre, ".wav"), *mot = motion ? out(pre, "_motion.csv") : NULL, *ym = ymlog ? out(pre, "_ym.csv") : NULL, *wat = NULL;
	uint8_t wh[44] = { 0 }; fwrite(wh, 1, 44, wav); uint32_t samples = 0; uint32_t text = 0; long run = -1, left = -1;
	static uint32_t prev[ST_MAXW * ST_MAXH], tiles[16][ST_MAXW * ST_MAXH]; int nt = 0;
	if (mot) fprintf(mot, "frame,changed,colours,screen\n");
	if (ym) fprintf(ym, "frame,r0,r1,r2,r3,r4,r5,r6,r7,r8,r9,r10,r11,r12,r13\n");
	for (long n = 1; n <= frames; n++) {
		for (int k = 0; k < nk; k++) if (kf[k] == n) st_key(abs(kc[k]), kc[k] >= 0);
		st_frame();
		uint32_t t = st_text(tlen);
		if (t && run < 0) {
			run = n; text = t; printf("RUN at frame %ld, code at $%X\n", n, t);
			for (int m = 0; m < nm; m++) { char c[128]; snprintf(c, sizeof c, "pc = $%lX && HBL ! HBL :trace", (unsigned long)(t + (uint32_t)marks[m])); printf("MARK %lX is $%lX\n", (unsigned long)marks[m], (unsigned long)(t + (uint32_t)marks[m])); fflush(stdout); if (!BreakCond_Command(c, false)) die("cannot set a mark", NULL); }
			if (nm) DebugCpu_SetDebugging();
			if (watch >= 0) wat = out(pre, "_watch.csv");
		} else if (!t && run >= 0 && left < 0) { left = n; printf("program ended at frame %ld\n", n); }
		size_t px = (size_t)st_w * (size_t)st_h;
		if (mot) {
			uint32_t set[513]; int c = 0; long ch = 0;
			for (size_t i = 0; i < px; i++) { ch += prev[i] != st_pix[i]; if (c < 512 && (!i || st_pix[i] != st_pix[i - 1])) { int j = 0; while (j < c && set[j] != st_pix[i]) j++; if (j == c) set[c++] = st_pix[i]; } }
			fprintf(mot, "%ld,%ld,%d,%06X\n", n, ch, c, Video_GetScreenBaseAddr()); memcpy(prev, st_pix, px * 4);
		}
		if (ym) { fprintf(ym, "%ld", n); for (int r = 0; r < 14; r++) fprintf(ym, ",%d", PSGRegisters[r]); fputc('\n', ym); }
		if (wat) { fprintf(wat, "%ld", n); for (int i = 0; i < wlen; i++) fprintf(wat, "%s%02X", i % 2 ? "" : ",", st_ram()[(text + (uint32_t)watch + (uint32_t)i) & (ST_RAM - 1)]); fputc('\n', wat); }
		bool shot = in(shots, ns, n);
		if (shot || (every && n >= from && (n - from) % every == 0)) { snprintf(path, sizeof path, "%s_f%05ld.png", pre, n); png(path, st_pix, st_w, st_h); }
		if (shot && cols && nt < 16) memcpy(tiles[nt++], st_pix, px * 4);
		if (in(dumps, nd, n)) { snprintf(path, sizeof path, "_d%05ld_ram.bin", n); FILE *d = out(pre, path); fwrite(st_ram(), 1, ST_RAM, d); fclose(d); }
		for (int i = 0; i < st_nsnd; i++) { uint8_t b[2] = { (uint8_t)st_snd[2 * i], (uint8_t)(st_snd[2 * i] >> 8) }; fwrite(b, 1, 2, wav); }
		samples += (uint32_t)st_nsnd;
	}
	if (nt) {
		int g = 4, w = st_w, h = st_h, r = (nt + cols - 1) / cols, W = cols * w + (cols - 1) * g, H = r * h + (r - 1) * g; uint32_t *s = calloc((size_t)W * (size_t)H, 4);
		for (int i = 0; i < nt; i++) for (int y = 0; y < h; y++) memcpy(s + (i / cols * (h + g) + y) * W + i % cols * (w + g), tiles[i] + y * w, (size_t)w * 4);
		snprintf(path, sizeof path, "%s_sheet.png", pre); png(path, s, W, H); free(s);
	}
	uint32_t b = samples * 2, v[] = { 0x46464952, 36 + b, 0x45564157, 0x20746D66, 16, 0x00010001, RATE, RATE * 2, 0x00100002, 0x61746164, b };
	for (int i = 0; i < 11; i++) for (int k = 0; k < 4; k++) wh[i * 4 + k] = (uint8_t)(v[i] >> 8 * k);
	fseek(wav, 0, SEEK_SET); fwrite(wh, 1, 44, wav); fclose(wav);
	if (mot) fclose(mot); if (ym) fclose(ym); if (wat) fclose(wat);
	if (run < 0) printf("WARNING: the program never started\n");
	printf("%ld frames of %dx%d, %.1f s of sound\n", frames, st_w, st_h, samples / (double)RATE);
	return 0;
}
