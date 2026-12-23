; ---- all colours of the picture, from the time of day, into the list that is shown next
	lea	(lists.l,a2),a3
	tst.b	which(a4)
	beq.s	.list
	add.w	#LIST,a3
.list:	lea	PALETTE+4+1*4+2(a3),a1
	move.w	#132,d5
	lea	out(a4),a6
	moveq	#3,d4			; four times: two colours of the clouds,
.four:	lea	day+HAZE(a4),a0
	lea	day+ZENITH(a4),a2
	move.w	#170,d6
	moveq	#80,d7
	bsr	mix
	subq.l	#6,a0
	lea	day+SUN(a4),a2
	moveq	#110,d6
	move.w	#144,d7
	bsr	mix
	lea	day+ZENITH(a4),a0	; and one of the stars, which twinkle
	lea	white(pc),a2
	move.w	d4,d7
	addq.w	#3,d7
	mulu.w	(time,pc),d7
	lsl.w	#1,d7
	and.w	#1023,d7
	move.w	(sinus.w,a4,d7.w*2),d7
	asr.w	#8,d7
	add.w	#190,d7
	mulu.w	day+STARS(a4),d7
	lsr.l	#8,d7
	move.w	#256,d6
	bsr	mix
	addq.l	#4,a1
	dbra	d4,.four
	sub.w	#12,a1			; 14: the sun and its glints
	lea	day+SUN(a4),a0
	moveq	#0,d7
	bsr	mix
	addq.l	#4,a1
	lea	day+ZENITH(a4),a0	; the light from everywhere
	lea	day+HAZE(a4),a2
	lea	dark(a4),a6
	moveq	#110,d6
	moveq	#40,d7
	bsr	mix
	subq.l	#4,a1
	tst.w	day+TILT(a4)		; the land in one picture, the sky in the next
	bne.s	.both
	tst.b	phase(a4)
	bne	.air2
.both:	moveq	#0,d4			; d4 = when the sun comes here, and the slope towards it
.land:	move.w	d4,d1
	lsr.w	#2,d1
	mulu.w	#180,d1
	moveq	#0,d7
	move.w	day+LIGHT(a4),d7
	lsl.w	#3,d7
	sub.w	d1,d7
	bpl.s	.lit
	moveq	#0,d7
.lit:	cmp.w	#256,d7
	bls.s	.full
	move.w	#256,d7
.full:	moveq	#3,d1
	and.w	d4,d1
	move.w	d1,d6
	mulu.w	#40,d1
	add.w	#40,d1
	mulu.w	d1,d7
	lsr.l	#8,d7
	mulu.w	#28,d6
	add.w	#110,d6
	lea	dark(a4),a0
	lea	day+SUN(a4),a2
	lea	col(a4),a6
	bsr	mix
	subq.l	#4,a1
	moveq	#0,d3			; and the haze in front of it
.haze:	move.l	a6,a0
	lea	day+HAZE(a4),a2
	move.w	#256,d6
	sub.w	d3,d6
	move.w	d3,d7
	lsr.w	#3,d7
	neg.w	d7
	add.w	d3,d7
	move.l	a6,-(sp)
	lea	out(a4),a6
	bsr	mix
	move.l	(sp)+,a6
	move.l	a1,d0			; the next 32 colours?
	sub.l	a3,d0
	sub.w	#PALETTE+4+2,d0
	divu.w	#264,d0
	swap	d0
	cmp.w	#128,d0
	bne.s	.same
	lea	136(a1),a1
.same:	add.w	#34,d3
	cmp.w	#7*34,d3
	bne.s	.haze
	addq.w	#1,d4
	cmp.w	#32,d4
	bne	.land
	tst.w	day+TILT(a4)
	beq	.nosky
; ---- the sky, line by line, and the water that mirrors it
.air2:	lea	SKY+10(a3),a1
	moveq	#12,d5
	moveq	#0,d4
.sky:	cmp.w	#(256-44)/2,d4
	bne.s	.upper
	addq.l	#4,a1
.upper:	move.w	d4,d0
	sub.w	#HORIZON,d0
	sub.w	day+TILT(a4),d0
	spl	d3
	bpl.s	.below
	neg.w	d0
.below:	moveq	#56,d7
	sub.w	d0,d7
	bpl.s	.near
	moveq	#0,d7
.near:	mulu.w	d7,d7
	mulu.w	#20,d7
	lsr.l	#8,d7
	move.w	#256,d6
	sub.w	d7,d6
	lea	day+ZENITH(a4),a0
	lea	day+HAZE(a4),a2
	lea	out(a4),a6
	tst.b	d3
	beq.s	.air
	mulu.w	#200,d6
	lsr.l	#8,d6
	mulu.w	#200,d7
	lsr.l	#8,d7
.air:	bsr	mix
	tst.b	d3
	bne.s	.nohalo
	move.l	a6,a0
	lea	day+SUN(a4),a2
	move.w	day+HALO(a4),d7
	move.w	#256,d6
	sub.w	d7,d6
	bsr	mix
	subq.l	#4,a1
.nohalo: add.w	#24,a1
	addq.w	#1,d4
	cmp.w	#H,d4
	bne.s	.sky
.nosky:	move.l	chip(pc),a2
	bra	shown
; ---- (a0) * d6 + (a2) * d7 -> (a6), and as a colour into the copper list: a1, the low bits d5 further
mix:	movem.l	d3/d4,-(sp)
	moveq	#0,d3
	moveq	#2,d4
.rgb:	move.w	(a0)+,d0
	mulu.w	d6,d0
	move.w	(a2)+,d1
	mulu.w	d7,d1
	add.l	d1,d0
	lsr.l	#8,d0
	cmp.w	#255,d0
	bls.s	.ok
	move.w	#255,d0
.ok:	move.w	d0,(a6)+
	lsl.l	#8,d3
	move.b	d0,d3
	dbra	d4,.rgb
	subq.l	#6,a6
	bsr.s	.half
	move.w	d1,(a1,d5.w)
	lsr.l	#4,d3
	bsr.s	.half
	move.w	d1,(a1)+
	addq.l	#2,a1
	movem.l	(sp)+,d3/d4
	rts
.half:	move.l	d3,d0			; every other digit
	moveq	#15,d1
	and.w	d0,d1
	lsr.l	#4,d0
	move.w	d0,d2
	and.w	#$f0,d2
	or.w	d2,d1
	lsr.l	#4,d0
	and.w	#$f00,d0
	or.w	d0,d1
	rts
; ---- a star: x (from the right), y
plot:	add.w	#-P,d2
	add.w	day+TILT(a4),d2
	bmi.s	.above
	move.w	columns(a4,d0.w*2),a0
	add.l	rows(a4,d2.w*4),a0
	move.w	d0,d1
	eor.w	d2,d1
	or.b	#$c0,d1			; 3, 7, 11 or 15
	rol.b	#2,d1
	and.b	#15,d1
	move.b	d1,(a0)
.above:	rts
random:	mulu.w	#7921,d3
	addq.w	#7,d3
	rts
shown:
