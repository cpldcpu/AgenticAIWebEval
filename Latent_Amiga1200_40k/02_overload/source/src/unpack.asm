; The unpacker's inner part, the same arithmetic as cm_bit() and cm_symbol() in cm.h: three chances, their mix, one bit, learning.
; void cm_line(u32 w): the next w pixels

	xdef	cm_line
	xref	cm

FLAT	= 6
LEFT	= 8
UP	= 10
RANGE	= 12
SRC	= 20
TAB	= 24
STR	= 28
SQ	= 32
D	= 36
REF	= 40
ROW	= 44			; - width
K1	= 48
K2	= 112
K3	= 176
K4	= 240
WEI	= 304
NK	= $d4ba				; a node's place in the tables
G	= 0				; on the stack: the value asked for, the lowest and the highest, node, step
LO	= 2
HI	= 4
NODE	= 6
STEP	= 8
WP	= 12

	section	.text,code
	cnop	0,16
cm_line:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),d2
	lea	cm,a5
	movem.l	RANGE(a5),d6-d7
	move.l	TAB(a5),a3
	add.l	#$8000,a3
	move.l	STR(a5),a4
	lea	-20(sp),sp
	move.l	d2,16(sp)
.next	move.l	D(a5),a0
	move.l	ROW(a5),d5
	lea	(a0,d5.l),a1
	moveq	#0,d0
	moveq	#0,d1
	moveq	#0,d2
	moveq	#0,d3
	move.b	-1(a0),d0		; left, up, up left, up right
	move.b	-1(a1),d2
	move.b	(a1),d1
	move.b	1(a1),d3
	movem.w	d0-d1,LEFT(a5)
	move.w	(K1,a5,d0.w*2),d4
	add.w	(K2,a5,d1.w*2),d4
	move.w	d4,(a5)
	add.w	(K3,a5,d2.w*2),d4
	add.w	(K4,a5,d3.w*2),d4
	move.w	d4,2(a5)
	move.w	d0,d4
	add.w	d1,d4
	move.l	REF(a5),d3
	beq.s	.alone
	move.l	d3,a0			; as in the other picture
	addq.l	#1,REF(a5)
	moveq	#0,d3
	move.b	(a0),d3
	move.w	d4,d5
	lsr.w	#1,d5
	move.w	(K2,a5,d5.w*2),d5
	add.w	(K1,a5,d3.w*2),d5
	move.w	d5,(a5)
	move.w	(K2,a5,d3.w*2),d5
	bra.s	.third
.alone	moveq	#0,d3
	move.b	(a1,d5.l),d3
	move.w	(K3,a5,d3.w*2),d5
.third	sub.w	d2,d4
	and.w	#31,d4
	add.w	(K1,a5,d4.w*2),d5
	move.w	d5,4(a5)
	cmp.b	d0,d1
	bne.s	.detail
	cmp.b	d1,d2
	bne.s	.detail
	cmp.b	1(a1),d1
	bne.s	.detail
	move.w	#NK,d1
	lea	WEI(a5),a6
	bsr.w	decide
	beq.s	.detail
	move.w	LEFT(a5),G(sp)		; flat: as the left one
	bra	.end
.detail	move.w	#(NK*3)&$ffff,d1
	lea	WEI+12(a5),a6
	bsr	decide			; steel or light?
	beq.s	.steel
	move.l	#17<<16|23,LO(sp)
	move.w	#(NK*40)&$ffff,NODE(sp)
	moveq	#16,d2
	moveq	#20,d3
	bra.s	.mean
.steel	move.l	#15,LO(sp)
	move.w	#(NK*4)&$ffff,NODE(sp)
	moveq	#0,d2
	moveq	#8,d3
.mean	movem.w	LEFT(a5),d0-d1
	move.w	d0,d4
	eor.w	d2,d4
	eor.w	d1,d2
	btst	#4,d4
	beq.s	.left
	btst	#4,d2
	bne.s	.g
	move.w	d1,d3
	bra.s	.g
.left	move.w	d0,d3
	btst	#4,d2
	bne.s	.g
	add.w	d1,d3
	addq.w	#1,d3
	lsr.w	#1,d3
.g	move.w	d3,G(sp)
	move.w	NODE(sp),d1
	lea	WEI+24(a5),a6
	bsr.w	decide
	bne.w	.end
	moveq	#1,d2
	move.w	G(sp),d0
	cmp.w	LO(sp),d0
	beq.s	.up
	cmp.w	HI(sp),d0
	beq.s	.down
	move.w	NODE(sp),d1
	add.w	#NK,d1
	lea	WEI+7*12(a5),a6
	bsr.w	decide			; above or below?
	beq.s	.down
	moveq	#1,d2
