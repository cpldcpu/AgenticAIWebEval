; SUPERPOSITION: a 4k intro for the Amiga 1200 with a 68030.
; Every pixel is a small neural network of the Kolmogorov-Arnold kind, computed live: f(x,y) = the sum of five Phi(phi(x) + psi(y)).
; The learned numbers are the control points of the curves phi, psi and Phi, and a palette of eight colours. Nothing else is stored of a picture.
; Shrinkler's small header wants one hunk without relocations, so everything is reached through the program counter or the base a4.
W	= 320
H	= 128
BYTES	= W/8*8*H
PW	= 128				; the network's columns (one more is put between two) and rows (every line shows twice)
PH	= 96
KO	= 16
	include	"net.i"
FIELDS	= 13				; an eighth
SCENE	= FIELDS*40			; four bars of 5/4
NX	= 33
NY	= 25
WORDS	= 5*NX+5*NY+10*(KO+1)+24	; numbers of one picture
; fast memory, from the base a4, which is the middle of the table that turns a sum into a colour
nets	= 32768				; noise, all pictures, noise again: 16 bits a number
now	= nets+WORDS*2*(PICS+2)
phi	= now+WORDS*2			; column by column five numbers
psi	= phi+PW*10			; row by row five numbers
outer	= psi+PH*10+20			; five tables of 2 x 256 words: luminance, chroma
chunky	= outer+5*1024
string	= chunky+W*H			; a plucked string, 16 bits a sample
FAST	= 32768+string+65536*2+1024
; chip memory
copper	= BYTES*2
pointers = copper+regsend-regs
tone	= pointers+8*8+8
pluck	= tone+32
CHIP	= pluck+65536+80

	section	code,code
MARK	macro				; for measuring: when the beam came here
	ifd	DEBUG
	movem.l	d0/a0,-(sp)
	move.l	chip(pc),a0
	add.l	#CHIP-32+4*\1,a0
	move.w	time(pc),(a0)+
	move.l	$04(a5),d0
	lsr.l	#8,d0
	and.w	#$1ff,d0
	move.w	d0,(a0)
	movem.l	(sp)+,d0/a0
	endc
	endm
start:	move.l	4.w,a6
	move.l	#$3111,d0		; both caches, bursts, write allocate
	move.l	d0,d1
	jsr	-648(a6)		; CacheControl
	move.l	#FAST,d0
	move.l	#$10000,d1
	jsr	-198(a6)		; AllocMem
	move.l	d0,-(sp)
	beq	nofast
	move.l	d0,a4
	add.l	#32768+64,a4
	move.l	#CHIP,d0
	move.l	#$10002,d1
	jsr	-198(a6)
	move.l	d0,-(sp)
	beq	nochip
	addq.l	#7,d0
	and.b	#$f8,d0
	move.l	d0,a2			; a2 = the screen that is shown next
	lea	getvbr(pc),a5
	jsr	-30(a6)			; Supervisor
	lea	gfxname(pc),a1
	jsr	-408(a6)		; OldOpenLibrary
	move.l	d0,a6
	move.l	34(a6),-(sp)		; gb_ActiView
	sub.l	a1,a1
	jsr	-222(a6)		; LoadView(NULL)
	jsr	-270(a6)		; WaitTOF
	jsr	-270(a6)
	lea	$dff000,a5
	move.w	$1c(a5),-(sp)		; INTENA
	move.w	$02(a5),-(sp)		; DMACON
	move.w	#$7fff,$9a(a5)
	move.w	#$7fff,$96(a5)

; ---- a sum -> a colour. The sum: 256 * luminance + chroma, both twice as large as in training. Limits instead of wrapping round
	move.l	a4,a0
	add.w	#-32768,a0
	move.w	#-32768,d0
.clamp:	moveq	#0,d1
	move.w	d0,d1
	lsr.w	#8,d1
	addq.b	#8,d1			; the top 8 are a little below nothing
	sub.w	#40,d1			; 32..223 are the 32 steps
	bpl.s	.dark
	moveq	#0,d1
