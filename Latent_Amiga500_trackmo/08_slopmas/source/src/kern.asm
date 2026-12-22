; MERRY SLOPMAS kernels. C ABI: longs on the stack, d0/d1/a0/a1 scratch.
	xdef	edge_prepare,edge_run,ground_rows,bl_clear,bl_fill,sand,fire_rows,cane_rows,copy_longs
	section	.text,code

WAITB	macro
	tst.b	$002(a1)
.w\@:	btst	#6,$002(a1)
	bne.s	.w\@
	endm


; void sand(u8 *plane, u8 *solid, u16 *grains, u32 n, const u16 *births, u32 random) -> how many came to rest
; A grain is the offset of its byte and the number of its bit. It falls two rows, or one, or slides to a free side;
; if there is none it stays, becomes solid for the others, and a new one starts at the top.
sand:	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a1		; plane
	move.l	44(sp),a2		; solid
	move.l	48(sp),a0		; grains
	move.w	54(sp),d7
	move.l	56(sp),a4		; births: offset, bit
	move.l	60(sp),d4		; random
	moveq	#0,d6
	subq.w	#1,d7
.g:	move.w	(a0)+,d0
	move.w	(a0)+,d1
	btst	d1,40(a2,d0.w)
	bne.s	.slide
	bclr	d1,(a1,d0.w)
	btst	d1,80(a2,d0.w)
	bne.s	.one
	add.w	#40,d0
.one:	add.w	#40,d0
	bset	d1,(a1,d0.w)
	move.w	d0,-4(a0)
	dbra	d7,.g
	bra.s	.end
.slide:	ror.l	#1,d4
	bmi.s	.rl
	bsr.s	.left
	bsr.s	.right
	bra.s	.rest
.rl:	bsr.s	.right
	bsr.s	.left
.rest:	bset	d1,(a2,d0.w)		; it stays
	bset	d1,(a1,d0.w)
	move.w	d6,d2
	add.w	d6,d2
	add.w	d2,d2
	move.l	(a4,d2.w),-4(a0)
	addq.w	#1,d6
	dbra	d7,.g
.end:	move.l	d6,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts
.left:	move.w	d0,d3
	move.w	d1,d2
	addq.w	#1,d2
	btst	#3,d2
	beq.s	.try
	moveq	#0,d2
	subq.w	#1,d3
	bra.s	.try
.right:	move.w	d0,d3
	move.w	d1,d2
	subq.w	#1,d2
	bpl.s	.try
	moveq	#7,d2
	addq.w	#1,d3
.try:	btst	d2,40(a2,d3.w)
	bne.s	.no
	bclr	d1,(a1,d0.w)
	add.w	#40,d3
	bset	d2,(a1,d3.w)
	move.w	d3,-4(a0)
	move.w	d2,-2(a0)
	addq.l	#4,sp			; done with this grain
	dbra	d7,.g
	bra.s	.end
.no:	rts

; void fire_rows(u8 *cells, u8 *out, u32 rows, const u8 *cool, const u32 *c2p)
; 40 cells a row and 2 spare bytes. A cell becomes the cooled mean of three below it and one below those. A cell and its left
; neighbour make an index into c2p, two cells one byte in each of four planes; out: rows of 20 bytes, plane after plane.
fire_rows:
	movem.l	d2-d7/a2-a3,-(sp)
	movem.l	36(sp),a0-a1
	move.w	46(sp),d7
	movem.l	48(sp),a2-a3
	subq.w	#1,d7
	moveq	#0,d0
CELL	macro					; \1: result register
	moveq	#0,\1
	move.b	41(a0),\1
	move.b	42(a0),d0
	add.w	d0,\1
	move.b	43(a0),d0
	add.w	d0,\1
	move.b	84(a0),d0
	add.w	d0,\1
	move.b	(a2,\1.w),\1
	move.b	\1,(a0)+
	endm
.row:	moveq	#19,d6
	moveq	#0,d3
