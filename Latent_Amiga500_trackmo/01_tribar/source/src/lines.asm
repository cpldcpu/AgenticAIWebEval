; Edge lines for the XOR fill. Screens are two interleaved planes (row stride 80).
;   rb_segs  a frame's segments, each into the planes its bits name: one XOR dot per row, rows
;            (y0, y1] of each segment
; Each line's blitter values are worked out while the blitter still draws the line before; the
; registers that never change are set once a frame.

	xdef	rb_segs

WAITB	macro
	tst.b	$002(a1)
.w\@:	btst	#6,$002(a1)
	bne.s	.w\@
	endm

	section	.text,code

; void rb_segs(u8 *screen, const s16 *pt, const u8 *seg, u32 n, const u16 *rows)
; pt: x, y pairs; seg: n triples (point a, point b, planes); rows: y * 80 for every row
rb_segs:
	movem.l	d2-d7/a2-a6,-(sp)		; 44 bytes
	move.l	48(sp),a2			; screen
	move.l	52(sp),a3			; points
	move.l	56(sp),a4			; segments
	move.w	62(sp),d7
	move.l	64(sp),a5			; row offsets
	lea	$dff000,a1
	WAITB
	move.w	#80,$060(a1)			; BLTCMOD
	move.w	#80,$066(a1)			; BLTDMOD
	move.l	#$ffff8000,$072(a1)		; BLTBDAT, BLTADAT
	move.l	#$ffffffff,$044(a1)		; BLTAFWM, BLTALWM
	subq.w	#1,d7
	bmi	.done
.seg:	moveq	#0,d6
	move.b	(a4)+,d6
	add.w	d6,d6
	add.w	d6,d6
	move.l	(a3,d6.w),d0			; x0, y0
	moveq	#0,d6
	move.b	(a4)+,d6
	add.w	d6,d6
	add.w	d6,d6
	move.l	(a3,d6.w),d2			; x1, y1
	swap	d7
	move.b	(a4)+,d7			; planes, in the counter's high word
	swap	d7
	cmp.w	d0,d2
	beq	.next				; flat: no dots
	move.w	d0,d1
	swap	d0
	move.w	d2,d3
	swap	d2
	; ---- the line's blitter values (once for both planes)
	cmp.w	d1,d3
	bgt.s	.down
	exg	d0,d2
	exg	d1,d3
.down:	sub.w	d1,d3				; dy > 0
	sub.w	d0,d2				; dx
	moveq	#3,d4				; SING, LINE
	tst.w	d2
	bpl.s	.right
	neg.w	d2
	moveq	#4+3,d4				; leftward
.right:	cmp.w	d2,d3
	bgt.s	.ymaj
	or.w	#$10,d4				; x-major: $10, leftward $14
	bra.s	.oct
.ymaj:	exg	d2,d3				; y-major: d2 = dmax = dy, d3 = dmin = dx
	btst	#2,d4
	beq.s	.oct
	eor.w	#$0c,d4				; leftward $08
.oct:	add.w	d3,d3
	add.w	d3,d3				; 4 dmin: BLTBMOD
	add.w	d2,d2				; 2 dmax
	move.w	d3,d5
	sub.w	d2,d5				; 4 dmin - 2 dmax: BLTAPT
	bpl.s	.pos
	or.w	#$40,d4				; SIGN
.pos:	move.w	d5,a6
	suba.w	d2,a6				; 4 dmin - 4 dmax: BLTAMOD
	lsl.w	#5,d2
	add.w	#$42,d2				; BLTSIZE: dmax rows, 2 words
	move.l	a2,a0
	add.w	d1,d1
	adda.w	(a5,d1.w),a0			; row of y0, plane 0
	move.w	d0,d6
	asr.w	#3,d6				; byte of x0
	move.w	d6,d1
	and.w	#-2,d1
	adda.w	d1,a0				; its word
	and.w	#1,d6				; the byte in the word
	move.w	d0,d1
	not.w	d1				; the bit
	and.w	#15,d0
	ror.w	#4,d0
	or.w	#$0b4a,d0			; A, C, D; D = A xor C
	ext.l	d5
	btst	#16,d7
	beq.s	.p1
	bsr.s	.blit
.p1:	btst	#17,d7
	beq.s	.next
	lea	40(a0),a0
	bsr.s	.blit
.next:	dbra	d7,.seg
.done:	movem.l	(sp)+,d2-d7/a2-a6
	rts

.blit:	WAITB
	bchg	d1,(a0,d6.w)			; the blitter always plots the first dot: cancel it
	move.w	d0,$040(a1)
	move.w	d4,$042(a1)
	move.w	d3,$062(a1)
	move.l	d5,$050(a1)
	move.w	a6,$064(a1)
	move.l	a0,$048(a1)
	move.l	a0,$054(a1)
	move.w	d2,$058(a1)
	rts
