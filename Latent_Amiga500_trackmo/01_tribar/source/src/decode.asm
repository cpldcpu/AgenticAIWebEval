; Movie frame bodies (the stream format is in proto/scene.py's notes), for movie.c. Points are
; kept as longs, x << 16 | y; a step adds a long from steps[] (dx << 16 + dy: the sum is exact,
; since y + dy stays positive). Written for this production: in C a new frame took ~11k ticks.
;
; const u8 *dec_body(const u8 *p, u32 mode, u32 *pt, u16 *counts, u8 *seg, u32 *tmp, const s32 *steps)
;   counts: [0] points, [1] segments (in and out)

	xdef	dec_body

	section	.text,code

dec_body:
	movem.l	d2-d4/a2-a5,-(sp)		; 28 bytes
	move.l	32(sp),a0			; p
	move.l	36(sp),d0			; mode
	move.l	40(sp),a1			; pt
	move.l	44(sp),a3			; counts
	move.l	56(sp),a2			; steps
	moveq	#0,d1
	cmp.b	#1,d0
	beq.w	.steps
	cmp.b	#2,d0
	beq.w	.patch

; ---- 3: new points (from the old ones or absolute), then new segments
	move.l	52(sp),a4			; tmp
	move.l	a4,a5
	moveq	#0,d2
	move.b	(a0)+,d2			; points
	move.w	d2,(a3)
	subq.w	#1,d2
	bmi.s	.pdone
.pt:	moveq	#0,d1
	move.b	(a0)+,d1
	bmi.s	.far
	add.w	d1,d1
	add.w	d1,d1
	move.l	(a1,d1.w),d3			; old point i
	moveq	#0,d1
	move.b	(a0)+,d1
	add.w	d1,d1
	add.w	d1,d1
	add.l	(a2,d1.w),d3			; + nibble step
	move.l	d3,(a4)+
	dbra	d2,.pt
	bra.s	.pdone
.far:	cmp.b	#$80,d1
	bne.s	.abs
	moveq	#0,d1
	move.b	(a0)+,d1
	add.w	d1,d1
	add.w	d1,d1
	move.l	(a1,d1.w),d3			; old point i
	move.b	(a0)+,d1
	ext.w	d1
	swap	d3
	add.w	d1,d3				; + dx
	swap	d3
	move.b	(a0)+,d1
	ext.w	d1
	add.w	d1,d3				; + dy
	move.l	d3,(a4)+
	dbra	d2,.pt
	bra.s	.pdone
.abs:	moveq	#0,d3				; 0xc0 | x8 << 1 | y8, x, y
	move.b	d1,d3
	and.b	#2,d3
	lsl.w	#7,d3
	move.b	(a0)+,d3			; x
	swap	d3
	move.w	#0,d3
	and.b	#1,d1
	move.b	d1,d3
	lsl.w	#8,d3
	move.b	(a0)+,d3			; y
	move.l	d3,(a4)+
	dbra	d2,.pt
.pdone:	move.w	(a3),d2				; copy back
	subq.w	#1,d2
	bmi.s	.segs
.cp:	move.l	(a5)+,(a1)+
	dbra	d2,.cp
.segs:	move.l	48(sp),a4			; seg
	moveq	#0,d2
	move.b	(a0)+,d2
	move.w	d2,2(a3)
	moveq	#0,d3				; a
	subq.w	#1,d2
	bmi.w	.out
.sg:	move.b	(a0)+,d1
	move.b	d1,d4
	lsr.b	#2,d1
	cmp.b	#63,d1
	bne.s	.sg1
	move.b	(a0)+,d1
.sg1:	add.b	d1,d3
	move.b	d3,(a4)+			; a
	move.b	(a0)+,(a4)+			; b
	and.b	#3,d4
	move.b	d4,(a4)+			; planes
	dbra	d2,.sg
	bra.s	.out

; ---- 1: every point steps by a nibble pair
.steps:	move.w	(a3),d2
	subq.w	#1,d2
	bmi.s	.out
.st:	moveq	#0,d1
	move.b	(a0)+,d1
	add.w	d1,d1
	add.w	d1,d1
	move.l	(a2,d1.w),d3
	add.l	d3,(a1)+
	dbra	d2,.st
	bra.s	.out

; ---- 2: some points move: (k, nibbles) or (0x80, k, dx, dy)
.patch:	moveq	#0,d2
	move.b	(a0)+,d2
	subq.w	#1,d2
	bmi.s	.out
.pa:	moveq	#0,d1
	move.b	(a0)+,d1
	bmi.s	.pfar
	add.w	d1,d1
	add.w	d1,d1
	lea	(a1,d1.w),a4
	moveq	#0,d1
	move.b	(a0)+,d1
	add.w	d1,d1
	add.w	d1,d1
	move.l	(a2,d1.w),d3
	add.l	d3,(a4)
	dbra	d2,.pa
	bra.s	.out
.pfar:	moveq	#0,d1
	move.b	(a0)+,d1
	add.w	d1,d1
	add.w	d1,d1
	lea	(a1,d1.w),a4
	move.b	(a0)+,d1
	ext.w	d1
	add.w	d1,(a4)				; x
	move.b	(a0)+,d1
	ext.w	d1
	add.w	d1,2(a4)			; y
	dbra	d2,.pa
.out:	move.l	a0,d0
	movem.l	(sp)+,d2-d4/a2-a5
	rts
