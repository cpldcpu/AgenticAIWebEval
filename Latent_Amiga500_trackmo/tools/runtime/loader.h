// Latent trackmo loader: reads files from DF0 with our own MFM trackloader after sys_take.
//
// load_file() blocks: call it from main(), never from the VBL interrupt. The show keeps running
// in the VBL interrupt while main() loads and decrunches. Its delays are minimums counted in
// raster lines, so interrupts only make them longer. It polls INTREQR bit 1 (DSKBLK) and leaves
// the disk interrupt disabled; do not acknowledge DSKBLK in your own interrupt code.
//
// Typical start:
//   void *tbuf = sys_alloc(LOAD_TRACKBUF, MEMF_CHIP);
//   void *stage = sys_alloc(load_staging_size(), 0);
//   sys_take();
//   load_init(tbuf, stage);
//   load_file(FILE_PIC, dest);          // FILE_* comes from the generated files.h
#pragma once
#include "hw.h"

#define LOAD_TRACKBUF 13600             // chip RAM for one raw track read (6800 words)

void load_init(void *trackbuf_chip, void *staging);
// Stage 2 provides these queries from entry to main, even before load_init.
// For prepacked files stored with pack:false, size includes your own headers.
u16  load_count(void);                  // files on the disk, file 0 is the main program
u32  load_size(u16 file);               // unpacked bytes
u32  load_staging_size(void);           // bytes the staging buffer needs (largest packed file + 4)
void load_file(u16 file, void *dest);   // read, check, decrunch. Retries until it succeeds.
u32  load_first(u16 file);              // the file's first sector on the disk; 11 sectors are a track
void load_part(u16 file, u16 sector, u16 count, void *dest);   // stream a stored file: whole sectors, best up to the end of a track
void load_ahead(void *second_trackbuf_chip);   // optional, after load_init: reads the next track while this one is decoded (files in disk order)
extern void (*load_idle)(void);         // optional: called while the drive turns; may take a field or two
void load_motor_off(void);              // load_file leaves the motor on for the next file

extern volatile u16 load_sectors;       // sectors read so far for the current file (progress)
extern volatile u16 load_total;         // sectors of the current file
extern volatile u16 load_retries;       // failed track reads since load_init (debug)