.byte:	CELL	d1
	and.w	#$f0,d3
	move.w	d1,d5
	lsr.w	#4,d5
	or.w	d3,d5
	add.w	d5,d5
	add.w	d5,d5
	move.l	(a3,d5.w),d4
	lsl.l	#4,d4
	CELL	d3
	and.w	#$f0,d1
	move.w	d3,d5
	lsr.w	#4,d5
	or.w	d1,d5
	add.w	d5,d5
	add.w	d5,d5
	or.l	(a3,d5.w),d4
	move.b	d4,60(a1)
	lsr.w	#8,d4
	move.b	d4,40(a1)
	swap	d4
	move.b	d4,20(a1)
	lsr.w	#8,d4
	move.b	d4,(a1)+
	dbra	d6,.byte
	addq.l	#2,a0
	lea	60(a1),a1
	dbra	d7,.row
	movem.l	(sp)+,d2-d7/a2-a3
	rts

; void cane_rows(u16 *cop, sway, turns, place, u32 phase, u32 step, and the last five for the second stick)
; 208 Copper lines of 32 bytes: wait, scroll, low words of the pointers 1 3 5 and 2 4, a colour. A line shows the stick at
; another turn (high word of the phase) and place: `place` turns four times x into scroll and byte offset.
cane_rows:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0-a2/a5
	movem.l	64(sp),d4-d5
	movem.l	72(sp),a3-a4/a6
	movem.l	84(sp),d6-d7
	move.w	#25,-(sp)
CANE	macro					; \1: byte offset of the line
	move.w	(a1)+,d0
	move.l	(a5,d0.w),d1
	move.w	(a3)+,d0
	move.l	(a6,d0.w),d2
	move.l	d1,d0
	or.l	d2,d0
	swap	d0
	move.w	d0,\1+6(a0)
	add.l	d5,d4
	move.l	d4,d3
	swap	d3
	and.w	#62,d3
	add.w	(a2,d3.w),d1
	move.w	d1,\1+10(a0)
	add.w	#104,d1
	move.w	d1,\1+14(a0)
	add.w	#104,d1
	move.w	d1,\1+18(a0)
	add.l	d7,d6
	move.l	d6,d3
	swap	d3
	and.w	#62,d3
	add.w	(a4,d3.w),d2
	move.w	d2,\1+22(a0)
	add.w	#104,d2
	move.w	d2,\1+26(a0)
	endm
.l:	CANE	0
	CANE	32
	CANE	64
	CANE	96
	CANE	128
	CANE	160
	CANE	192
	CANE	224
	lea	256(a0),a0
	subq.w	#1,(sp)
	bpl	.l
	addq.l	#2,sp
	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void copy_longs(const void *src, void *dst, u32 n)
copy_longs:
	move.l	4(sp),a0
	move.l	8(sp),a1
	move.l	12(sp),d0
	bra.s	.in
.l:	move.l	(a0)+,(a1)+
.in:	dbra	d0,.l
	rts

; void edge_prepare(const s16 *xyxy, u16 *rec, u32 n)
; Edges for a fill, one dot a row, rows (y0, y1], 40 bytes a row, worked out beforehand. A record of 16 bytes: offset of the
; first byte, number of its bit, BLTCON0, BLTCON1, BLTBMOD, BLTAMOD, BLTAPTL, BLTSIZE.
edge_prepare:
	movem.l	d2-d7/a2,-(sp)
	movem.l	32(sp),a0-a1
	move.w	42(sp),d7
	bra	.next
.seg:	movem.w	(a0)+,d0-d3
	cmp.w	d1,d3
	bgt.s	.down
	exg	d0,d2
	exg	d1,d3
.down:	sub.w	d1,d3
	sub.w	d0,d2
	moveq	#3,d4
	tst.w	d2
	bpl.s	.right
	neg.w	d2
	addq.w	#4,d4
.right:	cmp.w	d2,d3
	bgt.s	.ymaj
	or.w	#$10,d4
	bra.s	.oct
.ymaj:	exg	d2,d3
	btst	#2,d4
	beq.s	.oct
	eor.w	#$0c,d4
.oct:	add.w	d3,d3
	add.w	d3,d3
	add.w	d2,d2
	move.w	d3,d5
	sub.w	d2,d5
	bpl.s	.pos
	or.w	#$40,d4
.pos:	mulu	#40,d1
	move.w	d0,d6
	lsr.w	#3,d6
	add.w	d6,d1
	move.w	d1,(a1)+
	move.w	d0,d1
	not.w	d1
	and.w	#7,d1
	move.w	d1,(a1)+
	and.w	#15,d0
	ror.w	#4,d0
	add.w	#$0b4a,d0
	move.w	d0,(a1)+
	move.w	d4,(a1)+
	move.w	d3,(a1)+
	move.w	d5,d0
	sub.w	d2,d0
	move.w	d0,(a1)+
	move.w	d5,(a1)+
	lsl.w	#5,d2
	add.w	#$42,d2
	move.w	d2,(a1)+
