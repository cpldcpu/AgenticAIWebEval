; SWEEP kernels. C ABI: longs on the stack, d0/d1/a0/a1 scratch.
	xdef	rot3,bl_lines48,plot_persp,turn_axis,plot_cloud,plot_cloud2,bl_lines,bl_clear,bl_fill,kef_run,chk_row,chk_col,time_rows
	section	.text,code

WAITB	macro
	tst.b	$002(a1)
.w\@:	btst	#6,$002(a1)
	bne.s	.w\@
	endm

; void rot3(const s16 *xyz, const s16 *m9, s16 *out, u32 n): the full 2.14 matrix, x y z out
rot3:	movem.l	d2-d6/a2-a4,-(sp)
	move.l	36(sp),a0
	move.l	40(sp),a1
	move.l	44(sp),a2
	move.w	50(sp),d6
	subq.w	#1,d6
.p:	movem.w	(a0)+,d0-d2
	move.l	a1,a3
	moveq	#2,d5
.r:	move.w	(a3)+,d3
	muls	d0,d3
	move.w	(a3)+,d4
	muls	d1,d4
	add.l	d4,d3
	move.w	(a3)+,d4
	muls	d2,d4
	add.l	d4,d3
	add.l	d3,d3
	add.l	d3,d3
	swap	d3
	move.w	d3,(a2)+
	dbra	d5,.r
	dbra	d6,.p
	movem.l	(sp)+,d2-d6/a2-a4
	rts

; void plot_persp(const u16 *a, u32 na, const u16 *b, u32 nb, u8 *screen, const u16 *tab)
; One dot at a[i] + b[j] for every pair, seen in perspective; nb is a multiple of 4. The sum of two
; words is depth and place, and the tables hold every place at every depth: tab (its middle) gives
; the row's offset, the 64K after it the byte in the row and the bit. Screen: 256x256.
plot_persp:
	movem.l	d2-d5/a2-a5,-(sp)
	move.l	36(sp),a0
	move.w	42(sp),d5
	move.l	44(sp),a2
	move.w	50(sp),d4
	move.l	52(sp),a1
	move.l	56(sp),a4
	move.l	a4,a5
	add.l	#$10000,a5
	lsr.w	#2,d4
	subq.w	#1,d4
	subq.w	#1,d5
.a:	move.w	(a0)+,d2
	move.w	(a0)+,d3
	move.l	a2,a3
	move.w	d4,-(sp)
.b:	rept	4
	move.w	(a3)+,d1
	add.w	d2,d1
	move.w	(a3)+,d0
	add.w	d3,d0
	move.w	(a4,d0.w),d0
	or.b	(a5,d1.w),d0
	move.b	1(a5,d1.w),d1
	bset	d1,(a1,d0.w)
	endr
	dbra	d4,.b
	move.w	(sp)+,d4
	dbra	d5,.a
	movem.l	(sp)+,d2-d5/a2-a5
	rts

; void turn_axis(u32 *mid, s32 dx, s32 dy, s32 dz, u32 n)
; One column of a rotation as a table: entry k (-n..n) is k steps along an axis of the object, turned,
; as two packed words, x then y: the depth in the top six bits (4 pixels a level, near is positive),
; below it twice the place in half pixels. Such words can be added. dx, dy: half pixels a step, 16.16; dz: levels * 1024.
turn_axis:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a0
	move.l	a0,a1
	movem.l	36(sp),d1-d3
	move.w	50(sp),d7
	move.w	#$fc00,d6
	move.l	d1,a2
	move.l	#$8000,d0		; x
	move.l	d0,d1			; y
	move.l	#$2000000,d4		; z, half a level up
.k:	move.l	d4,d5
	swap	d5
	and.w	d6,d5
	swap	d0
	add.w	d0,d5
	add.w	d0,d5
	swap	d0
	move.w	d5,(a0)+
	neg.w	d5
	move.w	d5,(a1)
	move.l	d4,d5
	swap	d5
	and.w	d6,d5
	swap	d1
	add.w	d1,d5
	add.w	d1,d5
	swap	d1
	move.w	d5,(a0)+
	neg.w	d5
	move.w	d5,2(a1)
	subq.l	#4,a1
	add.l	a2,d0
	add.l	d2,d1
	add.l	d3,d4
	dbra	d7,.k
	movem.l	(sp)+,d2-d7/a2
	rts

; void plot_cloud(const s16 *pts, u32 n, u8 *screen, const u16 *tab, const u32 *tx, *ty, *tz)
; A rigid object: each point is three table offsets, and its turned place is the sum of the three
; entries. plot_cloud2 also draws the opposite of every point, for symmetrical objects.
DOT	macro					; \1: x word, y word
	move.w	(a4,\1.w),d0
	swap	\1
	or.b	(a5,\1.w),d0
	move.b	1(a5,\1.w),d1
	bset	d1,(a1,d0.w)
	endm
CLOUD	macro
\1:	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0
	move.w	54(sp),d6
	movem.l	56(sp),a1/a4
	movem.l	64(sp),a2/a3/a6
	move.l	a4,a5
	add.l	#$10000,a5
	move.l	#$fffefffe,d7		; a carry between the words must not make an odd index
	subq.w	#1,d6
.p\@:	movem.w	(a0)+,d0-d2
	move.l	(a2,d0.w),d3
	add.l	(a3,d1.w),d3
	add.l	(a6,d2.w),d3
	and.l	d7,d3
	ifne	\2
	move.l	d3,d4
	neg.l	d4
	and.l	d7,d4
	DOT	d4
	endc
	DOT	d3
	dbra	d6,.p\@
	movem.l	(sp)+,d2-d7/a2-a6
	rts
	endm
	CLOUD	plot_cloud,0
	CLOUD	plot_cloud2,1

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
	BLINES	bl_lines,40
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

