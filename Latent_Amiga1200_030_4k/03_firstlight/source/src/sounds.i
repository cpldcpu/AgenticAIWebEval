; ---- sounds: a plucked string (noise in a loop of 64 that gets duller)
	lea	((string-256).l,a2),a1	; the hard start is overwritten later
	lea	(terrain.l,a4),a0	; 16 bits a sample, for now
	moveq	#64,d2
	moveq	#1,d1
.pluck:	mulu.w	#7921,d1
	addq.w	#7,d1
	move.w	d1,d0
	asr.w	#1,d0
	move.w	d0,(a0)+
	dbra	d2,.pluck
	move.w	#32767,d3
.karp:	move.w	-130(a0),d0
	add.w	-126(a0),d0
	asr.w	#1,d0
	add.w	-128(a0),d0
	muls.w	#32640,d0
	swap	d0
	move.w	d0,(a0)+
	asr.w	#6,d0
	move.b	d0,(a1)+
	dbra	d3,.karp
	lea	-32768+256(a1),a0	; every other sample of it: an octave higher
	lea	(octave.l,a2),a1
	move.w	#16383,d3
.half:	move.b	(a0)+,(a1)+
	addq.l	#1,a0
	dbra	d3,.half
; ---- and a choir: two voices of four partials, a little apart
	lea	(pad.l,a2),a1
	lea	sinus(a4),a0
	moveq	#0,d7
.choir:	move.w	d7,d5
	lsl.w	#4,d5			; the first voice, 64 samples a wave
	move.w	d7,d6
	lsr.w	#4,d6
	add.w	d5,d6
	moveq	#0,d3
	moveq	#0,d0
	moveq	#0,d1
	moveq	#1,d2
.partial: add.w	d5,d0
	add.w	d6,d1
	and.w	#1023,d0
	and.w	#1023,d1
	move.w	(a0,d0.w*2),d4
	asr.w	d2,d4
	add.w	d4,d3
	move.w	(a0,d1.w*2),d4
	asr.w	d2,d4
	add.w	d4,d3
	addq.w	#1,d2
	cmp.w	#5,d2
	bne.s	.partial
	asr.w	#8,d3
	move.w	d3,d0
	asr.w	#1,d0
	add.w	d0,d3
	move.b	d3,(a1)+
	addq.w	#1,d7
	bpl.s	.choir
	lea	(terrain.l,a4),a0	; an empty sea again
	move.l	#32768+64,d0
.empty:	clr.w	(a0)+
	subq.l	#1,d0
	bpl.s	.empty
