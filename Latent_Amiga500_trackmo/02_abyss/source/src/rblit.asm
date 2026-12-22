; Blitter routines for the tribar renderer. Every buffer here is interleaved two planes deep:
; row y of plane p starts at base + y*80 + p*40.
;   rb_clear  clear a box of a screen (both planes)
;   rb_fill   exclusive area fill of a box of a screen (both planes); the edges come from lines.asm
; Each routine waits for the blitter before it starts, not after: the last blit runs on while
; the CPU goes on.

	xdef	rb_clear
	xdef	rb_fill

WAITB	macro
	tst.b	$002(a1)
.w\@:	btst	#6,$002(a1)
	bne.s	.w\@
	endm

	section	.text,code

; void rb_clear(u8 *screen, u32 w0, u32 w1, u32 y0, u32 y1)
rb_clear:
	movem.l	d2-d3,-(sp)
	lea	$dff000,a1
	move.l	12(sp),a0
	moveq	#0,d0
	moveq	#0,d2
	move.w	18(sp),d0		; w0
	move.w	22(sp),d1		; w1
	move.w	26(sp),d2		; y0
	move.w	30(sp),d3		; y1
	sub.w	d0,d1
	addq.w	#1,d1
	sub.w	d2,d3
	addq.w	#1,d3
	add.w	d3,d3			; both planes' rows
	mulu.w	#80,d2
	add.w	d0,d0
	add.l	d0,d2
	add.l	d2,a0
	moveq	#40,d0
	sub.w	d1,d0
	sub.w	d1,d0			; modulo
	lsl.w	#6,d3
	or.w	d1,d3
	WAITB
	move.l	#$01000000,$040(a1)
	move.w	d0,$066(a1)
	move.l	a0,$054(a1)
	move.w	d3,$058(a1)
	movem.l	(sp)+,d2-d3
	rts

; void rb_fill(u8 *screen, u32 w0, u32 w1, u32 y0, u32 y1)
; exclusive area fill of both planes, words w0..w1, rows y0..y1, descending. An edge dot takes
; the value of the area to its left, so every pixel belongs to exactly one face
rb_fill:
	movem.l	d2-d3,-(sp)
	lea	$dff000,a1
	move.l	12(sp),a0
	moveq	#0,d0
	moveq	#0,d2
	move.w	18(sp),d0		; w0
	move.w	22(sp),d1		; w1
	move.w	26(sp),d2		; y0
	move.w	30(sp),d3		; y1
	add.w	d3,d3			; the last word: row y1 of plane 1, word w1
	mulu.w	#40,d3
	add.w	d1,d3
	add.w	d1,d3
	sub.w	d0,d1
	addq.w	#1,d1			; W
	add.l	d3,a0
	lea	40(a0),a0
	move.w	30(sp),d3
	sub.w	d2,d3
	addq.w	#1,d3
	add.w	d3,d3			; both planes' rows
	moveq	#40,d0
	sub.w	d1,d0
	sub.w	d1,d0			; modulo
	lsl.w	#6,d3
	or.w	d1,d3
	WAITB
	move.l	#$ffffffff,$044(a1)
	move.l	#$09f00012,$040(a1)	; A, D; D = A; exclusive fill, descending
	move.w	d0,$064(a1)
	move.w	d0,$066(a1)
	move.l	a0,$050(a1)
	move.l	a0,$054(a1)
	move.w	d3,$058(a1)
	movem.l	(sp)+,d2-d3
	rts
