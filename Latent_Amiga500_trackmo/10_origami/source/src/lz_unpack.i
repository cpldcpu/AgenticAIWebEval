; Include once in a demo .asm file for the C interface to tools/lzdec.i.
; u8 *lz_unpack(const u8 *src, u32 srclen, u8 *dst)  -> returns the end of the output (a0 = src, d4 = src + srclen)
	xdef	lz_unpack
	section	.text,code

lz_unpack:
	movem.l	d2-d4/a2,-(sp)
	move.l	20(sp),a0
	move.l	24(sp),d4
	move.l	28(sp),a1
	include "lzdec.i"
        move.l	a1,d0
	movem.l	(sp)+,d2-d4/a2
	rts
