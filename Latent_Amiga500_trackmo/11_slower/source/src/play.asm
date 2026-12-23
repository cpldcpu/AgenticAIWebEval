; ORIGAMI: the vector player. A picture: box, palette, edges gone, corners gone, a step for every corner, new corners, new edges.
	xdef	lev1,copy_longs,vec_step,vec_lines,vec_clear,vec_fill,vec_reset
	section	.text,code
WAITB	macro
	tst.b	$002(a6)
.w\@:	btst	#6,$002(a6)
	bne.s	.w\@
	endm
SLOTS	equ	256

vec_reset:				; no corners, no edges; the table of steps
	movem.l	d2-d3,-(sp)
	lea	pts,a0
	move.w	#SLOTS-1,d0
.a:	move.l	#-1,(a0)+
	clr.l	(a0)+
	dbra	d0,.a
	clr.w	nedges
	lea	steps,a0
	moveq	#-8,d0
.x:	moveq	#-8,d1
.y:	move.l	d0,d2
	swap	d2
	clr.w	d2
	move.l	d1,d3
	add.l	d3,d2			; (x << 16) + y as one sum: carries come out right
	move.l	d2,(a0)+
	addq.l	#1,d1
	cmp.w	#8,d1
	bne.s	.y
	addq.l	#1,d0
	cmp.w	#8,d0
	bne.s	.x
	lea	rows,a0
	moveq	#0,d0
.r:	move.w	d0,(a0)+
	add.w	#120,d0
	cmp.w	#120*257,d0
	bne.s	.r
	lea	xtab,a0
	moveq	#0,d0
.t:	move.w	d0,d1
	and.w	#15,d1
	ror.w	#4,d1
	or.w	#$0b4a,d1
	move.w	d1,(a0)+
	clr.w	(a0)+
	move.w	d0,d1
	lsr.w	#3,d1
	move.w	d1,(a0)+
	move.w	d0,d1
	not.w	d1
	and.w	#7,d1
	move.w	d1,(a0)+
	addq.w	#1,d0
	cmp.w	#320,d0
	bne.s	.t
	movem.l	(sp)+,d2-d3
	rts

; const u8 *vec_step(const u8 *s, u16 *pal)	s: behind the box
vec_step:
	movem.l	d2-d5/a2-a3,-(sp)
	move.l	28(sp),a0
	move.l	32(sp),a1
	moveq	#0,d1
	move.b	(a0)+,d0		; palette: number and colour in two bytes
	beq.s	.nopal
.pal:	move.b	(a0)+,d1
	move.b	d1,d2
	and.w	#$0f,d2
	lsl.w	#8,d2
	move.b	(a0)+,d2
	lsr.b	#3,d1
	and.w	#$1e,d1
	move.w	d2,(a1,d1.w)
	subq.b	#1,d0
	bne.s	.pal
.nopal:	lea	edges,a1
	lea	pts,a2
	move.w	nedges,d3
	lsl.w	#3,d3
	lea	(a1,d3.w),a3		; behind the last edge
	moveq	#0,d1
	move.b	(a0)+,d0
	beq.s	.nogone
.gone:	moveq	#0,d1
	move.b	(a0)+,d1
	lsl.w	#3,d1
	move.l	-(a3),d2
	move.l	d2,4(a1,d1.w)		; the last edge fills the gap
	move.l	-(a3),(a1,d1.w)
	subq.b	#1,d0
	bne.s	.gone
.nogone:
	move.b	(a0)+,d0
	beq.s	.nodead
.dead:	moveq	#0,d1
	move.b	(a0)+,d1
	lsl.w	#3,d1
	move.l	#-1,(a2,d1.w)
	subq.b	#1,d0
	bne.s	.dead
.nodead:
	moveq	#0,d0
	move.b	(a0)+,d0		; the highest slot in use so far, + 1
	beq.s	.nomove
	subq.w	#1,d0
	move.l	a2,a1
	lea	steps,a2
	bra.s	.move
