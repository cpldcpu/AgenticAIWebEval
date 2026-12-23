; DSP kernels for the startup synth: the inner loops gcc compiles badly on the 68000.
; Written for this production. C ABI: args are 32-bit stack slots (u16 in the low word).
; All lengths n must be 1..65535.

	xdef	add16
	xdef	scale_copy
	xdef	peak_abs
	xdef	to_s8
	xdef	clear16

	section	.text,code

; void add16(s16 *dst, const s16 *src, u16 n): dst[i] += src[i] (no saturation)
add16:
	move.l	4(sp),a0
	move.l	8(sp),a1
	move.w	14(sp),d1
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	add.w	d0,(a0)+
	dbra	d1,.l
	rts

; void scale_copy(s16 *dst, const s16 *src, u16 n, s16 vol): dst[i] = src[i] * vol >> 15
scale_copy:
	move.l	d2,-(sp)
	move.l	8(sp),a0
	move.l	12(sp),a1
	move.w	18(sp),d1
	move.w	22(sp),d2
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	muls.w	d2,d0
	add.l	d0,d0
	swap	d0
	move.w	d0,(a0)+
	dbra	d1,.l
	move.l	(sp)+,d2
	rts

; u16 peak_abs(const s16 *src, u16 n): largest |src[i]|, at least 1
peak_abs:
	move.l	d2,-(sp)
	move.l	8(sp),a0
	move.w	14(sp),d1
	subq.w	#1,d1
	moveq	#1,d0
.l:	move.w	(a0)+,d2
	bpl.s	.p
	neg.w	d2
.p:	cmp.w	d0,d2
	bls.s	.n
	move.w	d2,d0
.n:	dbra	d1,.l
	move.l	(sp)+,d2
	rts

; void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale): dst[i] = src[i] * scale >> 16. What the rounding loses
; is added to the next sample: the error becomes a faint hiss at the top of the band instead of a rough tail
to_s8:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.l	16(sp),a1
	move.w	22(sp),d1
	move.w	26(sp),d2
	move.l	#$8000,d3
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	muls.w	d2,d0
	add.l	d3,d0
	move.w	d0,d3
	swap	d0
	move.b	d0,(a0)+
	dbra	d1,.l
	movem.l	(sp)+,d2-d3
	rts

; void osc_run(s16 *o, u16 n, u32 step, const s16 *t, s16 vol, u32 phase): adds a 1024-entry table, 32 bits of phase
	xdef	osc_run
osc_run:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.w	22(sp),d1
	move.l	24(sp),d2
	move.l	28(sp),a1
	move.w	34(sp),d3
	move.l	36(sp),d4
	subq.w	#1,d1
.l:	move.l	d4,d0
	swap	d0
	lsr.w	#5,d0
	and.w	#$7fe,d0
	move.w	(a1,d0.w),d0
	muls.w	d3,d0
	add.l	d0,d0
	swap	d0
	add.w	d0,(a0)+
	add.l	d2,d4
	dbra	d1,.l
	movem.l	(sp)+,d2-d4
	rts

; void osc_add(s16 *o, u16 n, u32 step, const s16 *t, u32 phase): the same at full level
	xdef	osc_add
osc_add:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.w	18(sp),d1
	move.l	20(sp),d2
	move.l	24(sp),a1
	move.l	28(sp),d3
	subq.w	#1,d1
.l:	move.l	d3,d0
	swap	d0
	lsr.w	#5,d0
	and.w	#$7fe,d0
	move.w	(a1,d0.w),d0
	add.w	d0,(a0)+
	add.l	d2,d3
	dbra	d1,.l
	movem.l	(sp)+,d2-d3
	rts

; void comb(s16 *wet, s16 *t, const s16 *x, u16 n, u16 d): one echo path of a room. t[i] = x[i] / 8 + 13/16 of what
; came back after d samples, a little duller each time; wet[i] += t[i]. The first d samples of t are x / 8.
	xdef	comb
comb:	movem.l	d2-d5/a2-a3,-(sp)
	move.l	28(sp),a0
	move.l	32(sp),a1
	move.l	36(sp),a2
	move.w	42(sp),d1
	move.w	46(sp),d2
	move.l	a1,a3
	sub.w	d2,d1
	subq.w	#1,d1
	subq.w	#1,d2
.f:	move.w	(a2)+,d0
	asr.w	#3,d0
	move.w	d0,(a1)+
	dbra	d2,.f
	move.w	46(sp),d2
	add.w	d2,d2
	add.w	d2,a0			; the direct sound stays out of the wet path
	moveq	#0,d3
.l:	move.w	(a3)+,d0
	sub.w	d3,d0
	asr.w	#1,d0
	add.w	d0,d3
	move.w	d3,d0
	move.w	d3,d4
	asr.w	#3,d4
	sub.w	d4,d0
	asr.w	#1,d4
	sub.w	d4,d0
	add.w	d0,(a0)+
	move.w	(a2)+,d4
	asr.w	#3,d4
	add.w	d4,d0
	move.w	d0,(a1)+
	dbra	d1,.l
	movem.l	(sp)+,d2-d5/a2-a3
	rts


; void clear16(s16 *dst, u16 n)
clear16:
	move.l	4(sp),a0
	move.w	10(sp),d1
	subq.w	#1,d1
	moveq	#0,d0
.l:	move.w	d0,(a0)+
	dbra	d1,.l
	rts

; void pluck_run(s16 *dst, const s16 *src, u16 n, s16 a, s16 b): dst[i] = a src[i+1] + 2 b (src[i] + src[i+2]) / 2,
; the string: src runs behind dst in the same buffer
	xdef	pluck_run
pluck_run:
	movem.l	d2-d6/a2,-(sp)
	move.l	28(sp),a0
	move.l	32(sp),a1
	move.w	38(sp),d1
	move.w	42(sp),d2
	move.w	46(sp),d3
	subq.w	#1,d1
	move.w	(a1)+,d4
	asr.w	#1,d4			; src[i] / 2
	move.w	(a1)+,d5
.l:	move.w	d4,d0			; d4 = src[i] / 2, d5 = src[i+1]
	move.w	d5,d6
	move.w	d5,d4
	asr.w	#1,d4
	muls.w	d2,d6
	move.w	(a1)+,d5
	move.w	d5,a2
	asr.w	#1,d5
	add.w	d5,d0
	move.w	a2,d5
	muls.w	d3,d0
	add.l	d6,d0
	add.l	d0,d0
	add.l	#$8000,d0
	swap	d0
	move.w	d0,(a0)+
	dbra	d1,.l
	movem.l	(sp)+,d2-d6/a2
	rts
