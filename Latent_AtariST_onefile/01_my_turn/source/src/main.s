| MY TURN - Latent, Atari ST one-file demo 01. 520ST, 512 KB, no blitter, 50 Hz. GNU as, 68000, by Claude Opus 5.6
| An answer to "We did it" by Hemoroids.
| Two frames are drawn per 2 VBLs into one 4-plane screen (frame A = planes 0/1, frame B = planes 2/3), so one clear serves both.
| All 64 or 128 dots of a ring share one screen line. x is generated code (ori.l #bits,d16(An)), y comes from a table that is
| rebuilt every frame. Every second dot of a ring has the other colour; after 4 frames the threads have moved by one dot and
| the palette exchanges the two colours.
	.text
	.equ S,252
	.equ N,1008
	.equ LINES,184
	.equ DUR,320			| pairs per figure (= 8 bars of music)
	.equ CODESZ,104000

start:	move.l	4(sp),a5
	lea	stack,sp
	move.l	12(a5),d0
	add.l	20(a5),d0
	add.l	28(a5),d0
	add.l	#0x100,d0
	move.l	d0,-(sp)
	move.l	a5,-(sp)
	clr.w	-(sp)
	move.w	#0x4a,-(sp)		| Mshrink
	trap	#1
	lea	12(sp),sp
	tst.l	d0
	bne	quit
	move.w	#4,-(sp)		| Getrez: colour monitor only
	trap	#14
	addq.l	#2,sp
	cmp.w	#2,d0
	beq	quit
	clr.l	-(sp)
	move.w	#0x20,-(sp)		| Super
	trap	#1
	addq.l	#6,sp
	move.l	d0,oldsp

	move.w	#0x2700,sr
	bsr	waitkbd
	move.b	#0x12,0xfffffc02.w	| mouse off
	move.l	0x70.w,oldvbl
	move.b	0xfffffa07.w,oldmfp
	move.b	0xfffffa09.w,oldmfp+1
	clr.b	0xfffffa07.w
	clr.b	0xfffffa09.w
	move.b	0xffff8201.w,oldvid
	move.b	0xffff8203.w,oldvid+1
	move.b	0xffff820a.w,oldsync
	move.b	0xffff8260.w,oldres
	movem.l	0xffff8240.w,d0-d7
	movem.l	d0-d7,oldpal
	clr.b	0xffff8260.w
	move.b	#2,0xffff820a.w

	lea	bssbeg,a0		| clear work RAM
	move.l	#(bssend-bssbeg)/4-1,d0
1:	clr.l	(a0)+
	subq.l	#1,d0
	bpl.s	1b
	move.l	#screens+255,d0
	clr.b	d0
	move.l	d0,scr0
	move.l	d0,fixscr
	add.l	#32000,d0
	move.l	d0,scr1
	bsr	mkline
	move.l	scr0,d0
	bsr	setvid
	lea	figs,a0
	bsr	setpal
	lea	pals,a0
	add.w	palset,a0
	move.l	a0,newpal
	move.l	a0,curpal
	move.l	#song,songpos
	move.w	#1,songcnt
	move.l	#vbl,0x70.w
	move.w	#0x2300,sr

	| title cards while the tables and the first figure are built
	lea	card1,a5
	bsr	docard
	bsr	mktrig
	lea	bufs,a5
	move.w	#0,d0
	bsr	gen
	move.w	#150,d0
	bsr	waitv
	bsr	cls
	lea	card2,a5
	bsr	docard
	move.w	#4*80-4,d0
	bsr	waitv
	bsr	cls
	move.l	#bufs,curbuf
	move.l	#figs,curfig
	move.w	#4*80-1,d0
	bsr	waitv
	move.w	#1,running

	| background: status line, then generate the next figure
	moveq	#0,d7			| index of the figure on screen
bg:	move.w	d7,bgfig
	move.w	d7,d0
	bsr	figptr
	move.l	16(a4),a0		| msga
	bsr	stline
	move.w	bgfig,d0
	addq.w	#1,d0
	and.w	#7,d0
	move.w	d0,nextno
	lea	bufs,a5
	cmp.l	curbuf,a5
	bne.s	1f
	add.l	#bufsize,a5
1:	move.l	a5,nextbuf
	bsr	gen
	move.w	nextno,d0
	bsr	figptr
	move.l	a4,nextfig
	move.w	pairs,genpair		| when generation finished (for tests)
	move.w	#1,nextok
2:	tst.w	quitf
	bne	leave
	cmp.w	#DUR/2,pairs
	blt.s	2b
	move.w	bgfig,d0
	bsr	figptr
	move.l	20(a4),a0		| msgb
	bsr	stline
3:	tst.w	quitf
	bne	leave
	tst.w	nextok
	bne.s	3b
	move.w	nextno,d7
	bra	bg

figptr:	lea	figs,a4			| d0 = index -> a4 (record = 40 bytes)
	mulu	#40,d0
	add.w	d0,a4
	rts

waitv:	tst.w	quitf			| wait until vblcnt >= d0
	bne	leave
	cmp.w	vblcnt+2,d0
	bgt.s	waitv
	rts

leave:	move.w	#0x2700,sr
	lea	stack,sp
	move.l	oldvbl,0x70.w
	move.b	oldmfp,0xfffffa07.w
	move.b	oldmfp+1,0xfffffa09.w
	move.b	oldvid,0xffff8201.w
	move.b	oldvid+1,0xffff8203.w
	move.b	oldsync,0xffff820a.w
	move.b	oldres,0xffff8260.w
	movem.l	oldpal,d0-d7
	movem.l	d0-d7,0xffff8240.w
	bsr	ymoff
	bsr	waitkbd
	move.b	#8,0xfffffc02.w		| mouse on
	move.w	#0x2300,sr
	move.l	oldsp,-(sp)
	move.w	#0x20,-(sp)
	trap	#1
	addq.l	#6,sp
quit:	clr.w	-(sp)
	trap	#1

waitkbd:btst	#1,0xfffffc00.w
	beq.s	waitkbd
	rts

setvid:	lsr.l	#8,d0
	move.b	d0,0xffff8203.w
	lsr.w	#8,d0
	move.b	d0,0xffff8201.w
	rts

| ---------------------------------------------------------------- VBL
vbl:	movem.l	d0-d7/a0-a6,-(sp)
	not.w	phase
	bne.s	1f
	move.l	newpal,curpal		| the pair drawn last is on the screen from now on
	move.l	curpal,a0
	movem.l	(a0),d0-d7
	bra.s	2f
1:	move.l	curpal,a0
	movem.l	32(a0),d0-d7
2:	movem.l	d0-d7,0xffff8240.w
	addq.l	#1,vblcnt
	bsr	music
	addq.w	#1,meter+8
3:	btst	#0,0xfffffc00.w		| keyboard, polled
	beq.s	5f
	move.b	0xfffffc02.w,d0
	cmp.b	#0x39,d0
	bne.s	4f
	move.w	#1,quitf
4:	cmp.b	#0x14,d0
	bne.s	3b
	not.w	raster
	bra.s	3b
5:	tst.w	phase
	bne.s	9f
	tst.w	running
	beq.s	9f
	tst.w	busy
	beq.s	6f
	addq.w	#1,meter+6		| late: a dropped frame
	bra.s	9f
6:	move.w	#1,busy
	move.w	#0x2300,sr		| music VBL may interrupt the drawing
	bsr	draw
	move.w	#0x2700,sr
	clr.w	busy
9:	movem.l	(sp)+,d0-d7/a0-a6
	rte

| ---------------------------------------------------------------- draw 2 frames
draw:	move.l	scr1,d0			| d0 = hidden screen
	move.l	d0,a0
	lea	160*LINES(a0),a0
	moveq	#0,d0
	moveq	#0,d1
	moveq	#0,d2
	moveq	#0,d3
	moveq	#0,d4
	moveq	#0,d5
	moveq	#0,d6
	moveq	#0,d7
	move.l	d0,a1
	move.l	d0,a2
	move.l	d0,a3
	move.l	d0,a4
	move.l	d0,a5
	move.l	d0,a6
	.rept	525			| 525*56 + 40 = 29440 = 184 lines
	movem.l	d0-d7/a1-a6,-(a0)
	.endr
	movem.l	d0-d7/a1-a2,-(a0)
	| amplitude: figures collapse to a line, the code is swapped, they grow again
	move.w	pairs,d0
	cmp.w	#16,d0
	bge.s	1f
	lea	ease_in,a0
	bra.s	3f
1:	sub.w	#DUR-16,d0
	bmi	5f			| full size: static table
	cmp.w	#16,d0
	blt.s	2f
	bsr	swapfig
	moveq	#0,d0
	lea	ease_in,a0
	bra.s	3f
2:	tst.w	nextok
	bne.s	21f
	subq.w	#1,pairs		| next figure not ready: hold
	addq.w	#1,meter+10
	bra	5f
21:	lea	ease_out,a0
3:	add.w	d0,d0
	add.w	d0,d0
	move.l	0(a0,d0.w),d1		| 16.16 amplitude
	move.l	d1,d0
	lsr.l	#2,d0
	mulu	#92,d0			| 92*amp/4 (fits 16 bit input)
	lsl.l	#2,d0
	neg.l	d0
	add.l	#(92<<16)+0x8000,d0
	move.l	lutp1,a0
	lea	dynlut,a1
	moveq	#LINES/4-1,d3
4:	.rept	4
	move.l	d0,d2
	add.l	d1,d0
	swap	d2
	lsl.w	#3,d2
	move.l	0(a0,d2.w),(a1)+
	move.l	4(a0,d2.w),(a1)+
	.endr
	dbra	d3,4b
	lea	dynlut+92*8,a2
	bra.s	6f
5:	move.l	lutp1,a2
	lea	92*8(a2),a2
6:	move.l	a2,lutc
	addq.w	#1,pairs

	move.w	wavepos,d0		| advance the travelling wave
	move.l	curfig,a4
	add.w	28(a4),d0
	bpl.s	7f
	add.w	30(a4),d0
7:	cmp.w	30(a4),d0
	blt.s	8f
	sub.w	30(a4),d0
8:	move.w	d0,wavepos

	move.w	frameno,d0		| frame A: planes 0/1
	and.w	#3,d0
	move.l	lutc,a2
	moveq	#0,d1
	bsr	oneframe
	move.w	frameno,d0		| frame B: planes 2/3
	and.w	#3,d0
	addq.w	#1,d0
	move.l	lutc,a2
	addq.l	#4,a2
	move.w	28(a4),d1		| wave moves half a step for frame B
	asr.w	#2,d1
	add.w	d1,d1
	bsr	oneframe
	lea	pals,a0			| the palettes that go with this pair
	add.w	palset,a0
	btst	#2,frameno+1
	beq.s	9f
	lea	64(a0),a0
9:	move.l	a0,newpal
	addq.w	#2,frameno
	and.w	#7,frameno

	move.l	scr1,d0			| show it from the next VBL on
	move.l	scr0,scr1
	move.l	d0,scr0
	bsr	setvid
	move.l	lutp1,d0
	move.l	lutp0,lutp1
	move.l	d0,lutp0
	addq.w	#2,meter+4
drawend:tst.w	raster
	beq.s	1f
	move.w	#0x0300,0xffff8240.w
1:	rts

| d0 = frame 0..3, d1 = extra wave offset, a2 = centre of line table
oneframe:
	move.l	curbuf,a5
	move.l	curfig,a4
	move.w	d0,d2			| rings of a flowing figure move on by flow/4
	mulu	24(a4),d2		| slots per frame: keep the wave fixed to the
	lsr.w	#2,d2			| surface position, not to the ring number
	add.w	d2,d2
	add.w	d2,d1
	move.w	d0,d2
	add.w	d2,d2
	add.w	d2,d2
	move.l	0(a5,d2.w),a6		| generated code
	mulu	#S*2,d0
	lea	16(a5),a0
	add.w	d0,a0			| y of all rings, this frame
	move.l	curfig,a4
	move.l	12(a4),a1
	add.w	wavepos,d1
	bpl.s	1f
	add.w	30(a4),d1
1:	cmp.w	30(a4),d1
	blt.s	2f
	sub.w	30(a4),d1
2:	add.w	d1,a1
	lea	ytab,a3
	tst.w	28(a4)
	bne	3f
	.rept	S			| figures that flow by themselves: no wave
	move.w	(a0)+,d0
	move.l	0(a2,d0.w),(a3)+
	.endr
	bra.w	run
3:	.rept	S
	move.w	(a0)+,d0
	add.w	(a1)+,d0
	move.l	0(a2,d0.w),(a3)+
	.endr
run:	move.l	a4,-(sp)
	jsr	(a6)
move.l	(sp)+,a4
	rts

swapfig:move.l	nextbuf,curbuf
	move.l	nextfig,a0
	move.l	a0,curfig
	clr.w	pairs
	clr.w	wavepos
	clr.w	frameno
	clr.w	nextok
	addq.w	#1,swaps
		| fall through
setpal:	lea	32(a0),a0		| 4 colours -> 4 palettes of 16
	eor.w	#128,palset
	lea	pals,a1
	add.w	palset,a1
	bsr.s	1f
	move.l	(a0),d0			| the same with colours 1 and 2 exchanged
	move.l	4(a0),d1
	lea	palx,a0
	swap	d1
	move.w	d1,2(a0)
	swap	d1
	move.w	d1,6(a0)
	move.w	d0,4(a0)
	swap	d0
	move.w	d0,(a0)
1:	moveq	#0,d3			| shift: planes 0/1, then planes 2/3
2:	moveq	#0,d0
3:	move.w	d0,d1
	lsr.w	d3,d1
	and.w	#3,d1
	add.w	d1,d1
	move.w	0(a0,d1.w),(a1)+
	addq.w	#1,d0
	cmp.w	#16,d0
	bne.s	3b
	addq.w	#2,d3
	cmp.w	#4,d3
	bne.s	2b
	rts

| ---------------------------------------------------------------- generator
| d0 = figure, a5 = buffer: 4 code pointers, 4*S y words, code
gen:	movem.l	d0-d7/a0-a6,-(sp)
	bsr	figptr
	move.w	24(a4),gflow
	move.w	26(a4),gstep
	move.l	0(a4),grad
	move.l	4(a4),gph
	move.l	8(a4),gy
	lea	16(a5),a6		| y output
	lea	16+4*S*2(a5),a4		| code output
	clr.w	gk
gframe:	move.w	gk,d0
	move.w	d0,d1
	add.w	d1,d1
	add.w	d1,d1
	move.l	a4,0(a5,d1.w)
	mulu	gflow,d0
	move.w	d0,gidx
	clr.w	gring
	move.l	#ytab,gytab
gring1:	move.w	gring,d0
	ext.l	d0
	divu	#7,d0
	swap	d0
	move.w	d0,d5			| address register for this ring
	bne.s	1f
	move.l	#0x4cf97f00,(a4)+	| movem.l abs.l,a0-a6
	move.l	gytab,(a4)+
	add.l	#28,gytab
1:	add.w	#0x00a8,d5		| ori.l #imm,d16(An)
	move.w	gidx,d1
	move.l	gy,a0
	move.b	0(a0,d1.w),d0
	ext.w	d0
	lsl.w	#3,d0
	move.w	d0,(a6)+
	move.l	gph,a0
	moveq	#0,d6
	move.b	0(a0,d1.w),d6
	move.l	grad,a0
	moveq	#0,d0
	move.b	0(a0,d1.w),d0		| radius
	move.l	a5,-(sp)
	move.w	gstep,d7
	move.w	gk,d2			| rotate by step/4 per frame
	mulu	d7,d2
	lsr.w	#2,d2
	add.w	d2,d6			| 0 .. 3 steps
	lea	linebuf,a3		| a3: words of the even dots, a5: of the odd ones
	lea	2(a3),a5
20:	cmp.w	d7,d6			| each step of twist renumbers the dots by one
	blt.s	21f
	sub.w	d7,d6
	exg	a3,a5
	bra.s	20b
21:
	mulu	#257,d0
	lea	trig,a0
	add.l	d0,a0
	lea	256(a0),a1
	add.w	d6,a0			| r*cos(o+i*step)
	sub.w	d6,a1			| r*sin(o+i*step)
	lea	xtab,a2
	move.w	#128,d6
	divu	d7,d6
	subq.w	#1,d6			| pairs of dots per quadrant - 1
	move.w	d5,-(sp)
2:
	moveq	#0,d0
	move.b	(a0),d0
	add.w	d7,a0
	lsl.w	#3,d0
	movem.w	0(a2,d0.w),d1-d4
	or.w	d2,0(a3,d1.w)		| centre + r cos, front
	or.w	d4,0(a3,d3.w)		| centre - r cos, back
	moveq	#0,d0
	move.b	(a1),d0
	sub.w	d7,a1
	lsl.w	#3,d0
	movem.w	0(a2,d0.w),d1-d4
	or.w	d4,0(a3,d3.w)		| centre - r sin, front
	or.w	d2,0(a3,d1.w)		| centre + r sin, back
	moveq	#0,d0
	move.b	(a0),d0
	add.w	d7,a0
	lsl.w	#3,d0
	movem.w	0(a2,d0.w),d1-d4
	or.w	d2,0(a5,d1.w)		| centre + r cos, front
	or.w	d4,0(a5,d3.w)		| centre - r cos, back
	moveq	#0,d0
	move.b	(a1),d0
	sub.w	d7,a1
	lsl.w	#3,d0
	movem.w	0(a2,d0.w),d1-d4
	or.w	d4,0(a5,d3.w)		| centre - r sin, front
	or.w	d2,0(a5,d1.w)		| centre + r sin, back
	dbra	d6,2b
	move.w	(sp)+,d5
	move.l	(sp)+,a5
	lea	linebuf,a3
	moveq	#0,d6
	moveq	#0,d1
	moveq	#19,d2
3:	move.l	(a3)+,d0
	beq.s	4f
	move.w	d5,(a4)+
	move.l	d0,(a4)+
	move.w	d6,(a4)+
	move.l	d1,-4(a3)
4:	addq.w	#8,d6
	dbra	d2,3b
	move.w	gidx,d0
	addq.w	#4,d0
	cmp.w	#N,d0
	blt.s	5f
	sub.w	#N,d0
5:	move.w	d0,gidx
	addq.w	#1,gring
	cmp.w	#S,gring
	bne	gring1
	move.w	#0x4e75,(a4)+		| rts
	tst.w	quitf
	bne.s	6f
	addq.w	#1,gk
	cmp.w	#4,gk
	bne	gframe
6:	movem.l	(sp)+,d0-d7/a0-a6
	rts

| ---------------------------------------------------------------- tables
mktrig:	lea	trig,a0			| trig[r][t] = round(r*cos(t*2pi/1024))
	moveq	#0,d0			| r = 0..155
1:	lea	qcos,a1
	move.w	#256,d1
	moveq	#0,d3
2:	move.w	(a1)+,d2
	mulu	d0,d2
	add.l	#0x8000,d2
	swap	d2
	move.b	d2,(a0)+
	dbra	d1,2b
	addq.w	#1,d0
	cmp.w	#156,d0
	bne.s	1b
	lea	xtab,a0			| v -> offset/bit of 160+v and 160-v
	moveq	#0,d0
3:	move.w	#160,d1
	add.w	d0,d1
	bsr.s	4f
	move.w	#160,d1
	sub.w	d0,d1
	bsr.s	4f
	addq.w	#1,d0
	cmp.w	#156,d0
	bne.s	3b
	rts
4:	move.w	d1,d2
	lsr.w	#4,d2
	add.w	d2,d2
	add.w	d2,d2
	move.w	d2,(a0)+
	and.w	#15,d1
	move.w	#0x8000,d2
	lsr.w	d1,d2
	move.w	d2,(a0)+
	rts

mkline:	lea	lut0,a0			| line -> address in plane 0 / plane 2
	move.l	a0,lutp0
	move.l	scr0,d0
	bsr.s	1f
	lea	lut1,a0
	move.l	a0,lutp1
	move.l	scr1,d0
1:	move.w	#LINES-1,d1
2:	move.l	d0,(a0)+
	addq.l	#4,d0
	move.l	d0,(a0)+
	add.l	#156,d0
	dbra	d1,2b
	rts

| ---------------------------------------------------------------- text
| a0 = 40 characters: status line in rows 184..199, both screens, all planes
stline:	moveq	#0,d6
1:	moveq	#0,d0
	move.b	(a0)+,d0
	move.w	d0,-(sp)
	move.l	fixscr,a2		| fixed pointers: scr0/scr1 swap under interrupt
	bsr.s	2f
	move.w	(sp)+,d0
	move.l	fixscr,a2
	lea	32000(a2),a2
	bsr.s	2f
	addq.w	#1,d6
	cmp.w	#40,d6
	bne.s	1b
	rts
2:	lea	160*184(a2),a2
	move.w	d6,d1
	bsr.s	colofs
	sub.w	#32,d0
	lsl.w	#4,d0
	lea	font,a1
	add.w	d0,a1
	moveq	#15,d2
3:	move.b	(a1)+,d1
	bsr.s	spread
	movep.l	d1,0(a2)
	lea	160(a2),a2
	dbra	d2,3b
	rts
spread:	move.b	d1,-(sp)		| byte -> 4 copies
	move.w	(sp),d1
	move.b	(sp)+,d1
	move.w	d1,-(sp)
	move.w	(sp),d1
	swap	d1
	move.w	(sp)+,d1
	rts
colofs:	move.w	d1,d2			| a2 += byte column d1
	and.w	#1,d2
	add.w	d2,a2
	and.w	#0xfffe,d1
	add.w	d1,d1
	add.w	d1,d1
	add.w	d1,a2
	rts

| card: list of  y.b, style.b, text 0-terminated ... y=255 ends. Centred.
| style 0 = 8 pixels wide, 1 = 16 pixels wide; drawn on the visible screen
docard:	moveq	#0,d5
	move.b	(a5)+,d5
	cmp.b	#255,d5
	beq	9f
	move.b	(a5)+,d4		| style
	move.l	a5,a0
	moveq	#-1,d3
1:	addq.w	#1,d3
	tst.b	(a0)+
	bne.s	1b
	move.l	a0,-(sp)
	ext.w	d4
	lsl.w	d4,d3
	moveq	#40,d6
	sub.w	d3,d6
	lsr.w	#1,d6			| start column
	tst.w	d4
	beq.s	2f
	and.w	#0xfffe,d6
2:	moveq	#0,d0
	move.b	(a5)+,d0
	beq	8f
	move.l	scr0,a2
	move.w	d5,d1
	mulu	#160,d1
	add.l	d1,a2
	move.w	d6,d1
	bsr	colofs
	sub.w	#32,d0
	lsl.w	#4,d0
	lea	font,a1
	add.w	d0,a1
	moveq	#15,d2
3:	move.b	(a1)+,d1
	tst.w	d4
	bne.s	4f
	bsr	spread
	movep.l	d1,0(a2)
	bra.s	6f
4:	moveq	#7,d3			| double every pixel
	moveq	#0,d0
5:	add.b	d1,d1
	scs	d7
	and.w	#3,d7
	lsl.w	#2,d0
	or.w	d7,d0
	dbra	d3,5b
	move.w	d0,(a2)
	move.w	d0,2(a2)
	move.w	d0,4(a2)
	move.w	d0,6(a2)
6:	lea	160(a2),a2
	dbra	d2,3b
	addq.w	#1,d6
	add.w	d4,d6
	move.w	d6,-(sp)		| typewriter: one character per 2 VBLs
	move.w	vblcnt+2,d0
	addq.w	#2,d0
	bsr	waitv
	move.w	(sp)+,d6
	bra	2b
8:	move.l	(sp)+,a5
	bra	docard
9:	rts

cls:	move.l	scr0,a0
	move.w	#8000-1,d0
1:	clr.l	(a0)+
	dbra	d0,1b
	rts

| ---------------------------------------------------------------- music (YM2149, VBL only)
music:	subq.w	#1,songcnt
	bne	3f
	move.w	#5,songcnt
	move.l	songpos,a0
	cmp.l	#songend,a0
	bne.s	1f
	lea	song+SONGLOOP,a0
1:	move.b	(a0)+,d0
	beq.s	11f
	move.b	d0,bnote
	clr.w	bage
11:	move.b	(a0)+,d0
	beq.s	12f
	move.b	d0,achord
	clr.w	aage
12:	move.b	(a0)+,d0
	beq.s	13f
	move.b	d0,lnote
	clr.w	lage
13:	move.b	(a0)+,d0
	beq.s	14f
	move.b	d0,dtype
	clr.w	dage
14:	move.l	a0,songpos
3:	lea	0xffff8800.w,a1
	lea	periods,a2
	moveq	#0,d7
	move.b	#0x38,d7		| mixer: tones on, noise off
	| channel A: bass, first frame one octave up for attack
	moveq	#0,d0
	move.b	bnote,d0
	move.w	bage,d1
	bne.s	4f
	add.w	#12,d0
4:	add.w	d0,d0
	move.w	0(a2,d0.w),d0
	moveq	#0,d3
	bsr	ymper
	lea	bvol,a3
	move.w	bage,d1
	cmp.w	#39,d1
	bge.s	41f
	addq.w	#1,bage
41:	move.b	0(a3,d1.w),d0
	tst.b	bnote
	bne.s	42f
	moveq	#0,d0
42:	move.b	#8,(a1)
	move.b	d0,2(a1)
	| channel B: chord arpeggio, one note per VBL
	moveq	#0,d0
	move.b	achord,d0
	beq.s	5f
	subq.w	#1,d0
	lsl.w	#2,d0
	lea	chords,a3
	add.w	d0,a3
	move.w	arpn,d0
	addq.w	#1,d0
	cmp.w	#3,d0
	bne.s	43f
	moveq	#0,d0
43:	move.w	d0,arpn
	moveq	#0,d1
	move.b	0(a3,d0.w),d1
	add.w	d1,d1
	move.w	0(a2,d1.w),d0
	moveq	#2,d3
	bsr	ymper
	lea	avol,a3
	move.w	aage,d1
	cmp.w	#23,d1
	bge.s	44f
	addq.w	#1,aage
44:	move.b	#9,(a1)
	move.b	0(a3,d1.w),2(a1)
	| channel C: lead with vibrato, drums take it over for a few VBLs
5:	moveq	#0,d0
	move.b	lnote,d0
	moveq	#0,d6			| volume
	tst.b	d0
	beq.s	6f
	cmp.b	#255,d0
	beq.s	6f
	add.w	d0,d0
	move.w	0(a2,d0.w),d0
	move.w	lage,d1
	lea	lvol,a3
	cmp.w	#47,d1
	bge.s	51f
	addq.w	#1,lage
51:	move.b	0(a3,d1.w),d6
	cmp.w	#12,d1
	blt.s	52f
	move.w	vblcnt+2,d2
	and.w	#7,d2
	lea	vib,a3
	move.b	0(a3,d2.w),d2
	ext.w	d2
	add.w	d2,d0
52:	bra.s	61f
6:	move.w	#100,d0
61:	moveq	#0,d1
	move.b	dtype,d1
	beq.s	8f
	move.w	dage,d2
	cmp.w	#8,d2
	bge.s	8f
	addq.w	#1,dage
	subq.w	#1,d1
	lsl.w	#5,d1			| 8 frames x (period.w, volume.b, noise.b)
	lea	drums,a3
	add.w	d1,a3
	add.w	d2,d2
	add.w	d2,d2
	add.w	d2,a3
	tst.b	2(a3)
	beq.s	8f
	tst.w	(a3)
	beq.s	62f
	move.w	(a3),d0
	bra.s	63f
62:	bset	#2,d7			| no tone
63:	move.b	2(a3),d6
	move.b	3(a3),d1
	beq.s	8f
	bclr	#5,d7			| noise on C
	move.b	#6,(a1)
	move.b	d1,2(a1)
8:	moveq	#4,d3
	bsr.s	ymper
	move.b	#10,(a1)
	move.b	d6,2(a1)
	move.b	#7,(a1)
	or.b	#0xc0,d7		| keep port A/B as outputs
	move.b	d7,2(a1)
	rts
ymper:	move.b	d3,(a1)			| d0 = period, d3 = register
	move.b	d0,2(a1)
	addq.b	#1,d3
	move.b	d3,(a1)
	lsr.w	#8,d0
	move.b	d0,2(a1)
	rts
ymoff:	lea	0xffff8800.w,a1
	moveq	#8,d0
1:	move.b	d0,(a1)
	clr.b	2(a1)
	addq.w	#1,d0
	cmp.w	#11,d0
	bne.s	1b
	rts

bvol:	.dc.b	14,14,14,13,13,13,12,12,12,11,11,11,10,10,10,9,9,9,8,8,8,8,7,7,7,7,6,6,6,6,6,5,5,5,5,5,4,4,4,4
avol:	.dc.b	11,11,10,10,9,9,8,8,7,7,7,6,6,6,6,5,5,5,5,5,5,4,4,4
lvol:	.dc.b	12,13,13,13,12,12,12,12,11,11,11,11,11,11,10,10,10,10,10,10,9,9,9,9,9,9,8,8,8,8,8,8,7,7,7,7,7,7,6,6,6,6,6,6,5,5,5,5
vib:	.dc.b	0,1,1,1,0,-1,-1,-1
	.even
drums:	.dc.w	0x180,0x0f0c, 0x280,0x0f00, 0x3c0,0x0e00, 0x540,0x0d00, 0x700,0x0b00, 0x900,0x0900, 0,0, 0,0
	.dc.w	0x0e0,0x0f09, 0x130,0x0e0a, 0,0x0d0b, 0,0x0c0b, 0,0x0a0c, 0,0x080c, 0,0x060d, 0,0
	.dc.w	0,0x0b03, 0,0x0802, 0,0x0502, 0,0, 0,0, 0,0, 0,0, 0,0

| for tools/capture.mjs check: pictures drawn, pictures late, music calls, figures held back
	.even
meter:	.ascii	"DBG!"
	.dc.w	0,0,0,0
card1:	.dc.b	40,0
	.ascii	"AN COOL    7280 DOTS"
	.dc.b	0,64,0
	.ascii	"HEMOROIDS  7560 AND 8064 DOTS"
	.dc.b	0,96,0
	.ascii	"\"YOUR TURN...\""
	.dc.b	0,255
card2:	.dc.b	72,1
	.ascii	"MY TURN"
	.dc.b	0,104,0
	.ascii	"SAME ST   8 MHZ   512 KB   NO BLITTER"
	.dc.b	0,136,0
	.ascii	"LATENT ATARI ST 01"
	.dc.b	0,255
	.even
	.include "gen_data.inc"

	.bss
	.even
oldsp:	.ds.l	1
oldvbl:	.ds.l	1
oldpal:	.ds.l	8
oldmfp:	.ds.w	1
oldvid:	.ds.w	1
oldsync:.ds.w	1
oldres:	.ds.w	1
	.balign	4
	.ds.l	512
stack:	.ds.l	1
bssbeg:
fixscr:	.ds.l	1
scr0:	.ds.l	1
scr1:	.ds.l	1
lutp0:	.ds.l	1
lutp1:	.ds.l	1
lutc:	.ds.l	1
vblcnt:	.ds.l	1
curbuf:	.ds.l	1
curfig:	.ds.l	1
nextbuf:.ds.l	1
nextfig:.ds.l	1
grad:	.ds.l	1
gph:	.ds.l	1
gy:	.ds.l	1
gytab:	.ds.l	1
songpos:.ds.l	1
songcnt:.ds.w	1
swaps:	.ds.w	1
genpair:.ds.w	1
phase:	.ds.w	1
quitf:	.ds.w	1
raster:	.ds.w	1
running:.ds.w	1
busy:	.ds.w	1
pairs:	.ds.w	1
frameno:.ds.w	1
wavepos:.ds.w	1
nextok:	.ds.w	1
nextno:	.ds.w	1
bgfig:	.ds.w	1
gflow:	.ds.w	1
gstep:	.ds.w	1
gk:	.ds.w	1
gidx:	.ds.w	1
gring:	.ds.w	1
bage:	.ds.w	1
aage:	.ds.w	1
lage:	.ds.w	1
dage:	.ds.w	1
arpn:	.ds.w	1
bnote:	.ds.b	1
achord:	.ds.b	1
lnote:	.ds.b	1
dtype:	.ds.b	1
	.balign	4
pals:	.ds.w	128
palx:	.ds.w	4
newpal:	.ds.l	1
curpal:	.ds.l	1
palset:	.ds.w	2
linebuf:.ds.l	20
ytab:	.ds.l	S
lut0:	.ds.l	LINES*2
lut1:	.ds.l	LINES*2
dynlut:	.ds.l	LINES*2
xtab:	.ds.w	156*4
trig:	.ds.b	156*257
	.balign	4
	.equ	bufsize,CODESZ+16+4*S*2
bufs:	.ds.b	2*(CODESZ+16+4*S*2)
	.balign	4
screens:.ds.b	64000+256
	.balign	4
bssend:
