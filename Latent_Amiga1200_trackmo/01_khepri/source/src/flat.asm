; The walls of the second maze, and the two interrupts that draw behind the show.
	xdef	flat_tops,stone_walls,stone_joints,lev1,lev3
	xref	draw_job,blit_done,vbl_interrupt

; void flat_tops(u8 *to, s32 h, s32 dh, u32 bits, u32 n, const u32 *shade, const u16 *tops, u32 bytes)
; one point per column and plane where a wall begins, on two lines (even and odd lines have their own dither). A blit adds them up downwards.
; h: half a wall in lines, 16 bits behind the point. shade[h]: 8 pixels for even A, even B, odd A, odd B. bits: the first column's, four times
; bytes: how many are left of the eight of this strip
POINTS	macro				; d4: points (four times) for walls of height d3. Every access to chip RAM that can be saved counts
	move.l	a3,d5
	and.l	d4,d5
	moveq	#0,d4
	move.w	(a2,d3.w*2),d4
	lea	(a0,d4.l),a4
	btst	#4,d4			; (y * 80: bit 4 is that of y)
	beq.s	.ev\@
	swap	d5
.ev\@:	moveq	#0,d4
	tst.b	d5
	beq.s	.z1\@
	eor.b	d5,88(a4)
.z1\@:	lsr.w	#8,d5
	beq.s	.z2\@
	eor.b	d5,80(a4)
.z2\@:	swap	d5
	tst.b	d5
	beq.s	.z3\@
	eor.b	d5,8(a4)
.z3\@:	lsr.w	#8,d5
	beq.s	.z4\@
	eor.b	d5,(a4)
.z4\@:
	endm
	cnop	0,4
flat_tops:
	movem.l	d2-d7/a2-a4,-(sp)
	movem.l	40(sp),a0
	movem.l	44(sp),d0-d2/d7
	movem.l	60(sp),a1-a2
	move.l	68(sp),d6
	subq.w	#1,d7
	moveq	#0,d4			; points that wait
	move.l	d0,d3
	swap	d3
	ext.l	d3
	swap	d6
	move.l	d2,d5			; every wall begins with a dark edge, two columns wide
	lsr.l	#1,d5
	and.l	#$7f7f7f7f,d5
	or.l	d2,d5
	move.l	d5,a4
	not.l	d5
	and.l	(a1,d3.l*4),d5		; the byte's shade
	exg	d5,a4
	and.l	#$ff00ff00,d5
	add.l	d5,a4
	move.l	a4,a3
	bra.s	.x
.new:	move.w	d5,d6
	tst.l	d4
	beq.s	.n2
	POINTS
.n2:	move.w	d6,d3
	bra.s	.same
.x:	move.l	d0,d5
	swap	d5
	cmp.w	d3,d5
	bne.s	.new
.same:	or.l	d2,d4
	add.l	d1,d0
	lsr.l	#1,d2
	dbcs	d7,.x
	bcc.s	.last			; the end
	POINTS				; a byte is full
	subq.w	#1,d7
	bmi.s	.end
	move.l	d0,d3
	swap	d3
	ext.l	d3
	move.l	(a1,d3.l*4),a3
	addq.l	#1,a0
	move.l	#$80808080,d2
	sub.l	#$10000,d6
	cmp.l	#$10000,d6
	bcc.s	.x
	moveq	#8,d6
	swap	d6
	addq.l	#8,a0
	bra.s	.x
.last:	tst.l	d4
	beq.s	.end
	POINTS
.end:	movem.l	(sp)+,d2-d7/a2-a4
	rts

; void stone_walls(u8 *up, const struct { u16 a, n; s32 h, dh; } *walls, const u16 *tops, const struct { u32 f; u32 *mask; u16 both, plane; } courses[4][5])
; walls: a: bit 15 the side, bit 14 the last one, bit 13 far away, column. Each course edge is a slanting line at f / 2^31 of the wall's height: one point a column, through a mask.
; Long words of a line lie 4 and 12 bytes apart in turn (sprites of 64 pixels: two words of plane A, two of B)
HALF	equ	116
RUNS	macro				; less steep than 45 degrees. d0 the column where the next line begins, d1 columns a line, d2 mask, d3 end, d4 ones from the last end on
	cnop	0,4
