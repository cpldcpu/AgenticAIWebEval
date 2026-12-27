; ONE TAKE kernels
	xdef	relight,relines,light_step,tiles_draw,copy_longs,rgb_make,repair
	section	.text,code

; void relight(u16 *cop, const u8 *p, const u8 *q, const u16 *ramp, u32 odd): the colours of every second patch in 34
; bands: ramp[p + q]. 144 bytes a band: eight lines with a wait, seven of them with four colours.
relight:
	movem.l	d7/a2-a3,-(sp)
	movem.l	16(sp),a0-a3
	moveq	#0,d0
	moveq	#28,d1
	moveq	#33,d7
	tst.l	32(sp)
	bne	.odd
HALF	macro
N	set	\1
	rept	14
CE	set	6+(N/4)*20+(N&3)*4
	move.b	N(a1),d0
	add.b	N(a2),d0
	move.w	(a3,d0.w),CE(a0)
N	set	N+2
	endr
	add.l	d1,a1
	add.l	d1,a2
	lea	144(a0),a0
	endm
.even:	HALF	0
	dbra	d7,.even
	movem.l	(sp)+,d7/a2-a3
	rts
.odd:	HALF	1
	dbra	d7,.odd
	movem.l	(sp)+,d7/a2-a3
	rts

; void relines(u16 *cop, u32 first): the raster lines of all the waits
relines:
	move.l	4(sp),a0
	move.l	8(sp),d0
	moveq	#33,d1
.r:
N	set	0
	rept	8
	move.b	d0,N(a0)
	addq.b	#1,d0
N	set	N+20
	endr
	lea	144(a0),a0
	dbra	d1,.r
	rts

; more bits: d5 the next bits from the top, d6 how many beyond 16 are left
FILL	macro
	bpl.s	.f\@
	moveq	#0,d0
	move.w	(a0)+,d0
	neg.w	d6
	lsl.l	d6,d0
	or.l	d0,d5
	neg.w	d6
	add.w	#16,d6
.f\@:
	endm
; whole words that were taken too early go back
GIVE	macro
	subq.l	#2,a0
	cmp.w	#16,d6
	blt.s	.g\@
	subq.l	#2,a0
.g\@:
	endm

; const u8 *light_step(const u8 *src, u8 *state, u8 *mid, u8 *out, const s8 *huff): one step of the light, 36 bands of 28.
; mid gets old + new, out twice new.
light_step:
	movem.l	d2-d7/a2-a4,-(sp)
	movem.l	40(sp),a0-a4
	move.l	(a0)+,d5
	moveq	#16,d6
	move.w	#36*28-1,d7
	moveq	#0,d1
.s:	move.l	d5,d0
	swap	d0
	lsr.w	#8,d0
	add.w	d0,d0
	move.b	1(a4,d0.w),d1
	move.b	(a4,d0.w),d2
	lsl.l	d1,d5
	sub.w	d1,d6
	FILL
	cmp.b	#64,d2
	beq.s	.esc
.have:	move.b	(a1),d3
	add.b	d3,d2
	move.b	d2,(a1)+
	add.b	d2,d3			; a table offset has to be even: neighbours round different ways
	moveq	#1,d4
	and.w	d7,d4
	add.b	d4,d3
	and.b	#$fe,d3
	move.b	d3,(a2)+
	add.b	d2,d2
	move.b	d2,(a3)+
	dbra	d7,.s
	GIVE
	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts
.esc:	move.l	d5,d2
	swap	d2
	lsr.w	#8,d2
	lsl.l	#8,d5
	subq.w	#8,d6
	FILL
	bra.s	.have

; const u8 *tiles_draw(const u8 *bits, u8 *screen, const u8 *tiles, u32 rows): the new tiles of some rows. A row: seven flags,
; a mask of four for every flag, 11 bits a tile. Screen: 28 bytes, four planes line by line.
tiles_draw:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a0
	move.l	44(sp),a4
	move.l	48(sp),a2
	move.l	(a0)+,d5
	moveq	#16,d6
	subq.w	#1,54(sp)
	bmi	.end
.row:	move.l	d5,d1
	lsl.l	#7,d5
	subq.w	#7,d6
	FILL
	and.l	#$fe000000,d1
	beq	.next
	moveq	#0,d3
	moveq	#6,d2
.group:	lsl.l	#4,d3
	add.l	d1,d1
	bcc.s	.none
	move.l	d5,d0
	rol.l	#4,d0
	and.w	#15,d0
	or.b	d0,d3
	lsl.l	#4,d5
	subq.w	#4,d6
	FILL
