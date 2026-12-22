; COLOURFAST kernels. C ABI: longs on the stack, d0/d1/a0/a1 scratch.
	xdef	blit_next,blit_queue,lev3_install
	xref	vbl_interrupt
	xdef	map_run,roto_rows,span_clear,edge_span,span_clip,span_bands,tex_nodes,tex_cells,vine_rows,edge_rows,solid_run,ray_run,copy_longs
	section	.text,code

; u16 *map_run(const void *code, u16 *dst, const u32 *bases): eight rows of a map. The map is code:
; one MOVE.W d16(An),(A2)+ a texel, the address register picks the shade. bases: a0 a1 a3 a4 a5 a6
map_run:
	movem.l	d2/a2-a6,-(sp)
	move.l	28(sp),d2
	move.l	32(sp),a2
	move.l	36(sp),a0
	movem.l	(a0),a0/a1/a3-a6
	pea	.back(pc)
	move.l	d2,-(sp)
	rts
.back:	move.l	a2,d0
	movem.l	(sp)+,d2/a2-a6
	rts

; u16 *roto_rows(const void *code, u16 *dst, const u8 *tex, const u16 *starts, u32 n)
; Every row runs the same 80 moves from another start (a byte offset into the 128x128 tile)
roto_rows:
	movem.l	d2-d3/a2-a5,-(sp)
	move.l	28(sp),a3
	move.l	32(sp),a2
	move.l	36(sp),a4
	move.l	40(sp),a5
	move.w	46(sp),d3
	subq.w	#1,d3
	moveq	#0,d2
.r:	move.w	(a5)+,d2
	lea	(a4,d2.l),a0
	jsr	(a3)
	dbra	d3,.r
	move.l	a2,d0
	movem.l	(sp)+,d2-d3/a2-a5
	rts

; void span_clear(s16 (*lim)[2]): 64 rows, nothing in them
span_clear:
	move.l	4(sp),a0
	move.l	#80<<16,d0
	moveq	#15,d1
.l:	move.l	d0,(a0)+
	move.l	d0,(a0)+
	move.l	d0,(a0)+
	move.l	d0,(a0)+
	dbf	d1,.l
	rts

; void edge_span(s16 *lim, s32 x, s32 step, u32 n): an edge (16.16), one border of the span of every row
edge_span:
	move.l	4(sp),a0
	move.l	8(sp),d0
	move.l	12(sp),a1
	move.l	d2,-(sp)
	move.w	22(sp),d1
	subq.w	#1,d1
.l:	move.l	d0,d2
	swap	d2
	move.w	d2,(a0)
	addq.l	#4,a0
	add.l	a1,d0
	dbf	d1,.l
	move.l	(sp)+,d2
	rts

; void span_clip(s16 *lim, u32 n): borders into 0..80
span_clip:
	move.l	4(sp),a0
	move.w	10(sp),d1
	add.w	d1,d1
	subq.w	#1,d1
.l:	move.w	(a0)+,d0
	bpl.s	.a
	clr.w	-2(a0)
.a:	cmp.w	#80,d0
	ble.s	.b
	move.w	#80,-2(a0)
.b:	dbf	d1,.l
	rts

; void span_bands(const s16 *lim, u8 *out, u32 bands): first and last cell of 16 pixels in each 8 rows; first > last: none
span_bands:
	move.l	4(sp),a0
	move.l	8(sp),a1
	move.w	14(sp),d0
	movem.l	d2-d5,-(sp)
	move.w	d0,d5
	subq.w	#1,d5
.b:	moveq	#80,d0
	moveq	#0,d1
	moveq	#7,d4
.l:	move.w	(a0)+,d2
	move.w	(a0)+,d3
	cmp.w	d3,d2
	bge.s	.n
	cmp.w	d0,d2
	bge.s	.m
	move.w	d2,d0
.m:	cmp.w	d1,d3
	ble.s	.n
	move.w	d3,d1
.n:	dbf	d4,.l
	subq.w	#1,d1
	bpl.s	.o
	moveq	#0,d1
.o:	lsr.w	#4,d0
	lsr.w	#4,d1
	move.b	d0,(a1)+
	move.b	d1,(a1)+
	dbf	d5,.b
	movem.l	(sp)+,d2-d5
	rts