.run\@:	move.l	d0,d5
	swap	d5
	add.l	d1,d0
	cmp.w	d3,d5
	bge.s	.last\@
.seg\@:	cmp.w	#32,d5
	bge.s	.cross\@
	moveq	#-1,d6
	lsr.l	d5,d6
	eor.l	d6,d4
	and.l	d2,d4
	eor.l	d4,(a0)
	ifne	\1
	eor.l	d4,8(a0)
	endc
	move.l	d6,d4
	add.l	a2,a0
	bra.s	.run\@
.cross\@:
	and.l	d2,d4
	eor.l	d4,(a0)
	ifne	\1
	eor.l	d4,8(a0)
	endc
	add.l	d7,a0
	eor.w	#8,d7
	move.l	(a1)+,d2
	moveq	#-1,d4
	sub.l	#32<<16,d0
	sub.w	#32,d3
	sub.w	#32,d5
	bra.s	.seg\@
.last\@:	cmp.w	#32,d3
	blt.s	.fin\@
	and.l	d2,d4
	eor.l	d4,(a0)
	ifne	\1
	eor.l	d4,8(a0)
	endc
	add.l	d7,a0
	eor.w	#8,d7
	move.l	(a1)+,d2
	moveq	#-1,d4
	sub.w	#32,d3
	bra.s	.last\@
.fin\@:	moveq	#-1,d6
	lsr.l	d3,d6
	eor.l	d6,d4
	and.l	d2,d4
	beq.s	.o\@
	eor.l	d4,(a0)
	ifne	\1
	eor.l	d4,8(a0)
	endc
.o\@:	rts
	endm
COLUMNS	macro				; steep: d0 height, d1 its step, d2 mask, d4 columns - 1, d6 the point
	cnop	0,4
.x\@:	move.l	d6,d5
	and.l	d2,d5
	beq.s	.no\@
	swap	d0
	move.w	(a4,d0.w*2),d3
	swap	d0
	eor.l	d5,(a0,d3.l)
	ifne	\1
	eor.l	d5,8(a0,d3.l)
	endc
.no\@:	add.l	d1,d0
	lsr.l	#1,d6
	dbcs	d4,.x\@
	bcc.s	.o\@
	move.l	#$80000000,d6
	move.l	(a1)+,d2
	add.l	d7,a0
	eor.w	#8,d7
	dbf	d4,.x\@
.o\@:	rts
	endm
stone_walls:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a3/a6
	move.l	56(sp),a4
.wall:	move.l	60(sp),a5
	tst.w	(a6)
	bpl.s	.near
	lea	5*12(a5),a5
.near:	btst	#5,(a6)			; far away: joints one line high
	beq.s	.row
	lea	10*12(a5),a5
.row:	move.l	(a5)+,d7
	beq	.next
	move.l	4(a6),d2
	muls.l	d7,d0:d2
	add.l	d0,d0
	move.l	8(a6),d2
	muls.l	d7,d1:d2
	add.l	d1,d1
	movem.w	(a6),d3-d4
	and.l	#511,d3
	cmp.l	#HALF<<16,d0
	bgt.s	.high
	tst.l	d1
	ble.s	.norm
	move.l	d4,d5			; rising: beyond the top of the screen at the end?
	subq.l	#1,d5
	muls.l	d1,d5
	add.l	d0,d5
	cmp.l	#HALF<<16,d5
	ble.s	.norm
	move.l	#HALF<<16,d5
	sub.l	d0,d5
	divu.l	d1,d5
	addq.l	#1,d5
	cmp.l	d4,d5
	bcc.s	.norm
	sub.w	d5,d4
	add.w	d3,d5
	movem.w	d4-d5,-(sp)
	sub.w	d3,d5
	move.w	d5,d4
	bsr.s	.line
	movem.w	(sp)+,d4-d5
	move.l	d5,d3
.flat:	moveq	#0,d1
	move.l	#HALF<<16,d0
	bra.s	.norm
.high:	tst.l	d1
	bpl.s	.flat
	move.l	d0,d5
	sub.l	#HALF<<16,d5
	move.l	d1,d6
	neg.l	d6
	divu.l	d6,d5
	addq.l	#1,d5
	cmp.l	d4,d5
	bcc.s	.flat
	movem.l	d0-d1/d3-d5,-(sp)
	move.l	d5,d4
	moveq	#0,d1
	move.l	#HALF<<16,d0
	bsr.s	.line
	movem.l	(sp)+,d0-d1/d3-d5
	move.l	d1,d6
	muls.l	d5,d6
	add.l	d6,d0
	add.w	d5,d3
	sub.w	d5,d4
.norm:	bsr.s	.line
	addq.l	#8,a5
	bra	.row
.next:	btst	#6,(a6)
	lea	12(a6),a6
	beq	.wall
	movem.l	(sp)+,d2-d7/a2-a6
	rts

.line:	move.w	d3,d6			; d0 height at column d3, d1 step, d4 columns
	lsr.w	#5,d6
	move.l	(a5),a1
	lea	(a1,d6.w*4),a1
	moveq	#4,d7
	move.w	d6,d5
	lsl.w	#3,d5
	btst	#0,d6
	beq.s	.even
	moveq	#12,d7
	subq.w	#4,d5
.even:	lea	(a3,d5.w),a0
	add.w	6(a5),a0
	and.w	#31,d3
	move.l	(a1)+,d2
	move.l	d1,d6
	bpl.s	.pos
	neg.l	d6
.pos:	cmp.l	#65536,d6
	bcc.w	.steep
	move.l	d0,d5
	swap	d5
	add.w	(a4,d5.w*2),a0
	move.w	#80,a2
	cmp.l	#64,d6
	bcs.s	.level
	moveq	#0,d5
	move.w	d0,d5
	tst.l	d1
	bmi.s	.down
	move.w	#-80,a2
	neg.l	d5
	add.l	#65535,d5
.down:	addq.l	#1,d5
	moveq	#-1,d1
	divu.l	d6,d1			; columns a line
	mulu.l	d1,d6:d5
	move.w	d6,d5
	swap	d5
	move.l	d3,d0
	swap	d0
	add.l	d5,d0
	add.l	#$ffff,d0
	bra.s	.go
.level:	move.l	#$40000000,d0
	moveq	#0,d1
.go:	moveq	#-1,d5
	lsr.l	d3,d5
	add.w	d4,d3
	move.l	d5,d4
	tst.w	4(a5)
	bne.w	.two
	RUNS	0
.two:
	RUNS	1
.steep:	move.l	#$80000000,d6
	lsr.l	d3,d6
	moveq	#0,d3
	subq.w	#1,d4
	tst.w	4(a5)
	bne.w	.stwo
	COLUMNS	0
.stwo:
	COLUMNS	1

; void stone_joints(const u16 *list, u32 *courses)   holes in the masks of two courses, 44 bytes each: column << 7 | course << 6 | columns, 0xffff
	cnop	0,4
stone_joints:
	movem.l	d2-d3,-(sp)
	movem.l	12(sp),a0-a1
	moveq	#0,d0
	moveq	#0,d1			; a bit field's offset has 32 bits
	bra.s	.n
.l:	move.w	d0,d1
	lsr.w	#7,d1
	btst	#6,d0
	beq.s	.first
	add.w	#44*8,d1
.first:	and.w	#63,d0
	bfclr	(a1){d1:d0}
.n:	move.w	(a0)+,d0
	cmp.w	#-1,d0
	bne.s	.l
	movem.l	(sp)+,d2-d3
	rts

; level 1: the pictures are drawn here, below the vertical blank and above the disk
lev1:	movem.l	d0-d7/a0-a6,-(sp)
	move.w	#$0004,$dff09c
	move.w	#$0004,$dff09c
	jsr	draw_job
	movem.l	(sp)+,d0-d7/a0-a6
	rte
; level 3: the blitter works through its list; the vertical blank shows
lev3:	movem.l	d0-d1/a0-a1,-(sp)
	btst	#6,$dff01f
	beq.s	.v
	move.w	#$0040,$dff09c
	move.w	#$0040,$dff09c
	jsr	blit_done
.v:	btst	#5,$dff01f
	beq.s	.o
	move.w	#$0020,$dff09c
	move.w	#$0020,$dff09c
	jsr	vbl_interrupt
.o:	movem.l	(sp)+,d0-d1/a0-a1
	rte

	include	"lz_unpack.i"
