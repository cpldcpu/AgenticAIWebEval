; ---- the land. First mountains: every square gets its middle from the corners and a random step, smaller and smaller
CORNER	macro
	move.l	d3,d0
	\1.l	\2,d0
	and.l	d1,d0
	add.w	(a0,d0.l*2),a5
	endm
make:	lea	(terrain.l,a4),a0
	moveq	#5,d6			; the seed: this one looked best
	move.w	#10500,a3
	moveq	#64,d7
	add.w	d7,d7
.level:	move.l	d7,d4
	mulu.w	#513,d4
	move.l	d7,d5
	mulu.w	#511,d5
	move.l	d7,d2
	move.l	d7,a1
	add.l	a1,a1
	bsr	.pass
	move.l	d7,d4
	move.l	d7,d5
	lsl.l	#8,d5
	add.l	d5,d5
	moveq	#0,d2
	move.l	d7,a1
	bsr	.pass
	move.w	a3,d0
	mulu.w	#150,d0
	lsr.l	#8,d0
	move.w	d0,a3
	lsr.w	#1,d7
	bne.s	.level
; ---- the mountains upside down and squeezed are clouds: 384 x 64, thin at the rim
	move.l	chip(pc),a1
	add.l	#sprites+16,a1
	lea	bayer(pc),a3
	moveq	#0,d7
.cy:	moveq	#0,d6
.cx:	move.l	d7,d0
	moveq	#11,d1
	lsl.l	d1,d0
	add.w	d6,d0			; four lines down, one right
	move.w	((192*N*2).l,a0,d0.l*2),d0
	asr.w	#6,d0
	moveq	#32,d1			; two banks, one more to the right
	and.w	d7,d1
	lsl.w	#2,d1
	add.w	#130,d1
	sub.w	d6,d1
	bpl.s	.r
	neg.w	d1
.r:	sub.w	#60,d1
	bmi.s	.core
	lsl.w	#2,d1
	sub.w	d1,d0
.core:	moveq	#31,d1
	and.w	d7,d1
	sub.w	#16,d1
	bpl.s	.d
	neg.w	d1
.d:	lsl.w	#3,d1
	sub.w	d1,d0
	add.w	#CLOUDS,d0
	moveq	#3,d1
	and.w	d6,d1
	moveq	#3,d2
	and.w	d7,d2
	lsl.w	#2,d2
	add.w	d2,d1
	moveq	#0,d2
	move.b	(a3,d1.w),d2
	lsl.w	#3,d2
	sub.w	d2,d0			; above 0: thin, above 128: thick
	ble.s	.clear
	move.l	d6,d1
	lsr.w	#6,d1
	mulu.w	#SPRITE*8-64,d1
	add.l	d6,d1
	cmp.w	#128,d0
	bls.s	.thin
	moveq	#64,d2
	add.l	d2,d1
.thin:	bfset	(a1){d1:1}
.clear:	addq.w	#1,d6
	cmp.w	#384,d6
	bne.s	.cx
	lea	16(a1),a1
	addq.w	#1,d7
	cmp.w	#64,d7
	bne	.cy
	bra	valley
.pass:	move.l	a1,d3
	eor.w	d2,d3
	and.w	d7,d3
	move.l	d2,d0
	lsl.l	#8,d0
	add.l	d0,d0
	add.l	d0,d3
	lea	N,a2
	add.l	d0,a2
.point:	sub.l	a5,a5
	move.l	#N*N-1,d1
	CORNER	add,d4
	CORNER	sub,d4
	CORNER	add,d5
	CORNER	sub,d5
	mulu.w	#7921,d6
	addq.w	#7,d6
	move.w	a3,d0
	muls.w	d6,d0
	moveq	#15,d1
	asr.l	d1,d0
	move.l	a5,d1
	asr.l	#2,d1
	add.w	d1,d0
	move.w	d0,(a0,d3.l*2)
	add.l	d7,d3
	add.l	d7,d3
	cmp.l	a2,d3
	bcs.s	.point
	add.l	a1,d2
	cmp.w	#N,d2
	bcs.s	.pass
	rts
; ---- then a fjord that winds through them
valley:	lea	sinus(a4),a3
	lea	mid(a4),a1
	moveq	#0,d7
.y:	move.w	d7,d0
	add.w	d0,d0
	move.w	d0,d1
	and.w	#1023,d0
	move.w	(a3,d0.w*2),d2
	muls.w	#40,d2
	move.w	512(a3,d0.w*2),d5	; its width
	muls.w	#20,d5
	add.w	d1,d1
	and.w	#1023,d1
	move.w	(a3,d1.w*2),d3
	muls.w	#10,d3
	add.l	d3,d2
	move.l	d2,d0
	asr.l	#8,d0
	add.w	#256*64,d0
	move.w	d0,(a1)+
	moveq	#14,d0
	asr.l	d0,d2
	asr.l	d0,d5
	add.w	#48,d5
	add.w	#256,d2
	neg.w	d2			; x - middle
	move.w	#N-1,d6
