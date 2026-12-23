; void c2p(const u8 *src, u8 *dst, u32 plane, u32 row, u32 w32, u32 h): 32 bytes at a time to eight planes

	xdef	c2p
	section	.text,code

swp	macro				; a, b, shift: exchange the masked bits (mask in d6)
	move.l	\2,d4
	lsr.l	#\3,d4
	eor.l	\1,d4
	and.l	d6,d4
	eor.l	d4,\1
	lsl.l	#\3,d4
	eor.l	d4,\2
	endm

half	macro				; every other long: offset
	move.l	\1(a0),d0
	move.l	8+\1(a0),d1
	move.l	16+\1(a0),d2
	move.l	24+\1(a0),d3
	move.w	d0,d4
	swap	d2
	move.w	d2,d0
	move.w	d4,d2
	swap	d2
	move.w	d1,d4
	swap	d3
	move.w	d3,d1
	move.w	d4,d3
	swap	d3
	move.l	#$00ff00ff,d6
	swp	d0,d1,8
	swp	d2,d3,8
	move.l	#$33333333,d6
	swp	d0,d1,2
	swp	d2,d3,2
	move.l	#$55555555,d6
	swp	d0,d2,1
	swp	d1,d3,1
	endm

out	macro				; even, odd
	move.l	\1,d5
	swp	d5,\2,4
	move.l	d5,(a6)
	move.l	\2,(a6,d7.l)
	endm

	cnop	0,16
c2p:	movem.l	d2-d7/a2-a6,-(sp)	; arguments from 48(sp)
	movem.l	48(sp),a0-a1
	move.l	56(sp),d0
	lsl.l	#2,d0
	neg.l	d0
	move.l	d0,d7
.row	move.l	64(sp),d0
	move.l	a1,-(sp)
	move.l	d0,-(sp)
.long	move.l	(a0),d0
	or.l	4(a0),d0
	or.l	8(a0),d0
	or.l	12(a0),d0
	or.l	16(a0),d0
	or.l	20(a0),d0
	or.l	24(a0),d0
	or.l	28(a0),d0
	beq.w	.empty
	half	0
	move.l	d0,a2
	move.l	d2,a3
	move.l	d1,a4
	move.l	d3,a5
	half	4
	move.l	#$0f0f0f0f,d6
	move.l	a1,a6
	sub.l	d7,a6
	sub.l	d7,a6
	sub.l	64(sp),a6		; the plane of 128
	out	a2,d0
	sub.l	64(sp),a6
	out	a3,d2
	sub.l	64(sp),a6
	out	a4,d1
	sub.l	64(sp),a6
	out	a5,d3
.next	lea	32(a0),a0
	addq.l	#4,a1
	subq.l	#1,(sp)
	bne.w	.long
	addq.l	#4,sp
	move.l	(sp)+,a1
	add.l	60(sp),a1
	subq.l	#1,68(sp)
	bne.w	.row
	movem.l	(sp)+,d2-d7/a2-a6
	rts
.empty	move.l	a1,a6
	moveq	#7,d1
.e	move.l	d0,(a6)
	add.l	64(sp),a6
	dbf	d1,.e
	bra.s	.next
