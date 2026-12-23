; DAWN, again: a second take on Azure's 4k intro of 1995, for the Amiga 1200 with a 68030.
; One hunk, no relocations: code and constants through the program counter, everything else from the base a4 in fast memory.
W	= 320
H	= 128
GUARD	= 96				; lines above and below, so nothing has to be cut in y
STEPS	= 26				; how far the land goes
CAMERA	= 120
ZOOM	= 12
NEAR	= 4
HORIZON	= 24
BAR	= 96
BYTES	= W*H				; a screen of eight planes
	ifnd	NU
NU	= 28				; pieces along the ring and around the tube
	endc
	ifnd	NV
NV	= 11
	endc
VX	= 16				; a point: x y u v z next
RING	= (NV+1)*VX
SCENES	= 6
; fast memory, from a4 (32 K into the block)
	rsset	-32768
sinus	rs.w	1024+256+1024
recip	rs.w	1024			; 32768/n
columns	rs.w	W			; where a column begins in the scrambled buffer
	rs.l	GUARD
rows	rs.l	H+GUARD			; where a line begins
filled	rs.b	W/32*H*2
lines	rs.b	128*STEPS
vtab	rs.w	4*(NV+1)		; cos, sin, slope factor around the tube
angle	rs.w	2048			; slope -> angle, from the middle
points	rs.b	(NU+1)*RING+VX
bucket	rs.w	512
	rs.l	2*256
upper	rs.l	2*(W+256)		; y, u:v of the upper edge for every column, and of the lower one
	rs.l	2*256
lower	rs.l	2*(W+256)
er	rs.w	4			; the ring's directions: outwards, along; and the axis
eu	rs.w	4
axis	rs.w	4
ca	rs.w	1
sa	rs.w	1
cb	rs.w	1
sb	rs.w	1
slope	rs.w	1
dist	rs.w	1
wide	rs.w	1
minx	rs.w	1
maxx	rs.w	1
start_	rs.w	1			; when this scene began
which	rs.b	1
keep	rs.b	1			; the picture stays in the buffer
colour	rs.w	1
map	rs.l	1
script_	rs.l	1			; this scene
now	rs.w	1			; fields since it began
bright	rs.w	1			; 0..256
lobes	rs.w	1
hills	rs.w	1
far	rs.w	1
SMALL	rs.b	0
	rsset	65536
glow	rs.b	65536			; two maps, index from the middle: signed y, signed x
tiles	rs.b	65536
land	rs.b	131072			; heights, light
	rs.b	W*GUARD
chunky	rs.b	W*(H+GUARD)
FAST	= __RS+32768+64
	rsreset
	rs.b	BYTES*2
kick	rs.b	8192
noise	rs.b	8192
string	rs.b	32768
octave	rs.b	16384
tone	rs.b	32
copper	rs.b	regsend-regs
pointers rs.b	8*8+8
CHIP	rs.b	64

	section	code,code
MARK	macro				; for measuring: when the beam came here
	ifd	DEBUG
	movem.l	d0/a0,-(sp)
	move.l	chip(pc),a0
	add.l	#CHIP+32+4*\1,a0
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
	add.l	#32768+16,a4
	move.l	#CHIP+80,d0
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
	include	"tables.i"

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
	moveq	#0,d0
	move.w	time(pc),d0
	lea	script(pc),a0		; which scene?
.scene:	moveq	#0,d1
	move.b	(a0),d1
	beq.s	.this			; the last one stays
	mulu.w	#BAR,d1
	cmp.w	d1,d0
	bcs.s	.this
	sub.w	d1,d0
	lea	SCENE(a0),a0
	bra.s	.scene
.this:	move.w	d0,now(a4)
	sub.w	d0,d1			; dark at both ends
	cmp.w	d1,d0
	bls.s	.early
	move.w	d1,d0
.early:	lsl.w	#3,d0
	cmp.w	#256,d0
	bls.s	.full
	move.w	#256,d0
.full:	move.w	d0,bright(a4)
	addq.l	#1,a0
	movem.l	a2/a3/a5,-(sp)
	move.b	(a0)+,d7		; what is on
	move.l	a0,script_(a4)
	move.b	d7,d0
	and.b	#BLUR+LAND,d0
	move.b	d0,keep(a4)
	lsr.b	#1,d7
	bcc.s	.sharp
	bsr	blur
.sharp:	move.l	script_(a4),a0
	move.b	-1(a0),d7
	btst	#1,d7
	beq.s	.notext
	bsr	text