.up	add.w	#(NK*2)&$ffff,NODE(sp)
	bra.s	.go
.down	moveq	#-1,d2
	add.w	#(NK*18)&$ffff,NODE(sp)
.go	move.w	d2,STEP(sp)
	lea	WEI+3*12(a5),a6
.further
	move.w	G(sp),d0
	add.w	STEP(sp),d0
	move.w	d0,G(sp)
	cmp.w	LO(sp),d0
	beq.w	.end
	cmp.w	HI(sp),d0
	beq.w	.end
	move.w	NODE(sp),d1
	move.l	a6,WP(sp)
	bsr.w	decide
	bne.w	.end
	add.w	#NK,NODE(sp)
	move.l	WP(sp),a6
	lea	WEI+6*12(a5),a0
	cmp.l	a0,a6
	beq.s	.further
	lea	12(a6),a6
	bra.s	.further
.end	move.l	D(a5),a0
	move.b	G+1(sp),(a0)+
	move.l	a0,D(a5)
	subq.l	#1,16(sp)
	bne.w	.next
	lea	20(sp),sp
	movem.l	d6-d7,RANGE(a5)
	movem.l	(sp)+,d2-d7/a2-a6
	rts

guess	macro				; model, slot, input
	move.w	\1*2(a5),d0
	add.w	d1,d0
	lea	(\1*65536,a3,d0.w),\2
	move.w	(\2),\3
	lsr.w	#4,\3
	move.w	(a4,\3.w*2),\3
	move.w	\3,d0
	muls.w	\1*4(a6),d0
	add.l	d0,d2
	endm

learn	macro				; slot, up or down
	move.w	(\1),d1
	moveq	#15,d0
	and.w	d1,d0
	bne.s	.new\@
	move.w	d1,d0
	ifc	'\2','up'
	not.w	d0
	endc
	lsr.w	#4,d0
	and.w	d3,d0
	ifc	'\2','up'
	add.w	d0,d1
	else
	sub.w	d0,d1
	endc
	bra.s	.set\@
.new\@	move.w	rate(pc,d0.w*2),d2
	move.w	d1,d0
	ifc	'\2','up'
	not.w	d0
	endc
	and.w	d3,d0
	mulu.w	d2,d0
	swap	d0
	and.w	d3,d0
	ifc	'\2','up'
	add.w	d0,d1
	else
	sub.w	d0,d1
	endc
	subq.w	#1,d1
.set\@	move.w	d1,(\1)
	endm

rate	dc.w	4096,4600,5200,5800,6600,7600,9000,10500,13000,17000,24000,32000

	cnop	0,16
decide:					; d1 node, a6 weights -> not equal: 1
	moveq	#0,d2
	guess	0,a0,d3
	guess	1,a1,d4
	guess	2,a2,d5
	moveq	#13,d0
	asr.l	d0,d2
	cmp.w	#2047,d2
	ble.s	.a
	move.w	#2047,d2
.a	cmp.w	#-2047,d2
	bge.s	.b
	move.w	#-2047,d2
.b	move.w	([SQ,a5],d2.w*2,4096),d1
	move.l	d6,d0
	swap	d0
	mulu.w	d1,d0
	cmp.l	d0,d7
	bcs.w	.one
	sub.l	d0,d7
	sub.l	d0,d6
	bsr.w	.norm
	lsr.w	#2,d1
	cmp.w	#480,d1
	bcs.w	.d
	muls.w	d1,d3
	sub.l	d3,(a6)+
	muls.w	d1,d4
	sub.l	d4,(a6)+
	muls.w	d1,d5
	sub.l	d5,(a6)
.d	moveq	#-16,d3
	learn	a0,down
	learn	a1,down
	learn	a2,down
	moveq	#0,d0
	rts
.shift	lsl.l	#8,d7
	move.b	([SRC,a5]),d7
	addq.l	#1,SRC(a5)
	lsl.l	#8,d6
.norm	cmp.l	#$1000000,d6
	bcs.s	.shift
	rts
.one	move.l	d0,d6
	bsr.s	.norm
	not.w	d1
	lsr.w	#2,d1
	cmp.w	#480,d1
	bcs.w	.u
	muls.w	d1,d3
	add.l	d3,(a6)+
	muls.w	d1,d4
	add.l	d4,(a6)+
	muls.w	d1,d5
	add.l	d5,(a6)
.u	moveq	#-16,d3
	learn	a0,up
	learn	a1,up
	learn	a2,up
	moveq	#1,d0
	rts