; void tex_nodes(const s16 *p, s16 *out, s32 num, u32 n, u32 c)
; p: dn, du, dv at the left border of the screen, their steps from one grid point to the next, low, tu,
; tv; starts at grid point c. u = num/dn*du >> 11 - tu, and v likewise
tex_nodes:
	movem.l	d2-d7/a2-a5,-(sp)
	move.l	44(sp),a0
	move.l	48(sp),a1
	move.l	52(sp),d7
	move.l	56(sp),d6
	subq.w	#1,d6
	move.w	62(sp),d5
	movem.w	(a0)+,d0-d2/a2-a4
	move.w	a2,d3
	muls	d5,d3
	add.w	d3,d0
	move.w	a3,d3
	muls	d5,d3
	add.w	d3,d1
	move.w	a4,d3
	muls	d5,d3
	add.w	d3,d2
	move.w	(a0)+,d5		; low
	move.w	(a0)+,a5		; tu
	move.w	(a0)+,a0		; tv
.l:	move.w	d0,d4
	cmp.w	d5,d4
	ble.s	.a
	move.w	d5,d4
.a:	move.l	d7,d3
	divs	d4,d3
	move.w	d3,d4
	muls	d1,d3
	lsl.l	#5,d3			; all of it modulo 256 texels, so nothing can overflow
	swap	d3
	sub.w	a5,d3
	move.w	d3,(a1)+
	muls	d2,d4
	lsl.l	#5,d4
	swap	d4
	sub.w	a0,d4
	move.w	d4,(a1)+
	add.w	a2,d0
	add.w	a3,d1
	add.w	a4,d2
	dbf	d6,.l
	movem.l	(sp)+,d2-d7/a2-a5
	rts

; void tex_cells(u16 *dst, const s16 *lim, const s16 *top, const s16 *bot, const u16 *tex, u32 x0, u32 cols)
; Eight rows of a textured face in cells of 16 pixels. top, bot: u, v (8.8) at the grid points above and
; below. Inside a cell every row walks the same way through the texture, so the way is written into
; sixteen instructions once and each row only enters them at another texel: 16 cycles a pixel
	rsreset
TB_U	rs.w	1
TB_V	rs.w	1
TB_UY	rs.w	1
TB_VY	rs.w	1
TB_ROW	rs.w	1
TB_COLS	rs.w	1
TB_A4	rs.l	2
TB_TEX	equ	84
TB_X0	equ	90
tex_cells:
	movem.l	d2-d7/a2-a6,-(sp)
	lea	-20(sp),sp
	move.l	68(sp),a6
	move.l	72(sp),a3
	move.l	76(sp),a4
	move.l	80(sp),a5
	move.w	94(sp),TB_COLS(sp)
.col:	movem.w	(a4),d0-d3
	movem.w	(a5),d4-d7
	move.w	d0,TB_U(sp)
	move.w	d1,TB_V(sp)
	sub.w	d4,d6			; to the right, along the bottom and the top
	sub.w	d5,d7
	sub.w	d0,d2
	sub.w	d1,d3
	sub.w	d0,d4			; down the left side
	sub.w	d1,d5
	asr.w	#1,d2
	asr.w	#1,d6
	add.w	d6,d2
	asr.w	#1,d3
	asr.w	#1,d7
	add.w	d7,d3
	asr.w	#4,d2			; the step to the right, in the middle of the cell
	asr.w	#4,d3
	asr.w	#3,d4			; and down
	asr.w	#3,d5
	movem.w	d4-d5,TB_UY(sp)
	asr.w	#1,d4			; the first row's centre
	add.w	d4,TB_U(sp)
	asr.w	#1,d5
	add.w	d5,TB_V(sp)
	movem.l	a4-a5,TB_A4(sp)
; the way: offsets from the first texel
	lea	texway+2(pc),a1
	move.w	#$80,d0			; v
	moveq	#0,d1			; u, whole
	move.w	d2,d4
	asr.w	#8,d4
	lsl.w	#8,d2			; du's fraction, on top
	move.w	#$8000,d5		; u's
	rept	16
	move.w	d0,d6
	clr.b	d6
	add.w	d1,d6
	add.w	d6,d6
	move.w	d6,(a1)+
	addq.l	#2,a1
	add.w	d3,d0
	add.w	d2,d5
	addx.w	d4,d1
	endr
	move.l	a3,a1
	movem.w	TB_U(sp),d2-d3/a4-a5		; u, v, their steps down
	move.w	TB_X0(sp),d0
	moveq	#16,d1
	moveq	#7,d4
