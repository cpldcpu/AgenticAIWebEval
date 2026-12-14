; Latent Amiga 500 toolchain smoke test (not a production).
; Copper rainbow, blitter box, Paula 440 Hz square tone toggling every 25 frames.
; Left mouse button exits and restores the system.
; Build: node ../../tools/build.mjs 00_smoke

custom	= $dff000
DMACONR	= $002
VPOSR	= $004
INTENAR	= $01c
COP1LC	= $080
COPJMP1	= $088
DIWSTRT	= $08e
DIWSTOP	= $090
DDFSTRT	= $092
DDFSTOP	= $094
DMACON	= $096
INTENA	= $09a
INTREQ	= $09c
AUD0LC	= $0a0
AUD0LEN	= $0a4
AUD0PER	= $0a6
AUD0VOL	= $0a8
BPLCON0	= $100
BPLCON1	= $102
BPLCON2	= $104
BPL1MOD	= $108
BPL2MOD	= $10a
BLTCON0	= $040
BLTCON1	= $042
BLTAFWM	= $044
BLTALWM	= $046
BLTDPT	= $054
BLTSIZE	= $058
BLTDMOD	= $066

	section	code,code

start:
	move.l	4.w,a6
	lea	gfxname(pc),a1
	moveq	#0,d0
	jsr	-552(a6)		; OpenLibrary
	move.l	d0,gfxbase
	beq	.nolib
	move.l	d0,a6
	move.l	34(a6),oldview		; gb_ActiView
	sub.l	a1,a1
	jsr	-222(a6)		; LoadView(NULL)
	jsr	-270(a6)		; WaitTOF
	jsr	-270(a6)
	move.l	4.w,a6
	jsr	-132(a6)		; Forbid

	lea	custom,a5
	move.w	DMACONR(a5),olddma
	move.w	INTENAR(a5),oldint
	move.w	#$7fff,INTENA(a5)
	move.w	#$7fff,INTREQ(a5)
	bsr	waitvb
	move.w	#$7fff,DMACON(a5)

	bsr	makerainbow

	; display: 1 bitplane lores 320x256 PAL
	move.w	#$1200,BPLCON0(a5)
	move.w	#0,BPLCON1(a5)
	move.w	#0,BPLCON2(a5)
	move.w	#0,BPL1MOD(a5)
	move.w	#0,BPL2MOD(a5)
	move.w	#$2c81,DIWSTRT(a5)
	move.w	#$2cc1,DIWSTOP(a5)
	move.w	#$0038,DDFSTRT(a5)
	move.w	#$00d0,DDFSTOP(a5)

	move.l	#screen,d0
	move.w	d0,cbpll
	swap	d0
	move.w	d0,cbplh

	moveq	#0,d7			; frame counter
	bsr	buildcopper
	move.l	#copper,COP1LC(a5)
	move.w	d0,COPJMP1(a5)

	; audio channel 0: 32-byte square wave, period 252 -> ~440 Hz on PAL
	move.l	#square,AUD0LC(a5)
	move.w	#16,AUD0LEN(a5)
	move.w	#252,AUD0PER(a5)
	move.w	#48,AUD0VOL(a5)

	move.w	#$83c1,DMACON(a5)	; SET|DMAEN|BPLEN|COPEN|BLTEN|AUD0EN

.frame:
	bsr	waitvb
	bsr	buildcopper

	; blitter: clear screen
	bsr	waitblit
	move.w	#$0100,BLTCON0(a5)	; D only, minterm 0
	move.w	#0,BLTCON1(a5)
	move.l	#screen,BLTDPT(a5)
	move.w	#0,BLTDMOD(a5)
	move.w	#(256<<6)|20,BLTSIZE(a5)

	; blitter: solid 64x128 box, x bounces 0..15 words
	move.w	d7,d0
	and.w	#63,d0
	cmp.w	#32,d0
	blo.s	.up
	eor.w	#63,d0
