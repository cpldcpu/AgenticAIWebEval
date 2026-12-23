; ---- sounds: a plucked string (noise in a loop of 64 that gets duller), a falling sine, fading noise, a wave
	lea	(string-256.l,a2),a1	; the hard start is overwritten later
	lea	(chunky.l,a4),a0	; 16 bits a sample, for now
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
	lea	(kick.l,a2),a1
	lea	sinus(a4),a0
	moveq	#0,d2
	move.w	#8191,d3
.kick:	move.w	d3,d0			; the pitch falls with the square of the time left
	lsr.w	#5,d0
	mulu.w	d0,d0
	lsr.w	#5,d0
	add.w	#150,d0
	add.w	d0,d2
	move.w	d2,d0
	lsr.w	#6,d0
	move.w	(a0,d0.w*2),d0
	muls.w	d3,d0
	moveq	#19,d4
	asr.l	d4,d0
	move.b	d0,(a1)+
	mulu.w	#7921,d1
	addq.w	#7,d1
	move.w	d3,d0
	lsr.w	#6,d0
	mulu.w	d0,d0
	lsr.w	#7,d0
	move.w	d1,d5
	asr.w	#8,d5
	muls.w	d5,d0
	asr.w	#7,d0
	move.b	d0,8191(a1)
	dbra	d3,.kick
	lea	(tone.l,a2),a1
	moveq	#31,d3
.tone:	move.w	(a0),d0
	asr.w	#8,d0
	move.b	d0,(a1)+
	lea	64(a0),a0
	dbra	d3,.tone