.row:	move.w	(a1)+,d5
	move.w	(a1)+,d7
	sub.w	d0,d7
	ble.s	.next
	sub.w	d0,d5
	bpl.s	.l
	moveq	#0,d5
	bra.s	.m
.l:	cmp.w	d1,d5
	bge.s	.next
.m:	cmp.w	d5,d7
	ble.s	.next
	move.w	d3,d6
	clr.b	d6
	move.w	d2,d1
	asr.w	#8,d1
	add.w	d1,d6
	moveq	#16,d1
	ext.l	d6
	add.l	d6,d6
	move.l	TB_TEX(sp),a0
	add.l	d6,a0
	add.w	d5,d5
	lea	(a6,d5.w),a2
	add.w	d5,d5
	cmp.w	d1,d7
	bge.s	.whole
	add.w	d7,d7
	add.w	d7,d7
	lea	texway(pc,d7.w),a3
	move.w	#$4e75,(a3)
	jsr	texway(pc,d5.w)
	move.w	#$34e8,(a3)
	bra.s	.next
.whole:	jsr	texway(pc,d5.w)
.next:	add.w	a4,d2
	add.w	a5,d3
	lea	160(a6),a6
	dbf	d4,.row
	lea	-32(a1),a3
	lea	32-1280(a6),a6
	movem.l	TB_A4(sp),a4-a5
	addq.l	#4,a4
	addq.l	#4,a5
	add.w	d1,TB_X0(sp)
	subq.w	#1,TB_COLS(sp)
	bne	.col
	lea	20(sp),sp
	movem.l	(sp)+,d2-d7/a2-a6
	rts
texway:	rept	16
	dc.w	$34e8,0			; move.w x(a0),(a2)+
	endr
	rts

; Held buffers: a row is five planes of 40 bytes: 0-3 the base colour's number, 4 the control plane,
; all ones: "modify, by nothing". One pixel there cleared sets a base colour, and the video chip
; repeats it to the right until the next one.
PLOTX	macro				; d0 x, d6 row offset -> d1 byte, d0 bit. Kills d0
	move.w	d0,d1
	lsr.w	#3,d1
	add.w	d6,d1
	not.w	d0
	bclr	d0,120(a2,d1.w)		; a2 points at plane 1
	endm
SETC	macro				; \1: colour number
	ifne	(\1)&1
	bset	d0,-40(a2,d1.w)
	endc
	ifne	(\1)&2
	bset	d0,(a2,d1.w)
	endc
	ifne	(\1)&4
	bset	d0,40(a2,d1.w)
	endc
	ifne	(\1)&8
	bset	d0,80(a2,d1.w)
	endc
	endm

; void vine_rows(u8 *buf, u16 *cop, u32 ang, u32 step, const s16 *cx, u32 mid, const u16 *tab, u32 n, u32 which)
; A square column, one row at a time: three pixels and two colours. tab: 1024 entries of 16 bytes by
; angle: x of the three corners, the colours of the two visible sides.
; cop: the first of the vine's two colour values; a copper row is ROWCOP bytes.
ROWCOP	equ	48
PIXEL	macro				; d0 x, a2 the row at plane 1 -> d1 byte, d0 bit
	move.w	d0,d1
	lsr.w	#3,d1
	not.w	d0
	bclr	d0,120(a2,d1.w)
	endm
VINE	macro
.v\1:
	rept	5
	move.w	d4,d2
	add.w	a0,d4
	and.w	d6,d2
	lea	(a4,d2.w),a5
	move.w	(a3)+,d3
	add.w	d5,d3
	move.w	(a5)+,d0
	add.w	d3,d0
	PIXEL
	SETC	\1
	move.w	(a5)+,d0
	add.w	d3,d0
	PIXEL
	SETC	\2
	move.w	(a5)+,d0
	add.w	d3,d0
	PIXEL
	move.w	(a5)+,(a1)
	move.w	(a5)+,4(a1)
	lea	ROWCOP(a1),a1
	lea	200(a2),a2
	endr
	dbra	d7,.v\1
	bra	.out
	endm
