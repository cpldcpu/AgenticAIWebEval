; void span(u8 *to, u32 n, const u32 *dither, u32 x, u32 vu, s32 dvu, s32 light, s32 dlight): one line of a textured polygon, as texel numbers.
; v and u: 16 texels = 65536; the dither (four pairs: added to v:u, limit of the dark) decides between neighbours.

	xdef	span
	section	.text,code
	cnop	0,16
span:	movem.l	d2-d7,-(sp)
	move.l	28(sp),a0
	move.l	32(sp),d7
	move.l	36(sp),a1
	movem.l	40(sp),d2-d6
	exg	d2,d6			; d6 x, d3 vu, d4 dvu, d5 light, d2 dlight
	and.w	#3,d6
	lsl.w	#3,d6
.pixel	cmp.w	6(a1,d6.w),d5
	bge.s	.dark
	move.l	d3,d0
	add.l	(a1,d6.w),d0
	move.l	d0,d1
	rol.w	#4,d0
	and.w	#15,d0
	swap	d1
	lsr.w	#8,d1
	and.w	#$f0,d1
	or.w	d1,d0
	bne.s	.ok
	moveq	#1,d0
.ok	move.b	d0,(a0)+
	add.l	d4,d3
	add.w	d2,d5
	addq.w	#8,d6
	and.w	#31,d6
	subq.w	#1,d7
	bne.s	.pixel
	movem.l	(sp)+,d2-d7
	rts
.dark	clr.b	(a0)+
	add.l	d4,d3
	add.w	d2,d5
	addq.w	#8,d6
	and.w	#31,d6
	subq.w	#1,d7
	bne.s	.pixel
	movem.l	(sp)+,d2-d7
	rts