.next:	dbra	d7,.seg
	movem.l	(sp)+,d2-d7/a2
	rts

; void edge_run(u8 *plane, const u16 *rec, u32 n)
edge_run:
	movem.l	d2-d7/a2-a4,-(sp)
	movem.l	40(sp),a2-a3
	move.w	50(sp),d7
	lea	$dff000,a1
	WAITB
	move.w	#40,$060(a1)
	move.w	#40,$066(a1)
	move.l	#$ffff8000,$072(a1)
	move.l	#$ffffffff,$044(a1)
	moveq	#6,d6
	lea	$058(a1),a4
	bra.s	.next
.seg:	movem.w	(a3)+,d0-d5		; offset, bit, con0, con1, bmod, amod
	lea	(a2,d0.w),a0
.w:	btst	d6,$002(a1)
	bne.s	.w
	bchg	d1,(a0)			; the blitter always plots the first dot: cancel it
	movem.w	d2-d3,$040(a1)
	movem.w	d4-d5,$062(a1)
	move.w	(a3)+,$052(a1)
	move.l	a0,$048(a1)		; the blitter ignores bit 0
	move.l	a0,$054(a1)
	move.w	(a3)+,(a4)
.next:	dbra	d7,.seg
	movem.l	(sp)+,d2-d7/a2-a4
	rts

; u16 *ground_rows(u16 *cop, u32 *x, u32 first, u32 wait, u32 n, u32 rows)
; n pairs of moving rows of the ground (366 bytes a row, 640 pixels round), all of them moved, `rows` of them written:
; wait, scroll, three pointers. Every pair is faster than the one above.
ground_rows:
	movem.l	d2-d7/a2-a5,-(sp)
	movem.l	44(sp),a0-a2
	move.l	56(sp),d6
	move.w	62(sp),d7
	move.w	66(sp),d5
	move.l	#32768,a3
	lea	$dff000,a5
	bra	.next
.row:	move.l	(a1),d0
	add.l	a3,d0
	cmp.l	#640<<16,d0
	blt.s	.in
	sub.l	#640<<16,d0
.in:	move.l	d0,(a1)+
	lea	10400(a3),a3
	subq.w	#1,d5
	bmi.s	.skip
	swap	d0
	moveq	#15,d1
	and.w	d0,d1
	eor.w	#15,d1
	lsl.w	#4,d1
	lsr.w	#4,d0
	add.w	d0,d0
	ext.l	d0
	add.l	a2,d0			; the first plane of this row
	move.l	d6,(a0)+
	move.w	#$102,(a0)+
	move.w	d1,(a0)+
	moveq	#122,d2
	move.w	#$0e6,d3
PLANE1	macro
	move.w	d3,(a0)+
	move.w	d0,(a0)+
	subq.w	#2,d3
	swap	d0
	move.w	d3,(a0)+
	move.w	d0,(a0)+
	swap	d0
	endm
	PLANE1
	add.l	d2,d0
	move.w	#$0ee,d3
	PLANE1
	add.l	d2,d0
	move.w	#$0f6,d3
	PLANE1
.skip:	add.l	#$02000000,d6
	lea	732(a2),a2
.next:	dbra	d7,.row
	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a5
	rts

; void bl_clear(void *dst, u32 modulo, u32 bltsize)
bl_clear:
	lea	$dff000,a1
	WAITB
	move.l	#$01000000,$040(a1)
	move.w	10(sp),$066(a1)
	move.l	4(sp),$054(a1)
	move.w	14(sp),$058(a1)
	rts

; void bl_fill(void *last_word, u32 modulo, u32 bltsize): exclusive fill, descending
bl_fill:
	lea	$dff000,a1
	WAITB
	move.l	#$ffffffff,$044(a1)
	move.l	#$09f00012,$040(a1)
	move.w	10(sp),$064(a1)
	move.w	10(sp),$066(a1)
	move.l	4(sp),$050(a1)
	move.l	4(sp),$054(a1)
	move.w	14(sp),$058(a1)
	rts


	include	"lz_unpack.i"
