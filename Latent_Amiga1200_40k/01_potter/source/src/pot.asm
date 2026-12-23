; The two loops of POTTER. line_loop: strip, colour bank and shift of every raster line into the Copper list, no pixel is touched.
; strip_loop: the strips themselves, once, at the start.
	xdef	line_loop
	xdef	mirror_loop
	xdef	strip_loop
	xdef	lev1
	xdef	blit_next
	xdef	blitq
	xref	dr
	xref	shifts
	xref	frame

; struct dr: list, third, aux, rows, banks, sine, phases | segs, shift, vel, acc, phase, step, sway
SEGS	equ	28
SHIFT	equ	32
VEL	equ	36
ACC	equ	40
PHASE	equ	44
STEP	equ	46
SWAY	equ	48
	section	.text.lines,code
	cnop	0,4
line_loop:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	dr,a0-a6
	move.w	dr+PHASE,d3
seg:	move.l	dr+SEGS,a1
	move.w	(a1)+,d7		; lines, width, slope, curve, change of the curve
	beq	done
	movem.l	(a1)+,d4-d6/a4
	exg	d4,d6			; d6 width, d5 slope, d4 curve
	move.l	a1,dr+SEGS
	move.l	a4,a1
	move.l	dr+16,a4
	subq.w	#1,d7
	bra.s	line
	cnop	0,4
line:	move.l	d5,d1
	swap	d1			; slope * 128
	add.w	#512,d1
	bpl.s	.pos
	moveq	#0,d1
.pos:	cmp.w	#1023,d1
	ble.s	.in
	move.w	#1023,d1
.in:	lsl.w	#3,d1
	move.w	(a2)+,d2		; pattern in bit 12, dither in bits 1-2
	or.b	d2,d1
	clr.b	d2
	move.w	(a4,d1.w),d1
	eor.w	d1,d2			; BPLCON4: XOR 32 * bank, 16 for the pattern
	move.w	d2,42+4(a0)
	and.w	#$e000,d1
	or.w	#$c20,d1
	move.w	d1,50(a0)
	or.w	#$200,d1
	move.w	d1,62(a0)
	move.l	d6,d0
	swap	d0			; width * 128
	add.w	#64,d0
	lsr.w	#7,d0
	move.l	(a3,d0.w*4),d0
	add.w	dr+STEP,d3
	move.w	d3,d1
	lsr.w	#8,d1
	lsr.w	#4,d1
	add.w	(a6,d1.w*2),d0		; sixteen phases never cross 64K
	moveq	#48,d1
	move.w	d0,6(a0)
	add.w	d1,d0
	move.w	d0,14(a0)
	add.w	d1,d0
	move.w	d0,22(a0)
	add.w	d1,d0
	move.w	d0,30(a0)
	add.w	d1,d0
	move.w	d0,38(a0)
	swap	d0
	move.w	d0,2(a0)
	move.w	d0,10(a0)
	move.w	d0,18(a0)
	move.w	d0,26(a0)
	move.w	d0,34(a0)
	add.l	d5,d6
	add.l	d4,d5
	add.l	a1,d4
	move.w	(a5)+,d1
	muls.w	dr+SWAY,d1
	move.l	dr+SHIFT,d0
	add.l	d0,d1
	add.l	dr+VEL,d0
	move.l	d0,dr+SHIFT
	move.l	dr+ACC,d0
	add.l	d0,dr+VEL
	swap	d1
	and.w	#255,d1			; quarter pixels
	move.w	(shifts,d1.w*2),42(a0)
	lea	76(a0),a0
	dbf	d7,line
	bra	seg
done:	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void mirror_loop(u16 *dst, u16 *src, u16 count, const u8 *show, u32 empty): the table's reflection, upwards from src
mirror_loop:
	movem.l	d2-d3/a2-a3,-(sp)
	movem.l	20(sp),a0-a3
	exg	a2,d1
	move.l	36(sp),d3
	subq.w	#1,d1
.l:	move.w	42(a1),42(a0)
	move.w	6(a1),d0
	move.w	2(a1),d2
	tst.b	(a3)+
	bne.s	.show
	move.w	d3,d0
	move.l	d3,d2
	swap	d2
.show:	move.w	d2,2(a0)
	move.w	d2,10(a0)
	move.w	d2,18(a0)
	move.w	d2,26(a0)
	move.w	d2,34(a0)
	moveq	#48,d2
	move.w	d0,6(a0)
	add.w	d2,d0
	move.w	d0,14(a0)
	add.w	d2,d0
	move.w	d0,22(a0)
	add.w	d2,d0
	move.w	d0,30(a0)
	add.w	d2,d0
	move.w	d0,38(a0)
	lea	76(a0),a0
	lea	-76(a1),a1
	dbf	d1,.l
	move.l	a2,d1
	movem.l	(sp)+,d2-d3/a2-a3
	rts

; void strip_loop(u32 bytes, const u8 *pos, const u8 *shade, u8 *dst, const u32 *spread, u32 noise)
	cnop	0,4
strip_loop:
	movem.l	d2-d7/a2-a5,-(sp)
	movem.l	44(sp),d7/a0-a3
	move.l	64(sp),d5		; four and four dither steps
	move.l	d5,d6
	eor.l	#$02020202,d6
	moveq	#0,d0
	moveq	#0,d1
	subq.w	#1,d7
.byte:	moveq	#0,d2
	moveq	#3,d4
.p1:	move.b	(a0)+,d0
	move.b	(a1,d0.w),d1
	add.b	d5,d1
	ror.l	#8,d5
	add.l	d2,d2
	or.l	(a3,d1.w*4),d2
	add.b	d1,d1
	addx.b	d3,d3
	dbf	d4,.p1
	moveq	#3,d4
.p2:	move.b	(a0)+,d0
	move.b	(a1,d0.w),d1
	add.b	d6,d1
	ror.l	#8,d6
	add.l	d2,d2
	or.l	(a3,d1.w*4),d2
	add.b	d1,d1
	addx.b	d3,d3
	dbf	d4,.p2
	move.b	d2,(a2)
	lsr.l	#8,d2
	move.b	d2,48(a2)
	lsr.w	#8,d2
	move.b	d2,96(a2)
	swap	d2
	move.b	d2,144(a2)
	move.b	d3,192(a2)
	addq.l	#1,a2
	dbf	d7,.byte
	movem.l	(sp)+,d2-d7/a2-a5
	rts

; software interrupt: one frame, below the blitter's and the picture's interrupts
lev1:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	#4,$dff09c
	move.w	#4,$dff09c
	jsr	frame
	movem.l	(sp)+,d0-d1/a0-a1
	rte

; the next line of a rim: outside & ~hole | inside. blitq: count, then A, B, C, D of each
blit_next:
	move.l	a2,-(sp)
	lea	blitq,a0
	tst.l	(a0)
	beq.s	.none
	subq.l	#1,(a0)
	move.l	4(a0),a1
	lea	$dff000,a2
	move.l	(a1)+,$50(a2)
	move.l	(a1)+,$4c(a2)
	move.l	(a1)+,$48(a2)
	move.l	(a1)+,$54(a2)
	move.l	a1,4(a0)
	move.w	#5<<6|24,$58(a2)
.none:	move.l	(sp)+,a2
	rts
	section	.bss,bss
	cnop	0,4
blitq:	ds.l	2
