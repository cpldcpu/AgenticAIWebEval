; Run (plan 3.2): the per-line row loops of the drums, and the line-map writer of the guillotine. One copper list entry per line
; (32 bytes, written ahead by run.c); the loops rewrite the modulo values only (the shade pointers are static for a drum).
; Generated text (proto/ has no generator: edit the four loops together).
;   entry: +0 nop/barrier, +4 wait, +8 BPL1MOD +10 value, +12 BPL2MOD +14 value, +16 PTH +18, +20 PTL +22, +24 / +28: two spare moves
; u16 run_rows_{f,r}(u8 *prev, const s32 *S, s32 rc32, const u16 *wtb, u16 prev_ro, u16 n)    modulo into +10 and +14 (BPL1MOD, BPL2MOD)
; u16 run_rows2_{f,r}(same)                                                                    modulo into +14 only (the title: BPL1MOD stays 0)
;   prev: list entry of the line before the first line done here (its modulo is written here), S: the next table entry (f: read upward,
;   r: read downward from the entry after the line), rc32: rotation, 8.8 rows << 8, wtb: ring row offset table biased to row 0,
;   n: lines (>= 1). Line i: row = (rc32 + S) >> 16 (a signed word), ro = wtb[row] (byte offset in the ring plane),
;   modulo of the line before = ro - prev_ro - 40. Returns ro of the last line.
; void run_apply(u8 *e, const u32 *map, u16 prev_ro, u16 n)       lines: map[i] = ro << 16 | ptl; e = entry of the first line.
;   writes PTL into e + 22, and the modulo (ro - prev_ro - 40) into +10 / +14 of the entry before; returns nothing.
	xdef	run_rows_f, run_rows_r, run_rows2_f, run_rows2_r, run_apply
	section	.text,code

run_rows_f:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a4
	move.l	44(sp),a0
	move.l	48(sp),d4
	move.l	52(sp),a3
	move.w	58(sp),d5
	move.w	62(sp),d7
	moveq	#40,d3
	move.w	d7,d6
	lsr.w	#2,d6
	beq	.trun_rows_f
	subq.w	#1,d6
.qrun_rows_f:
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d6,.qrun_rows_f
.trun_rows_f:
	and.w	#3,d7
	beq	.erun_rows_f
	subq.w	#1,d7
.srun_rows_f:
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d7,.srun_rows_f
.erun_rows_f:
	moveq	#0,d0
	move.w	d5,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts

run_rows_r:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a4
	move.l	44(sp),a0
	move.l	48(sp),d4
	move.l	52(sp),a3
	move.w	58(sp),d5
	move.w	62(sp),d7
	moveq	#40,d3
	move.w	d7,d6
	lsr.w	#2,d6
	beq	.trun_rows_r
	subq.w	#1,d6
.qrun_rows_r:
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d6,.qrun_rows_r
.trun_rows_r:
	and.w	#3,d7
	beq	.erun_rows_r
	subq.w	#1,d7
.srun_rows_r:
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,10(a4)
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d7,.srun_rows_r
.erun_rows_r:
	moveq	#0,d0
	move.w	d5,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts

run_rows2_f:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a4
	move.l	44(sp),a0
	move.l	48(sp),d4
	move.l	52(sp),a3
	move.w	58(sp),d5
	move.w	62(sp),d7
	moveq	#40,d3
	move.w	d7,d6
	lsr.w	#2,d6
	beq	.trun_rows2_f
	subq.w	#1,d6
.qrun_rows2_f:
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d6,.qrun_rows2_f
.trun_rows2_f:
	and.w	#3,d7
	beq	.erun_rows2_f
	subq.w	#1,d7
.srun_rows2_f:
	move.l	(a0)+,d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d7,.srun_rows2_f
.erun_rows2_f:
	moveq	#0,d0
	move.w	d5,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts

run_rows2_r:
	movem.l	d2-d7/a2-a4,-(sp)
	move.l	40(sp),a4
	move.l	44(sp),a0
	move.l	48(sp),d4
	move.l	52(sp),a3
	move.w	58(sp),d5
	move.w	62(sp),d7
	moveq	#40,d3
	move.w	d7,d6
	lsr.w	#2,d6
	beq	.trun_rows2_r
	subq.w	#1,d6
.qrun_rows2_r:
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d6,.qrun_rows2_r
.trun_rows2_r:
	and.w	#3,d7
	beq	.erun_rows2_r
	subq.w	#1,d7
.srun_rows2_r:
	move.l	-(a0),d0
	add.l	d4,d0
	swap	d0
	add.w	d0,d0
	move.w	0(a3,d0.w),d1
	move.w	d1,d2
	sub.w	d5,d2
	sub.w	d3,d2
	move.w	d1,d5
	move.w	d2,14(a4)
	lea	32(a4),a4
	dbra	d7,.srun_rows2_r
.erun_rows2_r:
	moveq	#0,d0
	move.w	d5,d0
	movem.l	(sp)+,d2-d7/a2-a4
	rts

run_apply:
	movem.l	d2-d5/a2-a4,-(sp)
	move.l	32(sp),a4
	move.l	36(sp),a0
	move.w	42(sp),d5
	move.w	46(sp),d2
	moveq	#40,d3
	subq.w	#1,d2
.l:	move.l	(a0)+,d0
	move.w	d0,22(a4)
	swap	d0
	move.w	d0,d1
	sub.w	d5,d1
	sub.w	d3,d1
	move.w	d1,-22(a4)
	move.w	d1,-18(a4)
	move.w	d0,d5
	lea	32(a4),a4
	dbra	d2,.l
	movem.l	(sp)+,d2-d5/a2-a4
	rts
