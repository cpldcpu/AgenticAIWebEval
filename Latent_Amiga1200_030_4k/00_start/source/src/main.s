; Start of a 4k intro for the Amiga 1200 with a 68030, to be copied; not a production.
; A turning, zooming texture: computed byte by byte in fast RAM, converted to eight planes into chip RAM, lines doubled by AGA. A tone.
; The left mouse button leads back to the system.
; One hunk without relocations, as Shrinkler's small header (-m) wants it: all memory is allocated here.
W	= 320
H	= 128
BYTES	= W/8*8*H			; one screen: eight planes, line by line
; fast memory (a4)
sine	= 0				; 256 words
texture	= sine+512			; 256 x 256 bytes
chunky	= texture+65536
FAST	= chunky+W*H
; chip memory, on 8 bytes
screens	= 0
copper	= screens+BYTES*2
pointers = copper+regsend-regs
tone	= pointers+8*8+4
debug	= tone+8
CHIP	= debug+16+8

	section	code,code
start:	move.l	4.w,a6
	move.l	#$3111,d0		; both caches, bursts, write allocate
	move.l	d0,d1
	jsr	-648(a6)		; CacheControl
	move.l	#FAST,d0
	moveq	#0,d1			; any memory: fast, if there is some
	jsr	-198(a6)		; AllocMem
	move.l	d0,-(sp)
	beq	nofast
	move.l	d0,a4
	move.l	#CHIP,d0
	move.l	#$10002,d1		; chip, cleared
	jsr	-198(a6)
	move.l	d0,-(sp)
	beq	nochip
	addq.l	#7,d0
	and.b	#$f8,d0
	move.l	d0,a2			; a2 = the screen that is shown next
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

; ---- tables
	lea	texture(a4),a0		; 256 x 256: two waves crossed
	moveq	#0,d0			; d0 = y << 8 | x
.tex:	move.b	d0,d1
	bpl.s	.x
	not.b	d1
.x:	move.w	d0,d2
	bpl.s	.y
	not.w	d2
.y:	lsr.w	#8,d2
	eor.b	d1,d2
	add.b	d1,d2
	move.b	d2,(a0)+
	addq.w	#1,d0
	bne.s	.tex

	lea	(a4),a0			; 256 words, a parabola up and one down, -16384..16384
	moveq	#0,d0
.sin:	moveq	#127,d1
	and.w	d0,d1
	moveq	#64,d2
	add.w	d2,d2
	sub.w	d1,d2
	muls.w	d1,d2
	lsl.l	#2,d2
	tst.b	d0
	bpl.s	.up
	neg.w	d2
.up:	move.w	d2,(a0)+
	addq.b	#1,d0
	bne.s	.sin

	lea	(copper.l,a2),a1	; the list: registers, then the pointers of the planes
	move.l	a1,$80(a5)
	lea	regs(pc),a0
	moveq	#(regsend-regs)/4-1,d0
.regs:	move.l	(a0)+,(a1)+
	dbra	d0,.regs
	move.l	a1,a3			; a3 = the pointers in the list
	lea	8*8(a1),a1
	moveq	#-2,d0
	move.l	d0,(a1)

	moveq	#1,d6			; colours: the lower halves need the upper ones to be there already
.pal:	moveq	#0,d5			; d5 = colour
	moveq	#0,d0
.bank:	move.w	d5,d0
	lsl.w	#8,d0			; bits 5-7 -> 13-15
	move.w	d0,d1
	and.w	#$e000,d1
	tst.b	d6
	bne.s	.hi
	or.w	#$0200,d1		; LOCT
.hi:	move.w	d1,$106(a5)
	move.w	d5,d0			; red = i, green = i*i, blue = the root's cheap cousin
	mulu.w	d0,d0
	lsr.l	#8,d0			; green
	move.w	d5,d1
	not.b	d1
	mulu.w	d1,d1
	lsr.l	#8,d1
	not.b	d1			; blue
	move.w	d5,d2			; red
	tst.b	d6
	beq.s	.lo
	lsr.b	#4,d0
	lsr.b	#4,d1
	lsr.b	#4,d2
.lo:	moveq	#15,d3
	and.w	d3,d0
	and.w	d3,d1
	and.w	d3,d2
	lsl.w	#4,d2
	or.w	d0,d2
	lsl.w	#4,d2
	or.w	d1,d2
	moveq	#31,d0
	and.w	d5,d0
	move.w	d2,$180(a5,d0.w*2)
	addq.b	#1,d5
	bne.s	.bank
	dbra	d6,.pal

	lea	tone-pointers(a3),a0
	move.l	a0,$a0(a5)
	move.w	#4,$a4(a5)
	move.l	#$5a5a5a5a,(a0)+
	move.l	#$a6a6a6a6,(a0)
	move.w	#1000,$a6(a5)

	bsr	show
	move.w	d0,$88(a5)
	move.w	#$8381,$96(a5)

; ---- the show. $bfe801 counts fields by itself
frame:	moveq	#0,d7
	move.b	$bfe801,d7		; time
	move.w	d7,d0
	lsr.w	#1,d0
	and.w	#31,d0
	move.w	d0,$a8(a5)
	move.w	(a4,d7.w*2),d4		; sine
	add.b	#64,d7
	move.w	(a4,d7.w*2),d5		; cosine
	asr.w	#5,d4
	asr.w	#5,d5
	move.w	d4,d2			; the corner: half a screen back in both directions
	muls.w	#H/2,d2
	move.w	d5,d0
	muls.w	#W/2,d0
	add.l	d2,d2			; lines count twice
	sub.l	d0,d2			; u = H sin - W/2 cos
	move.w	d5,d3
	muls.w	#H,d3
	move.w	d4,d0
	muls.w	#W/2,d0
	add.l	d0,d3
	neg.l	d3			; v = -(W/2 sin) - H cos
	lea	texture(a4),a0
	lea	(chunky.l,a4),a1
	move.w	#H-1,d7
