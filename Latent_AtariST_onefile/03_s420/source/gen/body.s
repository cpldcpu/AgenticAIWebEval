| sprites on An Cool's curve - the part that runs at a fixed address. 68000, GNU as.
	.include "gen.inc"
	.include "as.inc"
	.include "map.inc"
	.text
	.equ	logo,MH
	.equ	startp,MH+LOGOH*40
	.equ	ballp,startp+2*NBALL*4
	.equ	strip,ballp+64
	.equ	SSPTOP,0x80000
	.equ	KREF,190*160+152		| address of the long word at the other end of the picture
	.equ	FLIP,SCR0+6			| the fourth bitplane of screen 0 holds the table for upside down
init:	move.w	#0x2700,sr
	lea	SSPTOP,sp
	lea	0xffff8240.w,a0
	moveq	#7,d0
1:	clr.l	(a0)+
	dbra	d0,1b
	lea	bss,a0
	move.l	#(bssend-bss)/4-1,d0
	bsr	clear
	lea	SCR0,a0
	move.l	#32000/4-1,d0
	bsr	clear
	lea	SCR1,a0
	move.l	#32000/4-1,d0
	bsr	clear

	lea	FLIP,a0				| row r, column c -> row 190-r, column c
	move.w	#190*160,d0
	move.w	#190,d1
1:	move.w	d0,d2
	moveq	#19,d3
2:	move.w	d2,(a0)
	addq.w	#8,d2
	addq.l	#8,a0
	dbra	d3,2b
	sub.w	#160,d0
	dbra	d1,1b

	lea	logo,a0				| the number in plane 2 of both screens
	lea	SCR0+LOGOY*160+4,a1
	lea	SCR1+LOGOY*160+4,a2
	move.w	#LOGOH*20-1,d0
1:	move.w	(a0),(a1)
	move.w	(a0)+,(a2)
	addq.l	#8,a1
	addq.l	#8,a2
	dbra	d0,1b

	lea	strip,a0
	lea	SCR1+6,a1
	move.w	#STRIDE*4-1,d0
1:	move.w	(a0)+,(a1)
	addq.l	#8,a1
	dbra	d0,1b

	lea	startp,a0			| both screens get complete pictures: frames 358 and 359
	lea	SCR0,a1
	bsr	plain
	lea	SCR1,a1
	bsr	plain

	| four orientations of the routines: 1 half turn, 2 upside down, 3 mirrored; 0 as they are, last because in place
	moveq	#1,d7
	lea	MP,a1
	lea	OP,a3
	bsr	orient
	moveq	#2,d7
	lea	MV,a1
	lea	OV,a3
	bsr	orient
	moveq	#3,d7
	lea	MH,a1
	lea	OH,a3
	bsr	orient
	moveq	#0,d7
	lea	M0,a1
	lea	O0,a3
	bsr	orient

	move.b	#0,0xffff8260.w
	move.b	#2,0xffff820a.w
	move.l	#SCR1,d0
	bsr	setvid
	bsr	minit
	clr.b	0xfffffa07.w
	clr.b	0xfffffa09.w
	clr.b	0xfffffa13.w
	clr.b	0xfffffa15.w
	clr.b	0xfffffa1b.w
	move.l	#timerb,0x120.w
	move.l	#vbl,0x70.w
	move.l	#trap0,0x80.w
	bset	#0,0xfffffa07.w
	bset	#0,0xfffffa13.w
	bclr	#3,0xfffffa17.w
	move.b	#0x12,0xfffffc02.w		| mouse off
	move.l	#SCR0,back
	move.w	#-1,minidle
	move.w	#-1,quart
	lea	bss,a0
	move.l	a0,usp
	move.w	#0x0300,sr			| user mode: interrupts use the other stack, A7 reads the frame lists
	move.w	vcount,d6
1:	cmp.w	vcount,d6
	beq.s	1b
	move.w	vcount,shown

| ---- one picture ------------------------------------------------------------------------------------
frame:	moveq	#0,d0
	move.w	idx,d0				| 0..359
	moveq	#0,d1
	divu	#90,d0
	move.w	d0,d1				| quarter
	swap	d0				| 0..89
	btst	#0,d1
	bne.s	1f
	neg.w	d0				| quarters 0 and 2 run backwards: 90..1
	add.w	#90,d0
