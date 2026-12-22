; void shrinkler_decrunch(const void *src, void *dst)
; C wrapper around Blueberry's ShrinklerDecompress (see ../shrinkler.i). Needs 3 KB of stack.

	xdef	shrinkler_decrunch

	section	.text,code
shrinkler_decrunch:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a0
	move.l	52(sp),a1
	sub.l	a2,a2
	moveq	#1,d7
	bsr.w	ShrinklerDecompress
	movem.l	(sp)+,d2-d7/a2-a6
	rts

	include	"shrinkler.i"
