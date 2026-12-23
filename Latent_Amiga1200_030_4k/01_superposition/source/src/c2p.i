; ---- bytes to planes. 32 pixels are 8 longs, numbered in binary ABC. Five exchanges turn them into 32 bits of each plane:
; halves with A, bytes with B, 4 bits with C, then 2 bits with A, 1 bit with B. The first and third first, for B = 0 and for B = 1.
SWAPS	macro				; \1 upper, \2 lower long, \3 shift, \4 mask; uses d4
	move.l	\2,d4
	lsr.l	#\3,d4
	eor.l	\1,d4
	and.l	\4,d4
	eor.l	d4,\1
	lsl.l	#\3,d4
	eor.l	d4,\2
	endm
HALVES	macro
	swap	\2
	move.w	\2,d4
	move.w	\1,\2
	move.w	d4,\1
	swap	\2
	endm
FOUR	macro				; four longs with B = \1 -> d0-d3: AC = 00 01 10 11
	movem.l	(\1*8)(a0),d0/d1
	movem.l	(\1*8+16)(a0),d2/d3
	HALVES	d0,d2
	HALVES	d1,d3
	SWAPS	d0,d1,4,#$0f0f0f0f
	SWAPS	d2,d3,4,#$0f0f0f0f
	endm
LAST	macro				; d0,d2: B = 0; d1,d3: B = 1 (A = 0, A = 1) -> planes from \1 down
	SWAPS	d0,d1,8,d5
	SWAPS	d2,d3,8,d5
	SWAPS	d0,d2,2,d6
	SWAPS	d1,d3,2,d6
	SWAPS	d0,d1,1,d7
	SWAPS	d2,d3,1,d7
	move.l	d0,(\1*40)(a1)
	move.l	d1,(\1*40-40)(a1)
	move.l	d2,(\1*40-80)(a1)
	move.l	d3,(\1*40-120)(a1)
	endm
c2p:	lea	(chunky.l,a4),a0
	move.l	a2,a1
	movem.l	a2-a6,-(sp)
	move.l	#$00ff00ff,d5
	move.l	#$33333333,d6
	move.l	#$55555555,d7
	pea	H-1
.line:	move.w	#W/32,(sp)		; (sp): pieces of 32 pixels, 2(sp): lines
	cmp.w	#H-PH,2(sp)
	bge.s	.next
	move.w	#PW/16,(sp)
.next:	FOUR	0
	move.l	d0,a2
	move.l	d1,a3
	move.l	d2,a4
	move.l	d3,a5
	FOUR	1
	move.l	d1,-(sp)		; C = 1 waits
	move.l	d3,a6
	move.l	d0,d1
	move.l	d2,d3
	move.l	a2,d0
	move.l	a4,d2
	LAST	7
	move.l	a3,d0
	move.l	(sp)+,d1
	move.l	a5,d2
	move.l	a6,d3
	LAST	3
	lea	32(a0),a0
	addq.l	#4,a1
	subq.w	#1,(sp)
	bne	.next
	cmp.w	#H-PH-1,2(sp)		; under the picture the last 64 pixels are always empty
	bgt.s	.full
	lea	64(a0),a0
	addq.l	#8,a1
.full:	lea	7*40(a1),a1
	subq.w	#1,2(sp)
	bpl	.line
	addq.l	#4,sp
	movem.l	(sp)+,a2-a6
	rts