1:	add.w	d0,d0
	add.w	d0,d0
	lea	ftab,a0
	movea.l	0(a0,d0.w),a0
	adda.l	#frames,a0
	movea.l	a0,sp
	lsl.w	#4,d1
	lea	quarts,a4
	adda.w	d1,a4				| way in, base of the OR routines, table, offset
	cmp.w	quart,d1
	beq.s	3f
	move.w	d1,quart
	move.l	4(a4),d0
	movea.l	8(a4),a0
	moveq	#15,d1
2:	move.l	d0,(a0)
	lea	36(a0),a0
	dbra	d1,2b
3:	movea.l	back,a6
	adda.l	12(a4),a6
	movea.l	(a4),a4
	lea	MH,a5
	moveq	#0,d0
	jmp	(a4)

done:	| the balls are drawn; the text: 20 words x 8 lines from the ring with the right shift
	trap	#0				| show the screen from the next frame on: early, the video chip reads the address 3 lines before the frame ends
	move.w	tpos,d0				| in steps of 2 dots
	move.w	d0,d1
	and.w	#7,d1				| ring 0..7
	move.w	ringw,d2			| first word in the ring, 0..20
	move.w	d1,d3
	mulu	#672,d3
	lea	rings,a1
	adda.w	d3,a1
	move.w	d2,d4
	add.w	#19,d4
	cmp.w	#21,d4
	blt.s	1f
	sub.w	#21,d4
1:	add.w	d4,d4
	lea	0(a1,d4.w),a2
	move.w	twrd,d4
	lsl.w	#3,d4
	lea	SCR1+6,a3
	adda.w	d4,a3
	move.w	d1,d5
	add.w	d5,d5				| shift 0,2,..14
	lea	STRIDE*4.w,a4
	moveq	#7,d6
2:	move.w	(a3),d4
	swap	d4
	move.w	8(a3),d4
	lsl.l	d5,d4
	swap	d4
	move.w	d4,(a2)
	move.w	d4,42(a2)
	adda.l	a4,a3
	lea	84(a2),a2
	dbra	d6,2b
	add.w	d2,d2
	adda.w	d2,a1
	movea.l	back,a0
	lea	192*160(a0),a0
	.rept	8
	move.w	(a1)+,(a0)
	.set	k,8
	.rept	19
	move.w	(a1)+,k(a0)
	.set	k,k+8
	.endr
	lea	44(a1),a1
	lea	160(a0),a0
	.endr
	addq.w	#1,d0
	move.w	d0,tpos
	and.w	#7,d0
	bne.s	4f
	move.w	ringw,d0
	addq.w	#1,d0
	cmp.w	#21,d0
	bne.s	3f
	moveq	#0,d0
3:	move.w	d0,ringw
	move.w	twrd,d0
	addq.w	#1,d0
	cmp.w	#STRIPW,d0
	bne.s	3f
	moveq	#0,d0
3:	move.w	d0,twrd
4:	eor.l	#SCR0^SCR1,back
	move.w	idx,d0
	addq.w	#1,d0
	cmp.w	#360,d0
	bne.s	5f
	moveq	#0,d0
5:	move.w	d0,idx
	addq.w	#1,meter+4
	move.w	shown,d6
	lea	vcount,a5
	moveq	#0,d7
7:	addq.w	#1,d7				| 24 cycles a round: the time that is left
	cmp.w	(a5),d6
	beq.s	7b
	move.w	(a5),d5
	sub.w	d6,d5
	subq.w	#1,d5
	beq.s	8f
	add.w	d5,meter+6			| more than one frame has passed: late
	bra.s	9f
8:	cmp.w	minidle,d7
	bcc.s	9f
	move.w	d7,minidle
	move.w	idx,minat
	move.w	d7,meter+10
9:	move.w	(a5),shown
	bra	frame

trap0:	move.l	back,d0
	bsr.s	setvid
	rte
setvid:	lsr.w	#8,d0
	move.b	d0,0xffff8203.w
	swap	d0
	move.b	d0,0xffff8201.w
	rts
