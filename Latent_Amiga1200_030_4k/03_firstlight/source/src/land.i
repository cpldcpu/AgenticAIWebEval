; ---- the stars, in the buffer before the land
	moveq	#P,d4
	sub.w	day+TILT(a4),d4		; d4 = lines the view is below its highest
	cmp.w	#40,day+STARS(a4)
	bcs.s	.nostars
	moveq	#1,d3
	moveq	#0,d5
	move.w	time(pc),d5		; one after the other
	lsr.w	#2,d5
	cmp.w	#200,d5
	bcs.s	.star
	move.w	#200,d5
.star:	bsr	random
	move.l	d3,d0
	mulu.w	#W,d0
	swap	d0
	bsr	random
	move.l	d3,d2
	mulu.w	#104,d2
	swap	d2
	bsr	plot
	dbra	d5,.star
	lea	latent(pc),a1		; and seven of the letters' lines
	move.w	#W-78,d6
.letters: move.b (a1)+,d7
	beq.s	.gap
	moveq	#14,d2
.point:	add.b	d7,d7
	bcc.s	.no
	move.w	d6,d0
	move.w	d2,d5
	neg.w	d2
	add.w	#58,d2
	bsr	plot
	move.w	d5,d2
.no:	addq.w	#4,d2
	tst.b	d7
	bne.s	.point
.gap:	subq.w	#5,d6
	cmp.w	#W-78-32*5,d6
	bne.s	.letters
.nostars:
; ---- the land: from near to far, a row of the map at a time, over the whole width
CAST	macro				; \1 = 1 or 2 pixels a sample
.sample\@: add.l d3,d2
	addx.l	d4,d2			; u: the fraction is the upper word, its carry goes round
	ifeq	\1-2
	addq.l	#1,a2
	endc
	move.b	(a0,d2.w),d0		; height
	move.b	(a1,d0.w),d0		; -> line
	cmp.b	(a2)+,d0
	dbcs	d7,.sample\@
	bcc.s	.end\@
	moveq	#0,d5			; visible: from line d0 down to the land in front of it
	move.b	-1(a2),d5
	move.b	d0,-\1(a2)
	ifeq	\1-2
	move.b	d0,-1(a2)
	endc
	cmp.w	a5,d0
	bhi.s	.inside\@
	clr.b	-\1(a2)			; nothing more to see in this column
	ifeq	\1-2
	clr.b	-1(a2)
	endc
	move.w	a5,d0
.inside\@: move.w water(a4),d1
	cmp.w	d1,d5
	bls.s	.dry\@
	tst.b	shore-top-1(a2)
	bne.s	.old\@
	move.b	d1,shore-top-\1(a2)
	move.b	d5,nearer-top-\1(a2)
	ifeq	\1-2
	move.b	d1,shore-top-1(a2)
	move.b	d5,nearer-top-1(a2)
	endc
.old\@:	move.w	d1,d5
.dry\@:	sub.w	d0,d5
	ble.s	.hidden\@
	move.l	(a3,d0.w*4),a6
	ifeq	\1-2
	move.w	d7,d1
	add.w	d1,d1
	add.w	columns+2(a4,d1.w*2),a6
	else
	add.w	columns(a4,d7.w*2),a6
	endc
	move.b	((cmap-hmap).l,a0,d2.w),d6
	add.b	fog(a4),d6
	subq.w	#1,d5
.pixel\@: move.b d6,(a6)
	ifeq	\1-2
	move.b	d6,4(a6)
	endc
	lea	W(a6),a6
	dbra	d5,.pixel\@
.hidden\@: moveq #0,d0
	dbra	d7,.sample\@
.end\@:
	endm
	lea	top(a4),a2
	move.w	d4,a5			; a5 = the first line in view
	move.w	d4,d0
	add.b	#H,d0
	move.w	#W-1,d7
.clear:	move.b	d0,(a2)+
	clr.b	W-1(a2)
	dbra	d7,.clear
	lsl.w	#2,d4
	lea	rows(a4),a3
	sub.w	d4,a3
	moveq	#0,d0
	move.w	time(pc),d0
	lsr.w	#3,d0			; the camera follows the middle of the fjord, softly
	add.w	#64,d0
	and.w	#N-1,d0
	moveq	#10,d2
	moveq	#0,d1
	move.w	mid(a4,d0.w*2),d1
	lsl.l	d2,d1
	sub.l	camx(a4),d1
	asr.l	#4,d1
	add.l	d1,camx(a4)
	move.w	#NEAR,zz(a4)
	lea	levels(pc),a6
.level:	moveq	#0,d6
	move.b	(a6)+,d6		; the shift
	move.b	(a6)+,d7
.mapline: move.b d7,left(a4)
	move.l	a6,-(sp)
	moveq	#0,d5
	move.w	time(pc),d5
	move.l	d5,d0
	lsr.l	#3,d0
	add.w	zz(a4),d0
	lsr.w	d6,d0
	move.w	d0,d1			; odd or even: for the haze
	lsl.w	d6,d0			; d0 = v
	moveq	#1,d2
	lsl.w	d6,d2
	add.w	d2,zz(a4)
	moveq	#0,d2
	move.w	d0,d2
	and.w	#N-1,d0
	ext.l	d0
	lsl.l	#8,d0
	add.l	d0,d0
	lea	(hmap.l,a4),a0
	add.l	d0,a0
	lsl.l	#3,d2
	sub.l	d5,d2			; d2 = z in 1/8
	move.l	d2,d0
	lsl.l	#8,d0
	lea	(project.l,a4),a1
	add.l	d0,a1
	move.l	#CAMERA*ZOOM,d0
	divu.w	d2,d0
	add.w	#HORIZON+P,d0
	move.w	d0,water(a4)		; the line of the water at this distance
	moveq	#0,d0
	move.w	d2,d0
	lsr.w	#1,d1
	bcc.s	.even
	add.w	#208,d0
