; Proof (plan 3.3): the per-group writers of the copper list. One entry (24 bytes: WAIT, BPL1PTL..BPL4PTL, BPLCON1) a group of 4 lines.
; void prf_plate(u16 *dst, const s16 *wave, u16 lin, u16 ph, u16 step, u16 n)
;   dst: the pointer word of this plate in the first entry (g = 1); n entries. For g = 1..n: ph = (ph + step) & 510 (bytes into the wave,
;   which holds s16 displacements); word = lin + wave[ph]; lin += 176 (4 rows of 44 bytes) after each entry. (lin, ph: values for g = 0.)
; void prf_scroll(u16 *dst, const u8 *hwa, const u8 *hwb, u16 pha, u16 sta, u16 phb, u16 stb, u16 n)
;   dst: the BPLCON1 word of entry 1. g = 1..n: pha = (pha + sta) & 255; phb likewise; word = hwa[pha] | hwb[phb] (hwb is the table << 4).
	xdef	prf_plate, prf_scroll
	section	.text,code

prf_plate:
	movem.l	d2-d6/a2,-(sp)
	move.l	28(sp),a1
	move.l	32(sp),a0
	move.w	38(sp),d2
	move.w	42(sp),d1
	move.w	46(sp),d4
	move.w	50(sp),d3
	move.w	#510,d6
	move.w	#176,d5
	subq.w	#1,d3
.l:	add.w	d4,d1
	and.w	d6,d1
	move.w	0(a0,d1.w),d0
	add.w	d2,d0
	move.w	d0,(a1)
	add.w	d5,d2
	lea	24(a1),a1
	dbra	d3,.l
	movem.l	(sp)+,d2-d6/a2
	rts

prf_scroll:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a1
	move.l	36(sp),a0
	move.l	40(sp),a2
	move.w	46(sp),d1
	move.w	50(sp),d4
	move.w	54(sp),d2
	move.w	58(sp),d5
	move.w	62(sp),d3
	move.w	#255,d6
	subq.w	#1,d3
.l:	add.w	d4,d1
	and.w	d6,d1
	add.w	d5,d2
	and.w	d6,d2
	moveq	#0,d0
	move.b	0(a0,d1.w),d0
	or.b	0(a2,d2.w),d0
	move.w	d0,(a1)
	lea	24(a1),a1
	dbra	d3,.l
	movem.l	(sp)+,d2-d7/a2
	rts
