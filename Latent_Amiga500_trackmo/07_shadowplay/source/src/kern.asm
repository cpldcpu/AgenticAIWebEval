; SHADOWPLAY kernels
	xdef	bl_lines48,bl_clear,bl_fill,copy_longs,shade,water_rows,sprite_copy,rows_run
	section	.text,code

WAITB	macro
	tst.b	$002(a1)
.w\@:	btst	#6,$002(a1)
	bne.s	.w\@
	endm

; void bl_lines(u8 *plane, const s16 *xyxy, u32 n, u32 xor)
; Blitter lines in one plane, 40 bytes a row. xor=0: solid lines (or). xor=1: one dot a row for
; the fill, rows (y0, y1]. The next line is worked out while the blitter draws this one.
BLINES	macro
\1:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a2
	move.l	44(sp),a3
	move.w	50(sp),d7
	move.l	52(sp),d6
	lea	$dff000,a1
	WAITB
	move.w	#\2,$060(a1)
	move.w	#\2,$066(a1)
	move.l	#$ffff8000,$072(a1)
	move.l	#$ffffffff,$044(a1)
	move.w	#$0bca,a4		; D = A ? B : C
	tst.w	d6
	beq.s	.go\@
	move.w	#$0b4a,a4
.go\@:	subq.w	#1,d7
	bmi	.done\@
.seg\@:	movem.w	(a3)+,d0-d3
	cmp.w	d1,d3
	bgt.s	.down\@
	bne.s	.swap\@
	tst.w	d6			; flat edges have no dot in a fill
	bne	.next\@
.swap\@:	exg	d0,d2
	exg	d1,d3
.down\@:	sub.w	d1,d3
	sub.w	d0,d2
	moveq	#1,d4
	tst.w	d6
	beq.s	.nosing\@
	moveq	#3,d4
.nosing\@:
	tst.w	d2
	bpl.s	.right\@
	neg.w	d2
	addq.w	#4,d4
.right\@:	cmp.w	d2,d3
	bgt.s	.ymaj\@
	or.w	#$10,d4
	bra.s	.oct\@
.ymaj\@:	exg	d2,d3
	btst	#2,d4
	beq.s	.oct\@
	eor.w	#$0c,d4
.oct\@:	add.w	d3,d3
	add.w	d3,d3
	add.w	d2,d2
	move.w	d3,d5
	sub.w	d2,d5
	bpl.s	.pos\@
	or.w	#$40,d4
.pos\@:	mulu	#\2,d1
	lea	(a2,d1.w),a0
	move.w	d0,d1
	lsr.w	#3,d1
	add.w	d1,a0			; the byte of x0
	move.w	d0,d1
	not.w	d1
	and.w	#15,d0
	ror.w	#4,d0
	add.w	a4,d0
	WAITB
	tst.w	d6
	beq.s	.keep\@
	bchg	d1,(a0)			; the blitter always plots the first dot: cancel it
.keep\@:	move.w	d0,$040(a1)
	move.w	d4,$042(a1)
	move.w	d3,$062(a1)
	ext.l	d5
	move.l	d5,$050(a1)
	sub.w	d2,d5
	move.w	d5,$064(a1)
	move.l	a0,$048(a1)		; the blitter ignores bit 0
	move.l	a0,$054(a1)
	lsl.w	#5,d2
	add.w	#$42,d2
	move.w	d2,$058(a1)
.next\@:	dbra	d7,.seg\@
.done\@:	movem.l	(sp)+,d2-d7/a2-a4
	rts
	endm
	BLINES	bl_lines48,48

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

; void copy_longs(const void *src, void *dst, u32 n): n is a multiple of 8
copy_longs:
	move.l	4(sp),a0
	move.l	8(sp),a1
	move.l	12(sp),d0
	lsr.l	#3,d0
	subq.w	#1,d0
.c:	rept	8
	move.l	(a0)+,(a1)+
	endr
	dbra	d0,.c
	rts

; const u8 *shade(u8 *plane, const u8 *s, u32 contours): the outline from its packed form, 48 bytes a row,
; one dot a row for the fill
shade:	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a2
	move.l	44(sp),a3
	lea	$dff000,a1
	WAITB
	move.w	#48,$060(a1)
	move.w	#48,$066(a1)
	move.l	#$ffff8000,$072(a1)
	move.l	#$ffffffff,$044(a1)
	subq.w	#1,50(sp)
	bmi	.end
.cont:	move.w	(a3)+,d7
	movem.w	(a3)+,d0-d1
	subq.w	#1,d7
.seg:	move.b	(a3)+,d2
	ext.w	d2
	move.b	(a3)+,d3
	ext.w	d3
	beq.s	.flat
	bmi.s	.up
	move.w	d0,d4
	move.w	d1,d5
	add.w	d2,d0
	add.w	d3,d1
	bra.s	.go