clear:	clr.l	(a0)+
	subq.l	#1,d0
	bpl.s	clear
	rts

plain:	move.w	#NBALL-1,d7			| OR all balls of a list at a0 into the screen a1, the slow way
1:	move.w	(a0)+,d0
	move.w	(a0)+,d1
	mulu	#160,d1
	lea	0(a1,d1.l),a2
	move.w	d0,d1
	lsr.w	#4,d1
	lsl.w	#3,d1
	adda.w	d1,a2
	and.w	#15,d0
	lea	ballp,a3
	moveq	#15,d6
2:	moveq	#0,d2
	move.w	(a3)+,d2
	swap	d2
	lsr.l	d0,d2
	moveq	#0,d3
	move.w	(a3)+,d3
	swap	d3
	lsr.l	d0,d3
	tst.w	d2
	beq.s	3f
	or.w	d2,8(a2)
	or.w	d3,10(a2)
3:	swap	d2
	swap	d3
	or.w	d2,(a2)
	or.w	d3,2(a2)
	lea	160(a2),a2
	dbra	d6,2b
	dbra	d7,1b
	rts

| make orientation d7 of both banks: MOVE routines to a1, OR routines to a3
orient:	move.w	d7,d6
	lsl.w	#4,d6
	lea	ends,a4
	adda.w	d6,a4				| 8 words: ending of the MOVE routines
	adda.w	d6,a4				| 8 words: ending of the OR routines
	lea	M0,a0
	lea	M0+MSIZE,a2
	bsr.s	turn
	movea.l	a3,a1
	lea	O0,a0
	lea	O0+OSIZE,a2
turn:	move.w	(a0)+,d0
	cmp.w	#0x4afa,d0
	beq.s	1f
	cmp.w	#0x4afb,d0
	beq.s	21f
	cmp.w	#0x4af8,d0			| after a table load: the address is there already, only fetch the routine
	beq.s	22f
	cmp.w	#0x4af9,d0
	bne.s	3f
	move.w	#0x325f,(a1)+			| MOVEA.W (A7)+,A1; JMP 0(A1,A2.L)
	move.l	#0x4ef1a800,(a1)+
	addq.l	#4,a1
	bra.s	23f
22:	move.w	#0x325f,(a1)+
	move.w	d7,d1
	lsl.w	#3,d1
	lea	jumps,a5
	adda.w	d1,a5
	move.l	(a5)+,(a1)+
	move.l	(a5)+,(a1)+
23:	addq.l	#8,a0
	bra	9f
21:	lea	16(a4),a5
	bra.s	2f
1:	movea.l	a4,a5
2:	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	move.w	(a5)+,(a1)+
	lea	12(a0),a0
	bra	9f
3:	cmp.w	#0x4cf9,d0			| MOVEM.L table,...
	bne.s	5f
	move.w	d0,(a1)+
	move.w	(a0)+,(a1)+
	move.l	(a0)+,d1
	add.l	#TAB0,d1
	btst	#0,d7				| turned by half or mirrored: values with reversed bits
	beq.s	4f
	add.l	#TAB1-TAB0,d1
4:	move.l	d1,(a1)+
	bra	9f
5:	cmp.w	#0x4ef9,d0
	bne.s	6f
	move.w	d0,(a1)+
	addq.l	#4,a0
	move.l	#done,(a1)+
	bra	9f
6:	move.w	d0,(a1)+
	move.w	d0,d4
	move.w	d0,d1
	rol.w	#4,d1
	and.w	#15,d1
	cmp.w	#2,d1
	bne.s	24f
	moveq	#0x3f,d1			| MOVE.L
	and.w	d4,d1
	cmp.w	#0x3c,d1
	bne.s	25f
	bsr	rev
	bsr	rev
25:	and.w	#0x1c0,d4
	cmp.w	#0x140,d4
	bne	9f				| (A0): nothing to turn
	bra.s	8f
24:	tst.w	d1				| OR or ORI
	bne.s	26f
	btst	#7,d4
	beq.s	27f
	bsr	rev
27:	bsr	rev
26:	and.w	#0x38,d4
	cmp.w	#0x28,d4
	bne	9f