.line:	movem.w	d2/d3/d7,-(sp)
	move.w	d2,d0			; u, v: 8 bits and 8 bits of fraction
	move.w	d3,d1
	moveq	#0,d6
	move.w	#W-1,d7
.pixel:	move.w	d0,d2
	lsr.w	#8,d2
	add.w	d5,d0
	move.w	d1,d6
	move.b	d2,d6
	add.w	d4,d1
	ifd	TESTC2P
	move.b	d7,(a1)+
	else
	move.b	(a0,d6.l),(a1)+
	endc
	dbra	d7,.pixel
	movem.w	(sp)+,d2/d3/d7
	sub.w	d4,d2			; one line down: two pixels
	sub.w	d4,d2
	add.w	d5,d3
	add.w	d5,d3
	dbra	d7,.line

	move.l	#BYTES,d0		; the other screen
	lea	which(pc),a0
	not.b	(a0)
	bne.s	.up2
	neg.l	d0
.up2:	add.l	d0,a2
	bsr	c2p
	ifd	DEBUG			; lines of the beam for the conversion alone
	bsr	beam
	lea	debug-pointers(a3),a0
	move.l	d0,8(a0)
	bsr	c2p
	bsr	beam
	lea	debug-pointers(a3),a0
	sub.l	8(a0),d0
	move.l	d0,12(a0)
	endc
	bsr	show
	ifd	DEBUG
	lea	debug-pointers(a3),a0
	move.l	#'DBG!',(a0)+
	addq.w	#1,(a0)+
	endc
	ifd	EXITAFTER		; for tests: leave after so many pictures
	lea	count(pc),a0
	subq.w	#1,(a0)
	bne	frame
	else
	btst	#6,$bfe001
	bne	frame
	endc

; ---- back to the system
	move.w	#$7fff,$96(a5)
	moveq	#0,d0
	move.w	d0,$1fc(a5)
	move.w	#$0c00,$106(a5)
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

	ifd	DEBUG
beam:	move.l	$04(a5),d0
	and.l	#$1ff00,d0
	lsr.l	#8,d0
	rts
	endc
; wait for the end of the picture, then put the screen a2 into the list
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

; ---- bytes to planes. 32 pixels are 8 longs, numbered in binary ABC. Five exchanges turn them into 32 bits of each plane:
; halves with A, bytes with B, 4 bits with C, then 2 bits with A, 1 bit with B. The first and third first, for B = 0 and for B = 1.
SWAPS	macro				; \1 upper, \2 lower long, \3 shift, \4 mask; uses d4
	move.l	\2,d4
	lsr.l	#\3,d4
	eor.l	\1,d4
	and.l	#\4,d4
	eor.l	d4,\1
	lsl.l	#\3,d4
	eor.l	d4,\2
	endm
HALVES	macro
	swap	\2
	move.w	\2,d4
	move.w	\1,\2
	move.w	d4,\1
	swap	\2
	endm
FOUR	macro				; four longs with B = \1 -> d0-d3: AC = 00 01 10 11
	movem.l	(\1*8)(a0),d0/d1
	movem.l	(\1*8+16)(a0),d2/d3
	HALVES	d0,d2
	HALVES	d1,d3
	SWAPS	d0,d1,4,$0f0f0f0f
	SWAPS	d2,d3,4,$0f0f0f0f
	endm
LAST	macro				; d0,d2: B = 0; d1,d3: B = 1 (A = 0, A = 1) -> planes from \1 down
	SWAPS	d0,d1,8,$00ff00ff
	SWAPS	d2,d3,8,$00ff00ff
	SWAPS	d0,d2,2,$33333333
	SWAPS	d1,d3,2,$33333333
	SWAPS	d0,d1,1,$55555555
	SWAPS	d2,d3,1,$55555555
	move.l	d0,(\1*40)(a1)
	move.l	d1,(\1*40-40)(a1)
	move.l	d2,(\1*40-80)(a1)
	move.l	d3,(\1*40-120)(a1)
	endm
c2p:	lea	(chunky.l,a4),a0
	move.l	a2,a1
	movem.l	a2-a6,-(sp)
	move.w	#H-1,d7
.line:	moveq	#W/32-1,d6
.next:	FOUR	0
	move.l	d0,a2
	move.l	d1,a3
	move.l	d2,a4
	move.l	d3,a5
	FOUR	1
	move.l	d1,d5			; C = 1 waits
	move.l	d3,a6
	move.l	d0,d1
	move.l	d2,d3
	move.l	a2,d0
	move.l	a4,d2
	LAST	7
	move.l	a3,d0
	move.l	d5,d1
	move.l	a5,d2
	move.l	a6,d3
	LAST	3
	lea	32(a0),a0
	addq.l	#4,a1
	dbra	d6,.next
	lea	7*40(a1),a1
	dbra	d7,.line
	movem.l	(sp)+,a2-a6
	rts

regs:	dc.w	$1fc,$4003		; 64-bit fetches, every line twice
	dc.w	$100,$0211		; eight planes
	dc.w	$102,0,$104,0
	dc.w	$08e,$2c81,$090,$2cc1,$092,$38,$094,$a0
	dc.w	$108,7*40,$10a,-40
regsend:
gfxname:	dc.b	"graphics.library",0
which:	dc.b	0
	ifd	EXITAFTER
	even
count:	dc.w	EXITAFTER
	endc
	even

