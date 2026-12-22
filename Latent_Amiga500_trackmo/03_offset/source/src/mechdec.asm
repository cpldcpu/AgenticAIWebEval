; Mechanism ring decoder (format: proto/mech_format.md).
; u8 *mech_unpack(const u8 *stream, const u8 *prev, u8 *dst)
;   Builds one 7040-byte frame from the previous one and one frame record stream. Returns the stream pointer
;   behind the records. prev and dst have the same parity (frame 0 decodes in place over a cleared slot).
	xdef	mech_unpack
	section	.text,code

mech_unpack:
	movem.l	d2-d5/a2,-(sp)
	move.l	24(sp),a0
	move.l	28(sp),a1
	move.l	32(sp),a2
	move.w	#7040,d4
.rec:	moveq	#0,d3
	move.b	(a0)+,d3
	move.w	d3,d2
	and.w	#$3f,d3
	bne.s	.n
	move.b	(a0)+,d3
	add.w	#64,d3
.n:	sub.w	d3,d4
	lsr.w	#6,d2
	beq.s	.copy
	subq.w	#2,d2
	blt.s	.lit
	moveq	#0,d5
	tst.w	d2
	beq.s	.f
	moveq	#-1,d5
.f:	adda.w	d3,a1
	move.l	a2,d1
	btst	#0,d1
	beq.s	.fa
	move.b	d5,(a2)+
	subq.w	#1,d3
.fa:	move.w	d3,d1
	lsr.w	#2,d1
	beq.s	.fb
	subq.w	#1,d1
.fl:	move.l	d5,(a2)+
	dbra	d1,.fl
.fb:	and.w	#3,d3
	beq.s	.next
	subq.w	#1,d3
.fc:	move.b	d5,(a2)+
	dbra	d3,.fc
	bra.s	.next
.lit:	adda.w	d3,a1
	subq.w	#1,d3
.ll:	move.b	(a0)+,(a2)+
	dbra	d3,.ll
	bra.s	.next
.copy:	move.l	a2,d1
	btst	#0,d1
	beq.s	.ca
	move.b	(a1)+,(a2)+
	subq.w	#1,d3
.ca:	move.w	d3,d1
	lsr.w	#2,d1
	beq.s	.cb
	subq.w	#1,d1
.cl:	move.l	(a1)+,(a2)+
	dbra	d1,.cl
.cb:	and.w	#3,d3
	beq.s	.next
	subq.w	#1,d3
.cc:	move.b	(a1)+,(a2)+
	dbra	d3,.cc
.next:	tst.w	d4
	bne	.rec
	move.l	a0,d0
	movem.l	(sp)+,d2-d5/a2
	rts

; u8 *mech_copy(u8 *dst, const u8 *src, u16 chunks): copies chunks * 32 bytes (the poster copy of the closed hold)
	xdef	mech_copy
mech_copy:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a0
	move.l	36(sp),a1
	move.w	42(sp),d1
	subq.w	#1,d1
	blt.s	.e
.c:	movem.l	(a1)+,d0/d2-d7/a2
	movem.l	d0/d2-d7/a2,(a0)
	lea	32(a0),a0
	dbra	d1,.c
.e:	move.l	a0,d0
	movem.l	(sp)+,d2-d7/a2
	rts
