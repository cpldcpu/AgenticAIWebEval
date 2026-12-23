; The folded strip as one line per segment, for the dragon curve.
; void strip_draw(u8 *plane0, u8 *plane1, const StripVec *const *segs, const u16 *rows, s32 x, s32 y, u16 n)
; There are only nine directions, so everything about a line but its start is worked out once per
; direction (strip_vec in p_dragon.c). segs: for each segment the address of its direction's record:
;   0 dx, dy (16.16)   8 BLTCON1   10 BLTAPTL   12 BLTBMOD, BLTAMOD   16 BLTSIZE
; rows: byte offset of each line. Even segments go into plane0, odd ones into plane1, so the two sides
; of the paper get their own colour. About 270 cycles a segment.

	xdef	strip_draw
	section	.text,code

seg	macro
	move.l	d7,d1
	swap	d1			; y
	add.w	d1,d1
	move.w	(a3,d1.w),d1
	move.l	d6,d0
	swap	d0			; x
	move.w	d0,d2
	lsr.w	#3,d2
	add.w	d2,d1
	lea	(\1,d1.w),a4
	and.w	d4,d0
	ror.w	#4,d0
	or.w	d3,d0
	move.l	(a2)+,a6
	add.l	(a6)+,d6
	add.l	(a6)+,d7
.w\@:	btst	#6,$02(a5)
	bne.s	.w\@
	move.w	d0,$40(a5)
	move.w	(a6)+,$42(a5)
	move.w	(a6)+,$52(a5)
	move.l	(a6)+,$62(a5)
	move.l	a4,$48(a5)
	move.l	a4,$54(a5)
	move.w	(a6),$58(a5)
	endm

strip_draw:
	movem.l	d2-d7/a2-a6,-(sp)
	lea	$dff000,a5
	movem.l	48(sp),a0-a3
	movem.l	64(sp),d6/d7
	move.w	74(sp),d5
	lsr.w	#1,d5
	subq.w	#1,d5
.wa:	btst	#6,$02(a5)
	bne.s	.wa
	moveq	#-1,d0
	move.l	d0,$44(a5)
	move.l	#$ffff8000,$72(a5)
	move.w	#40,$60(a5)
	move.w	#40,$66(a5)
	move.w	#$0bca,d3		; D = line or background
	moveq	#15,d4
.pair:	seg	a0
	seg	a1
	dbf	d5,.pair
	movem.l	(sp)+,d2-d7/a2-a6
	rts