; n: groups of five rows
vine_rows:
	movem.l	d2-d7/a2-a5,-(sp)
	move.l	44(sp),a2
	lea	40(a2),a2
	move.l	48(sp),a1
	move.w	54(sp),d4
	move.w	58(sp),a0
	move.l	60(sp),a3
	move.w	66(sp),d5
	move.l	68(sp),a4
	move.w	74(sp),d7
	subq.w	#1,d7
	move.w	#$3ff0,d6
	move.w	78(sp),d0
	beq	.v1
	subq.w	#1,d0
	beq	.v3
	bra	.v5
	VINE	1,2
	VINE	3,4
	VINE	5,6
.out:	movem.l	(sp)+,d2-d7/a2-a5
	rts

; void edge_rows(u8 *buf, const s16 *s1, const s16 *s2, u32 c, u32 clip, u32 colour): one edge down 85
; rows, at s1 + s2 + c; with clip the pixel is left out where that is off the screen
edge_rows:
	movem.l	d2-d7/a2-a5,-(sp)
	move.l	44(sp),a2
	lea	40(a2),a2
	move.l	48(sp),a0
	move.l	52(sp),a1
	move.w	58(sp),d5
	moveq	#16,d7
	move.w	#320,d4
	move.w	66(sp),d0
	tst.w	62(sp)
	beq.s	.fast
	addq.w	#6,d0
.fast:	add.w	d0,d0
	move.w	.jt(pc,d0.w),d0
	jmp	.jt(pc,d0.w)
.jt:	dc.w	.c1-.jt,.c1-.jt,.c2-.jt,.c3-.jt,.c4-.jt,.c5-.jt
	dc.w	.k1-.jt,.k1-.jt,.k2-.jt,.k3-.jt,.k4-.jt,.k5-.jt
EDGEK	macro
	move.w	(a0)+,d0
	add.w	(a1)+,d0
	add.w	d5,d0
	cmp.w	d4,d0
	bcc.s	.o\@
	PIXEL
	SETC	\1
.o\@:	lea	200(a2),a2
	endm
EDGE	macro
.c\1:
	rept	5
	move.w	(a0)+,d0
	add.w	(a1)+,d0
	add.w	d5,d0
	PIXEL
	SETC	\1
	lea	200(a2),a2
	endr
	dbra	d7,.c\1
	bra	.out
.k\1:
	rept	5
	EDGEK	\1
	endr
	dbra	d7,.k\1
	bra	.out
	endm
	EDGE	1
	EDGE	2
	EDGE	3
	EDGE	4
	EDGE	5
.out:	movem.l	(sp)+,d2-d7/a2-a5
	rts

; void solid_run(const u16 *pieces, u8 *buf, u32 n, u32 mirror): borders between two colours, straight pieces:
; x (128ths), step a row (256ths), row * 200, rows << 8 | colour left << 4 | colour right. Only the pixel where a new
; colour begins is set: the video chip holds it until the next one
solid_run:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a0
	move.l	44(sp),a3
	lea	80(a3),a3
	move.w	50(sp),d7
	subq.w	#1,d7
	move.w	54(sp),a4
.p:	moveq	#0,d0
	move.w	(a0)+,d0
	move.w	(a0)+,d3
	move.w	a4,d1
	beq.s	.as
	move.w	#321*128,d1		; seen from the other side: right is left
	sub.w	d0,d1
	move.w	d1,d0
	neg.w	d3
.as:	lsl.l	#8,d0
	add.l	d0,d0
	ext.l	d3
	lsl.l	#8,d3
	moveq	#0,d1
	move.w	(a0)+,d1
	lea	(a3,d1.l),a2
	moveq	#0,d6
	move.b	(a0)+,d6
	subq.w	#1,d6
	moveq	#0,d4
	move.b	(a0)+,d4
	move.w	a4,d5
	beq.s	.r
	lsr.b	#4,d4
.r:	and.w	#15,d4
	add.w	d4,d4
	move.w	.jt(pc,d4.w),d4
	jmp	.jt(pc,d4.w)
.next:	dbf	d7,.p
	movem.l	(sp)+,d2-d7/a2-a4
	rts