.x:	move.w	d2,d0
	bpl.s	.right
	neg.w	d0
.right:	sub.w	d5,d0
	bpl.s	.wall
	moveq	#0,d0
.wall:	add.w	d0,d0
	cmp.w	#255,d0
	bls.s	.v
	move.w	#255,d0
.v:	move.w	(a0),d1
	asr.w	#7,d1
	add.w	#95,d1
	bpl.s	.positive
	moveq	#0,d1
.positive: cmp.w #255,d1
	bls.s	.h
	move.w	#255,d1
.h:	mulu.w	d1,d0
	lsr.l	#1,d0
	move.w	d0,(a0)+
	addq.w	#1,d2
	dbra	d6,.x
	addq.w	#1,d7
	cmp.w	#N,d7
	bne	.y
; ---- the way to the sun, ten steps, longer and longer
	lea	steps(a4),a0
	move.w	#2*256,d7
	moveq	#9,d6
.step:	move.w	d7,d0
	lsr.w	#8,d0
	moveq	#0,d1
	move.w	d0,d1
	mulu.w	#225,d1
	add.w	#128,d1
	clr.b	d1
	add.l	d1,d1
	move.w	d0,d2
	muls.w	#-123,d2
	add.w	#128,d2
	asr.w	#8,d2
	ext.l	d2
	add.l	d2,d1
	move.l	d1,(a0)+
	move.l	#32768,d1
	divu.w	d0,d1
	move.w	d1,(a0)+
	mulu.w	#371,d7
	lsr.l	#8,d7
	add.w	#256,d7
	dbra	d6,.step
; ---- when does the sun come over what is in its way? That, and the slope, is all the colour there is
	lea	(terrain.l,a4),a0
	lea	(hmap.l,a4),a1
	lea	bayer(pc),a5
	sub.w	#N,a1
	move.l	#-N,d3
	move.l	#N*N-1,d7
.place:	move.l	d3,d0
	and.l	d7,d0
	move.w	(a0,d0.l*2),d4
	move.w	d4,d0
	lsr.w	#7,d0
	move.b	d0,(a1)+
	beq	.sea
	lea	steps(a4),a3
	moveq	#0,d5
	moveq	#9,d6
.look:	move.l	(a3)+,d0
	add.l	d3,d0
	and.l	d7,d0
	move.w	(a0,d0.l*2),d1
	move.w	(a3)+,d2
	sub.w	d4,d1
	ble.s	.lower
	mulu.w	d2,d1
	cmp.l	d5,d1
	bls.s	.lower
	move.l	d1,d5
.lower:	dbra	d6,.look
	move.l	d3,d0
	lsr.l	#7,d0
	moveq	#12,d1
	and.w	d1,d0
	moveq	#3,d1
	and.w	d3,d1
	add.w	d1,d0
	moveq	#0,d6
	move.b	(a5,d0.w),d6		; d6 = 0..15 for the grid
	move.l	d5,d0
	add.l	d0,d5
	add.l	d0,d5
	moveq	#15,d0
	lsr.l	d0,d5
	move.w	d6,d0
	lsl.w	#3,d0
	add.w	d0,d5
	add.w	#20,d5
	lsr.w	#6,d5
	cmp.w	#7,d5
	bls.s	.t
	moveq	#7,d5
.t:	moveq	#0,d0			; the slope: five points
	move.w	d4,d0
	mulu.w	#5,d0
	move.l	d0,a2
	move.l	d3,d0
	add.l	#1536-3,d0
	and.l	d7,d0
	sub.w	(a0,d0.l*2),a2
	move.l	d3,d0
	add.l	#1024+2,d0
	and.l	d7,d0
	sub.w	(a0,d0.l*2),a2
	sub.w	(a0,d0.l*2),a2
	move.l	d3,d0
	sub.l	#1024+2,d0
	and.l	d7,d0
	sub.w	(a0,d0.l*2),a2
	sub.w	(a0,d0.l*2),a2
	move.l	a2,d0
	muls.l	#6,d0
	asr.l	#8,d0
	and.w	#7,d6
	add.w	d6,d0
	add.w	#30,d0
	asr.w	#4,d0
	bpl.s	.s0
	moveq	#0,d0
.s0:	cmp.w	#3,d0
	bls.s	.s3
	moveq	#3,d0
.s3:	lsl.w	#2,d5
	add.w	d5,d0
	mulu.w	#7,d0
	add.w	#16,d0
	move.b	d0,((cmap-hmap-1).l,a1)
.sea:	addq.l	#1,d3
	cmp.l	#N*N+N,d3
	blt	.place
	rts
