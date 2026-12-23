; FIRST LIGHT: a 4k intro for the Amiga 1200 with a 68030. A sunrise over a fjord, from the stars to the day, in one shot.
; One hunk, no relocations: code and constants through the program counter, everything else from the base a4 in fast memory.
W	= 320
H	= 128				; lines, each shown twice
N	= 512				; the land is N x N and repeats
P	= 56				; how far up the view can tilt
HORIZON	= 50
CAMERA	= 34				; above the water
ZOOM	= 1360				; for distances in 1/8
NEAR	= 40
	ifnd	MIDDLE
MIDDLE	= 72+48			; up to here a sample is two pixels wide
	endc
BYTES	= W*H				; a screen of eight planes
GLINTS	= 300
	ifnd	CLOUDS
CLOUDS	= 170
	endc
	ifnd	RATE
RATE	= 3				; fields for a picture
	endc
; what the time of day decides, 14 words, read from the script
	rsreset
ZENITH	rs.w	3
HAZE	rs.w	3			; the sky at the horizon
SUN	rs.w	3
LIGHT	rs.w	1			; how far down the slopes the light has come
STARS	rs.w	1
TILT	rs.w	1
SUNY	rs.w	1			; its height + 64
HALO	rs.w	1
KEYS	= 14
; fast memory, from a4 (32 K into the block)
	rsset	-32768
sinus	rs.w	1024+256+1024
columns	rs.w	W			; from the right: where a column begins in the scrambled buffer
rows	rs.l	H+256
filled	rs.b	W/32*H*2
top	rs.b	W			; per column: the land drawn so far begins here,
shore	rs.b	W			; the water in front of it here,
nearer	rs.b	W			; and that ends here
day	rs.w	KEYS
dark	rs.w	3
col	rs.w	3
out	rs.w	3
steps	rs.b	10*6			; the way to the sun: offset, 32768/distance
mid	rs.w	N			; the middle of the fjord
camx	rs.l	1
zz	rs.w	1
water	rs.w	1
fog	rs.b	1
left	rs.b	1
last	rs.w	1
seed	rs.w	1
which	rs.b	1
phase	rs.b	1
	rs.b	1
ready	rs.b	1
SMALL	rs.b	0
	rsset	32768
chunky	rs.b	W*(H+4)
	rs.b	N			; a row more on both sides: there is no wrap in x
hmap	rs.b	N*N+N
	rs.b	N
cmap	rs.b	N*N+N
terrain	rs.w	N*N
FARZ	= 3400
project	rs.b	FARZ*256
FAST	= __RS+32768+64
	rsreset
	rs.b	BYTES*2
	rs.b	256
string	rs.b	32768
octave	rs.b	16384
pad	rs.b	32768
nothing	rs.b	16
sprites	rs.b	8*SPRITE		; six of clouds, two of the sun
SPRITE	= 16+128*16+16
lists	rs.b	2*LIST
LIST	= (regsend-regs)+16*4+16*4+8*264+4+H*28+4+4
PALETTE	= (regsend-regs)+16*4+16*4
SKY	= PALETTE+8*264+4
CHIP	rs.b	64

	section	code,code
MARK	macro				; for measuring: when the beam came here
	ifd	DEBUG
	movem.l	d0/a0,-(sp)
	move.l	chip(pc),a0
	add.l	#CHIP+32+4*\1,a0
	move.w	time(pc),(a0)+
	move.l	$dff004,d0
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
	move.l	d0,a2			; a2 = chip memory
	lea	chip(pc),a0
	move.l	a2,(a0)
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
	include	"sounds.i"
	move.l	vecs(pc),a0
	move.l	$6c(a0),-(sp)
	lea	irq(pc),a1
	move.l	a1,$6c(a0)
	lea	(lists.l,a2),a1
	move.l	a1,$80(a5)
	move.w	#$83a0,$96(a5)
	move.w	#$c020,$9a(a5)

; ================ a picture
frame:	MARK	0
	movem.l	a2/a5,-(sp)
	moveq	#0,d0			; the day: up to noon and back
	move.w	time(pc),d0
	and.w	#8191,d0
	cmp.w	#4096,d0
	bls.s	.rising
	neg.w	d0
	add.w	#8192,d0
.rising: moveq	#9,d1
	move.w	d0,d2
	lsr.w	d1,d2
	mulu.w	#KEYS,d2
	lea	(script,pc,d2.w),a0
	lsr.w	#1,d0
	and.w	#255,d0
	lea	day(a4),a1
	moveq	#KEYS-1,d7
.key:	moveq	#0,d1
	move.b	(a0)+,d1
	moveq	#0,d2
	move.b	KEYS-1(a0),d2
	sub.w	d1,d2
	muls.w	d0,d2
	asr.l	#8,d2		; long: 255 * 200 does not fit a word
	add.w	d2,d1
	move.w	d1,(a1)+
	dbra	d7,.key
	include	"land.i"
	movem.l	(sp)+,a2/a5
	MARK	3
	move.l	a2,a1
	not.b	which(a4)
	beq.s	.first
	not.b	phase(a4)
	lea	(BYTES.l,a1),a1
