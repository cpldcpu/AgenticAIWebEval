; void add_voice(const s8 *sample, u32 *pos, u32 step, const u32 *from, u32 *to, u32 longs): to = from + a voice, four samples at a time

	xdef	add_voice
	section	.text,code
	cnop	0,16
get	macro
	lsl.l	#8,d2
	move.b	(a0,d1.w),d2
	add.w	d3,d0
	addx.w	d4,d1
	endm
add_voice:	movem.l	d2-d5/a2,-(sp)
	move.l	24(sp),a0
	move.l	28(sp),a1
	move.l	(a1),d0
	move.l	d0,d1
	swap	d1
	move.l	32(sp),d3
	move.l	d3,d4
	swap	d4
	move.l	36(sp),a2
	move.l	40(sp),a1
	move.l	44(sp),d5
	subq.w	#1,d5
.four	get
	get
	get
	get
	add.l	(a2)+,d2
	move.l	d2,(a1)+
	dbf	d5,.four
	movem.l	(sp)+,d2-d5/a2
	rts