.jt:	dc.w	.s0-.jt,.s1-.jt,.s2-.jt,.s3-.jt,.s4-.jt,.s5-.jt,.s6-.jt,.s7-.jt
	dc.w	.s8-.jt,.s9-.jt,.s10-.jt,.s11-.jt,.s12-.jt,.s13-.jt,.s14-.jt,.s15-.jt
SOL	macro
.s\1:	move.l	d0,d1
	swap	d1
	move.w	d1,d2
	lsr.w	#3,d1
	not.w	d2
	bclr	d2,80(a2,d1.w)
	ifne	(\1)&1
	bset	d2,-80(a2,d1.w)
	endc
	ifne	(\1)&2
	bset	d2,-40(a2,d1.w)
	endc
	ifne	(\1)&4
	bset	d2,(a2,d1.w)
	endc
	ifne	(\1)&8
	bset	d2,40(a2,d1.w)
	endc
	lea	200(a2),a2
	add.l	d3,d0
	dbf	d6,.s\1
	bra	.next
	endm
	SOL	0
	SOL	1
	SOL	2
	SOL	3
	SOL	4
	SOL	5
	SOL	6
	SOL	7
	SOL	8
	SOL	9
	SOL	10
	SOL	11
	SOL	12
	SOL	13
	SOL	14
	SOL	15

; void ray_run(const void *code, u16 *dst, const u16 *map, const u16 *xt, const u16 *col, u32 n, u32 raybytes)
; n columns of the canyon, front to back. The ray is code: it looks into the map, drops the point onto the
; screen and calls ray_plot when it rises above all that is nearer. d3, d4: rows * 4
ray_run:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a5
	move.l	52(sp),a2
	move.l	56(sp),a0
	move.w	70(sp),d7
	subq.w	#1,d7
	moveq	#0,d2
	lea	ray_plot(pc),a6
.r:	move.l	60(sp),a1
	move.l	64(sp),a3
	move.w	#256,d4
	lea	10240(a2),a4
	jsr	(a5)
	add.l	72(sp),a5
	addq.l	#2,a2
	dbra	d7,.r
	movem.l	(sp)+,d2-d7/a2-a6
	rts
; from row d4 up to row d3 in the colour d0's high byte points at
ray_plot:
	lsr.w	#8,d0
	move.w	(a3,d0.w),d5
	move.w	d3,d1
	sub.w	d4,d1
	add.w	#256,d1
	move.w	d3,d4
	jmp	.fill(pc,d1.w)
.fill:
n	set	64
	rept	64
	move.w	d5,-160*n(a4)
n	set	n-1
	endr
	move.w	.row(pc,d3.w),d1
	lea	(a2,d1.w),a4
	rts
	dc.w	0
.row:
n	set	0
	rept	65
	dc.w	n*160,0
n	set	n+1
	endr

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

; void lev3_install(void): vertical blank as before, and a queue of blits that feeds itself: 11 words
; each: con0 (0 ends the queue), con1, B, A, B modulo, A modulo, D, C data
lev3_install:
	move.l	#lev3,$6c.w
	rts
lev3:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	$dff01e,d0
	btst	#6,d0
	beq.s	.nb
	move.w	#$40,$dff09c
	move.w	#$40,$dff09c
	move.w	d0,-(sp)
	bsr.s	blit_next
	move.w	(sp)+,d0
.nb:	btst	#5,d0
	beq.s	.out
	move.w	#$20,$dff09c
	move.w	#$20,$dff09c
	jsr	vbl_interrupt
.out:	movem.l	(sp)+,d0-d1/a0-a1
	rte
blit_next:
	move.l	blit_queue,d0
	beq.s	.no
	move.l	d0,a0
	tst.w	(a0)
	beq.s	.no
	lea	$dff000,a1
	move.l	(a0)+,$040(a1)
	move.l	(a0)+,$04c(a1)
	move.l	(a0)+,$050(a1)
	move.l	(a0)+,$062(a1)
	move.l	(a0)+,$054(a1)
	move.w	(a0)+,$070(a1)
	move.l	a0,blit_queue
	move.w	#(64<<6)|21,$058(a1)
.no:	rts

	include	"lz_unpack.i"
	section	.bss,bss
	cnop	0,4
blit_queue:	ds.l	1
