; ---- music: 125 beats a minute, D minor. Everything follows from the time
irq:	movem.l	d0-d4/a0-a2/a5,-(sp)
	lea	$dff000,a5
	move.w	#$20,$9c(a5)
	move.w	#$20,$9c(a5)
	lea	time(pc),a0
	addq.w	#1,(a0)
	moveq	#0,d0
	move.w	(a0)+,d0
	move.w	(a0),d1			; the melody fades
	beq.s	.still
	subq.w	#1,(a0)
.still:	lsr.w	#1,d1
	move.w	d1,$d8(a5)
	divu.w	#6,d0
	swap	d0
	subq.w	#1,d0
	bne.s	.no
	move.w	#$800f,$96(a5)		; one field after the notes were cut off
.no:	addq.w	#1,d0
	bne	.out
	swap	d0
	moveq	#15,d4
	and.w	d0,d4			; step
	lsr.w	#4,d0			; bar
	moveq	#3,d1
	and.w	d0,d1
	lea	chords(pc),a1
	lea	(a1,d1.w*4),a1
	move.l	chip(pc),a0
	add.l	#octave,a0
	move.w	d4,d1			; the runs, all the time
	lsr.w	#1,d1
	bcc.s	.even
	eor.w	#5,d1
.even:	moveq	#3,d2
	and.w	d1,d2
	move.b	(a1,d2.w),d1
	cmp.b	#3,d2
	beq.s	.low			; (Paula ends at A5)
	btst	#3,d4
	beq.s	.low
	btst	#0,d4
	beq.s	.low
	add.b	#12,d1
.low:	sub.b	#12,d1
	lea	$c0(a5),a2
	moveq	#64,d2
	bsr	note
	cmp.w	#6,d0
	bcs	.out
	add.l	#string-octave,a0
	move.w	#%0100100101001001,d1	; bass
	btst	d4,d1
	beq.s	.nobass
	move.b	(a1),d1
	sub.b	#24,d1
	lea	$b0(a5),a2
	moveq	#64,d2
	bsr	note
.nobass: moveq	#-18,d1			; none over the land
	add.w	d0,d1
	cmp.w	#8,d1
	bcs.s	.nodrum
	lea	drums(pc),a2
	move.b	(a2,d4.w),d1
	beq.s	.nodrum
	add.l	#kick-string,a0
	moveq	#64,d2
	ext.w	d1
	bpl.s	.isbass
	add.w	#noise-kick,a0
	neg.w	d1
	move.w	d1,d2
	lsr.w	#1,d2
.isbass: lsl.w	#2,d1
	lea	$a0(a5),a2
	move.w	d1,6(a2)
	move.w	d2,8(a2)
	move.l	a0,(a2)
	move.w	#4096,4(a2)
	moveq	#1,d2
	move.w	d2,$96(a5)
.nodrum: cmp.w	#12,d0
	bcs.s	.out
	lsr.w	#1,d4
	bcs.s	.out
	lsr.w	#1,d4
	bcs.s	.out
	moveq	#7,d1
	and.w	d1,d0
	lsl.w	#2,d0
	add.w	d0,d4
	lea	melody(pc),a1
	move.b	(a1,d4.w),d1
	beq.s	.out
	move.l	chip(pc),a0
	add.l	#tone,a0
	lea	$d0(a5),a2
	bsr.s	note
	move.w	#16,4(a2)
	lea	volume(pc),a0
	move.w	#110,(a0)
.out:	movem.l	(sp)+,d0-d4/a0-a2/a5
	rte
note:	ext.w	d1			; note d1 with sample a0 and volume d2 on the channel a2
	move.w	d2,8(a2)
	move.w	#43040,d2		; 32 times the period of the lowest note
	bra.s	.next
.lower:	mulu.w	#61858,d2		; a semitone
	swap	d2
.next:	dbra	d1,.lower
	lsr.w	#5,d2
	move.w	d2,6(a2)
	move.w	#$2000,4(a2)
	move.l	a0,(a2)
	move.w	a2,d1			; $a0 $b0 $c0 $d0 -> 1 2 4 8: silent until the next field
	lsr.w	#4,d1
	moveq	#1,d2
	subq.w	#2,d1
	and.w	#3,d1
	lsl.w	d1,d2
	move.w	d2,$96(a5)
	rts
N	= 28
chords:	dc.b	62-N,65-N,69-N,74-N, 58-N,62-N,65-N,70-N, 57-N,60-N,65-N,69-N, 60-N,64-N,67-N,72-N
drums:	dc.b	60,0,-32,0,-100,0,-32,60,0,60,-32,0,-100,0,-32,-32	; kick, or noise: the period also sets the volume
M	= 40
melody:	dc.b	74-M,0,0,72-M, 70-M,0,74-M,0, 72-M,0,0,69-M, 67-M,0,64-M,0
	dc.b	69-M,0,74-M,77-M, 77-M,0,74-M,0, 72-M,0,69-M,72-M, 76-M,0,0,74-M
	even
