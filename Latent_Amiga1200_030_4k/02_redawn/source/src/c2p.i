; ---- bytes to planes. The order in the buffer has done two of the five exchanges already; 4, 2 and 1 bits are left
SWAPS	macro				; \1 upper, \2 lower long, \3 shift, \4 mask; uses d4
	move.l	\2,d4
	lsr.l	#\3,d4
	eor.l	\1,d4
	and.l	\4,d4
	eor.l	d4,\1
	lsl.l	#\3,d4
	eor.l	d4,\2
	endm
PAIRS	macro				; longs \1 \1+4 \1+2 \1+6 -> d0-d3
	move.l	\1*4(a0),d0
	move.l	\1*4+16(a0),d1
	SWAPS	d0,d1,4,#$0f0f0f0f
	move.l	\1*4+8(a0),d2
	move.l	\1*4+24(a0),d3
	SWAPS	d2,d3,4,#$0f0f0f0f
	SWAPS	d0,d2,2,d7
	SWAPS	d1,d3,2,d7
	endm
ONES	macro				; \1 (address register) and \2 -> planes \3 and \3-1
	move.l	\1,d5
	SWAPS	d5,\2,1,d6
	move.l	d5,\3*40(a1)
	move.l	\2,\3*40-40(a1)
	endm
c2p:	lea	(chunky.l,a4),a0
	move.l	a2,a1
	movem.l	a2-a6,-(sp)
	lea	filled(a4),a3
	tst.b	which(a4)
	beq.s	.first
	lea	W/32*H(a3),a3
.first:	move.b	keep(a4),-(sp)
	move.l	a3,a4			; which pieces of this screen are not black
	move.l	#$55555555,d6
	move.l	#$33333333,d7
	pea	((H-1)<<16+W/32).l
.next:	movem.l	(a0),d0-d3
	or.l	d1,d0
	or.l	d2,d0
	or.l	d3,d0
	or.l	16(a0),d0
	or.l	20(a0),d0
	or.l	24(a0),d0
	or.l	28(a0),d0
	beq	.black
	st	(a4)+
	PAIRS	0
	move.l	d0,a2
	move.l	d1,a3
	move.l	d2,a5
	move.l	d3,a6
	PAIRS	1
	ONES	a2,d0,7
	ONES	a5,d2,5
	ONES	a3,d1,3
	ONES	a6,d3,1
	tst.b	4(sp)
	bne.s	.done
	clr.l	(a0)			; empty for the next picture
	clr.l	4(a0)
	clr.l	8(a0)
	clr.l	12(a0)
	clr.l	16(a0)
	clr.l	20(a0)
	clr.l	24(a0)
	clr.l	28(a0)
	bra.s	.done
.black:	tst.b	(a4)
	sf	(a4)+
	beq.s	.done
	move.l	d0,(a1)
	move.l	d0,40(a1)
	move.l	d0,80(a1)
	move.l	d0,120(a1)
	move.l	d0,160(a1)
	move.l	d0,200(a1)
	move.l	d0,240(a1)
	move.l	d0,280(a1)
.done:	lea	32(a0),a0
	addq.l	#4,a1
	subq.w	#1,2(sp)
	bne	.next
	move.w	#W/32,2(sp)
	lea	7*40(a1),a1
	subq.w	#1,(sp)
	bpl	.next
	addq.l	#6,sp
	movem.l	(sp)+,a2-a6
	rts
