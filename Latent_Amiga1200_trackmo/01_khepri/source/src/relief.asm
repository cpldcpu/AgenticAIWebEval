; Two lines of Copper moves that give 16 colours to one light. The loop fits in the instruction cache.
	xdef	tint_line
	xref	fade_r,fade_g,fade_b
; void tint_line(const u32 *rgb, u32 *upper, u32 *lower, u32 con, u32 reg)     con: move to BPLCON3, reg: move to the first colour
; The colours are number 0 1 4 5 16 17 20 21 from there, then the same two banks further. Tables: component -> upper bits in the high word, lower bits in the low word
ONE	macro
	move.l	(a0)+,d0
	move.b	d0,d3
	move.l	(a3,d3.l*4),d1
	lsr.l	#8,d0
	move.b	d0,d3
	or.l	(a2,d3.l*4),d1
	lsr.l	#8,d0
	or.l	(a1,d0.l*4),d1
	move.w	d1,d2
	move.l	d2,(a5)+
	swap	d1
	move.w	d1,d2
	move.l	d2,(a4)+
	add.l	\1,d2
	endm
tint_line:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0/a4-a6
	move.l	64(sp),d7
	lea	fade_r,a1
	lea	fade_g,a2
	lea	fade_b,a3
	moveq	#0,d3
	move.l	#2<<16,d5
	move.l	#6<<16,d6
	moveq	#1,d4
.bank:	move.l	a6,d0
	move.l	d0,(a4)+
	bset	#9,d0
	move.l	d0,(a5)+
	move.l	d7,d2
	bsr.s	.four
	add.l	#(16-6)*2<<16,d2
	bsr.s	.four
	lea	$4000(a6),a6
	dbf	d4,.bank
	movem.l	(sp)+,d2-d7/a2-a6
	rts
.four:	ONE	d5
	ONE	d6
	ONE	d5
	ONE	d5
	rts