.esc:	move.b	(a0)+,(a1)+		; a new place
	move.b	(a0)+,(a1)+
	clr.b	(a1)+
	move.b	(a0)+,(a1)+
	clr.l	(a1)+
	dbra	d0,.move
	bra.s	.moved
.skip:	addq.l	#8,a1
	dbra	d0,.move
	bra.s	.moved
.move:	tst.b	(a1)
	bmi.s	.skip
	moveq	#0,d1
	move.b	(a0)+,d1
	beq.s	.esc
	add.w	d1,d1
	add.w	d1,d1
	move.l	4(a1),d2
	add.l	(a2,d1.w),d2
	add.l	d2,(a1)+
	move.l	d2,(a1)+
	dbra	d0,.move
.moved:	lea	pts,a2
.nomove:
	move.b	(a0)+,d0
	beq.s	.nonew
.new:	moveq	#0,d1
	move.b	(a0)+,d1
	lsl.w	#3,d1
	lea	(a2,d1.w),a1
	move.b	(a0)+,(a1)+
	move.b	(a0)+,(a1)+
	clr.b	(a1)+
	move.b	(a0)+,(a1)+
	clr.l	(a1)+
	subq.b	#1,d0
	bne.s	.new
.nonew:	move.b	(a0)+,d0
	beq.s	.noedge
.edge:	moveq	#0,d1
	move.b	(a0)+,d1
	lsl.w	#3,d1
	move.w	d1,(a3)+
	moveq	#0,d1
	move.b	(a0)+,d1
	lsl.w	#3,d1
	move.w	d1,(a3)+
	moveq	#0,d1
	move.b	(a0)+,d1
	moveq	#0,d2
.first:	lsr.w	#1,d1			; the first plane apart: most edges have only one
	bcs.s	.has
	add.w	#40,d2
	bra.s	.first
.has:	move.w	d1,(a3)+
	move.w	d2,(a3)+
	subq.b	#1,d0
	bne.s	.edge
.noedge:
	move.l	a3,d0
	sub.l	#edges,d0
	lsr.w	#3,d0
	move.w	d0,nedges
	move.l	a0,d0
	movem.l	(sp)+,d2-d5/a2-a3
	rts

; void vec_lines(u8 *screen): one dot a row for every edge, in each plane whose bit the colours differ in
LINE	macro				; \1 octant, \2 longer side, \3 shorter side
	add.w	\3,\3
	add.w	\3,\3
	add.w	\2,\2
	move.l	(a1,d1.w),d4		; BLTCON0 for this x
	move.w	\3,d5
	sub.w	\2,d5
	bpl.s	.p\@
	move.w	#\1+$40,d4
	bra.s	.q\@
.p\@:	move.w	#\1,d4
.q\@:	add.w	4(a1,d1.w),a0		; the byte of x
	move.w	6(a1,d1.w),d1		; its bit
	swap	\3
	move.w	d5,\3
	sub.w	\2,\3			; BLTBMOD:BLTAMOD
	ext.l	d5
	lsl.w	#5,\2
	add.w	#$42,\2
.w\@:	btst	#6,$002-$040(a6)
	bne.s	.w\@
	move.l	\3,$062-$040(a6)
.g\@:	bchg	d1,(a0)			; the blitter always plots the first dot: cancel it
	move.l	d4,(a6)			; both control words: the blitter changes them while it draws
	move.l	d5,$050-$040(a6)
	move.l	a0,$048-$040(a6)
	move.l	a0,$054-$040(a6)
	move.w	\2,$058-$040(a6)
	tst.w	d6
	bne.s	.m\@
	dbra	d7,.seg
	bra	.done
.m\@:	lea	40(a0),a0
	lsr.w	#1,d6
	bcc.s	.m\@
.v\@:	btst	#6,$002-$040(a6)
	bne.s	.v\@
	bra.s	.g\@
	endm

vec_lines:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a2
	lea	$dff000,a6
	lea	edges,a3
	lea	pts,a5
	lea	rows,a4
	lea	xtab,a1
	move.w	nedges,d7
	WAITB
	move.w	#120,$060(a6)
	move.w	#120,$066(a6)
	move.l	#$ffff8000,$072(a6)
	move.l	#$ffffffff,$044(a6)
	lea	$040(a6),a6
	subq.w	#1,d7
	bmi	.done
