; ---- music: D major, two bars in five seconds. Everything follows from the time
irq:	movem.l	d0-d6/a0-a3/a5,-(sp)
	lea	$dff000,a5
	move.w	#$20,$9c(a5)
	move.w	#$20,$9c(a5)
	lea	time(pc),a0
	moveq	#0,d0
	move.w	(a0),d0
	addq.w	#1,(a0)
	move.l	chip(pc),a3
	moveq	#127,d5
	and.w	d0,d5			; field in the bar
	move.w	d0,d4
	lsr.w	#3,d4
	and.w	#15,d4			; step
	lsr.w	#7,d0
	move.w	d0,d6
	and.w	#7,d6
	lea	chords(pc),a1
	lea	(a1,d6.w*4),a1
	and.w	#63,d0
	cmp.w	#32,d0
	bls.s	.up
	neg.w	d0
	add.w	#64,d0
.up:	move.w	d0,d3			; d3 = the hour, 0..32
	tst.w	d5			; the choir: two notes a bar, from nothing to nothing
	bne.s	.hold
	lea	(pad.l,a3),a0
	move.b	(a1),d1
	lea	$a0(a5),a2
	bsr	note
	move.b	2(a1),d1
	lea	$b0(a5),a2
	bsr	note
.hold:	move.w	d5,d1
	cmp.w	#64,d1
	bcs.s	.swell
	eor.w	#127,d1
.swell:	moveq	#26,d2
	add.w	d3,d2
	cmp.w	d2,d1
	bcs.s	.soft
	move.w	d2,d1
.soft:	move.w	d1,$a8(a5)
	lsr.w	#1,d1
	move.w	d1,d2
	lsr.w	#1,d2
	add.w	d2,d1
	move.w	d1,$b8(a5)
	move.w	#$8203,$96(a5)
	moveq	#7,d0
	and.w	d5,d0
	beq.s	.step
	subq.w	#1,d0
	bne.s	.no
	move.w	#$820f,$96(a5)		; one field after the notes were cut off
.no:	subq.w	#1,d0
	bne	.out
	lea	(nothing.l,a3),a0	; and nothing after them
	move.l	a0,$c0(a5)
	move.l	a0,$d0(a5)
	moveq	#1,d0
	move.w	d0,$c4(a5)
	move.w	d0,$d4(a5)
	bra	.out
.step:	lea	(octave.l,a3),a0
	move.w	d3,d1			; the runs: more notes as it gets brighter
	lsr.w	#2,d1
	move.w	runs(pc,d1.w*2),d1
	btst	d4,d1
	beq.s	.norun
	move.w	d4,d1
	lsr.w	#1,d1
	bcc.s	.even
	eor.w	#5,d1
.even:	moveq	#3,d2
	and.w	d1,d2
	move.b	(a1,d2.w),d1
	btst	#1,d2
	bne.s	.low			; (Paula ends at A5)
	btst	#3,d4
	beq.s	.low
	add.b	#12,d1
.low:	lea	$c0(a5),a2
	bsr.s	note
	moveq	#20,d2
	add.w	d3,d2
	move.w	d2,8(a2)
.norun:	cmp.w	#12,d3			; a melody for the sun
	bcs.s	.out
	lsr.w	#1,d4
	bcs.s	.out
	lsr.w	#1,d4
	bcs.s	.out
	lsl.w	#2,d6
	add.w	d6,d4
	lea	melody(pc),a1
	move.b	(a1,d4.w),d1
	beq.s	.out
	lea	$d0(a5),a2
	bsr.s	note
	move.w	#60,8(a2)
.out:	movem.l	(sp)+,d0-d6/a0-a3/a5
	rte
runs:	dc.w	%0000000000000001,%0000010000000001,%0000010001000001,%0001010101010101,%0111010101110101,-1,-1,-1,-1
note:	ext.w	d1			; note d1 with the sample a0 on the channel a2
	move.w	#43040,d2		; 32 times the period of the lowest note
	bra.s	.next
.lower:	mulu.w	#61858,d2		; a semitone
	swap	d2
.next:	dbra	d1,.lower
	lsr.w	#5,d2
	move.w	d2,6(a2)
	move.w	#$4000,4(a2)
	move.l	a0,(a2)
	move.w	a2,d1			; $a0 $b0 $c0 $d0 -> 1 2 4 8: silent until the next field
	lsr.w	#4,d1
	moveq	#1,d2
	subq.w	#2,d1
	and.w	#3,d1
	lsl.w	d1,d2
	subq.w	#4,d2			; (the choir goes on)
	bcs.s	.sings
	addq.w	#4,d2
	move.w	d2,$96(a5)
	move.w	#$2000,4(a2)
.sings:	rts
L	= 28
chords:	dc.b	50-L,57-L,62-L,66-L, 49-L,57-L,61-L,64-L, 47-L,54-L,62-L,66-L, 43-L,50-L,59-L,62-L
	dc.b	42-L,57-L,62-L,66-L, 40-L,55-L,59-L,62-L, 43-L,50-L,59-L,66-L, 45-L,52-L,62-L,64-L
M	= 40				; an octave up is in the sample
melody:	dc.b	78-M,0,76-M,74-M, 73-M,0,69-M,0, 74-M,0,73-M,71-M, 71-M,0,74-M,0
	dc.b	69-M,0,74-M,78-M, 79-M,0,78-M,76-M, 74-M,0,71-M,74-M, 76-M,0,73-M,0
	even
