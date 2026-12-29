/* SPDX-License-Identifier: GPL-2.0-or-later (links Hatari) */
#include "machine.h"
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <libretro.h>
#include "main.h"
#include "configuration.h"
#include "gemdos.h"
#include "ikbd.h"
#include "inffile.h"
#include "reset.h"
#include "sound.h"
#include "stMemory.h"

static uint32_t frame[ST_MAXW * ST_MAXH]; const uint32_t *st_pix = frame;
int st_w, st_h, st_nsnd; int16_t st_snd[2 * 8192]; static char sysdir[1024];

static void say(enum retro_log_level level, const char *fmt, ...) {
	if (level < RETRO_LOG_ERROR) return;
	va_list a; va_start(a, fmt); vfprintf(stderr, fmt, a); va_end(a);
}
static const char *option(const char *key) {      /* the machine of the rules: a 520ST, colour monitor, no blitter */
	static const char *set[][2] = { { "hatari_machinetype", "st" }, { "hatari_memory_size", "512" }, { "hatari_blitter", "disabled" },
		{ "hatari_borders", "enabled" }, { "hatari_aspect_correct", "disabled" }, { "hatari_cpu_cycle_exact", "enabled" },
		{ "hatari_cpu_compatible", "enabled" }, { "hatari_monitor_type", "rgb" }, { "hatari_video_timing", "ws3" }, { "hatari_fastboot", "enabled" } };
	for (size_t i = 0; i < sizeof set / sizeof *set; i++) if (!strcmp(key, set[i][0])) return set[i][1];
	return NULL;
}
static bool environment(unsigned cmd, void *data) {
	switch (cmd) {
	case RETRO_ENVIRONMENT_GET_LOG_INTERFACE: ((struct retro_log_callback *)data)->log = say; return true;
	case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY: *(const char **)data = sysdir; return true;
	case RETRO_ENVIRONMENT_GET_VARIABLE: { struct retro_variable *v = data; v->value = option(v->key); return v->value != NULL; }
	case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE: *(bool *)data = false; return true;
	case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT: case RETRO_ENVIRONMENT_SET_GEOMETRY: case RETRO_ENVIRONMENT_SET_SYSTEM_AV_INFO: return true;
	}
	return false;
}
static void video(const void *data, unsigned w, unsigned h, size_t pitch) {
	if (!data || w > ST_MAXW || h > ST_MAXH) return;
	st_w = (int)w; st_h = (int)h;
	for (unsigned y = 0; y < h; y++) memcpy(frame + y * w, (const uint8_t *)data + y * pitch, w * 4);
}
static size_t sound(const int16_t *d, size_t n) {
	if ((size_t)st_nsnd + n > 8192) n = 8192 - (size_t)st_nsnd;
	memcpy(st_snd + 2 * st_nsnd, d, n * 4); st_nsnd += (int)n; return n;
}
static void poll(void) {}
static int16_t input(unsigned a, unsigned b, unsigned c, unsigned d) { (void)a; (void)b; (void)c; (void)d; return 0; }

const char *st_open(const char *dir, int rate) {
	static bool ready;
	if (!ready) {
		snprintf(sysdir, sizeof sysdir, "%s", dir);
		retro_set_environment(environment); retro_set_video_refresh(video); retro_set_audio_sample_batch(sound);
		retro_set_input_poll(poll); retro_set_input_state(input);
		retro_init(); ready = true;
		nAudioFrequency = rate; ConfigureParams.Sound.nPlaybackFreq = rate; Sound_Init();
	}
	GemDOS_UnInitDrives();
	snprintf(ConfigureParams.HardDisk.szHardDiskDirectories[0], sizeof ConfigureParams.HardDisk.szHardDiskDirectories[0], "%s/c", dir);
	ConfigureParams.HardDisk.bUseHardDiskDirectories = true; ConfigureParams.HardDisk.bBootFromHardDisk = true;
	GemDOS_InitDrives();
	if (!INF_SetAutoStart("C:\\DEMO.PRG", 0)) return "cannot start the program";
	Reset_Cold();
	st_nsnd = 0;
	return NULL;
}
void st_frame(void) { st_nsnd = 0; retro_run(); }
void st_key(int sc, bool down) { IKBD_PressSTKey((uint8_t)sc, down); }
const uint8_t *st_ram(void) { return STRam; }
uint32_t st_long(uint32_t a) { return a < ST_RAM - 3 || (a >= 0xE00000 && a < 0xFF0000) ? STMemory_ReadLong(a) : 0; }
uint32_t st_text(uint32_t tlen) {
	uint32_t os = st_long(0x4F2); if (!os) return 0;
	os = st_long(os + 8);                           /* os_beg: the header in the ROM */
	uint32_t bp = st_long(st_long(os + 0x28));      /* p_run -> base page of the current process */
	return bp && !(bp & 1) && bp < ST_RAM - 256 && st_long(bp) == bp && st_long(bp + 12) == tlen ? st_long(bp + 8) : 0;
}