.seg:	movem.w	(a3)+,d0-d1/d6/a0	; two corners, the planes after the first, the first
	move.l	(a5,d0.w),d0		; x:y
	move.l	(a5,d1.w),d2
	cmp.w	d0,d2
	beq	.next
	bgt.s	.down
	exg	d0,d2
.down:	move.w	d2,d3
	sub.w	d0,d3			; dy > 0
	add.w	d0,d0
	add.w	(a4,d0.w),a0
	add.l	a2,a0
	swap	d0
	swap	d2
	move.w	d0,d1
	lsl.w	#3,d1
	sub.w	d0,d2			; dx
	bmi	.left
	cmp.w	d2,d3
	bgt	.ry
	LINE	$13,d2,d3
.ry:	LINE	$03,d3,d2
.left:	neg.w	d2
	cmp.w	d2,d3
	bgt	.ly
	LINE	$17,d2,d3
.ly:	LINE	$0b,d3,d2
.next:	dbra	d7,.seg
.done:	movem.l	(sp)+,d2-d7/a2-a6
	rts

; void vec_clear(void *dst, u32 modulo, u32 bltsize)
vec_clear:
	move.l	a6,-(sp)
	lea	$dff000,a6
	WAITB
	move.l	#$01000000,$040(a6)
	move.w	14(sp),$066(a6)
	move.l	8(sp),$054(a6)
	move.w	18(sp),$058(a6)
	move.l	(sp)+,a6
	rts
; void vec_fill(void *last_word, u32 modulo, u32 bltsize)
vec_fill:
	move.l	a6,-(sp)
	lea	$dff000,a6
	WAITB
	move.l	#$ffffffff,$044(a6)
	move.l	#$09f00012,$040(a6)
	move.w	14(sp),$064(a6)
	move.w	14(sp),$066(a6)
	move.l	8(sp),$050(a6)
	move.l	8(sp),$054(a6)
	move.w	18(sp),$058(a6)
	move.l	(sp)+,a6
	rts

; level 1: the pictures are drawn here, below the vertical blank and above the disk
	xref	draw_job
lev1:	movem.l	d0-d7/a0-a6,-(sp)
	move.w	#$0004,$dff09c
	move.w	#$0004,$dff09c
	jsr	draw_job
	movem.l	(sp)+,d0-d7/a0-a6
	rte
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

	section	.bss,bss
	cnop	0,4
pts:	ds.l	SLOTS*2
edges:	ds.w	SLOTS*4
steps:	ds.l	256
rows:	ds.w	258
xtab:	ds.l	640
nedges:	ds.w	1

; const u8 *drops(const u8 *s, u8 *plane, u32 *state, const u16 *rows, const u32 *table, u32 n)
	section	.text2,code
	xdef	drops
drops:
	movem.l	d2-d7/a2-a6,-(sp)
	movem.l	48(sp),a0-a4
	move.l	68(sp),d7
	subq.w	#1,d7
	moveq	#0,d6
.l:	moveq	#0,d0
	move.b	(a0)+,d0
	beq.s	.new
	add.w	d0,d0
	add.w	d0,d0
	move.l	(a4,d0.w),d1		; the change of the speed, y * 65536 + x
	add.l	(a2),d1
	move.l	d1,(a2)+
	add.l	(a2),d1
	move.l	d1,(a2)+
.plot:	move.w	d1,d2
	move.w	d1,d3
	lsr.w	#3,d2
	not.w	d3
	swap	d1
	add.w	d1,d1
	add.w	(a3,d1.w),d2
	bset	d3,(a1,d2.w)
	dbra	d7,.l
	bra.s	.x
.new:	move.b	2(a0),d1		; y
	move.l	d6,(a2)+
	and.w	#255,d1
	swap	d1
	move.b	(a0)+,d1
	lsl.w	#8,d1
	move.b	(a0),d1
	addq.l	#2,a0
	move.l	d1,(a2)+
	bra.s	.plot
.x:	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a6
	rts