8:
	move.w	(a0)+,d0			| displacement: rows*160 + 0 or 8
	move.w	d0,d1
	and.w	#8,d1
	add.w	d1,d1
	move.w	d7,d2
	add.w	d2,d2
	move.w	8f(pc,d2.w),d2
	jmp	8f(pc,d2.w)
8:	.dc.w	10f-8b,11f-8b,12f-8b,13f-8b
11:	neg.w	d0
	bra.s	10f
12:	neg.w	d0
	add.w	d1,d0
	bra.s	10f
13:	sub.w	d1,d0
10:	move.w	d0,(a1)+
9:	cmpa.l	a2,a0
	bcs	turn
	rts
rev:	move.w	(a0)+,d1
	btst	#0,d7
	beq.s	2f
	moveq	#15,d2
1:	lsr.w	#1,d1
	roxl.w	#1,d3
	dbra	d2,1b
	move.w	d3,d1
2:	move.w	d1,(a1)+
	rts

| how a routine reads the next address and jumps to the next routine, for each orientation
jumps:	.dc.w	0xd3fc
	.dc.l	M0
	.dc.w	0x4ed1
	.dc.w	0xd3fc
	.dc.l	MP
	.dc.w	0x4ed1
	.dc.w	0x4ee9,MV,0,0,0x4ef1,0xd800,0,0
ends:	.dc.w	0x204e,0xd0df,0x325f,0xd3fc	| MOVEA.L A6,A0; ADDA.W (A7)+,A0; MOVEA.W (A7)+,A1; ADDA.L #M0,A1; JMP (A1)
	.dc.l	M0
	.dc.w	0x4ed1,0
	.dc.w	0x204e,0xd0df,0x325f,0x4ef1,0xa800,0x4e71,0x4e71,0	| ... JMP 0(A1,A2.L)
	.dc.w	0x204e,0x90df,0x325f,0xd3fc	| SUBA.W: from the other end of the picture
	.dc.l	MP
	.dc.w	0x4ed1,0
	.dc.w	0x204e,0x90df,0x325f,0x4ef1,0xa800,0x4e71,0x4e71,0
	.dc.w	0x325f,0x204e,0xd0e9,FLIP,0x325f,0x4ee9,MV,0	| MOVEA.W (A7)+,A1; MOVEA.L A6,A0; ADDA.W FLIP(A1),A0; MOVEA.W (A7)+,A1; JMP MV(A1)
	.dc.w	0x325f,0x204e,0xd0e9,FLIP,0x325f,0x4ef1,0xa800,0
	.dc.w	0x325f,0x204e,0x90e9,FLIP,0x325f,0x4ef1,0xd800,0	| ... JMP 0(A1,A5.L)
	.dc.w	0x325f,0x204e,0x90e9,FLIP,0x325f,0x4ef1,0xa800,0
	.even
quarts:	.dc.l	MP,OP,TAB1+704+32,KREF		| frames 0-89: a half turn
	.dc.l	M0,O0,TAB0+704+32,0		| 90-179
	.dc.l	MH,OH,TAB1+704+32,KREF		| 180-269: mirrored
	.dc.l	MV,OV,TAB0+704+32,0		| 270-359: upside down

| ---- interrupts --------------------------------------------------------------------------------------
vbl:	movem.l	d0-d7/a0-a6,-(sp)
	addq.w	#1,vcount
	clr.b	0xfffffa1b.w
	move.b	#192,0xfffffa21.w		| one colour change, for the text
	move.b	#8,0xfffffa1b.w
	move.w	vcount,d0
	lsr.w	#3,d0
	and.w	#63,d0
	add.w	d0,d0
	move.w	d0,d1
	add.w	d0,d0
	add.w	d1,d0				| 6 bytes a step
	lea	cols,a0
	adda.w	d0,a0
	lea	0xffff8240.w,a1
	addq.l	#6,a0
	moveq	#1,d5