.dark:	cmp.w	#191,d1
	bls.s	.light
	move.w	#191,d1
.light:	divu.w	#6,d1
	lsl.w	#3,d1
	move.b	d0,d2			; 0..127, above it 64 of too much, then 64 of too little
	bpl.s	.in
	add.b	d2,d2
	spl	d2
	lsr.b	#1,d2
.in:	lsr.b	#4,d2
	or.b	d2,d1
	move.b	d1,(a0)+
	addq.w	#1,d0
	cmp.w	#-32768,d0
	bne.s	.clamp

; ---- the numbers: steps from one to the next, in runs. Picture 0 is the same stream read from the wrong place: noise
	lea	(nets.l,a4),a1
	lea	weights+NOISE(pc),a3
	bsr.s	unpack
	lea	weights(pc),a3
	moveq	#PICS-1,d7
.all:	bsr.s	unpack
	dbra	d7,.all
	lea	weights+NOISE(pc),a3	; and back into the noise at the end, so the show can go round
	bsr.s	unpack
	bra.s	sound
unpack:	lea	runs(pc),a0
.kind:	moveq	#0,d5
	move.b	(a0)+,d5		; runs
	beq.s	.done
	moveq	#0,d6
	move.b	(a0)+,d6		; steps in a run
.run:	moveq	#0,d0
	move.w	d6,d4
.step:	move.b	(a3)+,d1
	ext.w	d1
	add.w	d1,d0
	move.w	d0,(a1)+
	subq.w	#1,d4
	bne.s	.step
	subq.w	#1,d5
	bne.s	.run
	bra.s	.kind
.done:	rts

; ---- sound: a plucked string (noise in a loop that gets duller) and one round wave
sound:	lea	(string.l,a4),a0
	lea	(pluck.l,a2),a1
	moveq	#64,d2
	moveq	#1,d1
.noise:	mulu.w	#7919,d1
	addq.w	#7,d1
	move.w	d1,d0
	asr.w	#1,d0
	move.w	d0,(a0)+
	dbra	d2,.noise
	moveq	#0,d3			; 65536 samples
.karp:	move.w	-130(a0),d0
	add.w	-126(a0),d0
	asr.w	#1,d0
	add.w	-128(a0),d0		; 1 2 1 around 64 samples: exactly an octave below the round wave
	muls.w	#32700,d0
	swap	d0
	move.w	d0,(a0)+
	asr.w	#6,d0
	move.b	d0,(a1)+
	subq.w	#1,d3
	bne.s	.karp
	lea	(tone.l,a2),a1
	moveq	#-16,d3
.wave:	move.w	d3,d0			; two parabolas
	bpl.s	.half
	neg.w	d0
.half:	moveq	#16,d1
	sub.w	d0,d1
	mulu.w	d1,d0
	tst.w	d3
	bpl.s	.plus
	neg.w	d0
.plus:	move.b	d0,(a1)+
	addq.w	#1,d3
	cmp.w	#16,d3
	bne.s	.wave

; ---- screen
	lea	(copper.l,a2),a1
	move.l	a1,$80(a5)
	lea	regs(pc),a0
	moveq	#(regsend-regs)/4-1,d0
.regs:	move.l	(a0)+,(a1)+
	dbra	d0,.regs
	move.l	a1,a3			; a3 = the pointers in the list
	lea	8*8(a1),a1
	moveq	#-2,d0
	move.l	d0,(a1)
	bsr	show
	lea	chip(pc),a0
	move.l	a2,(a0)
	move.l	vecs(pc),a0
	move.l	$6c(a0),-(sp)
	lea	irq(pc),a1
	move.l	a1,$6c(a0)
	move.w	d0,$88(a5)
	move.w	#$8380,$96(a5)
	move.w	#$c020,$9a(a5)

; ================ a frame
frame:	MARK	0
	moveq	#0,d6
	move.w	time(pc),d6
	divu.w	#SCENE,d6
	move.w	d6,d0			; the picture we come from
	swap	d6			; fields in this scene
	cmp.w	#256,d6
	bls.s	.melt
	move.w	#256,d6
.melt:	move.w	#768,d1			; a soft start and end: w*w*(3-2w)
	sub.w	d6,d1
	sub.w	d6,d1
	mulu.w	d6,d6
	lsr.l	#4,d6
	mulu.w	d1,d6
	lsr.l	#8,d6			; 0..4096: 16 times the number
	mulu.w	#WORDS*2,d0
	lea	(nets.l,a4,d0.l),a0
	lea	(now.l,a4),a1
	move.l	a1,a6
	move.w	#WORDS-1,d7
.mix:	move.w	(WORDS*2,a0),d0
	move.w	(a0)+,d1
	sub.w	d1,d0
	muls.w	d6,d0
	asr.l	#8,d0
	lsl.w	#4,d1
	add.w	d1,d0
	move.w	d0,(a1)+
	dbra	d7,.mix

; ---- curves: straight lines between the control points (a6). Everything is added, so first nothing
	lea	(phi.l,a4),a0
	move.w	#(chunky-phi)/4-1,d0
.clear:	clr.l	(a0)+
	dbra	d0,.clear
	lea	(phi.l,a4),a1
	moveq	#5,d5			; curves
	moveq	#NX-1,d4		; pieces
	moveq	#2,d3			; log2 of steps in a piece
	moveq	#0,d6			; shift
	moveq	#2,d7			; to the next curve
	move.w	#10,a5			; to the next value: the inner curves lie five side by side, the tables are words in a row
	bsr	curves
	lea	(psi.l,a4),a1
	moveq	#5,d5
	moveq	#NY-1,d4
	bsr	curves
	lea	(outer.l,a4),a1
	moveq	#5,d5
	moveq	#KO,d4
	moveq	#4,d3
	moveq	#8,d6
	move.w	#1024,d7
	move.w	#2,a5
	bsr	curves
	lea	(outer.l,a4),a1
	moveq	#5,d5
	moveq	#0,d6
	bsr	curves
	lea	(outer.l,a4),a0		; the outer curves go round: once more
	moveq	#4,d1
.twice:	move.w	#255,d0
.again:	move.w	(a0)+,510(a0)
	dbra	d0,.again
	lea	512(a0),a0
	dbra	d1,.twice

; ---- a breath in the inner curves
	lea	(phi.l,a4),a0
	move.w	#(PW+PH)*5-1,d7
	move.w	time(pc),d5
	add.w	d5,d5
.breath: move.w	d7,d0
	add.w	d5,d0
	and.w	#255,d0
	cmp.w	#128,d0
	bcs.s	.rise
	not.b	d0
.rise:	lsr.w	#5,d0
	add.w	(a0),d0
	and.w	#255,d0
	move.w	d0,(a0)+
	dbra	d7,.breath

; ---- the network
	lea	$dff000,a5
	MARK	1
	lea	save(pc),a0
	movem.l	a2/a3/a5/a7,(a0)
	lea	(chunky.l,a4),a6
	move.l	a4,a7			; no register is left over: the stack pointer holds the table (interrupts have their own)
	lea	(psi.l,a4),a0
	move.w	#PH-1,d7
.line:	movem.l	d7/a0,-32768-64(a7)	; below the table
	lea	(outer.l,a7),a1
	lea	1024(a1),a2
	lea	1024(a2),a3
	lea	1024(a3),a4
	lea	1024(a4),a5
	move.w	(a0)+,d0
	lea	(a1,d0.w*2),a1
	move.w	(a0)+,d0
	lea	(a2,d0.w*2),a2
	move.w	(a0)+,d0
	lea	(a3,d0.w*2),a3
	move.w	(a0)+,d0
	lea	(a4,d0.w*2),a4
	move.w	(a0)+,d0
	lea	(a5,d0.w*2),a5
	moveq	#3,d0
	and.w	d7,d0
	lea	dither(pc),a0
	lea	(a0,d0.w*8),a0
	movem.w	(a0),d4-d7
	lea	(phi.l,a7),a0
	moveq	#0,d3
	moveq	#PW/2-1,d2
TWO	macro				; two terms, their phi in one long
	move.l	(a0)+,d1
	add.w	(\2,d1.w*2),d0
	swap	d1
	add.w	(\1,d1.w*2),d0
	endm
FIVEA	macro				; the longs stay on addresses of four: the first column begins with them, the second ends with them
	move.l	(a0)+,d1
	move.w	(a2,d1.w*2),d0
	swap	d1
	add.w	(a1,d1.w*2),d0
	TWO	a3,a4
	move.w	(a0)+,d1
	add.w	(a5,d1.w*2),d0
	endm
FIVEB	macro
	move.w	(a0)+,d1
	move.w	(a1,d1.w*2),d0
	TWO	a2,a3
	TWO	a4,a5
	endm
BOTH	macro				; the pixel between this one and the last, and this one
	add.w	d0,d3
	add.w	\1,d3
	move.b	(a7,d3.w),(a6)+
	move.w	d0,d3
	add.w	d0,d0
	add.w	\2,d0
	move.b	(a7,d0.w),(a6)+
	endm
.pixel:	FIVEA
	BOTH	d4,d5
	FIVEB
	BOTH	d6,d7
	dbra	d2,.pixel
	clr.b	-PW*2(a6)		; the first one had no neighbour on the left
	moveq	#15,d0
.side:	clr.l	(a6)+
	dbra	d0,.side
	movem.l	-32768-64(a7),d7/a0
	lea	10(a0),a0
	dbra	d7,.line
	move.l	a7,a4
	movem.l	save(pc),a2/a3/a5/a7

	MARK	2
; ---- the learned curves themselves: psi beside the picture, phi below
	move.l	a6,a1
	move.w	#(H-PH)*W/4-1,d0
.under:	clr.l	(a1)+
	dbra	d0,.under
	lea	(phi.l,a4),a0
	moveq	#0,d7
.below:	move.l	#$f9f9fafa,d6
	moveq	#4,d5
.five:	move.w	(a0)+,d0
	mulu.w	#H-PH-1,d0
	lsr.w	#8,d0
	mulu.w	#W,d0
	add.w	d7,d0
	move.w	d6,(a6,d0.w)
	add.l	#$01010101,d6
	dbra	d5,.five
	addq.w	#2,d7
	cmp.w	#PW*2,d7
	bne.s	.below
	lea	(chunky+PW*2.l,a4),a1
	moveq	#PH-1,d7
.beside: move.l	#$f9f9fafa,d6
	moveq	#4,d5
.five2:	move.w	(a0)+,d0
	mulu.w	#(W-PW*2)-1,d0		; two pixels wide, so one less
	lsr.w	#8,d0
	move.w	d6,(a1,d0.w)
	add.l	#$01010101,d6
	dbra	d5,.five2
	lea	W(a1),a1
	dbra	d7,.beside

	move.l	#BYTES,d0		; the other screen
	lea	which(pc),a0
	not.b	(a0)
	bne.s	.up
	neg.l	d0
.up:	add.l	d0,a2
	MARK	3
	bsr	c2p
	MARK	4
	ifd	DEBUG
	move.l	chip(pc),a0		; pictures drawn, and the beam's line and field when this one was ready
	add.l	#CHIP-56,a0
	move.l	#'DBG!',(a0)+
	addq.w	#1,(a0)+
	move.w	time(pc),(a0)
	endc
	bsr	show

	MARK	5
; ---- the palette: 4 x 2 learned colours -> 32 steps of luminance x 8 of chroma
	lea	(now+(WORDS-24)*2.l,a4),a6
	moveq	#0,d7
	move.b	which(pc),d7		; half of them for every picture
	and.b	#$80,d7
.colour: move.w	d7,d5
	lsr.w	#3,d5
	mulu.w	#24,d5			; 0..744: which of three pieces, and where in it
	move.w	d5,d6
	lsr.w	#8,d6
	and.w	#255,d5
	lea	(a6,d6.w*2),a0
	moveq	#0,d3			; the upper halves of red, green, blue; the lower halves
	moveq	#0,d4
	moveq	#2,d6
