TEXT	= 2
OBJECT	= 4
LAND	= 8
BLUR	= 1
TILES	= $80
SCENE	= 12
; bars, what, colour of the light and of the shadows, hills round the ring, their height, distance, text
script:	dc.b	2,TEXT+BLUR,255,190,110,140,50,90,0,0,0,dawn-words
	dc.b	2,TEXT+BLUR,90,190,255,30,50,150,0,0,0,azure-words
	dc.b	2,TEXT+BLUR,255,130,200,130,30,140,0,0,0,latent-words
	dc.b	6,OBJECT,255,235,150,110,50,165,2,0,$1b,0
	dc.b	6,OBJECT,255,235,150,110,50,165,2,34,$1a,0
	dc.b	8,LAND,255,205,120,135,42,95,0,0,0,0
	dc.b	6,OBJECT+TILES,255,215,50,140,80,0,5,38,$1a,0
	dc.b	6,OBJECT+TILES+BLUR,255,225,190,120,50,160,4,26,$1c,0
	dc.b	0,OBJECT+TILES+BLUR+TEXT,225,210,255,90,50,210,3,38,$1e,dawn-words
words:
dawn:	dc.b	$00,$00,$00,$00,$fe,$fe,$82,$82,$82,$fe,$7c,$00,$fc,$fe,$12,$12,$12,$fe,$fc,$00,$7e,$fe,$80,$e0,$e0,$80,$fe,$7e,$00,$fe,$fe,$02,$02,$02,$fe,$fc,$00,$00,$00,$00
azure:	dc.b	$00,$00,$00,$00,$00,$00,$7e,$7f,$09,$7f,$7e,$00,$71,$79,$49,$4f,$47,$00,$3f,$7f,$40,$40,$7f,$3f,$00,$7f,$7f,$09,$7f,$76,$00,$7f,$7f,$49,$49,$41,$00,$00,$00,$00
latent:	dc.b	$00,$00,$00,$fe,$fe,$80,$80,$00,$fc,$fe,$12,$fe,$fc,$00,$02,$fe,$fe,$02,$00,$fe,$fe,$92,$82,$00,$fe,$fe,$02,$fe,$fc,$00,$02,$fe,$fe,$02,$00,$00,$00,$00,$00,$00
	even
; ---- the text: 40 columns of 8 points, 8 x 8 pixels each, 8 x 4 behind an object. A long in the buffer is one column of pixels out
; of four letters' cells
text:	lea	words(pc),a1
	moveq	#0,d0
	move.b	9(a0),d0
	add.w	d0,a1
	moveq	#4,d2			; it trembles by a line, and the blur makes that soft
	and.w	time(pc),d2
	lea	rows+34*4(a4),a3
	moveq	#8-1,d1
	btst	#2,d7
	beq.s	.large
	moveq	#4-1,d1
	lea	14*4(a3),a3
.large:	move.w	d1,a5
	move.l	(a3,d2.w),a3
	moveq	#W/32-1,d7
.four:	move.l	(a1)+,d0
	move.l	a3,a2
	moveq	#8-1,d5
	move.l	#$bfbfbfbf,d3		; brighter from line to line
.bit:	move.l	#$01010101,d2
	and.l	d0,d2
	move.l	d2,d1			; 1 -> $ff
	lsl.l	#8,d2
	sub.l	d1,d2
	move.w	a5,d4
.line:	add.l	#$01010101,d3
	move.l	d2,d1
	and.l	d3,d1
	not.l	d2
	rept	8
	move.l	(a2),d6
	and.l	d2,d6
	or.l	d1,d6
	move.l	d6,(a2)+
	endr
	not.l	d2
	lea	W-32(a2),a2
	dbra	d4,.line
	lsr.l	#1,d0
	dbra	d5,.bit
	lea	32(a3),a3
	dbra	d7,.four
	ifd	DEBUG
	lea	$dff000,a5
	endc
	rts
; ---- every pixel 1/2 of itself and 3/8 of the one below: rounded down, so it always ends in black. Four at a time, and only where the last picture was not black
blur:	lea	((chunky+W*H).l,a4),a0	; nothing comes in from below
	moveq	#W/4-1,d7
.below:	clr.l	(a0)+
	dbra	d7,.below
	lea	(chunky.l,a4),a0
	lea	filled(a4),a1
	tst.b	which(a4)
	beq.s	.first
	lea	W/32*H(a1),a1
.first:	move.w	#W*H/32-1,d7
	move.l	#$7f7f7f7f,d5
	move.l	#$3f3f3f3f,d6
	move.l	#$1f1f1f1f,d3
.piece:	move.b	(a1)+,d0
	or.b	W/32-1(a1),d0
	bne.s	.some
	lea	32(a0),a0
	bra	.black
.some:	rept	8
	move.l	(a0),d0
	move.l	W(a0),d1
	lsr.l	#1,d0
	lsr.l	#2,d1
	move.l	d1,d2
	and.l	d5,d0
	and.l	d6,d1
	lsr.l	#1,d2
	add.l	d0,d1
	and.l	d3,d2
	add.l	d2,d1
	move.l	d1,(a0)+
	endr
.black:	dbra	d7,.piece
	rts
; ---- the land, column by column from the bottom up
voxel:	lea	(chunky.l,a4),a0	; the sky, brightest at the horizon
	move.w	#84*$101,d0
	moveq	#56,d7
.sky:	move.w	d0,d1
	swap	d1
	move.w	d0,d1
	moveq	#W/4-1,d6
.row:	move.l	d1,(a0)+
	dbra	d6,.row
	add.w	#3*$101,d0
	dbra	d7,.sky
	lea	columns(a4),a6
	lea	((land+32768).l,a4),a0
	lea	(65536.l,a0),a1
	move.w	#-W/2,d7
.column: move.w	time(pc),d2		; forward
	lsr.w	#1,d2
	move.w	d7,d1			; sideways in every step
	muls.w	#5,d1
	move.w	d1,d3
	lsl.w	#2,d3
	move.w	#H,d4			; drawn down from here
	lea	lines(a4),a3
	moveq	#0,d0
	moveq	#0,d6			; haze
.step:	move.w	d3,d5
	move.b	d2,d5
	add.w	d1,d3
	addq.b	#1,d2
	move.b	(a0,d5.w),d0
	move.b	(a3,d0.w),d0
	lea	128(a3),a3
	sub.w	d0,d4
	ble	.behind
	move.b	(a1,d5.w),d5
	add.b	d6,d5
	move.l	rows+64*4(a4,d0.w*4),a2
	add.w	(a6),a2
	neg.w	d4
	jmp	(.end,pc,d4.w*4)
PIX	set	H-65
	rept	H
	move.b	d5,PIX*W(a2)
PIX	set	PIX-1
	endr
.end:
	ifne	PIX+65
	fail
	endc
	move.w	d0,d4
	bra.s	.next
.behind: add.w	d0,d4
.next:	addq.w	#3,d6
	cmp.w	#3*STEPS,d6
	bne	.step
	addq.l	#2,a6
	addq.w	#1,d7
	cmp.w	#W/2,d7
	bne	.column
	rts
