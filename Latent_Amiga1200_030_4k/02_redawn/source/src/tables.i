; ---- sine: a point walks round a circle
	lea	sinus(a4),a0
	moveq	#0,d0
	move.l	#16100<<16,d1
	move.w	#1024+256+1024-1,d7
.sine:	move.l	d0,d2
	swap	d2
	move.w	d2,(a0)+
	muls.w	#402,d2
	sub.l	d2,d1
	move.l	d1,d2
	swap	d2
	muls.w	#402,d2
	add.l	d2,d0
	dbra	d7,.sine
; ---- 32768/n
	lea	recip+2(a4),a0
	moveq	#1,d1
.recip:	move.l	#32767,d0
	divu.w	d1,d0
	move.w	d0,(a0)+
	addq.w	#1,d1
	cmp.w	#1024,d1
	bne.s	.recip
; ---- the scrambled order: 32 pixels are 8 longs, a long holds every eighth of them
	lea	columns(a4),a0
	moveq	#0,d0
.column: moveq	#7,d1
	and.w	d0,d1
	move.w	d0,d2
	sub.w	d1,d2
	lsl.w	#2,d1
	bclr	#4,d2
	beq.s	.b4
	addq.w	#2,d1
.b4:	bclr	#3,d2
	beq.s	.b3
	addq.w	#1,d1
.b3:	add.w	d1,d2
	move.w	d2,(a0)+
	addq.w	#1,d0
	cmp.w	#W,d0
	bne.s	.column
	lea	rows-GUARD*4(a4),a0
	lea	(chunky-GUARD*W.l,a4),a1
	move.w	#GUARD+H+GUARD-1,d7
.row:	move.l	a1,(a0)+
	lea	W(a1),a1
	dbra	d7,.row
; ---- around the tube: cos, sin and the factor (cos + 1/2)/(1 + cos/2) of the slope
	lea	vtab(a4),a0
	lea	sinus(a4),a1
	moveq	#0,d7
.around: move.l	d7,d1
	divu.w	#NV,d1
	and.w	#1023,d1
	move.w	512(a1,d1.w*2),d0
	move.w	d0,(a0)+
	move.w	(a1,d1.w*2),(a0)+
	move.w	d0,d1
	add.w	#16384/2,d0
	asr.w	#1,d1
	add.w	#16384,d1
	ext.l	d0
	moveq	#13,d2
	asl.l	d2,d0
	divs.w	d1,d0			; 8192 = 1
	move.w	d0,(a0)+
	addq.l	#2,a0
	add.w	#1024,d7
	cmp.w	#1024*NV,d7
	bls.s	.around
; ---- slope (256 = 1) -> angle: tan backwards
	lea	angle+2048(a4),a0
	move.l	a0,a1
	lea	sinus(a4),a3
	moveq	#0,d0			; slope
	moveq	#0,d1			; angle
.tan:	move.w	(a3,d1.w*2),d2
	ext.l	d2
	lsl.l	#8,d2
	divs.w	512(a3,d1.w*2),d2
	cmp.w	d0,d2
	bgt.s	.fill
	addq.w	#1,d1
	bra.s	.tan
.fill:	move.w	d1,(a0)+
	move.w	d1,d2
	neg.w	d2
	and.w	#1023,d2
	move.w	d2,-(a1)
	addq.w	#1,d0
	cmp.w	#1023,d0
	bne.s	.tan
; ---- the maps: a soft light, and the same with tiles
	lea	((glow-32768).l,a4),a0
	lea	(65536.l,a0),a1
	moveq	#-128,d7
.my:	moveq	#0,d6
.mx:	move.w	d7,d0
	muls.w	d0,d0
	move.b	d6,d1
	ext.w	d1
	muls.w	d1,d1
	add.w	d1,d0
	lsr.w	#4,d0			; 0..255 at the rim
	not.b	d0
	cmp.w	#256,d0
	bcs.s	.in
	moveq	#0,d0
.in:	move.b	d0,(a0)+
	move.w	d6,d1
	eor.w	d7,d1
	btst	#5,d1
	beq.s	.tile
	move.b	d0,d1
	lsr.b	#2,d1
	sub.b	d1,d0
.tile:	move.b	d0,(a1)+
	addq.b	#1,d6
	bne.s	.mx
	addq.w	#1,d7
	cmp.w	#128,d7
	bne.s	.my
; ---- the land: heights 0..127 and light, 256 x 256 (x is the high byte); the light comes from the horizon
	lea	(land.l,a4),a0
	lea	(65536.l,a0),a1
	lea	sinus(a4),a3
	moveq	#0,d7
.land:	move.w	d7,d0			; y
	and.w	#255,d0
	move.w	d7,d1
	lsr.w	#8,d1			; x
	move.w	(a3,d0.w*8),d2		; one wave across the map, bends the others
	asr.w	#7,d2
	move.w	(a3,d1.w*8),d3
	asr.w	#8,d3
	lsl.w	#4,d1
	add.w	d2,d1
	and.w	#1023,d1
	lsl.w	#3,d0
	add.w	d3,d0
	and.w	#1023,d0
	move.w	(a3,d1.w*2),d2
	add.w	(a3,d0.w*2),d2
	asr.w	#8,d2
	asr.w	#2,d2
	add.w	#64,d2
	move.b	d2,(a0)+
	move.w	512(a3,d0.w*2),d3	; the slope away from us
	move.w	512(a3,d1.w*2),d2
	asr.w	#1,d2
	sub.w	d2,d3
	asr.w	#8,d3
	move.w	d3,d2
	asr.w	#2,d2
	sub.w	d2,d3
	add.w	#84,d3
	move.b	d3,(a1)+
	addq.w	#1,d7
	bne.s	.land
; ---- height and distance -> line
	lea	lines(a4),a0
	moveq	#0,d7
.far:	moveq	#0,d6
.high:	move.w	#CAMERA,d0
	sub.w	d6,d0
	muls.w	#ZOOM,d0
	move.w	d7,d1
	addq.w	#NEAR,d1
	divs.w	d1,d0
	add.w	#HORIZON,d0
	bpl.s	.top
	moveq	#0,d0
.top:	cmp.w	#H,d0
	ble.s	.bottom
	move.w	#H,d0
.bottom: move.b	d0,(a0)+
	addq.b	#1,d6
	bpl.s	.high
	addq.w	#1,d7
	cmp.w	#STEPS,d7
	bne.s	.far
	include	"sounds.i"
