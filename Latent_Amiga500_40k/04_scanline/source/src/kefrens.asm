; Kefrens bars: race the beam and paint one 16-px shaded bar per raster line into a single line
; buffer (2 planes, stride 44 bytes) that the display repeats with modulo -40. The bar position
; of each line is sa[pa] + sb[pb] (two sine tables, the centre folded into sa), computed while
; the loop waits for the beam. After each line the loop feeds the blitter from a queue, so the
; frame's blits run while the CPU paints and nobody waits for anybody.
; void kefrens(const KArgs *k)
;   0 buf   4 tab (per shift 0..15: inverted mask, plane 0, plane 1, unused: 4 longs)
;   8 sa   12 sb (1024 words each)
;  16 vstart (first raster line; the low 8 bits are compared)   18 n (lines)
;  20 pa  22 da  24 pb  26 db (byte offsets into the tables and their steps per line)
;  28 queue: records, each started only when the blitter is idle:
;     n > 0: n pairs (register offset, word value), written in order (end with BLTSIZE to start)
;     n = -1: column blit: BLTAFWM/LWM long, BLTAPT long, BLTCPT = BLTDPT long, size 32x1
;     n = 0: end
; The queue is drained after the last line.

	xdef	kefrens
	section	.text,code
kefrens:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a0
	move.l	28(a0),qptr
	move.w	26(a0),-(sp)		; 2(sp) = db
	move.w	22(a0),-(sp)		; (sp) = da
	move.l	4(a0),a2
	move.l	8(a0),a1
	move.l	12(a0),a6
	move.w	16(a0),d3		; low byte: beam line; bit 15: queue empty
	and.w	#$00ff,d3
	move.w	18(a0),d7
	move.w	20(a0),d2
	move.w	24(a0),d6
	move.l	(a0),a0
	subq.w	#1,d7
	lea	$dff000,a3
.line:	move.w	d2,d1			; x = sa[pa] + sb[pb]
	and.w	#2046,d1
	move.w	(a1,d1.w),d0
	move.w	d6,d1
	and.w	#2046,d1
	add.w	(a6,d1.w),d0
	add.w	(sp),d2
	add.w	2(sp),d6
	moveq	#15,d1
	and.w	d0,d1
	lsl.w	#4,d1
	lea	(a2,d1.w),a4
	lsr.w	#4,d0
	add.w	d0,d0
	lea	(a0,d0.w),a5
.wait:	move.b	6(a3),d0		; beam line, low 8 bits
	sub.b	d3,d0
	bmi.s	.wait			; wait until the beam reaches line d3
	addq.b	#1,d3
	move.l	(a4)+,d4
	move.l	(a5),d5
	and.l	d4,d5
	or.l	(a4)+,d5
	move.l	d5,(a5)
	move.l	44(a5),d5
	and.l	d4,d5
	or.l	(a4)+,d5
	move.l	d5,44(a5)
	tst.w	d3
	bmi.s	.next			; queue done
	btst	#6,2(a3)		; DMACONR bit 14: blitter busy
	bne.s	.next
	bsr.s	qstep
.next:	dbf	d7,.line
.drain:	move.l	qptr,a4
	tst.w	(a4)
	beq.s	.done
	bsr.s	qstep
	bra.s	.drain
.done:	addq.l	#4,sp
	movem.l	(sp)+,d2-d7/a2-a6
	rts

; start the next queued record if the blitter is idle (a3 = $dff000; uses d4/d5/a4)
qstep:	tst.w	2(a3)
	btst	#6,2(a3)		; DMACONR bit 14: blitter busy
	bne.s	.out
	move.l	qptr,a4
	move.w	(a4)+,d4
	bne.s	.rec
	bset	#15,d3			; queue empty
	rts
.rec:
	bmi.s	.col
	subq.w	#1,d4
.pair:	move.w	(a4)+,d5
	move.w	(a4)+,(a3,d5.w)
	dbf	d4,.pair
	move.l	a4,qptr
.out:	rts
.col:	move.l	(a4)+,$044(a3)		; BLTAFWM, BLTALWM
	move.l	(a4)+,$050(a3)		; BLTAPT
	move.l	(a4),$048(a3)		; BLTCPT
	move.l	(a4)+,$054(a3)		; BLTDPT
	move.w	#(32<<6)|1,$058(a3)
	move.l	a4,qptr
	rts

	section	.bss,bss
qptr:	ds.l	1
