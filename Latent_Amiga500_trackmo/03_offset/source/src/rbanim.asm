; Rainbow animation: writes the two animated colour values of 224 consecutive blocks.
; void rb_anim(u8 *blk, const u16 *s14, const u16 *s15, u16 passes)
;   blk: first block (52 bytes each; colour 14's value at byte 46, colour 15's at byte 50)
;   s14, s15: the tables, read forward one word a block. `passes` passes of 32 blocks (7: 224 blocks).
	include	"rbcfg.i"
	xdef	rb_anim
	section	.text,code
rb_anim:
	move.l	a2,-(sp)		; a2 is callee-saved in the C ABI
	move.l	8(sp),a0
	move.l	12(sp),a1
	move.l	16(sp),a2
	move.l	20(sp),d0
	subq.w	#1,d0			; passes - 1
.l:
n	set	0
	rept	32
	move.w	(a1)+,46+n(a0)
	move.w	(a2)+,50+n(a0)
n	set	n+RB_BLK
	endr
	lea	32*RB_BLK(a0),a0
	dbra	d0,.l
	move.l	(sp)+,a2
	rts