.flat:	add.w	d2,d0
	dbra	d7,.seg
	bra	.next
.up:	add.w	d2,d0
	add.w	d3,d1
	move.w	d0,d4
	move.w	d1,d5
	neg.w	d2
	neg.w	d3
.go:	moveq	#3,d6
	tst.w	d2
	bpl.s	.right
	neg.w	d2
	moveq	#7,d6
.right:	cmp.w	d2,d3
	bgt.s	.ymaj
	or.w	#$10,d6
	bra.s	.oct
.ymaj:	exg	d2,d3
	btst	#2,d6
	beq.s	.oct
	eor.w	#$0c,d6
.oct:	move.w	d5,a0
	add.w	d5,d5
	add.w	a0,d5
	lsl.w	#4,d5
	lea	(a2,d5.w),a0
	move.w	d4,d5
	lsr.w	#3,d5
	add.w	d5,a0
	add.w	d3,d3
	add.w	d3,d3
	add.w	d2,d2
	move.w	d3,d5
	sub.w	d2,d5
	bpl.s	.pos
	or.w	#$40,d6
.pos:	ext.l	d5
	move.l	d5,a4
	move.w	d4,d5
	not.w	d5
	ror.w	#4,d4
	and.w	#$f000,d4
	add.w	#$0b4a,d4
	WAITB
	bchg	d5,(a0)
	move.w	d4,$040(a1)
	move.w	d6,$042(a1)
	move.w	d3,$062(a1)
	move.l	a4,$050(a1)
	sub.w	d2,a4
	move.w	a4,$064(a1)
	move.l	a0,$048(a1)
	move.l	a0,$054(a1)
	lsl.w	#5,d2
	add.w	#$42,d2
	move.w	d2,$058(a1)
	dbra	d7,.seg
.next:	subq.w	#1,50(sp)
	bpl	.cont
.end:	move.l	a3,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts

; void water_rows(u16 *line, const s8 *shake, u32 x, u32 n): delay and modulo of each row of the water
LSIZE	equ	72
water_rows:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.l	20(sp),a1
	move.w	26(sp),d1
	move.w	30(sp),d4
	subq.w	#1,d4
	moveq	#0,d3
.w:	move.b	(a1)+,d0
	ext.w	d0
	add.w	d1,d0
	move.w	d0,d2
	neg.w	d2
	and.w	#15,d2
	add.w	d2,d0
	lsr.w	#3,d0
	lsl.w	#4,d2
	move.w	d2,10(a0)
	move.w	d0,d2
	sub.w	d3,d2
	sub.w	#186,d2
	move.w	d2,70-LSIZE(a0)
	move.w	d0,d3
	lea	LSIZE(a0),a0
	dbra	d4,.w
	movem.l	(sp)+,d2-d4
	rts

; void rows_run(u16 *line0, const u8 *rows, const u16 *offset, const s8 *shake, u32 x): any row of the city on
; any pair of lines, shifted: 128 pairs
rows_run:
	movem.l	d2-d7/a2-a3,-(sp)
	movem.l	36(sp),a0-a3
	move.w	54(sp),d6
	moveq	#127,d7
	moveq	#0,d4
	moveq	#15,d5
.r:	moveq	#0,d0
	move.b	(a1)+,d0
	add.w	d0,d0
	move.w	(a2,d0.w),d0
	move.b	(a3)+,d1
	ext.w	d1
	add.w	d6,d1
	move.w	d1,d2
	neg.w	d2
	and.w	d5,d2
	add.w	d2,d1
	lsr.w	#3,d1
	lsl.w	#4,d2
	move.w	d2,10(a0)
	add.w	d1,d0
	move.w	d0,d3
	sub.w	d4,d3
	sub.w	#186,d3
	move.w	d3,-2(a0)
	move.w	d0,d4
	lea	144(a0),a0
	dbra	d7,.r
	movem.l	(sp)+,d2-d7/a2-a3
	rts

; void sprite_copy(const void *src, void *dst): six sprites of 84 rows, 4 bytes of header before each
sprite_copy:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a0
	move.l	44(sp),a1
	addq.l	#4,a1
	moveq	#5,d7
.s:
OFS	set	0
	rept	9
	movem.l	(a0)+,d0-d6/a2-a3
	movem.l	d0-d6/a2-a3,OFS(a1)
OFS	set	OFS+36
	endr
	movem.l	(a0)+,d0-d2
	movem.l	d0-d2,OFS(a1)
	lea	344(a1),a1
	dbra	d7,.s
	movem.l	(sp)+,d2-d7/a2-a4
	rts

	include	"lz_unpack.i"
