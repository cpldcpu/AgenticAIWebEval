; Plot one ring of dots: points (x, y words) from a 64-point table, rotated by starting at index
; rot and wrapping at 64, offset by (cx, cy), clipped to 320x256, set in plane a (and plane b if
; not 0). Near rings (wide != 0) plot all n points 2 px wide; the others every second point.
; void dots(const DArgs *d)
;   0 pts  4 ytab  8 pa  12 pb  16 cx  18 cy  20 rot  22 n  24 wide

	xdef	dots
	section	.text,code
dots:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a0
	move.l	(a0),a1			; points
	move.l	4(a0),a2		; ytab
	move.l	8(a0),a3		; plane a
	move.l	12(a0),a4		; plane b or 0
	move.w	16(a0),d6		; cx
	move.w	18(a0),d7		; cy
	move.w	20(a0),d4
	lsl.w	#2,d4			; byte offset of the first point
	move.w	22(a0),d3
	subq.w	#1,d3
	tst.w	24(a0)
	bne.s	.wide
.pt:	and.w	#252,d4
	move.w	(a1,d4.w),d0
	add.w	d6,d0
	cmp.w	#320,d0
	bhs.s	.skip
	move.w	2(a1,d4.w),d1
	add.w	d7,d1
	cmp.w	#256,d1
	bhs.s	.skip
	add.w	d1,d1
	move.w	(a2,d1.w),d1
	move.w	d0,d2
	lsr.w	#3,d2
	add.w	d2,d1
	not.b	d0			; bit 7 - (x & 7)
	bset	d0,(a3,d1.w)
	move.l	a4,d5
	beq.s	.skip
	bset	d0,(a4,d1.w)
.skip:	addq.w	#8,d4
	dbf	d3,.pt
	movem.l	(sp)+,d2-d7/a2-a4
	rts
.wide:	and.w	#252,d4
	move.w	(a1,d4.w),d0
	add.w	d6,d0
	cmp.w	#319,d0
	bhs.s	.wskip
	move.w	2(a1,d4.w),d1
	add.w	d7,d1
	cmp.w	#256,d1
	bhs.s	.wskip
	add.w	d1,d1
	move.w	(a2,d1.w),d1
	move.w	d0,d2
	lsr.w	#3,d2
	add.w	d2,d1
	not.b	d0
	and.w	#7,d0
	bset	d0,(a3,d1.w)
	bset	d0,(a4,d1.w)
	subq.w	#1,d0			; the pixel to the right
	bpl.s	.same
	moveq	#7,d0
	addq.w	#1,d1
.same:	bset	d0,(a3,d1.w)
	bset	d0,(a4,d1.w)
.wskip:	addq.w	#4,d4
	dbf	d3,.wide
	movem.l	(sp)+,d2-d7/a2-a4
	rts
