LONG	= 100				; the longest column of a piece
; ---- the shape: a torus, scaled from its centre by a wave of LOBES hills round the ring. The scale m only divides the distance in the
; perspective, and the normal is the one of the torus, leant along the ring by atan(m'/m * factor). So nothing is stored.
VEC	macro				; angle d0 (in the ring) -> the turned direction at \1: x y z
	and.w	#1023,d0
	move.w	512(a6,d0.w*2),d1	; cos: x
	move.w	(a6,d0.w*2),d2
	move.w	d2,d3
	muls.w	cb(a4),d2
	muls.w	sb(a4),d3
	lsl.l	#2,d2
	swap	d2			; y
	lsl.l	#2,d3
	swap	d3
	move.w	d3,\1+4(a4)
	move.w	d1,d3
	move.w	d2,d4
	muls.w	ca(a4),d1
	muls.w	sa(a4),d2
	sub.l	d2,d1
	lsl.l	#2,d1
	swap	d1
	move.w	d1,\1(a4)
	muls.w	sa(a4),d3
	muls.w	ca(a4),d4
	add.l	d4,d3
	lsl.l	#2,d3
	swap	d3
	move.w	d3,\1+2(a4)
	endm
TILT	macro				; cos * outwards + sin * axis -> \2
	move.w	er+\1(a4),\2
	muls.w	d0,\2
	move.w	axis+\1(a4),\3
	muls.w	d1,\3
	add.l	\3,\2
	lsl.l	#2,\2
	swap	\2
	endm
object:	lea	sinus(a4),a6
	move.w	time(pc),d0
	move.w	d0,d7
	lsl.w	#1,d0
	and.w	#1023,d0
	move.w	(a6,d0.w*2),sa(a4)
	move.w	512(a6,d0.w*2),ca(a4)
	move.w	d7,d0
	mulu.w	#5,d0
	lsr.w	#1,d0
	and.w	#1023,d0
	move.w	(a6,d0.w*2),d1
	move.w	d1,sb(a4)
	move.w	512(a6,d0.w*2),cb(a4)
	move.w	cb(a4),axis+4(a4)	; the axis: 0 0 1, turned the same way
	move.w	d1,d2
	muls.w	sa(a4),d1
	lsl.l	#2,d1
	swap	d1
	move.w	d1,axis(a4)
	muls.w	ca(a4),d2
	neg.l	d2
	lsl.l	#2,d2
	swap	d2
	move.w	d2,axis+2(a4)

	lea	points(a4),a0
	moveq	#0,d6			; along the ring
.ring:	move.w	d6,-(sp)
	moveq	#10,d7
	lsl.l	d7,d6
	divu.w	#NU,d6
	move.w	d6,d7
	move.w	time(pc),d0
	add.w	d7,d0
	move.w	d0,-(sp)
	VEC	er
	move.w	(sp)+,d0
	add.w	#256,d0
	VEC	eu
	move.w	d7,d0			; the wave
	mulu.w	lobes(a4),d0
	and.w	#1023,d0
	move.w	(a6,d0.w*2),d1
	add.w	#16384,d1
	move.w	hills(a4),d2		; 16384 = 1
	mulu.w	d2,d1
	add.l	d1,d1
	swap	d1
	move.w	#16384,d3
	sub.w	d1,d3			; m
	moveq	#0,d0
	move.w	far(a4),d0
	swap	d0
	lsr.l	#3,d0
	divu.w	d3,d0
	add.w	d0,d0
	move.w	d0,dist(a4)
	move.w	d3,wide(a4)
	move.w	d7,d0
	mulu.w	lobes(a4),d0
	and.w	#1023,d0
	move.w	512(a6,d0.w*2),d1
	muls.w	d2,d1
	swap	d1
	muls.w	lobes(a4),d1
	lsl.l	#8,d1
	lsl.l	#4,d1			; amplitude * n * cos / 2
	divs.w	d3,d1			; 2048 = 1
	move.w	d1,slope(a4)

	lea	vtab(a4),a1
	moveq	#NV,d6
.point:	movem.w	(a1),d0/d1
	addq.l	#4,a1
	TILT	0,d2,d5
	TILT	2,d3,d5
	TILT	4,d4,d5
	move.w	er(a4),d0		; place: outwards + tilt/2, 2048 = 1
	move.w	d2,d1
	asr.w	#1,d1
	add.w	d1,d0
	ext.l	d0
	lsl.l	#5,d0
	move.w	er+2(a4),d1
	move.w	d3,d5
	asr.w	#1,d5
	add.w	d5,d1
	ext.l	d1
	lsl.l	#4,d1			; the lines are doubled
	asr.w	#1,d4
	add.w	er+4(a4),d4
	asr.w	#3,d4
	add.w	dist(a4),d4
	divs.w	d4,d0
	divs.w	d4,d1
	add.w	#W/2,d0
	add.w	#H/2,d1
	move.w	d0,(a0)+
	move.w	d1,(a0)+
	move.w	(a1),d5
	addq.l	#4,a1
	muls.w	slope(a4),d5
	swap	d5			; 256 = 1
	lea	angle+2048(a4),a2
	move.w	(a2,d5.w*2),d5
	lea	(a6,d5.w*2),a2
	muls.w	512(a2),d2
	muls.w	512(a2),d3
	move.w	(a2),d5
	move.w	d5,d1
	muls.w	eu(a4),d5
	muls.w	eu+2(a4),d1
	add.l	d5,d2
	add.l	d1,d3
	lsl.l	#2,d2			; -63..63 texels
	swap	d2
	lsl.l	#2,d3
	swap	d3
	move.w	d2,(a0)+
	move.w	d3,(a0)+
	muls.w	wide(a4),d4		; the true depth
	lsl.l	#2,d4
	swap	d4
	move.w	d4,(a0)+
	addq.l	#6,a0
	dbra	d6,.point
	move.w	(sp)+,d6
	addq.w	#1,d6
	cmp.w	#NU,d6
	bls	.ring
	ifd	DEBUG
	lea	$dff000,a5
	endc
	MARK	2

; ---- sort by depth: lists
	lea	bucket(a4),a2
	move.w	#512/2-1,d0
.empty:	clr.l	(a2)+
	dbra	d0,.empty
	lea	bucket(a4),a2
	lea	points(a4),a0
	moveq	#0,d0			; where in points, plus one
	moveq	#NU-1,d7
.along:	moveq	#NV-1,d6
.quad:	movem.w	(a0),d2/d3
	movem.w	VX(a0),d4/d5
	sub.w	RING+VX(a0),d2
	sub.w	RING+VX+2(a0),d3
	sub.w	RING(a0),d4
	sub.w	RING+2(a0),d5
	muls.w	d4,d3
	muls.w	d5,d2
	cmp.l	d3,d2
	ble.s	.hidden
	move.w	8(a0),d1
	add.w	RING+VX+8(a0),d1
	lsr.w	#6,d1
	and.w	#511,d1
	move.w	(a2,d1.w*2),10(a0)
	move.w	a0,d0
	sub.w	a4,d0			; never 0: the points lie below a4
	move.w	d0,(a2,d1.w*2)
.hidden: lea	VX(a0),a0
	dbra	d6,.quad
	lea	VX(a0),a0
	dbra	d7,.along

	lea	bucket+1024(a4),a2
	move.w	#511,d7
.list:	move.w	-(a2),d0
	beq.s	.none
	movem.l	d7/a2,-(sp)
.chain:	lea	(a4,d0.w),a0
	move.l	a0,-(sp)
	bsr.s	quad
	move.l	(sp)+,a0
	move.w	10(a0),d0
	bne.s	.chain
	movem.l	(sp)+,d7/a2
.none:	dbra	d7,.list
	rts

; ---- a piece: points a0, a0+VX, a0+RING+VX, a0+RING
quad:	movem.w	(a0),d0-d3		; the two diagonals
	lea	RING(a0),a1
	movem.w	VX(a1),d4-d7
	sub.w	d0,d4
	sub.w	d1,d5
	sub.w	d2,d6
	sub.w	d3,d7
	movem.w	(a1),d0-d3
	sub.w	VX(a0),d0
	sub.w	VX+2(a0),d1
	sub.w	VX+4(a0),d2
	sub.w	VX+6(a0),d3
	muls.w	d4,d1
	muls.w	d0,d5
	sub.l	d5,d1			; the area: which side we see
	muls.w	d4,d2
	muls.w	d0,d6
	sub.l	d6,d2
	divs.w	d1,d2			; steps of u and v down a column
	bvc.s	.u
	moveq	#0,d2			; a sliver
.u:
	muls.w	d4,d3
	muls.w	d0,d7
	sub.l	d7,d3
	divs.w	d1,d3
	bvc.s	.v
	moveq	#0,d3
.v:	movem.w	d2/d3,-(sp)
	move.l	#2000<<16,minx(a4)
	lea	VX(a0),a2
	move.l	a1,a3
	bsr.s	edge			; 0 1
	move.l	a2,a0
	lea	VX(a3),a2
	bsr.s	edge			; 1 2
	move.l	a2,a0
	move.l	a3,a2
	bsr.s	edge			; 2 3
	move.l	a2,a0
	lea	-RING(a3),a2
	bsr.s	edge
	bra	columnwise
edge:	move.l	a2,a1			; from a0 to a1, for every column between them
	move.w	(a1),d0
	sub.w	(a0),d0
	beq.s	.none
	bmi.s	.lower
	bsr.s	.slope			; the upper edge: y, u and v
	movem.w	4(a0),d2/d3
	movem.w	4(a1),d5/d6
	sub.w	d2,d5
	sub.w	d3,d6
	muls.w	d7,d5
	add.l	d5,d5
	muls.w	d7,d6
	add.l	d6,d6
	swap	d6
	swap	d5
	move.w	d5,d7			; whole steps of u; its fraction above v, as in the pixels
	asr.w	#8,d7
	ror.l	#8,d5
	move.w	d6,d5
	move.w	d2,d6
	ror.l	#8,d2
	move.w	d3,d2
	lsr.w	#8,d6
.walk:	move.l	d4,(a6)+
	move.w	d6,-2(a6)
	move.l	d2,(a6)+
	add.l	d1,d4
	add.l	d5,d2
	addx.b	d7,d6
	dbra	d0,.walk
.none:	rts
.lower:	neg.w	d0
	exg	a0,a1
	bsr.s	.slope			; the lower one: y
	lea	lower-upper(a6),a6
.down:	move.l	d4,(a6)+
	addq.l	#4,a6
	add.l	d1,d4
	dbra	d0,.down
	rts
.slope:	move.w	recip(a4,d0.w*2),d7
	movem.w	(a0),d3/d4
	lea	upper(a4),a6
	lea	(a6,d3.w*8),a6
	cmp.w	minx(a4),d3
	bge.s	.min
	move.w	d3,minx(a4)
.min:	add.w	d0,d3
	cmp.w	maxx(a4),d3
	ble.s	.max
	move.w	d3,maxx(a4)
.max:	move.w	2(a1),d1
	sub.w	d4,d1
	muls.w	d7,d1
	add.l	d1,d1			; 16.16
	swap	d4
	move.w	#$8000,d4
	subq.w	#1,d0
	rts
columnwise:
	movem.w	(sp)+,d1/d4
	move.w	d1,d2			; the step of u: whole in d2, the rest on top of d4
	swap	d4
	move.b	d1,d4
	ror.w	#8,d4
	swap	d4
	asr.w	#8,d2
	movem.w	minx(a4),d3/d6
	tst.w	d3			; cut left and right
	bpl.s	.left
	moveq	#0,d3
.left:	cmp.w	#W,d6
	ble.s	.right
	move.w	#W,d6
.right:	sub.w	d3,d6
	ble	.end
	lea	upper(a4),a0
	lea	(a0,d3.w*8),a0
	lea	columns(a4),a6
	lea	(a6,d3.w*2),a6
	lea	rows(a4),a3
	move.l	map(a4),a1
	bra	.end
.column: move.w	(a0)+,d1
	move.w	(a0)+,d0
	move.l	(a0)+,d3
	move.w	(a6)+,a2
	move.w	lower-upper-8(a0),d7
	sub.w	d1,d7
	ble	.end
	moveq	#LONG,d5
	cmp.w	d5,d7
	bls.s	.fits
	move.w	d5,d7
.fits:	add.w	d7,d1
	add.l	(a3,d1.w*4),a2
	neg.w	d7
	move.w	d7,d5
	lsl.w	#3,d5
	sub.w	d7,d5
	jmp	(.end,pc,d5.w*2)
PIX	set	LONG
	rept	LONG
	move.w	d3,d5
	move.b	d0,d5
	move.b	(a1,d5.w),-PIX*W(a2)
	add.l	d4,d3
	addx.b	d2,d0
PIX	set	PIX-1
	endr
.end:	dbra	d6,.column
	rts