.rgb:	movem.w	(a0),d0/d1		; along the luminance, in the first and in the second row
	sub.w	d0,d1
	muls.w	d5,d1
	asr.l	#8,d1
	add.w	d0,d1
	move.w	d1,-(sp)
	movem.w	24(a0),d0/d1
	sub.w	d0,d1
	muls.w	d5,d1
	asr.l	#8,d1
	add.w	d1,d0
	move.w	(sp)+,d1
	sub.w	d1,d0			; across the chroma
	moveq	#7,d2
	and.w	d7,d2
	muls.w	d2,d0
	asr.l	#3,d0
	add.w	d1,d0
	asr.w	#3,d0			; 16 * 127 -> 254
	bpl.s	.no
	moveq	#0,d0
.no:	lsl.w	#4,d4
	moveq	#15,d1
	and.w	d0,d1
	or.w	d1,d4
	lsr.w	#4,d0
	lsl.w	#4,d3
	or.w	d0,d3
	addq.l	#8,a0
	dbra	d6,.rgb
	move.w	d7,d0
	lsl.w	#8,d0
	and.w	#$e000,d0
	moveq	#31,d1
	and.w	d7,d1
	lea	$180(a5,d1.w*2),a0
	move.w	d0,$106(a5)
	move.w	d3,(a0)
	or.w	#$200,d0		; LOCT
	move.w	d0,$106(a5)
	move.w	d4,(a0)
	addq.b	#1,d7
	moveq	#127,d0
	and.w	d7,d0
	bne	.colour

	ifd	EXITAFTER
	cmp.w	#EXITAFTER,(time,pc)
	bcs	frame
	else
	btst	#6,$bfe001
	bne	frame
	endc

; ---- back to the system
	move.w	#$7fff,$9a(a5)
	move.w	#$000f,$96(a5)
	move.w	#$7fff,$96(a5)
	moveq	#0,d0
	move.w	d0,$1fc(a5)
	move.w	#$0c00,$106(a5)
	move.l	vecs(pc),a0
	move.l	(sp)+,$6c(a0)
	move.l	4.w,a6
	lea	gfxname(pc),a1
	jsr	-408(a6)
	move.l	d0,a6
	move.w	(sp)+,d0
	or.w	#$8000,d0
	move.w	d0,$96(a5)
	move.w	(sp)+,d0
	or.w	#$c000,d0
	move.w	d0,$9a(a5)
	move.l	38(a6),$80(a5)		; gb_copinit
	move.l	(sp)+,a1
	jsr	-222(a6)		; LoadView
	jsr	-270(a6)
	move.l	4.w,a6
	move.l	(sp),a1
	move.l	#CHIP,d0
	jsr	-210(a6)		; FreeMem
nochip:	addq.l	#4,sp
	move.l	(sp),a1
	move.l	#FAST,d0
	jsr	-210(a6)
nofast:	addq.l	#4,sp
	moveq	#0,d0
	rts

; ---- d5 curves of d4 pieces with 2^d3 steps, from the control points a6 (16 times the number) added to a1, shifted by d6
curves:	move.l	a1,-(sp)
	move.w	d4,-(sp)
.piece:	move.w	(a6)+,d0
	move.w	(a6),d1
	sub.w	d0,d1
	asr.w	d3,d1
	moveq	#1,d2
	lsl.w	d3,d2
	subq.w	#1,d2
.value:	move.w	d0,a0
	asr.w	#4,d0
	lsl.w	d6,d0
	add.w	d0,(a1)
	move.w	a0,d0
	add.w	d1,d0
	add.l	a5,a1
	dbra	d2,.value
	subq.w	#1,d4
	bne.s	.piece
	addq.l	#2,a6
	move.w	(sp)+,d4
	move.l	(sp)+,a1
	add.w	d7,a1
	subq.w	#1,d5
	bne.s	curves
	rts

; ---- wait for the end of the picture, then put the screen a2 into the list
show:	btst	#0,$05(a5)
	beq.s	show
