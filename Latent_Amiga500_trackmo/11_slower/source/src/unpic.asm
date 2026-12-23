; u8 *unpic(const u8 *src, u8 *dst, u32 columns): a picture of wpack.py. 27 x 5 columns of 256 words, 270 bytes from line to line
	xdef unpic
	xdef _unpic
	section .text,code
_unpic:
unpic:	movem.l	d2-d3/a2-a5,-(sp)
	move.l	28(sp),a0
	move.l	32(sp),a5		; top of the column
	lea	litend(pc),a3
	lea	matend(pc),a4
	move.l	36(sp),d3
	subq.w	#1,d3
column:	move.l	a5,a1
next:	move.w	(a0)+,d0
	bmi.s	match
	beq.s	coldone
	add.w	d0,d0
	adda.w	down(pc,d0.w),a1
	add.w	d0,d0
	neg.w	d0
	jmp	(a3,d0.w)
coldone: addq.l	#2,a5
	dbra	d3,column
	move.l	a0,d0			; the next column
	movem.l	(sp)+,d2-d3/a2-a5
	rts
match:	neg.w	d0
	add.w	d0,d0
	adda.w	down(pc,d0.w),a1
	move.w	(a0)+,a2
	adda.l	a1,a2
	move.w	d0,d1
	add.w	d0,d0
	add.w	d1,d0
	neg.w	d0
	jmp	(a4,d0.w)
down:
n	set	0
	rept	61
	dc.w	n*270
n	set	n+1
	endr
	rept	60
	dc.w	n*270
n	set	n+1
	endr
n	set	120
	rept	120
	move.w	(a0)+,-270*n(a1)
n	set	n-1
	endr
litend:	bra	next
n	set	120
	rept	120
	move.w	-270*n(a2),-270*n(a1)
n	set	n-1
	endr
matend:	bra	next