; void kef_run(const KefX *x, const s16 *s1, const s16 *s2, u32 lines)
; One 3-plane line of memory (40 bytes a plane), shown on every raster line. Behind the beam, each
; line gets one more 33-pixel bar. s1 + s2 is an offset into x[], 12 bytes per position: the bar's
; bits (long+word mask, 3 x long+word), where they go, and the beam position that has passed them.
; It must stay well below 454 cycles a line, or a late start is never made up.
kef_run:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a4
	move.l	52(sp),a2
	move.l	56(sp),a3
	move.w	62(sp),d7
	subq.w	#1,d7
	lea	$dff006,a6
	move.w	#$100,d1
.top:	move.l	$dff004,d0		; line 43
	and.l	#$1ff00,d0
	cmp.l	#$2b00,d0
	bcs.s	.top			; later is fine too: never wait a whole field
	move.w	#$2c5c,d6		; line 44, just behind a bar at x = 0
.line:	move.w	(a2)+,d0
	add.w	(a3)+,d0
	lea	(a4,d0.w),a5
	move.l	(a5)+,a1
	move.l	(a5)+,a0
	move.w	(a5),d2
	add.w	d6,d2			; when the beam has passed it
	move.l	a0,a5
	move.l	(a1)+,d4
	move.w	(a1)+,d5
.beam:	move.w	(a6),d3
	sub.w	d2,d3
	bmi.s	.beam
	rept	2
	move.l	(a5),d0
	and.l	d4,d0
	or.l	(a1)+,d0
	move.l	d0,(a5)+
	move.w	(a5),d0
	and.w	d5,d0
	or.w	(a1)+,d0
	move.w	d0,(a5)
	lea	36(a5),a5
	endr
	move.l	(a5),d0
	and.l	d4,d0
	or.l	(a1)+,d0
	move.l	d0,(a5)+
	and.w	(a5),d5
	or.w	(a1)+,d5
	move.w	d5,(a5)
	add.w	d1,d6
	dbra	d7,.line
	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void chk_row(u16 *row, u32 phase, u32 step): 22 words of a chequer row, then 22 of its inverse.
; A pixel is bit 15 of the phase.
chk_row:
	movem.l	d2-d5/a2,-(sp)
	move.l	24(sp),a0
	move.w	30(sp),d0
	move.w	34(sp),d1
	lea	44(a0),a1
	moveq	#21,d5
.word:	rept	16
	move.w	d0,d2
	add.w	d2,d2
	addx.w	d3,d3
	add.w	d1,d0
	endr
	move.w	d3,(a0)+
	not.w	d3
	move.w	d3,(a1)+
	dbra	d5,.word
	movem.l	(sp)+,d2-d5/a2
	rts

; void chk_col(u16 *cop, u32 phase, u32 step, u32 ptr): 256 lines, 24 bytes apart (the second
; block 4 bytes further for the wait at line 256): ptr or ptr + 44 by the phase's bit 15
chk_col:
	movem.l	d2-d6,-(sp)
	move.l	24(sp),a0
	move.w	30(sp),d0
	move.w	34(sp),d1
	move.w	38(sp),d4
	moveq	#44,d3
	moveq	#0,d2
	moveq	#52,d5			; 212 lines = 53 * 4, then 44
.l1:
o	set	0
	rept	4
	add.w	d1,d0
	smi	d2
	and.w	d3,d2
	add.w	d4,d2
	move.w	d2,o(a0)
	clr.w	d2
o	set	o+24
	endr
	lea	96(a0),a0
	dbra	d5,.l1
	addq.l	#4,a0
	moveq	#10,d5
.l2:
o	set	0
	rept	4
	add.w	d1,d0
	smi	d2
	and.w	d3,d2
	add.w	d4,d2
	move.w	d2,o(a0)
	clr.w	d2
o	set	o+24
	endr
	lea	96(a0),a0
	dbra	d5,.l2
	movem.l	(sp)+,d2-d6
	rts

; void time_rows(u16 *cop, const u16 *lag, const u8 *frames, u32 lines, u32 rowbytes)
; lag[y]: byte offset of a 16-byte record: long plane 0, 3 colours. A copper row is 32 bytes: wait,
; pointers of plane 0 and 1, 3 colours. Rows are interleaved: plane 1 follows plane 0.
; An extra 4 bytes after the line-255 row (212 lines from line 44; the caller's window starts at y0).
time_rows:
	movem.l	d2-d6/a2-a4,-(sp)
	move.l	36(sp),a0
	move.l	40(sp),a2
	move.l	44(sp),a3
	move.w	50(sp),d6
	moveq	#0,d5
	move.w	54(sp),d5
	moveq	#0,d3			; row offset
	subq.w	#1,d6
.r:	move.w	(a2)+,d0
	lea	(a3,d0.w),a4
	move.l	(a4)+,d1
	add.l	d3,d1
	move.w	d1,10(a0)
	swap	d1
	move.w	d1,6(a0)
	swap	d1
	add.l	d5,d1
	move.w	d1,18(a0)
	swap	d1
	move.w	d1,14(a0)
	move.w	(a4)+,22(a0)
	move.w	(a4)+,26(a0)
	move.w	(a4)+,30(a0)
	add.l	d5,d3
	add.l	d5,d3
	lea	32(a0),a0
	dbra	d6,.r
	movem.l	(sp)+,d2-d6/a2-a4
	rts

	include	"lz_unpack.i"
