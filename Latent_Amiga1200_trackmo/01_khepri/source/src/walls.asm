; The maze's inner loops, each inside the instruction cache.
	xdef	wall_rows,wall_planes
; void wall_rows(u8 *to, const u16 *ends, s32 h, s32 dh, u32 bit, u32 n)     h: height * 2^20
; seven points per column, where the rows of the texture begin; neighbours of the same height in one byte go together
wall_rows:
	movem.l	d2-d7/a2,-(sp)
	movem.l	32(sp),a0-a1
	movem.l	40(sp),d0-d2/d7
	subq.w	#1,d7
	moveq	#0,d4
	move.l	d0,d3
	swap	d3
	and.w	#$fff0,d3
.x:	move.l	d0,d5
	swap	d5
	and.w	#$fff0,d5
	cmp.w	d3,d5
	bne.s	.new
.same:	or.b	d2,d4
	add.l	d1,d0
	lsr.b	#1,d2
	beq.s	.byte
	dbf	d7,.x
	bsr.s	.put
	bra.s	.end
.new:	move.w	d5,d6
	bsr.s	.put
	move.w	d6,d3
	bra.s	.same
.byte:	bsr.s	.put
	addq.l	#1,a0
	moveq	#-128,d2
	dbf	d7,.x
.end:	movem.l	(sp)+,d2-d7/a2
	rts
.put:	tst.b	d4
	beq.s	.no
	lea	(a1,d3.w),a2
	move.l	(a2)+,d5
	eor.b	d4,(a0,d5.w)
	swap	d5
	eor.b	d4,(a0,d5.w)
	move.l	(a2)+,d5
	eor.b	d4,(a0,d5.w)
	swap	d5
	eor.b	d4,(a0,d5.w)
	move.l	(a2)+,d5
	eor.b	d4,(a0,d5.w)
	swap	d5
	eor.b	d4,(a0,d5.w)
	move.w	(a2),d5
	eor.b	d4,(a0,d5.w)
	moveq	#0,d4
.no:	rts

; void wall_planes(u8 *to, const u8 *columns, const u32 *bits)       320 columns -> three planes of the texture's column, one of the side
wall_planes:
	movem.l	d2-d3/d7/a2,-(sp)
	movem.l	20(sp),a0-a2
	moveq	#39,d7
	moveq	#0,d0
.b:	moveq	#0,d1
	moveq	#1,d3
.l:	move.l	(a1)+,d2		; four columns
	rol.l	#8,d2
	move.b	d2,d0
	add.l	d1,d1
	or.l	(a2,d0.w*4),d1
	rol.l	#8,d2
	move.b	d2,d0
	add.l	d1,d1
	or.l	(a2,d0.w*4),d1
	rol.l	#8,d2
	move.b	d2,d0
	add.l	d1,d1
	or.l	(a2,d0.w*4),d1
	rol.l	#8,d2
	move.b	d2,d0
	add.l	d1,d1
	or.l	(a2,d0.w*4),d1
	dbf	d3,.l
	move.b	d1,120(a0)
	lsr.w	#8,d1
	move.b	d1,80(a0)
	swap	d1
	move.b	d1,40(a0)
	lsr.w	#8,d1
	move.b	d1,(a0)+
	dbf	d7,.b
	movem.l	(sp)+,d2-d3/d7/a2
	rts

; void wall_places(u8 *to, u8 *end, s32 d, s32 o, s32 de4, s32 oe4, s32 dist, u32 org, u32 side)
; place = org + o * dist / d for every fourth column, straight between them
	xdef	wall_places
wall_places:
	movem.l	d2-d7/a2-a5,-(sp)
	movem.l	44(sp),a0-a1
	movem.l	52(sp),d0-d1/a4-a5
	move.l	68(sp),d5
	movem.l	72(sp),a2-a3
	moveq	#0,d6
	bsr.s	.div
	move.w	d6,d4
.l:	add.l	a4,d0
	add.l	a5,d1
	bsr.s	.div
	move.w	d6,d7
	sub.w	d4,d7
	asr.w	#2,d7
	add.w	a2,d4
	and.w	#$fff,d4
	add.w	a3,d4
	exg	d4,d6
	move.w	d6,d2
	add.w	d7,d6
	move.w	d6,d3
	lsr.w	#8,d3
	move.b	d3,d2
	swap	d2
	add.w	d7,d6
	move.w	d6,d2
	add.w	d7,d6
	move.w	d6,d3
	lsr.w	#8,d3
	move.b	d3,d2
	move.l	d2,(a0)+
	cmp.l	a1,a0
	bcs.s	.l
	movem.l	(sp)+,d2-d7/a2-a5
	rts
.div:	move.l	d0,d7
	asr.l	#7,d7
	ble.s	.bad
	move.l	d1,d6
	asr.l	#8,d6
	muls.w	d5,d6
	add.l	d6,d6
	divs.w	d7,d6
	rts
.bad:	move.w	d4,d6
	rts
