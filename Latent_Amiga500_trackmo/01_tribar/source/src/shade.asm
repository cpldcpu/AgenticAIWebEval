; Copper shading for show.c: the three face colours fall down a ramp, one ramp slot every
; 256/SLOPE lines (SLOPE = 12), the background steps every 32 lines. Only the lines where
; something changes get a WAIT. Written for this production (gcc's code needed ~1000 cycles an
; event; this needs about 100).
;
; u16 *shade_streams(u16 *q, const u16 *fr, const u8 *n, const u16 *bg, s16 i0, s16 i1, s16 i2, s16 lim)
;   q   copper list position          fr  faded ramp, 256 words: fr[128 + k] is ramp slot k
;   n   n[f]: lines until an 8.8 index with fraction f drops a slot (f / SLOPE + 1)
;   bg  8 background colours (one per 32 lines)
;   i0..i2  8.8 ramp index of colours 1-3 at display line 0;  lim  stop before this line
; returns the new q. C ABI: 32-bit stack slots.

	xdef	shade_streams

	section	.text,code

shade_streams:
	movem.l	d2-d7/a2-a6,-(sp)		; 44 bytes
	move.l	48(sp),a0
	move.l	52(sp),a1
	lea	256(a1),a1			; fr[128]
	move.l	56(sp),a2
	move.l	60(sp),a3
	move.w	66(sp),d4
	move.w	70(sp),d5
	move.w	74(sp),d6
	move.w	78(sp),a4			; lim
	moveq	#0,d0
	moveq	#0,d1
	moveq	#0,d2
	moveq	#0,d3
	suba.l	a5,a5				; last WAIT line
.loop:
	move.w	d0,d7				; y = min(d0, d1, d2, d3)
	cmp.w	d1,d7
	ble.s	.m1
	move.w	d1,d7
.m1:	cmp.w	d2,d7
	ble.s	.m2
	move.w	d2,d7
.m2:	cmp.w	d3,d7
	ble.s	.m3
	move.w	d3,d7
.m3:	cmp.w	a4,d7
	bge	.done
	cmp.w	a5,d7
	beq.s	.nowait
	cmp.w	#212,d7				; display line 212 is beam line 256: wrap the WAIT
	blt.s	.nx
	cmpa.w	#212,a5
	bge.s	.nx
	move.l	#$ffdffffe,(a0)+
.nx:	move.w	d7,a5
	move.b	d7,(a0)
	add.b	#$2c,(a0)
	move.b	#$07,1(a0)
	move.w	#$fffe,2(a0)
	addq.l	#4,a0
.nowait:

STREAM	macro	; next line reg, index reg, colour register
	cmp.w	\1,d7
	bne.s	.n\@
	move.w	#\3,(a0)+
	move.w	\2,\1
	asr.w	#7,\1
	and.w	#-2,\1
	move.w	(a1,\1.w),(a0)+
	moveq	#0,\1
	move.b	\2,\1
	move.b	(a2,\1.w),\1			; n lines until the slot drops
	move.w	\1,a6
	add.w	\1,\1
	add.w	a6,\1
	lsl.w	#2,\1				; n * 12
	sub.w	\1,\2
	move.w	a6,\1
	add.w	d7,\1				; next = y + n
.n\@:
	endm

	STREAM	d0,d4,$182
	STREAM	d1,d5,$184
	STREAM	d2,d6,$186
	cmp.w	d3,d7
	bne	.loop
	move.w	#$180,(a0)+
	move.w	d7,d3
	lsr.w	#4,d3
	and.w	#-2,d3
	move.w	(a3,d3.w),(a0)+
	move.w	d7,d3
	add.w	#32,d3
	bra	.loop
.done:
	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2-a6
	rts