.none:	dbra	d2,.group
	lsl.l	#4,d3
	move.l	a4,a1
.col:	add.l	d3,d3
	bcs.s	.draw
	addq.l	#1,a1
	bra.s	.col
.draw:	move.l	d5,d0
	clr.w	d0
	swap	d0
	and.w	#$ffe0,d0
	lea	(a2,d0.l),a3
	moveq	#11,d0
	lsl.l	d0,d5
	sub.w	d0,d6
	FILL
	move.b	(a3)+,(a1)+
N	set	27
	rept	31
	move.b	(a3)+,N(a1)
N	set	N+28
	endr
	tst.l	d3
	bne	.col
.next:	lea	28*4*8(a4),a4
	subq.w	#1,54(sp)
	bpl	.row
.end:	GIVE
	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a4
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

; void rgb_make(const u8 *line, u16 *out, const u32 *codes, u8 *map, const u8 *near, u32 odd): the true colour of every second pixel of
; a HAM line, and for every pixel the nearest of the 16 colours. codes: for each of the 64 codes what it keeps of the colour and what it
; puts in. A colour: bits 4,3,2 are bit 0 of blue, red, green; 7,6,5 bit 1 ... near: two answers for each colour, taken like a chessboard
RGBLINE	macro
	moveq	#39,d7
	moveq	#0,d0
	move.w	d0,a3
.b\@:	move.b	(a0),d0
	move.b	40(a0),d1
	move.b	80(a0),d2
	move.b	120(a0),d3
	move.b	160(a0),d4
	move.b	200(a0),d5
	addq.l	#1,a0
	move.w	a3,a4
K	set	0
	rept	8
	moveq	#0,d6
	add.b	d5,d5
	addx.w	d6,d6
	add.b	d4,d4
	addx.w	d6,d6
	add.b	d3,d3
	addx.w	d6,d6
	add.b	d2,d2
	addx.w	d6,d6
	add.b	d1,d1
	addx.w	d6,d6
	add.b	d0,d0
	addx.w	d6,d6
	add.w	d6,d6
	add.w	d6,d6
	swap	d7
	move.w	a4,d7
	and.w	(a2,d6.w),d7
	or.w	2(a2,d6.w),d7
	move.w	d7,a4
	ifeq	K&1
	move.w	d7,(a1)+
	endc
	lsr.w	#1,d7
	move.b	((K+\1)&1)(a6,d7.w),(a5)+
	swap	d7
K	set	K+1
	endr
	move.w	a4,a3
	dbra	d7,.b\@
	movem.l	(sp)+,d2-d7/a2-a6
	rts
	endm
rgb_make:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0-a2/a5-a6
	tst.l	68(sp)
	bne	.odd
	RGBLINE	0
.odd:	RGBLINE	1

; void repair(u8 *screen, const u8 *rgb, const u8 *ends, const u32 *put, u32 x): behind the ball's right edge three pixels that
; modify blue, red and green bring the painting's colour back. screen, rgb: the start of the ball's first line; put: for each
; x & 15 a mask and eight ways to set three pixels, 64 bytes; x: the ball's left edge
repair:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0-a3
	move.l	64(sp),d7
	moveq	#63,d6
.line:	moveq	#0,d0
	move.b	(a2)+,d0
	add.w	d7,d0
	addq.w	#4,d0
	and.w	#$fffe,d0		; here the colour is right again
	move.w	(a1,d0.w),d1
	subq.w	#2,d0
	move.w	d0,d2
	and.w	#15,d2
	lsl.w	#6,d2
	lea	(a3,d2.w),a5
	lsr.w	#4,d0
	add.w	d0,d0
	lea	(a0,d0.w),a4
	move.l	32(a5),d4
	moveq	#$1c,d5
O	set	0
	rept	4
	move.w	d1,d2
	and.w	d5,d2
	ror.w	#3,d1
	move.l	O(a4),d3
	and.l	d4,d3
	or.l	(a5,d2.w),d3
	move.l	d3,O(a4)
O	set	O+40
	endr
	move.l	160(a4),d3		; codes 01, 10, 11: blue, red, green
	and.l	d4,d3
	or.l	20(a5),d3
	move.l	d3,160(a4)
	move.l	200(a4),d3
	and.l	d4,d3
	or.l	12(a5),d3
	move.l	d3,200(a4)
	lea	240(a0),a0
	lea	320(a1),a1
	dbra	d6,.line
	movem.l	(sp)+,d2-d7/a2-a6
	rts

	include	"lz_unpack.i"
