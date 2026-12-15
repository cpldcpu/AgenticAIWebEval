; 32-bit multiply and divide helpers that gcc calls on the 68000 (no libgcc in this toolchain).
; Written for this production. Args on the stack, result in d0.

	xdef	__mulsi3
	xdef	__udivsi3
	xdef	__umodsi3
	xdef	__divsi3
	xdef	__modsi3

	section	.text,code

; u32 __mulsi3(u32 a, u32 b): low 32 bits of a*b
__mulsi3:
	move.w	4(sp),d0		; a.hi
	mulu.w	10(sp),d0		; a.hi * b.lo
	move.w	8(sp),d1		; b.hi
	mulu.w	6(sp),d1		; b.hi * a.lo
	add.w	d1,d0
	swap	d0
	clr.w	d0
	move.w	6(sp),d1
	mulu.w	10(sp),d1		; a.lo * b.lo
	add.l	d1,d0
	rts

; d0 = d0 / d1, d1 = d0 % d1 (unsigned); keeps d2
udivmod:
	move.l	d2,-(sp)
	cmp.l	#$ffff,d1
	bhi.s	.big
	move.l	d0,d2			; divisor fits in 16 bits: two divu steps
	clr.w	d2
	swap	d2			; d2 = n.hi
	divu.w	d1,d2			; d2 = r.hi : q.hi
	move.w	d2,a1
	move.w	d0,d2			; d2 = r.hi : n.lo
	divu.w	d1,d2			; d2 = r : q.lo
	move.w	a1,d0
	swap	d0
	move.w	d2,d0			; d0 = q.hi : q.lo
	moveq	#0,d1
	swap	d2
	move.w	d2,d1			; remainder
	move.l	(sp)+,d2
	rts
.big:	move.l	d3,-(sp)		; shift and subtract, 32 steps
	moveq	#0,d2
	moveq	#31,d3
.loop:	add.l	d0,d0
	addx.l	d2,d2
	cmp.l	d1,d2
	bcs.s	.next
	sub.l	d1,d2
	addq.l	#1,d0
.next:	dbra	d3,.loop
	move.l	d2,d1
	move.l	(sp)+,d3
	move.l	(sp)+,d2
	rts

__udivsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bra.s	udivmod

__umodsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bsr.s	udivmod
	move.l	d1,d0
	rts

; signed: quotient sign = sign(n) ^ sign(d), remainder sign = sign(n)
sdivmod:
	move.l	d0,a0			; remember n
	tst.l	d0
	bpl.s	.np
	neg.l	d0
.np:	tst.l	d1
	bpl.s	.dp
	neg.l	d1
	bsr.s	udivmod
	neg.l	d0			; d < 0: flip quotient
	bra.s	.fix
.dp:	bsr.s	udivmod
.fix:	exg	d0,a0			; d0 = n, a0 = q
	tst.l	d0
	bpl.s	.done
	neg.l	d1			; n < 0: negate remainder and flip quotient
	move.l	a0,d0
	neg.l	d0
	rts
.done:	move.l	a0,d0
	rts

__divsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bra.s	sdivmod

__modsi3:
	move.l	4(sp),d0
	move.l	8(sp),d1
	bsr.s	sdivmod
	move.l	d1,d0
	rts