.first:	bsr	c2p
	MARK	4
	include	"light.i"
	MARK	5
; ---- show it
.early:	move.w	time(pc),d0
	sub.w	last(a4),d0
	cmp.w	#RATE-1,d0
	bcs.s	.early
	move.w	time(pc),d1
	move.l	a3,$80(a5)
.wait:	move.w	time(pc),d0
	cmp.w	d0,d1
	beq.s	.wait
	move.w	d0,last(a4)
	lea	(sprites.l,a2),a0
	moveq	#HORIZON+22,d4		; the line of the horizon
	add.w	day+TILT(a4),d4
	add.w	d4,d4
	moveq	#0,d6
	move.w	d0,d6
	lsr.w	#4,d6			; the clouds drift
	moveq	#5,d7
.cloud:	divu.w	#384,d6
	clr.w	d6
	swap	d6
	move.w	d6,d3
	add.w	#$81-64,d3
	moveq	#-96,d0
	bsr	place
	add.w	#64,d6
	dbra	d7,.cloud
	move.w	#$81+130-64,d3
	bsr.s	half
	move.w	#$81+130-16,d3
	bsr.s	half
	bra.s	placed
half:	move.w	day+SUNY(a4),d0
	neg.w	d0
; ---- a sprite's header: x d3, y d0 from the horizon, which cuts it
place:	add.w	d4,d0
	move.w	d0,d2
	add.w	#128,d2
	cmp.w	d4,d2
	bls.s	.high
	move.w	d4,d2
.high:	moveq	#0,d1
	ror.w	#8,d0			; the ninth bits go to the second word
	lsr.b	#1,d0
	addx.b	d1,d1
	ror.w	#8,d2
	lsr.b	#1,d2
	addx.b	d1,d1
	lsr.w	#1,d3
	addx.b	d1,d1
	move.b	d3,d0
	move.b	d1,d2
	move.w	d0,(a0)
	move.w	d2,8(a0)
	lea	SPRITE(a0),a0
	rts
placed:
	ifd	DEBUG
	move.l	chip(pc),a0
	add.l	#CHIP+8,a0
	move.l	#'DBG!',(a0)+
	addq.w	#1,(a0)+
	move.w	time(pc),(a0)
	endc
	tst.b	ready(a4)		; after the first picture, the stars, there is time to make the land
	bne.s	made
	st	ready(a4)
	movem.l	a2/a5,-(sp)
	bsr	make
	movem.l	(sp)+,a2/a5
made:
	ifd	EXITAFTER
	cmp.w	#EXITAFTER,(time,pc)
	bcs	frame
	else
	btst	#6,$bfe001
	bne	frame
	endc

; ---- back to the system
	move.w	#$7fff,$9a(a5)
	move.w	#$7fff,$96(a5)
	moveq	#0,d0
	move.w	d0,$1fc(a5)
	move.w	#$0c00,$106(a5)
	move.w	#$0011,$10c(a5)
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
getvbr:	dc.w	$4e7a,$0801		; movec vbr,d0
	lea	vecs(pc),a0
	move.l	d0,(a0)
	rte
	include	"music.i"
	include	"make.i"
	include	"c2p.i"
; ten seconds each: zenith, horizon, sun; light, stars, tilt, height of the sun + 64, halo
script:	dc.b	0,0,3, 0,0,6, 0,0,0, 0,255,56,4,0
	dc.b	3,5,22, 10,16,44, 30,20,30, 0,255,56,4,0
	dc.b	10,14,52, 70,42,78, 110,45,40, 0,200,28,4,20
	dc.b	34,36,90, 200,88,60, 230,80,40, 14,0,0,34,40
	dc.b	44,60,118, 248,146,64, 255,150,70, 56,0,0,64,50
	dc.b	48,72,135, 252,172,84, 255,178,98, 84,0,0,74,52
	dc.b	52,84,152, 255,196,110, 255,205,130, 112,0,0,86,55
	dc.b	50,98,178, 215,215,205, 255,235,190, 170,0,0,102,55
	dc.b	50,105,190, 190,215,235, 255,245,215, 210,0,0,114,50
bayer:	dc.b	0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5
latent:	dc.b	$fe,$80,$80,$80,0,$fc,$12,$12,$fc,0,$02,$02,$fe,$02,$02,0,$fe,$92,$92,$82,0,$fe,$08,$10,$20,$fe,0,$02,$02,$fe,$02,$02
white:	dc.w	235,240,255
; distances: the step from row to row (as a shift), and how many
levels:	dc.b	1,36,2,36,3,20,0,0
regs:	dc.w	$1fc,$400f		; 64-bit fetches, every line twice, sprites 64 wide
	dc.w	$100,$0211		; eight planes
	dc.w	$102,0,$104,0,$10c,0	; the sprites are behind everything and use colours 1-15
	dc.w	$08e,$2c81,$090,$2cc1,$092,$38,$094,$a0
	dc.w	$108,-40,$10a,7*40
regsend:
gfxname: dc.b	"graphics.library",0
	even
	ifnd	AT
AT	= 0
	endc
time:	dc.w	AT
chip:	dc.l	0
vecs:	dc.l	0
