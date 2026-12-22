; Shared LZ4-style stream decoder for trusted output of tools/lzmain.py.
; A0 = input, D4 = packed bytes, A1 = output. Leaves A1 at output end.
; Clobbers D0-D4/A0-A2. Caller supplies a global label and return code.
; A stream may end after literals OR a match. Never fetch a padding token.
; Lengths are 32-bit. DBRA leaves the low word at $ffff, so subtract
; $10000 after each group to continue while the high word was nonzero.
        add.l	a0,d4
.tok:   cmp.l   d4,a0
        bhs.w   .done
        moveq	#0,d0
	move.b	(a0)+,d0
	move.l  d0,d1
	lsr.w	#4,d1			; literal count
	and.w	#15,d0			; match length - 4
	cmp.w	#15,d1
	bne.s	.lit
.l1:	moveq	#0,d2
	move.b	(a0)+,d2
	add.l   d2,d1
	cmp.b	#255,d2
	beq.s	.l1
.lit:	move.l  d1,d2
	lsr.l   #2,d2
	beq.s	.l4e
	subq.l  #1,d2
.l4:	move.b	(a0)+,(a1)+
	move.b	(a0)+,(a1)+
	move.b	(a0)+,(a1)+
	move.b	(a0)+,(a1)+
	dbra    d2,.l4
        sub.l   #$10000,d2
        bcc.s   .l4
.l4e:	and.w	#3,d1
	beq.s	.nl
	subq.l  #1,d1
.l1c:	move.b	(a0)+,(a1)+
	dbra	d1,.l1c
.nl:	cmp.l	d4,a0
	bhs.s	.done
	moveq	#0,d2
	move.b	(a0)+,d2
	lsl.w	#8,d2
	move.b	(a0)+,d2
	move.l	a1,a2
	sub.l	d2,a2			; match source
	addq.w	#4,d0
	cmp.w	#19,d0
	bne.s	.mc
.m1:	moveq	#0,d3
	move.b	(a0)+,d3
	add.l   d3,d0
	cmp.b	#255,d3
	beq.s	.m1
.mc:	move.l  d0,d1
	lsr.l   #2,d1
	beq.s	.m4e
	subq.l  #1,d1
.m4:	move.b	(a2)+,(a1)+
	move.b	(a2)+,(a1)+
	move.b	(a2)+,(a1)+
	move.b	(a2)+,(a1)+
	dbra    d1,.m4
        sub.l   #$10000,d1
        bcc.s   .m4
.m4e:	and.w	#3,d0
	beq.w   .tok
	subq.l  #1,d0
.m1c:	move.b	(a2)+,(a1)+
	dbra	d0,.m1c
	bra	.tok
.done:
