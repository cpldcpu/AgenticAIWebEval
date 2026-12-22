; DSP kernels for the startup synth: the inner loops gcc compiles badly on the 68000.
; Written for this production. C ABI: args are 32-bit stack slots (u16 in the low word).
; All lengths n must be 1..65535.

	xdef	peak_abs
	xdef	to_s8
	xdef	clear16
	xdef	osc_add
	xdef	sine_amp
	xdef	lp_shift
	xdef	copy16
	xdef	to_u8
	xdef	mul_env

	section	.text,code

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

; void to_s8(s8 *dst, const s16 *src, u16 n, s16 scale): dst[i] = src[i] * scale >> 16
to_s8:
	move.l	d2,-(sp)
	move.l	8(sp),a0
	move.l	12(sp),a1
	move.w	18(sp),d1
	move.w	22(sp),d2
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	muls.w	d2,d0
	swap	d0
	move.b	d0,(a0)+
	dbra	d1,.l
	move.l	(sp)+,d2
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


; void osc_add(s16 *dst, u16 n, u32 phase, u32 inc, const s16 *table): dst[i] += table at phase,
; a 1024-entry single-cycle table; one cycle is 2^27 of phase (so a 32-bit step closes a loop
; of a whole number of cycles exactly). n even.
osc_add:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.w	22(sp),d3
	move.l	24(sp),d1
	move.l	28(sp),d2
	move.l	32(sp),a1
	move.w	#$07fe,d4
	lsr.w	#1,d3
	subq.w	#1,d3
.l:	move.l	d1,d0
	swap	d0
	and.w	d4,d0
	move.w	(a1,d0.w),d0
	add.w	d0,(a0)+
	add.l	d2,d1
	move.l	d1,d0
	swap	d0
	and.w	d4,d0
	move.w	(a1,d0.w),d0
	add.w	d0,(a0)+
	add.l	d2,d1
	dbra	d3,.l
	movem.l	(sp)+,d2-d4
	rts

; void to_u8(u8 *dst, const s16 *src, u16 n, s16 scale, u16 off): dst[i] = (src[i] * scale >> 16) + off
to_u8:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.l	16(sp),a1
	move.w	22(sp),d1
	move.w	26(sp),d2
	move.w	30(sp),d3
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	muls.w	d2,d0
	swap	d0
	add.b	d3,d0
	move.b	d0,(a0)+
	dbra	d1,.l
	movem.l	(sp)+,d2-d3
	rts

; void mul_env(s16 *dst, const s16 *src, const s16 *env, u16 n): dst[i] += src[i] * env[i] >> 15
mul_env:
	move.l	a2,-(sp)
	move.l	8(sp),a0
	move.l	12(sp),a1
	move.l	16(sp),a2
	move.w	22(sp),d1
	subq.w	#1,d1
.l:	move.w	(a1)+,d0
	muls.w	(a2)+,d0
	add.l	d0,d0
	swap	d0
	add.w	d0,(a0)+
	dbra	d1,.l
	move.l	(sp)+,a2
	rts

; s16 lp_shift(s16 *buf, u16 n, u16 shift, s16 state): one pole in place, y += (x - y) >> shift;
; returns the state, so a sweep can go on in pieces
lp_shift:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.w	18(sp),d1
	move.w	22(sp),d2
	move.w	26(sp),d3
	subq.w	#1,d1
.l:	move.w	(a0),d0
	sub.w	d3,d0
	asr.w	d2,d0
	add.w	d0,d3
	move.w	d3,(a0)+
	dbra	d1,.l
	move.w	d3,d0
	movem.l	(sp)+,d2-d3
	rts

; void copy16(s16 *dst, const s16 *src, u16 n): n even
copy16:
	move.l	4(sp),a0
	move.l	8(sp),a1
	move.w	14(sp),d1
	lsr.w	#1,d1
	subq.w	#1,d1
.l:	move.l	(a1)+,(a0)+
	dbra	d1,.l
	rts

; u16 sine_amp(s16 *dst, u16 n, u16 phase, u16 inc, s16 amp, const s16 *sine): dst[i] +=
; sine[phase >> 6] * amp >> 15 (a 1024-entry Q15 table, 16-bit phase); returns the phase
sine_amp:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.w	22(sp),d3
	move.w	26(sp),d1
	move.w	30(sp),d2
	move.w	34(sp),d4
	move.l	36(sp),a1
	subq.w	#1,d3
.l:	move.w	d1,d0
	lsr.w	#6,d0
	add.w	d0,d0
	move.w	(a1,d0.w),d0
	muls.w	d4,d0
	add.l	d0,d0
	swap	d0
	add.w	d0,(a0)+
	add.w	d2,d1
	dbra	d3,.l
	move.w	d1,d0
	movem.l	(sp)+,d2-d4
	rts
