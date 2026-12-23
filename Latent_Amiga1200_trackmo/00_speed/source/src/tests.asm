; Small loops to time. void name(const void *src, void *dst, u32 times); every test runs its body of 16 steps "times" times
	section	.text,code
	xdef	t_empty,t_add,t_mulw,t_mull,t_divw,t_read,t_readc,t_write,t_copy,t_tex
START	macro
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a0
	move.l	36(sp),a1
	move.l	40(sp),d7
	move.l	a0,a2
	moveq	#3,d2
	moveq	#77,d3
	moveq	#0,d0
	moveq	#0,d1
	move.l	#$12345,d4
	subq.w	#1,d7
	cnop	0,4
	endm
FINI	macro
	movem.l	(sp)+,d2-d7/a2
	rts
	cnop	0,4
	endm
t_empty: START
.l:	dbra	d7,.l
	FINI
t_add:	START
.l:	rept	16
	add.l	d2,d0
	endr
	dbra	d7,.l
	FINI
t_mulw:	START
.l:	rept	16
	muls.w	d3,d0
	endr
	dbra	d7,.l
	FINI
t_mull:	START
.l:	rept	16
	muls.l	d3,d0
	endr
	dbra	d7,.l
	FINI
t_divw:	START
	move.l	#$12345,d0
.l:	rept	16
	move.l	d4,d0
	divu.w	d3,d0
	endr
	dbra	d7,.l
	FINI
t_read:	START				; one long after the other
.l:	rept	16
	move.l	(a0)+,d0
	endr
	dbra	d7,.l
	FINI
t_readc: START				; the same 64 bytes again and again: what a data cache is worth
.l:	move.l	a2,a0
	rept	16
	move.l	(a0)+,d0
	endr
	dbra	d7,.l
	FINI
t_write: START
.l:	rept	16
	move.l	d0,(a1)+
	endr
	dbra	d7,.l
	FINI
t_copy:	START
.l:	rept	16
	move.l	(a0)+,(a1)+
	endr
	dbra	d7,.l
	FINI
t_tex:	START				; a line of a texture, 256 x 256 bytes, at an angle: 16 pixels
	move.l	#$01000000,d2		; the fractions of u and v add up in one step
	move.l	#$40000103,d3
	moveq	#0,d5
.l:	rept	16
	move.b	(a0,d5.w),(a1)+
	add.l	d3,d0
	addx.w	d3,d5
	endr
	dbra	d7,.l
	FINI
