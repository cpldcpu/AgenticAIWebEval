; Minimal 68000 32-bit integer arithmetic helpers (no libgcc in amiga-debug).

	xdef	__mulsi3
	xdef	__udivsi3
	xdef	__umodsi3
	xdef	__divsi3
	xdef	__modsi3

	section	.text,code

__mulsi3:
	move.w	4(sp),d0		; ah
	mulu.w	10(sp),d0		; ah * bl
	move.w	8(sp),d1		; bh
	mulu.w	6(sp),d1		; bh * al
	add.w	d1,d0
	swap	d0
	clr.w	d0
	move.w	6(sp),d1		; al
	mulu.w	10(sp),d1		; al * bl
	add.l	d1,d0
	rts

__udivsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bsr.s	udiv32
	rts

__umodsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bsr.s	udiv32
	move.l	d1,d0
	rts

; unsigned d0 / d1 -> q in d0, r in d1
udiv32:
	tst.l	d1
	beq.s	.zero
	cmp.l	#$10000,d1
	bcc.s	.slow
	move.l	d2,-(sp)
	move.w	d0,d2
	clr.w	d0
	swap	d0
	divu.w	d1,d0
	move.l	d0,-(sp)
	move.w	d2,d0
	divu.w	d1,d0
	move.w	d0,d2
	swap	d0
	moveq	#0,d1
	move.w	d0,d1
	move.l	(sp)+,d0
	swap	d0
	move.w	d2,d0
	move.l	(sp)+,d2
	rts
.slow:
	movem.l	d2-d3,-(sp)
	moveq	#0,d2
	moveq	#31,d3
.lp:	add.l	d0,d0
	addx.l	d2,d2
	cmp.l	d1,d2
	bcs.s	.next
	sub.l	d1,d2
	addq.w	#1,d0
.next:	dbf	d3,.lp
	move.l	d2,d1
	movem.l	(sp)+,d2-d3
	rts
.zero:
	moveq	#0,d0
	moveq	#0,d1
	rts

__divsi3:
	movem.l	d2,-(sp)
	move.l	8(sp),d0
	move.l	12(sp),d1
	move.l	d0,d2
	eor.l	d1,d2
	tst.l	d0
	bpl.s	.pa
	neg.l	d0
.pa:	tst.l	d1
	bpl.s	.pb
	neg.l	d1
.pb:	bsr	udiv32
	tst.l	d2
	bpl.s	.done
	neg.l	d0
.done:	movem.l	(sp)+,d2
	rts

__modsi3:
	movem.l	d2,-(sp)
	move.l	8(sp),d0
	move.l	12(sp),d1
	move.l	d0,d2
	tst.l	d0
	bpl.s	.pa
	neg.l	d0
.pa:	tst.l	d1
	bpl.s	.pb
	neg.l	d1
.pb:	bsr	udiv32
	move.l	d1,d0
	tst.l	d2
	bpl.s	.done
	neg.l	d0
.done:	movem.l	(sp)+,d2
	rts