.notext: MARK	1
	move.l	script_(a4),a0
	move.b	-1(a0),d7
	btst	#3,d7
	beq.s	.noland
	bsr	voxel
	bra.s	.drawn
.noland: btst	#2,d7
	beq.s	.drawn
	lea	((glow-10).l,a4),a1
	tst.b	d7
	bpl.s	.soft
	add.l	#tiles-glow,a1
.soft:	move.l	a1,map(a4)
	addq.l	#6,a0
	clr.l	lobes(a4)
	move.b	(a0)+,lobes+1(a4)
	lea	sinus(a4),a2
	moveq	#0,d1
	move.b	(a0)+,d1
	move.w	now(a4),d0		; the shape breathes
	move.w	d0,d2
	add.w	d0,d0
	and.w	#1023,d0
	move.w	512(a2,d0.w*2),d3	; cos
	neg.w	d3
	add.w	#16384,d3
	lsr.w	#7,d3
	mulu.w	d3,d1
	move.w	d1,hills(a4)
	move.w	(a2,d0.w*2),d3		; the light goes up and down
	asr.w	#1,d3
	clr.b	d3
	add.w	d3,map+2(a4)
	moveq	#0,d0
	move.b	(a0)+,d0		; it comes from afar
	lsl.w	#8,d0
	moveq	#127,d1
	sub.w	d2,d1
	bmi.s	.near
	mulu.w	d1,d1
	add.w	d1,d0
.near:	move.w	d0,far(a4)
	bsr	object
.drawn:	movem.l	(sp)+,a2/a3/a5
	MARK	3
	move.l	#BYTES,d0		; the other screen
	not.b	which(a4)
	bne.s	.up
	neg.l	d0
.up:	add.l	d0,a2
	bsr	c2p
	MARK	4
	ifd	DEBUG
	move.l	chip(pc),a0
	add.l	#CHIP+8,a0
	move.l	#'DBG!',(a0)+
	addq.w	#1,(a0)+
	move.w	time(pc),(a0)
	endc
	bsr	show
	MARK	5

; ---- the palette: 64 of 256 colours a picture, all of them in a fade
	move.w	colour(a4),d7
.colour: move.l	script_(a4),a0
	moveq	#0,d3
	moveq	#0,d4
	moveq	#0,d6
	move.b	d7,d6
	move.w	d6,d5
	mulu.w	d5,d5
	lsr.w	#8,d5			; x squared: the light
	sub.w	d5,d6
	add.w	d6,d6			; 2x(1 - x): the colour of the shadows
	moveq	#2,d2
.rgb:	moveq	#0,d1
	move.b	3(a0),d1
	mulu.w	d6,d1
	moveq	#0,d0
	move.b	(a0)+,d0
	mulu.w	d5,d0
	add.l	d1,d0
	lsr.l	#8,d0
	mulu.w	bright(a4),d0
	lsr.l	#8,d0
	cmp.w	#255,d0
	bls.s	.ok
	st	d0
.ok:	ror.l	#4,d0			; low nibble to the top
	lsl.w	#4,d3
	or.b	d0,d3
	rol.l	#4,d0
	and.w	#15,d0
	lsl.w	#4,d4
	or.b	d0,d4
	dbra	d2,.rgb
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
	beq.s	.all
	tst.b	bright(a4)		; 256: nothing changes but the scene's end is far, a part will do
	beq.s	.colour
	moveq	#63,d0
	and.w	d7,d0
	bne.s	.colour
.all:	move.w	d7,colour(a4)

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
	move.l	#CHIP+80,d0
	jsr	-210(a6)		; FreeMem
nochip:	addq.l	#4,sp
	move.l	(sp),a1
	move.l	#FAST,d0
	jsr	-210(a6)
nofast:	addq.l	#4,sp
	moveq	#0,d0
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

	include	"music.i"

getvbr:	dc.w	$4e7a,$0801		; movec vbr,d0
	lea	vecs(pc),a0
	move.l	d0,(a0)
	rte
	include	"object.i"
	include	"scenes.i"
	include	"c2p.i"

regs:	dc.w	$1fc,$4003		; 64-bit fetches, every line twice
	dc.w	$100,$0211		; eight planes
	dc.w	$102,0,$104,0
	dc.w	$08e,$2c81,$090,$2cc1,$092,$38,$094,$a0
	dc.w	$108,-40,$10a,7*40
regsend:
gfxname: dc.b	"graphics.library",0
	even
	ifnd	AT
AT	= 0
	endc
time:	dc.w	AT
volume:	dc.w	0
chip:	dc.l	0
vecs:	dc.l	0
