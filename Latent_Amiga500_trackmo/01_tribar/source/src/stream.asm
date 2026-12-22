; Stream mixer kernels (mixer.c) and the level-1 interrupt that runs the mixer.
; Written for this production. C ABI: args are 32-bit stack slots (u16 in the low word).
;
; Samples are unsigned bytes (the sound plus an offset per layer, see audio.h), so the layers add
; four at a time with add.l and no carries between bytes. n is a count of bytes, always even:
; the long loop does n/4, then one word if n is 2 more than a multiple of 4.

	xdef	st_copy
	xdef	st_fill
	xdef	st_add2
	xdef	st_addc
	xdef	st_eor
	xdef	st_echo2
	xdef	lev1
	xref	mix_service

	section	.text,code

; void st_copy(u8 *dl, u8 *dr, const u8 *sl, const u8 *sr, u16 n)
st_copy:
	movem.l	a2-a3,-(sp)
	movem.l	12(sp),a0-a3
	move.w	30(sp),d1
	move.w	d1,d0
	lsr.w	#2,d0
	subq.w	#1,d0
	bmi.s	.w
.l:	move.l	(a2)+,(a0)+
	move.l	(a3)+,(a1)+
	dbra	d0,.l
.w:	btst	#1,d1
	beq.s	.x
	move.w	(a2)+,(a0)+
	move.w	(a3)+,(a1)+
.x:	movem.l	(sp)+,a2-a3
	rts

; void st_fill(u8 *dl, u8 *dr, u32 cl, u32 cr, u16 n): constant bytes (a silent layer's offset)
st_fill:
	move.l	d2,-(sp)
	movem.l	8(sp),a0-a1
	move.l	16(sp),d0
	move.l	20(sp),d1
	move.w	26(sp),d2
	lsr.w	#2,d2
	subq.w	#1,d2
	bmi.s	.w
.l:	move.l	d0,(a0)+
	move.l	d1,(a1)+
	dbra	d2,.l
.w:	btst	#1,27(sp)
	beq.s	.x
	move.w	d0,(a0)+
	move.w	d1,(a1)+
.x:	move.l	(sp)+,d2
	rts

; void st_add2(u8 *dl, u8 *dr, const u8 *s, u16 n): the same sound on both sides (centre)
st_add2:
	move.l	a2,-(sp)
	movem.l	8(sp),a0-a2
	move.w	22(sp),d1
	lsr.w	#2,d1
	subq.w	#1,d1
	bmi.s	.w
.l:	move.l	(a2)+,d0
	add.l	d0,(a0)+
	add.l	d0,(a1)+
	dbra	d1,.l
.w:	btst	#1,23(sp)
	beq.s	.x
	move.w	(a2)+,d0
	add.w	d0,(a0)+
	add.w	d0,(a1)+
.x:	move.l	(sp)+,a2
	rts

; void st_addc(u8 *d, u32 c, u16 n): add a constant to every byte of one side
st_addc:
	move.l	4(sp),a0
	move.l	8(sp),d0
	move.w	14(sp),d1
	lsr.w	#2,d1
	subq.w	#1,d1
	bmi.s	.w
.l:	add.l	d0,(a0)+
	dbra	d1,.l
.w:	btst	#1,15(sp)
	beq.s	.x
	add.w	d0,(a0)+
.x:	rts

; void st_eor(u8 *d, u16 n): unsigned with offset 128 -> signed
st_eor:
	move.l	4(sp),a0
	move.w	10(sp),d1
	move.l	#$80808080,d0
	lsr.w	#2,d1
	subq.w	#1,d1
	bmi.s	.w
.l:	eor.l	d0,(a0)+
	dbra	d1,.l
.w:	btst	#1,11(sp)
	beq.s	.x
	eor.w	d0,(a0)+
.x:	rts

; u32 st_echo2(u8 *d, u16 n, const s8 *src, u32 pos, u32 step2, const u8 *vt): adds src resampled
; at half rate (pos and step2 16.16 from src; one source sample for every two bytes of d, so step2
; is twice the step) through the volume table vt (256 bytes, indexed by the sample as an unsigned
; byte) to d; returns the new pos. n even; src must be readable n * step past pos.
st_echo2:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a1
	move.w	38(sp),d7
	move.l	40(sp),a0
	move.l	44(sp),d3
	move.l	48(sp),d4
	move.l	52(sp),a2
	move.l	d3,d0
	clr.w	d0
	swap	d0
	add.l	d0,a0
	moveq	#0,d1
	move.w	d3,d2
	move.l	d4,d5
	swap	d5
	moveq	#0,d0
	lsr.w	#1,d7
	subq.w	#1,d7
.l:	move.b	(a0,d1.w),d0
	move.b	(a2,d0.w),d0
	add.b	d0,(a1)+
	add.b	d0,(a1)+
	add.w	d4,d2
	addx.w	d5,d1
	dbra	d7,.l
	move.l	d3,d0
	clr.w	d0
	swap	d0
	add.w	d1,d0
	swap	d0
	move.w	d2,d0
	movem.l	(sp)+,d2-d7/a2
	rts

; level 1: the software interrupt the vertical blank requests every frame. The VBL (level 3) and
; the render (level 2) interrupt the mixer; the mixer interrupts the main program (synth, loads)
lev1:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	#$0004,$dff09c		; ack SOFT only (the loader polls DSKBLK itself)
	move.w	#$0004,$dff09c
	jsr	mix_service
	movem.l	(sp)+,d0-d1/a0-a1
	rte