.up:	lsr.w	#1,d0
	add.w	d0,d0
	lea	screen+64*40,a0
	add.w	d0,a0
	bsr	waitblit
	move.w	#$01ff,BLTCON0(a5)	; D only, minterm $ff
	move.l	#-1,BLTAFWM(a5)
	move.l	a0,BLTDPT(a5)
	move.w	#40-8,BLTDMOD(a5)
	move.w	#(128<<6)|4,BLTSIZE(a5)

	; tone on/off every 25 frames
	moveq	#0,d0
	move.w	d7,d0
	divu	#25,d0
	moveq	#48,d1
	btst	#0,d0
	beq.s	.on
	moveq	#0,d1
.on:	move.w	d1,AUD0VOL(a5)

	addq.w	#1,d7
	btst	#6,$bfe001		; left mouse button
	bne	.frame

	; restore system
	bsr	waitblit
	move.w	#0,AUD0VOL(a5)
	move.w	#$7fff,DMACON(a5)
	move.w	#$7fff,INTENA(a5)
	move.l	gfxbase,a6
	move.l	38(a6),COP1LC(a5)	; gb_copinit
	move.w	d0,COPJMP1(a5)
	move.w	olddma,d0
	or.w	#$8000,d0
	move.w	d0,DMACON(a5)
	move.w	oldint,d0
	or.w	#$c000,d0
	move.w	d0,INTENA(a5)
	move.l	oldview,a1
	jsr	-222(a6)		; LoadView(old)
	jsr	-270(a6)
	jsr	-270(a6)
	move.l	4.w,a6
	jsr	-138(a6)		; Permit
	move.l	gfxbase,a1
	jsr	-414(a6)		; CloseLibrary
.nolib:
	moveq	#0,d0
	rts

; wait for raster line 303 (start of vertical blank)
waitvb:
	move.l	VPOSR(a5),d0
	and.l	#$1ff00,d0
	cmp.l	#303<<8,d0
	bne.s	waitvb
.out:	move.l	VPOSR(a5),d0
	and.l	#$1ff00,d0
	cmp.l	#303<<8,d0
	beq.s	.out
	rts

waitblit:
	tst.w	DMACONR(a5)		; A1000 Agnus quirk
.w:	btst	#6,DMACONR(a5)
	bne.s	.w
	rts

; one WAIT + MOVE COLOR00 per line, colour scrolls with the frame counter
buildcopper:
	lea	lines,a0
	lea	rainbow,a1
	move.w	#$2c,d5
.l:	cmp.w	#$100,d5
	bne.s	.n
	move.l	#$ffdffffe,(a0)+	; wait past line 255
.n:	move.w	d5,d0
	lsl.w	#8,d0
	or.w	#$07,d0
	move.w	d0,(a0)+
	move.w	#$fffe,(a0)+
	move.w	#$0180,(a0)+
	move.w	d7,d0
	add.w	d5,d0
	and.w	#63,d0
	add.w	d0,d0
	move.w	(a1,d0.w),(a0)+
	addq.w	#1,d5
	cmp.w	#$12c,d5
	bne.s	.l
	move.l	#$fffffffe,(a0)+
	rts

; 64 colours from three phase-shifted triangle waves
makerainbow:
	lea	rainbow,a1
	moveq	#0,d2
.r:	move.w	d2,d0
	bsr.s	tri
	lsl.w	#8,d0
	move.w	d0,d4
	move.w	d2,d0
	add.w	#21,d0
	bsr.s	tri
	lsl.w	#4,d0
	or.w	d0,d4
	move.w	d2,d0
	add.w	#42,d0
	bsr.s	tri
	or.w	d0,d4
	move.w	d4,(a1)+
	addq.w	#1,d2
	cmp.w	#64,d2
	bne.s	.r
	rts
tri:	and.w	#63,d0
	cmp.w	#32,d0
	blo.s	.a
	eor.w	#63,d0
.a:	lsr.w	#1,d0
	rts

gfxname:	dc.b	"graphics.library",0
	even

	section	vars,bss
gfxbase:	ds.l	1
oldview:	ds.l	1
olddma:		ds.w	1
oldint:		ds.w	1
rainbow:	ds.w	64

	section	chipdata,data_c
copper:
	dc.w	$00e0
cbplh:	dc.w	0
	dc.w	$00e2
cbpll:	dc.w	0
	dc.w	$0182,$0fff
lines:	ds.b	256*8+8
square:	dcb.b	16,100
	dcb.b	16,-100

	section	chipbss,bss_c
screen:	ds.b	40*256