1:	move.w	#0x001,(a1)+
	move.w	-6(a0),(a1)+
	move.w	-4(a0),(a1)+			| 2
	move.w	-2(a0),(a1)+			| 3
	move.w	#0x112,(a1)+			| 4: the number behind the balls
	move.w	-6(a0),(a1)+
	move.w	-4(a0),(a1)+
	move.w	-2(a0),(a1)+
	dbra	d5,1b				| 8-15 are the same: the fourth plane is a table and must not be seen
	bsr	music
	addq.w	#1,meter+8
	btst	#0,0xfffffc00.w
	beq.s	3f
	cmp.b	#0x39,0xfffffc02.w		| space: restart the machine
	bne.s	3f
	move.w	#0x2700,sr
	clr.l	0x420.w
	reset
	movea.l	4.w,a0
	jmp	(a0)
3:	movem.l	(sp)+,d0-d7/a0-a6
	rte
timerb:	move.w	#0x777,0xffff8242.w
	move.w	#0x777,0xffff8252.w
	clr.b	0xfffffa1b.w
	rte

| ---- music: per voice an event list (note, instrument, frames); an instrument is a list of (volume, half tones, noise, detune) ----
minit:	lea	voices,a0
	move.l	#evA,(a0)
	move.l	#evA,4(a0)
	move.l	#evB,16(a0)
	move.l	#evB,20(a0)
	move.l	#evC,32(a0)
	move.l	#evC,36(a0)
	moveq	#1,d0
	move.w	d0,12(a0)
	move.w	d0,28(a0)
	move.w	d0,44(a0)
	rts
music:	lea	voices,a0
	lea	0xffff8800.w,a4
	moveq	#0,d7				| voice
	moveq	#0x38,d6			| mixer: tones on, noise off
1:	subq.w	#1,12(a0)
	bne.s	3f
	movea.l	(a0),a1
	cmp.b	#255,(a1)
	bne.s	2f
	movea.l	4(a0),a1
2:	moveq	#0,d0
	move.b	(a1)+,d0
	move.w	d0,14(a0)
	moveq	#0,d0
	move.b	(a1)+,d0
	add.w	d0,d0
	add.w	d0,d0
	lea	instab,a2
	move.l	0(a2,d0.w),8(a0)
	moveq	#0,d0
	move.b	(a1)+,d0
	move.w	d0,12(a0)
	move.l	a1,(a0)
3:	movea.l	8(a0),a2
	cmp.b	#255,(a2)
	bne.s	4f
	moveq	#0,d0
	move.b	1(a2),d0
	suba.w	d0,a2
4:	move.b	(a2)+,d1			| volume
	move.b	(a2)+,d2
	ext.w	d2
	move.b	(a2)+,d3			| noise
	move.b	(a2)+,d4
	ext.w	d4
	move.l	a2,8(a0)
	add.w	14(a0),d2
	add.w	d2,d2
	lea	ptab,a2
	add.w	0(a2,d2.w),d4
	move.w	d7,d5
	add.w	d5,d5
	move.b	d5,(a4)
	move.b	d4,2(a4)
	addq.w	#1,d5
	move.b	d5,(a4)
	lsr.w	#8,d4
	move.b	d4,2(a4)
	move.w	d7,d5
	addq.w	#8,d5
	move.b	d5,(a4)
	move.b	d1,2(a4)
	tst.b	d3
	beq.s	6f
	bpl.s	5f
	bset	d7,d6				| noise alone
5:	move.w	d7,d5
	addq.w	#3,d5
	bclr	d5,d6
	and.b	#31,d3
	move.b	#6,(a4)
	move.b	d3,2(a4)
6:	lea	16(a0),a0
	addq.w	#1,d7
	cmp.w	#3,d7
	bne	1b
	or.b	#0xc0,d6
	move.b	#7,(a4)
	move.b	d6,2(a4)
	rts

	.even
	.include "song.inc"
	.even
meter:	.ascii	"DBG!"
	.dc.w	0,0,0,0				| pictures drawn, pictures late, music calls, least rounds of waiting
minidle:.dc.w	0
minat:	.dc.w	0
idx:	.dc.w	0
back:	.dc.l	0
cols:	.incbin	"cols.bin"
ftab:	.incbin	"ftab.bin"
	.even
	.bss
	.even
bss:
rings:	.ds.b	8*672
voices:	.ds.b	48
vcount:	.ds.w	1
shown:	.ds.w	1
tpos:	.ds.w	1
ringw:	.ds.w	1
twrd:	.ds.w	1
quart:	.ds.w	1
bssend:
frames:
