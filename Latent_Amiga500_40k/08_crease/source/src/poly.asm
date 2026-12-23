; CREASE drawing kernels: closed polygon loops drawn with the blitter's line mode for area filling,
; and the per-line Copper columns of the Miura sheet. C ABI: args on the stack, d0/d1/a0/a1 scratch.

	xdef	xpoly
	xdef	poly_setup
	xdef	sheet_lines
	xdef	poly_stride
	xdef	mixr
	xdef	movie_points

	section	.text,code

; void poly_setup(void): the blitter registers that stay the same for a run of xpoly() calls
poly_setup:
	move.l	a2,-(sp)
	lea	$dff000,a2
	tst.w	$02(a2)
.w:	btst	#6,$02(a2)
	bne.s	.w
	move.l	#$ffff8000,$72(a2)	; BLTBDAT = $ffff (solid), BLTADAT = $8000
	moveq	#-1,d0
	move.l	d0,$44(a2)		; first and last word masks
	move.w	poly_stride,d0
	move.w	d0,$60(a2)		; BLTCMOD
	move.w	d0,$66(a2)		; BLTDMOD
	move.l	(sp)+,a2
	rts

; void xpoly(u8 *plane, const s16 *pts, u16 n): XOR the outline of the closed loop pts (x, y words)
; into a plane, one dot per raster line and edge, ready for an exclusive area fill. The first dot of
; each edge is XORed away, so an edge covers the lines y0+1..y1 whatever its slope and direction.
xpoly:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a0
	move.l	52(sp),a1
	move.w	58(sp),d7
	lea	$dff000,a5
	move.w	poly_stride,a4
	move.w	d7,d0
	lsl.w	#2,d0
	move.w	-4(a1,d0.w),a2		; the last point closes the loop
	move.w	-2(a1,d0.w),a3
	subq.w	#1,d7
.edge:	move.w	a2,d0
	move.w	a3,d1
	move.w	(a1)+,d2
	move.w	(a1)+,d3
	move.w	d2,a2
	move.w	d3,a3
	cmp.w	d1,d3
	beq.w	.next			; horizontal: nothing to do for the fill
	bgt.s	.down
	exg	d0,d2
	exg	d1,d3
.down:	sub.w	d0,d2			; dx
	sub.w	d1,d3			; dy > 0
	moveq	#3,d4			; LINE, one dot per raster line
	tst.w	d2
	bpl.s	.right
	neg.w	d2
	cmp.w	d3,d2
	bge.s	.xl
	moveq	#$0b,d4			; mostly down, sometimes left
	exg	d2,d3
	bra.s	.oct
.xl:	moveq	#$17,d4			; mostly left, sometimes down
	bra.s	.oct
.right:	cmp.w	d3,d2
	bge.s	.xr
	exg	d2,d3			; mostly down, sometimes right
	bra.s	.oct
.xr:	moveq	#$13,d4			; mostly right, sometimes down
.oct:	add.w	d3,d3			; d2 = long side, d3 = short side
	add.w	d3,d3
	move.w	d3,d6
	sub.w	d2,d6
	sub.w	d2,d6			; 4 short - 2 long
	bpl.s	.pos
	or.w	#$40,d4			; SIGN
.pos:	move.w	a4,d5
	muls.w	d5,d1			; signed: an edge may start in the spare row above
	move.l	a0,a6
	add.l	d1,a6
	move.w	d0,d5
	lsr.w	#3,d5
	add.w	d5,a6
	moveq	#15,d5
	and.w	d0,d5
	ror.w	#4,d5
	or.w	#$0b4a,d5		; A, C, D on; D = A xor C
	not.w	d0
.wb:	btst	#6,$02(a5)
	bne.s	.wb
	bchg	d0,(a6)			; the first dot cancels
	move.w	d5,$40(a5)
	move.w	d4,$42(a5)
	move.w	d3,$62(a5)		; BLTBMOD
	move.w	d6,$52(a5)		; BLTAPTL
	sub.w	d2,d6
	sub.w	d2,d6
	move.w	d6,$64(a5)		; BLTAMOD
	move.l	a6,$48(a5)
	move.l	a6,$54(a5)
	addq.w	#1,d2
	lsl.w	#6,d2
	addq.w	#2,d2
	move.w	d2,$58(a5)
.next:	dbf	d7,.edge
	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void sheet_lines(const SheetArgs *a): one record per raster line in a fixed-layout Copper list
; (28 bytes: WAIT, two plane pointer low words, COLOR00-03). About 200 cycles a line.
;  0 cop (first value word)   4 rowptr (256 words, by the high byte of the row counter)
;  8 wave1  12 wave2 (signed bytes, one per line: how far the paper leans; the sum fits a byte)
; 16 step (256 words, centred: row counter steps by slope)
; 20 cols (records of 4 words for each 8 steps of slope, centred; odd lines use the next record: dither)
; 24 row counter (word)   26 pairs of lines (word)
sheet_lines:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a0
	move.w	24(a0),d0
	move.w	26(a0),d5
	movem.l	(a0),a1-a6		; a1 cop, a2 rowptr, a3 wave1, a4 wave2, a5 step, a6 cols
	move.w	#66*60,d6		; distance of the two planes
	moveq	#-8,d7
	subq.w	#2,sp
	moveq	#0,d2
	subq.w	#1,d5
.pair:	move.b	(a3)+,d4
	add.b	(a4)+,d4
	ext.w	d4
	move.w	d4,d3
	add.w	d4,d4
	add.w	(a5,d4.w),d0
	move.w	d0,(sp)
	move.b	(sp),d2
	move.w	d2,d4
	add.w	d4,d4
	move.w	(a2,d4.w),d4
	move.w	d4,(a1)
	add.w	d6,d4
	move.w	d4,4(a1)
	and.w	d7,d3
	lea	(a6,d3.w),a0
	move.w	(a0)+,8(a1)
	move.w	(a0)+,12(a1)
	move.w	(a0)+,16(a1)
	move.w	(a0)+,20(a1)
	move.b	(a3)+,d4
	add.b	(a4)+,d4
	ext.w	d4
	move.w	d4,d3
	add.w	d4,d4
	add.w	(a5,d4.w),d0
	move.w	d0,(sp)
	move.b	(sp),d2
	move.w	d2,d4
	add.w	d4,d4
	move.w	(a2,d4.w),d4
	move.w	d4,28(a1)
	add.w	d6,d4
	move.w	d4,32(a1)
	and.w	d7,d3
	lea	8(a6,d3.w),a0
	move.w	(a0)+,36(a1)
	move.w	(a0)+,40(a1)
	move.w	(a0)+,44(a1)
	move.w	(a0),48(a1)
	lea	56(a1),a1
	dbf	d5,.pair
	addq.l	#2,sp
	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void sheet_cols(u16 *d, const u16 *ramp0, const u16 *ramp1, u16 n): n records of four colours,
; two from each ramp (warm side, cool side) with the offsets in ramp0/1 already applied by the caller:
; ramp0 points at the pair of ramps for colours 0/2, ramp1 for 1/3 (see p_sheet.c)
	xdef	sheet_cols
sheet_cols:
	movem.l	d2/a2-a4,-(sp)
	move.l	20(sp),a0
	move.l	24(sp),a1
	movem.l	(a1),a1-a4
	move.w	30(sp),d0
	subq.w	#1,d0
.l:	move.w	(a1)+,(a0)+
	move.w	(a2)+,(a0)+
	move.w	(a3)+,(a0)+
	move.w	(a4)+,(a0)+
	dbf	d0,.l
	movem.l	(sp)+,d2/a2-a4
	rts

; u16 mixr(u16 a, u16 b, u16 t, u16 round_rb, u16 round_g): a + (b - a) * t / 256 per 4-bit channel
mixr:	movem.l	d2-d6,-(sp)
	move.w	26(sp),d1		; a
	move.w	30(sp),d2		; b
	move.w	34(sp),d3		; t
	move.w	#$0f0f,d6
	move.w	d1,d4			; red and blue together do not fit: one channel at a time
	and.w	#$0f00,d4
	move.w	d2,d5
	and.w	#$0f00,d5
	sub.w	d4,d5
	asr.w	#4,d5
	muls.w	d3,d5
	asr.l	#4,d5
	add.w	d5,d4
	add.w	38(sp),d4
	move.w	d4,d0
	and.w	#$0f00,d0
	move.w	d1,d4
	and.w	#$00f0,d4
	move.w	d2,d5
	and.w	#$00f0,d5
	sub.w	d4,d5
	lsl.w	#4,d4
	muls.w	d3,d5
	asr.l	#4,d5
	add.w	d5,d4
	add.w	42(sp),d4
	lsr.w	#4,d4
	and.w	#$00f0,d4
	or.w	d4,d0
	moveq	#15,d4
	and.w	d4,d1
	and.w	d4,d2
	sub.w	d1,d2
	lsl.w	#8,d1
	muls.w	d3,d2
	add.w	d2,d1
	add.w	38(sp),d1
	lsr.w	#8,d1
	and.w	d4,d1
	or.w	d1,d0
	movem.l	(sp)+,d2-d6
	rts

; const u8 *movie_points(Pt *d, const u8 *s, u16 n, const s16 *m, s16 *xrange): turn and scale n signed
; byte points; m: cos, sin (Q14 with the scale in it), centre x, y; xrange: smallest and largest x so far
movie_points:
	movem.l	d2-d7/a2-a3,-(sp)
	move.l	36(sp),a1
	move.l	40(sp),a0
	move.w	46(sp),d7
	move.l	48(sp),a2
	move.l	52(sp),a3
	movem.w	(a2),d2-d5		; cos, sin, cx, cy
	swap	d4
	move.w	#$8000,d4		; rounding
	swap	d5
	move.w	#$8000,d5
	subq.w	#1,d7
.p:	move.b	(a0)+,d0
	ext.w	d0
	add.w	d0,d0
	add.w	d0,d0
	move.b	(a0)+,d1
	ext.w	d1
	add.w	d1,d1
	add.w	d1,d1
	move.w	d0,d6
	muls.w	d2,d0			; x cos
	muls.w	d3,d6			; x sin
	move.w	d1,a2
	muls.w	d3,d1			; y sin
	sub.l	d1,d0
	add.l	d4,d0
	swap	d0
	move.w	d0,(a1)+
	cmp.w	(a3),d0
	bge.s	.nl
	move.w	d0,(a3)
.nl:	cmp.w	2(a3),d0
	ble.s	.nr
	move.w	d0,2(a3)
.nr:	move.w	a2,d1
	muls.w	d2,d1			; y cos
	add.l	d1,d6
	add.l	d5,d6
	swap	d6
	move.w	d6,(a1)+
	dbf	d7,.p
	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a3
	rts

	section	.bss,bss
poly_stride:	ds.w	1
