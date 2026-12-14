; DSP kernels for the startup synth: the inner loops gcc compiles badly on the 68000.
; Written for this production. C ABI: args are 32-bit stack slots (u16 in the low word).
; All lengths n must be 1..65535.

	xdef	saw_add
	xdef	wave_add
	xdef	add16
	xdef	scale_copy
	xdef	lowpass
	xdef	peak_abs
	xdef	to_s8
	xdef	clear16

	section	.text,code

; void saw_add(s16 *dst, u16 n, u16 phase, u16 inc, u16 shift): dst[i] += (s16)phase >> shift
saw_add:
	movem.l	d2-d4,-(sp)
	move.l	16(sp),a0
	move.w	22(sp),d3
	move.w	26(sp),d1
	move.w	30(sp),d2
	move.w	34(sp),d4
	subq.w	#1,d3
.l:	move.w	d1,d0
	add.w	d2,d1
	asr.w	d4,d0
	add.w	d0,(a0)+
	dbra	d3,.l
	movem.l	(sp)+,d2-d4
	rts

; void wave_add(s16 *dst, u16 n, u16 phase, u16 inc, const s16 *table): dst[i] += table[phase >> 6]
; (1024-entry single-cycle table, e.g. a band-limited saw)
wave_add:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.w	18(sp),d3
	move.w	22(sp),d1
	move.w	26(sp),d2
	move.l	28(sp),a1
	subq.w	#1,d3
.l:	move.w	d1,d0
	add.w	d2,d1
	lsr.w	#6,d0
	add.w	d0,d0
	move.w	(a1,d0.w),d0
	add.w	d0,(a0)+
	dbra	d3,.l
	movem.l	(sp)+,d2-d3
	rts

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

; void lowpass(s16 *buf, u16 n, s16 k): one pole in place, y += (x - y) * k >> 15, y0 = 0.
; |x| must stay below 16384 so that x - y fits in 16 bits.
lowpass:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.w	18(sp),d1
	move.w	22(sp),d2
	moveq	#0,d3
	subq.w	#1,d1
.l:	move.w	(a0),d0
	sub.w	d3,d0
	muls.w	d2,d0
	add.l	d0,d0
	swap	d0
	add.w	d0,d3
	move.w	d3,(a0)+
	dbra	d1,.l
	movem.l	(sp)+,d2-d3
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

; void chunky_put(u16 *cells, const u16 *src, u16 row0, u16 nrows)
; writes 40 colours per cell row into the 8 copper lines of that row (line stride 172 bytes)
	xdef	chunky_put
chunky_put:
	movem.l	d2-d3,-(sp)
	move.l	12(sp),a0
	move.l	16(sp),a1
	move.w	22(sp),d0
	move.w	26(sp),d1
	beq.s	.done
	move.w	d0,d2
	mulu.w	#1376,d2		; 8 lines * 168 bytes per cell row
	add.l	d2,a0
	mulu.w	#80,d0			; 40 words per source row
	add.l	d0,a1
	subq.w	#1,d1
.row:	moveq	#39,d2
.col:	move.w	(a1)+,d0
	move.w	d0,(a0)
	move.w	d0,172(a0)
	move.w	d0,344(a0)
	move.w	d0,516(a0)
	move.w	d0,688(a0)
	move.w	d0,860(a0)
	move.w	d0,1032(a0)
	move.w	d0,1204(a0)
	addq.l	#4,a0
	dbra	d2,.col
	lea	1216(a0),a0
	dbra	d1,.row
.done:	movem.l	(sp)+,d2-d3
	rts
