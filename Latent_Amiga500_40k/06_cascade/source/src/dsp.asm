; 68000 DSP primitives for boot-time Paula sample synthesis (overflow-safe).

	xdef	dsp_clear16
	xdef	dsp_scale_copy
	xdef	dsp_wave_add
	xdef	dsp_lowpass
	xdef	dsp_peak_abs
	xdef	dsp_to_s8

	section	.text,code

; void dsp_clear16(s16 *dst, u16 n)
dsp_clear16:
	move.l	4(sp),a0
	move.w	10(sp),d0
	beq.s	.done
	subq.w	#1,d0
.lp:	clr.w	(a0)+
	dbf	d0,.lp
.done:	rts

; void dsp_scale_copy(s16 *dst, const s16 *src, u16 n, s16 vol)
; dst[i] = (src[i] * vol) >> 15
dsp_scale_copy:
	move.l	d2,-(sp)
	move.l	8(sp),a0
	move.l	12(sp),a1
	move.w	18(sp),d0
	move.w	22(sp),d2
	beq.s	.done
	tst.w	d0
	beq.s	.done
	subq.w	#1,d0
.lp:	move.w	(a1)+,d1
	muls.w	d2,d1
	add.l	d1,d1
	swap	d1
	move.w	d1,(a0)+
	dbf	d0,.lp
.done:	move.l	(sp)+,d2
	rts

; void dsp_wave_add(s16 *dst, u16 n, u16 phase, u16 inc, const s16 *table)
; adds 1024-entry wavetable scaled by 1/8 (overflow-safe up to 7 voices)
dsp_wave_add:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0		; dst
	move.w	22(sp),d0		; n
	move.w	26(sp),d1		; phase
	move.w	30(sp),d2		; inc
	move.l	32(sp),a1		; table (1024 x s16)
	tst.w	d0
	beq.s	.done
	subq.w	#1,d0
.lp:	move.w	d1,d3
	lsr.w	#6,d3			; top 10 bits = 0..1023
	add.w	d3,d3
	move.w	0(a1,d3.w),d4
	asr.w	#3,d4
	add.w	d4,(a0)+
	add.w	d2,d1
	dbf	d0,.lp
.done:	movem.l	(sp)+,d2-d4
	rts

; void dsp_lowpass(s16 *buf, u16 n, s16 k)
; one-pole IIR: y += ((x - y) * k) >> 15 (overflow-safe)
dsp_lowpass:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.w	22(sp),d0
	move.w	26(sp),d2
	tst.w	d0
	beq.s	.done
	moveq	#0,d3
	subq.w	#1,d0
.lp:	move.w	(a0),d1
	asr.w	#1,d1
	move.w	d3,d4
	asr.w	#1,d4
	sub.w	d4,d1
	muls.w	d2,d1
	asr.l	#7,d1
	asr.l	#7,d1
	add.w	d1,d3
	move.w	d3,(a0)+
	dbf	d0,.lp
.done:	movem.l	(sp)+,d2-d4
	rts

; u16 dsp_peak_abs(const s16 *src, u16 n)
dsp_peak_abs:
	move.l	d2,-(sp)
	move.l	8(sp),a0
	move.w	14(sp),d1
	moveq	#0,d0
	tst.w	d1
	beq.s	.done
	subq.w	#1,d1
.lp:	move.w	(a0)+,d2
	bpl.s	.pos
	neg.w	d2
.pos:	cmp.w	d0,d2
	bls.s	.next
	move.w	d2,d0
.next:	dbf	d1,.lp
.done:	move.l	(sp)+,d2
	rts

; void dsp_to_s8(s8 *dst, const s16 *src, u16 n, s16 scale)
dsp_to_s8:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.l	16(sp),a1
	move.w	22(sp),d0
	move.w	26(sp),d2
	tst.w	d0
	beq.s	.done
	subq.w	#1,d0
.lp:	move.w	(a1)+,d1
	muls.w	d2,d1
	add.l	d1,d1
	swap	d1
	cmp.w	#127,d1
	ble.s	.chk_lo
	moveq	#127,d1
	bra.s	.st
.chk_lo:
	cmp.w	#-127,d1
	bge.s	.st
	moveq	#-127,d1
.st:	move.b	d1,(a0)+
	dbf	d0,.lp
.done:	movem.l	(sp)+,d2-d3
	rts