.wait:	cmp.b	#$2c,$06(a5)
	blo.s	.wait
	move.l	a2,d0
	move.l	a3,a0
	move.l	#$00e00000,d1
	moveq	#8-1,d2
.plane:	swap	d0
	move.w	d0,d1
	move.l	d1,(a0)+
	add.l	#$20000,d1
	swap	d0
	move.w	d0,d1
	move.l	d1,(a0)+
	add.l	#$20000,d1
	add.l	#W/8,d0
	dbra	d2,.plane
	rts

; ---- music: 5/4, everything follows from the time alone
irq:	movem.l	d0-d3/a0-a2/a5,-(sp)
	lea	$dff000,a5
	move.w	#$20,$9c(a5)
	move.w	#$20,$9c(a5)
	lea	time(pc),a0
	addq.w	#1,(a0)
	cmp.w	#SCENE*(PICS+1),(a0)
	bne.s	.on
	clr.w	(a0)
.on:	move.l	chip(pc),a2
	moveq	#0,d0
	move.w	(a0)+,d0
	move.w	(a0),d1			; the melody's volume
	beq.s	.still
	subq.w	#1,(a0)
.still:	lsr.w	#1,d1
	move.w	d1,$c8(a5)
	divu.w	#FIELDS,d0
	move.l	d0,d1
	swap	d1
	subq.w	#1,d1
	bne.s	.no
	move.w	#$800f,$96(a5)		; one field after the notes were cut off
.no:	addq.w	#1,d1
	bne	.out
	ext.l	d0
	divu.w	#10,d0			; bar, eighth
	moveq	#7,d1
	and.w	d0,d1
	move.w	d1,d3
	mulu.w	#6,d1
	lea	chords(pc),a1
	add.w	d1,a1
	mulu.w	#5,d3
	move.w	d0,d2			; bar
	swap	d0
	lea	(pluck.l,a2),a0
	tst.w	d0
	beq.s	.bass
	cmp.w	#6,d0
	bne.s	.harp
.bass:	move.b	(a1),d1
	lea	$a0(a5),a2
	moveq	#64,d2
	bsr.s	note
.harp:	lea	pattern(pc),a2
	move.b	(a2,d0.w),d1
	ext.w	d1
	move.b	(a1,d1.w),d1
	lea	$b0(a5),a2
	btst	#0,d0
	bne.s	.right
	lea	$d0(a5),a2
.right:	moveq	#52,d2
	bsr.s	note
	lsr.w	#1,d0
	bcs.s	.out
	cmp.w	#SCENE-1,(time,pc)
	bcs.s	.out
	add.w	d0,d3
	lea	melody(pc),a1
	move.b	(a1,d3.w),d1
	beq.s	.out
	lea	$c0(a5),a2
	move.l	chip(pc),a0
	lea	(tone.l,a0),a0
	bsr.s	note
	move.w	#16,4(a2)
	lea	time+2(pc),a0
	move.w	#127,(a0)
.out:	movem.l	(sp)+,d0-d3/a0-a2/a5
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
	move.w	#$8000,4(a2)
	move.l	a0,(a2)
	move.w	a2,d1			; $a0 $b0 $c0 $d0 -> 1 2 4 8: silent until the next field
	lsr.w	#4,d1
	moveq	#1,d2
	subq.w	#2,d1
	and.w	#3,d1
	lsl.w	d1,d2
	move.w	d2,$96(a5)
	rts

getvbr:	dc.w	$4e7a,$0801		; movec vbr,d0
	lea	vecs(pc),a0
	move.l	d0,(a0)
	rte
	include	"c2p.i"

regs:	dc.w	$1fc,$4003		; 64-bit fetches, every line twice
	dc.w	$100,$0211		; eight planes
	dc.w	$102,0,$104,0
	dc.w	$08e,$2c81,$090,$2cc1,$092,$38,$094,$a0
	dc.w	$108,-40,$10a,7*40
regsend:
	include	"data.i"
gfxname: dc.b	"graphics.library",0
which:	dc.b	0
	even
time:	dc.w	0
mel:	dc.w	0
chip:	dc.l	0
vecs:	dc.l	0
save:	ds.l	4