.even:	divu.w	#416,d0
	cmp.w	#6,d0
	bls.s	.f
	moveq	#6,d0
.f:	move.b	d0,fog(a4)
	move.l	#4915,d3
	mulu.l	d2,d3
	lsr.l	#7,d3			; d3 = step to the right, 16.16
	move.l	#W/2,d0
	mulu.l	d3,d0
	move.l	camx(a4),d2
	sub.l	d0,d2			; d2 = u
	lea	top(a4),a2
	moveq	#0,d0
	moveq	#0,d4
	move.w	d6,-(sp)
	cmp.w	#NEAR+MIDDLE,zz(a4)
	bhi	.fine
	add.l	d3,d3
	swap	d3
	swap	d2
	move.w	#W/2-1,d7
	CAST	2
	bra	.nextrow
.fine:	swap	d3
	swap	d2
	move.w	#W-1,d7
	CAST	1
.nextrow: move.w (sp)+,d6
	move.l	(sp)+,a6
	move.b	left(a4),d7
	subq.b	#1,d7
	bne	.mapline
	tst.b	(a6)
	bne	.level
	MARK	1
; ---- the same upside down in the water, every other pixel
	lea	top+W(a4),a2
	move.w	#W-1,d7
	moveq	#0,d1
.mirror: moveq	#0,d5
	move.b	nearer-top-W(a2),d5
	move.b	(a2)+,d1		; the shore
	beq.s	.nowater
	move.l	(a3,d1.w*4),a6		; from here down
	add.w	columns(a4,d7.w*2),a6
	lea	-W(a6),a0		; and up
	sub.w	d1,d5
	add.w	d7,d1
	lsr.w	#1,d1
	bcc.s	.drier
	lea	W(a6),a6
	lea	-W(a0),a0
	subq.w	#1,d5
.drier:	lsr.w	#1,d5
	bra.s	.go
.down:	move.b	(a0),d0
	beq.s	.nowater
	move.b	d0,(a6)
	lea	2*W(a6),a6
	lea	-2*W(a0),a0
.go:	dbra	d5,.down
.nowater: moveq	#0,d1
	dbra	d7,.mirror
	MARK	2
; ---- the sun on the water: points in a cone
	move.w	day+SUNY(a4),d5
	sub.w	#56,d5
	bmi.s	.noglints
	lsl.w	#4,d5
	cmp.w	#GLINTS,d5
	bcs.s	.few
	move.w	#GLINTS,d5
.few:	move.w	seed(a4),d3		; most of them stay for the next picture
	moveq	#31,d0
.skip:	bsr	random
	dbra	d0,.skip
	move.w	d3,seed(a4)
	moveq	#14,d1
.glint:	bsr	random
	move.w	d3,d2
	lsr.w	#8,d2			; 0..255
	move.w	d2,d0
	lsr.w	#1,d2
	lsr.w	#3,d0
	addq.w	#6,d0
	bsr	random
	move.w	d3,d6
	asr.w	#8,d6
	muls.w	d6,d0
	bsr	random
	move.w	d3,d6
	asr.w	#8,d6			; more in the middle
	muls.w	d6,d0
	moveq	#14,d6
	asr.l	d6,d0
	add.w	#W-1-130,d0
	add.w	day+TILT(a4),d2
	add.w	#HORIZON+1,d2
	cmp.w	#H,d2
	bcc.s	.beyond
	move.w	columns(a4,d0.w*2),a0
	add.l	rows(a4,d2.w*4),a0
	tst.b	(a0)
	bne.s	.beyond
	move.b	d1,(a0)
.beyond: dbra	d5,.glint
.noglints:
; ---- by day: seven birds in a wedge, five pixels each
	cmp.w	#88,day+SUNY(a4)
	bcs.s	.nobirds
	moveq	#6,d5
.bird:	move.w	time(pc),d3
	move.w	d5,d1
	lsl.w	#7,d1
	move.w	d3,d6
	lsl.w	#4,d6
	add.w	d1,d6
	and.w	#1023,d6
	move.w	(sinus.w,a4,d6.w*2),d6	; the wings
	lsr.w	#1,d3
	and.w	#511,d3
	move.w	d5,d1
	subq.w	#3,d1
	bpl.s	.behind
	neg.w	d1
.behind: lsl.w	#3,d1
	sub.w	d1,d3			; d3 = the left end, counted from the right
	cmp.w	#W-5,d3
	bcc.s	.gone
	moveq	#-2,d4
.wing:	move.w	d4,d1
	bpl.s	.w
	neg.w	d1
.w:	muls.w	d6,d1
	moveq	#14,d2
	asr.l	d2,d1
	add.w	d5,d1
	add.w	d5,d1
	add.w	d5,d1
	move.w	columns(a4,d3.w*2),a0
	add.l	rows+14*4(a4,d1.w*4),a0
	move.b	#16+7*28,(a0)
	addq.w	#1,d3
	addq.w	#1,d4
	cmp.w	#3,d4
	bne.s	.wing
.gone:	dbra	d5,.bird
.nobirds:
