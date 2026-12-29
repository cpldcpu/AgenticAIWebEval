/* SPDX-License-Identifier: GPL-2.0-or-later (links Hatari)
 * One Atari 520ST on Hatari's own core, one frame per call, without SDL. Used by LatentCapST.c and web.c.
 * It drives the libretro front end that is part of Hatari's sources (src/retro). */
#ifndef LATENT_ST_MACHINE_H
#define LATENT_ST_MACHINE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define ST_RAM 0x80000
#define ST_MAXW 832
#define ST_MAXH 576
#define ST_FPS (8021247.0 / 160256.0)      /* PAL: 313 lines of 512 cycles, 50.05 frames per second */
/* dir: a directory with tos.img and c/DEMO.PRG in it. Returns NULL, or what is wrong. */
const char *st_open(const char *dir, int rate);
void st_frame(void);                       /* run one frame; afterwards st_pix, st_w, st_h, st_snd and st_nsnd are valid */
extern const uint32_t *st_pix;             /* 0x00RRGGBB */
extern int st_w, st_h, st_nsnd;
extern int16_t st_snd[];                   /* stereo pairs, st_nsnd of them, both channels are the same on an ST */
void st_key(int scancode, bool down);      /* the ST's own scan codes: 0x39 space, 0x01 Esc ... */
uint32_t st_long(uint32_t address);        /* read RAM or ROM, no side effects */
const uint8_t *st_ram(void);               /* 512 KB */
uint32_t st_text(uint32_t tlen);           /* start of the running program's code, if its text segment has this length; else 0 */
#endif
