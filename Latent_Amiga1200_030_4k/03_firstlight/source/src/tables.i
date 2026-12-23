; ---- sine: a point walks round a circle
	lea	sinus(a4),a0
	moveq	#0,d0
	move.l	#16100<<16,d1
	move.w	#1024+256+1024-1,d7
.sine:	move.l	d0,d2
	swap	d2
	move.w	d2,(a0)+
	muls.w	#402,d2
	sub.l	d2,d1
	move.l	d1,d2
	swap	d2
	muls.w	#402,d2
	add.l	d2,d0
	dbra	d7,.sine
	move.b	#1,camx(a4)		; 256, the middle
; ---- the scrambled order: 32 pixels are 8 longs, a long holds every eighth of them
	lea	columns+W*2(a4),a0
	moveq	#0,d0
.column: moveq	#7,d1
	and.w	d0,d1
	move.w	d0,d2
	sub.w	d1,d2
	lsl.w	#2,d1
	bclr	#4,d2
	beq.s	.b4
	addq.w	#2,d1
.b4:	bclr	#3,d2
	beq.s	.b3
	addq.w	#1,d1
.b3:	add.w	d1,d2
	move.w	d2,-(a0)
	addq.w	#1,d0
	cmp.w	#W,d0
	bne.s	.column
	lea	rows(a4),a0
	lea	(chunky.l,a4),a1
	move.w	#H+256-1,d7
.row:	move.l	a1,(a0)+
	lea	W(a1),a1
	dbra	d7,.row
; ---- distance and height -> line
	lea	((project+256*256).l,a4),a0
	move.w	#256,d7
.far:	move.l	#ZOOM<<16,d1
	divu.l	d7,d1
	moveq	#CAMERA,d0
	mulu.l	d1,d0
	add.l	#(HORIZON+P)<<16,d0
	st	(a0)+			; water: never in front of anything
	move.w	#255-1,d6
.high:	sub.l	d1,d0
	bpl.s	.in
	moveq	#0,d0
.in:	swap	d0
	move.b	d0,(a0)+
	swap	d0
	dbra	d6,.high
	addq.l	#1,d7
	cmp.w	#FARZ,d7
	bne.s	.far
; ---- the sun and its halo: two sprites of 64 x 128. The first 16 pixels of both stay empty: when the horizon
; cuts the sprite, the hardware reads the next line as a new header, and so it finds zeros
	lea	((sprites+6*SPRITE+16).l,a2),a0
	lea	bayer(pc),a1
	moveq	#-64,d7
.sy:	moveq	#-64,d6
.sx:	move.w	d6,d0
	muls.w	d0,d0
	move.w	d7,d1
	muls.w	d1,d1
	add.w	d1,d0
	cmp.w	#15*15,d0
	bhi.s	.halo
	addq.w	#8,a0			; the disc: the other plane
	bsr.s	.dot
	subq.w	#8,a0
	bra.s	.next
.halo:	neg.w	d0
	add.w	#48*48,d0
	ble.s	.next
	lsr.w	#3,d0
	mulu.w	d0,d0
	moveq	#12,d1
	lsr.l	d1,d0			; 0..15
	moveq	#3,d1
	and.w	d6,d1
	moveq	#3,d2
	and.w	d7,d2
	lsl.w	#2,d2
	add.w	d2,d1
	cmp.b	(a1,d1.w),d0
	bls.s	.next
	bsr.s	.dot
.next:	addq.w	#1,d6
	cmp.w	#64,d6
	bne.s	.sx
	lea	16(a0),a0
	addq.w	#1,d7
	cmp.w	#64,d7
	bne.s	.sy
	bra.s	.copper
.dot:	moveq	#64,d1
	add.w	d6,d1
	bclr	#6,d1
	bne.s	.right			; the right half is in the other sprite
	bfset	(a0){d1:1}
	rts
.right:	add.w	#SPRITE*8+16,d1
	bfset	(a0){d1:1}
	rts
; ---- two copper lists, one for each screen
.copper: lea	(lists.l,a2),a1
	move.l	a2,d5
	moveq	#1,d7
.list:	lea	regs(pc),a0
	moveq	#(regsend-regs)/4-1,d0
.regs:	move.l	(a0)+,(a1)+
	dbra	d0,.regs
	move.l	#$01200000,d0
	lea	(sprites.l,a2),a0
	move.l	a0,d2
	moveq	#7,d6
.sprite: bsr	.pointer
	add.l	#SPRITE,d2
	dbra	d6,.sprite
	move.l	#$00e00000,d0
	moveq	#7,d6
.plane:	move.l	d5,d2
	bsr	.pointer
	add.l	#W/8,d5
	dbra	d6,.plane
	add.l	#BYTES-W,d5
	move.l	#$01060020,d3		; the palette: eight times 32 colours, high and low halves
.bank:	move.l	d3,(a1)+
	move.l	#$01800000,d1
.colour: move.l	d1,(a1)+
	add.l	#$20000,d1
	cmp.l	#$01c00000,d1
	bne.s	.colour
	bchg	#9,d3
	beq.s	.bank
	add.w	#$2000,d3
	bcc.s	.bank
	move.l	d3,(a1)+
	moveq	#$2c,d6			; the lines: colour 0, the sky, and colour 13, the halo
	lsl.w	#8,d6
	addq.w	#1,d6
	swap	d6
	move.w	#$fffe,d6
	moveq	#0,d4
.line:	cmp.w	#(256-44)/2,d4
	bne.s	.upper
	move.l	#$ffdffffe,(a1)+
.upper:	move.l	d6,(a1)+
	add.l	#$02000000,d6
	move.l	d3,(a1)+
	move.l	#$01800000,(a1)+
	move.l	#$019a0000,(a1)+
	move.l	#$01060220,(a1)+
	move.l	#$01800000,(a1)+
	move.l	#$019a0000,(a1)+
	addq.w	#1,d4
	cmp.w	#H,d4
	bne.s	.line
	moveq	#-2,d0
	move.l	d0,(a1)+
	dbra	d7,.list
	bra.s	.done
.pointer: swap	d2
	move.w	d2,d0
	move.l	d0,(a1)+
	add.l	#$20000,d0
	swap	d2
	move.w	d2,d0
	move.l	d0,(a1)+
	add.l	#$20000,d0
	rts
.done:
