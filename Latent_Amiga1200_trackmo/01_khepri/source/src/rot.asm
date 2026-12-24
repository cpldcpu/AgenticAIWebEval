; The rotator's loops. Each pass fits the instruction cache (256 bytes): centres of the lines, then the lines of u, of v, and the light.
; Rows of waves lie in banks of 64 KB, whole in one bank; each bank starts with the same edges and a zero row. So most lines change only the
; low words of the pointers, and two upper words can follow per line. A plane whose turn comes later keeps a row of a line before.
	xdef	ground_centres,rot_centres,rot_clear,rot_u,rot_v,rot_ul,rot_vl,rot_uf,rot_vf,rot_light
FAR	equ	937		; a texel is wider than half a screen from here on
CEN	equ	8		; struct { log den; u; log den; v } -> u and v become the delays
LINE	equ	52
FLINE	equ	72		; with five pointers of sprites
LO	equ	14
CON1	equ	46
CON4	equ	50
SLOTU	equ	4		; the slots for upper words come first in a line
LINES	equ	232
EDGES	equ	768
ZERO	equ	11264		; the zero row of a bank, behind the edges

; void rot_centres(struct cen *to, s32 den, s32 dstep4, s32 yd, s32 D4, s32 su, s32 sv, u32 u, u32 v, const u16 *logden)
; exact on every fourth line, straight between them: the error stays far below a line even near the horizon
rot_centres:
	movem.l	d2-d7/a2-a4,-(sp)
	movem.l	40(sp),a0/a2-a3		; to, den, dstep
	move.l	a2,d7
	movem.l	52(sp),d6/a4		; yd, D
	movem.l	60(sp),d2-d5		; su, sv, u, v
	move.l	76(sp),a1
	moveq	#4,d0
	add.w	rot_lines,d0
	lea	(a0,d0.w*8),a2
.l:	move.l	d6,d0
	swap	d7			; den and its step have 16 bits behind the point
	divs.w	d7,d0
	bvs	.far
.b:	move.w	d0,d1
	muls.w	d2,d0
	lsl.l	#7,d0
	swap	d0
	add.w	d4,d0
	muls.w	d3,d1
	lsl.l	#7,d1
	swap	d1
	add.w	d5,d1
	swap	d0
	move.w	d1,d0
	moveq	#0,d1
	move.w	d7,d1
	swap	d7
	lsr.w	#3,d1
	move.w	(a1,d1.l*2),(a0)
	move.w	(a0),4(a0)
	move.w	d0,6(a0)
	swap	d0
	move.w	d0,2(a0)
	lea	4*CEN(a0),a0
	add.l	a4,d6
	sub.l	a3,d7
	cmp.l	a2,a0
	bne.s	.l
	move.l	40(sp),a0
	movem.l	(a0),d0/d1		; ld : u, ld : v
	move.w	rot_lines,d7
	lsr.w	#2,d7
	subq.w	#1,d7
.m:	move.l	4*CEN(a0),d2
	move.l	4*CEN+4(a0),d3
	move.l	d2,a1
	move.l	d3,a2
	sub.w	d0,d2
	sub.w	d1,d3
	asr.w	#2,d2
	asr.w	#2,d3
	swap	d0
	swap	d1
	swap	d2
	swap	d3
	sub.w	d0,d2
	asr.w	#2,d2
	move.w	d2,d3
	addq.l	#CEN,a0
	rept	3
	add.w	d2,d0
	add.w	d3,d1
	swap	d0
	swap	d1
	swap	d2
	swap	d3
	add.w	d2,d0
	add.w	d3,d1
	move.l	d0,(a0)+
	move.l	d1,(a0)+
	swap	d0
	swap	d1
	swap	d2
	swap	d3
	endr
	move.l	a1,d0
	move.l	a2,d1
	dbf	d7,.m
	movem.l	(sp)+,d2-d7/a2-a4
	rts
.far:	moveq	#0,d0
	bra	.b

; void ground_centres(struct cen *to, const s16 *k, s32 su, s32 sv, u32 u, u32 v, u32 groups)
; the same for a floor that is always at the same place on the screen: distances k of every fourth line, and the logarithms are there already
	cnop	0,4
ground_centres:
	movem.l	d2-d7/a2,-(sp)
	movem.l	32(sp),a0-a1
	movem.l	40(sp),d2-d6
	move.w	(a1)+,d0
	move.w	d0,d1
	muls.w	d2,d0
	lsl.l	#7,d0
	swap	d0
	add.w	d4,d0
	muls.w	d3,d1
	lsl.l	#7,d1
	swap	d1
	add.w	d5,d1
	move.l	d6,a2
.l:	move.w	d0,2(a0)
	move.w	(a1)+,d6
	move.w	d6,d7
	muls.w	d2,d6
	lsl.l	#7,d6
	swap	d6
	add.w	d4,d6
	sub.w	d0,d6
	asr.w	#2,d6
	move.w	d1,6(a0)
	muls.w	d3,d7
	lsl.l	#7,d7
	swap	d7
	add.w	d5,d7
	sub.w	d1,d7
	asr.w	#2,d7
	add.w	d6,d0
	move.w	d0,10(a0)
	add.w	d7,d1
	move.w	d1,14(a0)
	add.w	d6,d0
	move.w	d0,18(a0)
	add.w	d7,d1
	move.w	d1,22(a0)
	add.w	d6,d0
	move.w	d0,26(a0)
	add.w	d7,d1
	move.w	d1,30(a0)
	add.w	d6,d0
	add.w	d7,d1
	lea	32(a0),a0
	subq.l	#1,a2
	move.l	a2,d6
	bne.s	.l
	movem.l	(sp)+,d2-d7/a2
	rts

; void rot_clear(u32 *used)   the slots for upper halves that this list used the last time: nothing again. used: count, addresses
rot_clear:
	move.l	4(sp),a0
	move.l	a0,used
	move.l	(a0),d0
	clr.l	(a0)+
	move.l	#$01fe0000,d1
	bra.s	.n
.l:	move.l	(a0)+,a1
	move.l	d1,(a1)
.n:	dbf	d0,.l
	rts

; void rot_x(u16 *q, struct cen *c, s32 index, u32 xor, u32 banks, const u16 *delay, const void *par)
; par[i]: 16 texels in units, half a screen, 4 banks, 4 low words. For far ones: a texel, half a screen in 1/4096 texel
ROT	macro			; \1: 0 u, 1 v    \2: 1 if plane 3 is light    \3: bytes a line
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a6
	move.l	52(sp),a0
	move.l	56(sp),d5
	move.l	60(sp),d4
	movem.l	64(sp),d6/a3
	move.l	72(sp),a1
	lea	(LO+\1*4)(a6),a6
	lea	edges,a5
	move.w	rot_lines,d7
	subq.w	#1,d7
.near\@:
	move.l	\1*4(a0),d1		; every access to chip RAM counts: long words
	move.l	d1,d0
	swap	d0
	add.w	d5,d0
	cmp.w	#FAR,d0
	bge	.far\@
	add.w	d0,d0
	lea	(a1,d0.w*8),a4
	move.l	(a4)+,d2
	sub.w	d2,d1
	move.b	d4,d3
	bclr	#15,d1
	ifeq	\2
	beq.s	.p\@
	eor.b	#$40<<\1,d3
.p\@:
	endc
	swap	d2
	mulu.w	d2,d1
	swap	d1
	ifne	\2
	move.w	d1,d2			; the light needs the delay
	neg.w	d2
	and.w	#127,d2
	move.w	d2,(2+\1*4)(a0)
	endc
	move.l	(a3,d1.w*4),d1		; words to skip : delay
	ifeq	\1
	move.w	d1,(CON1-LO)(a6)
	move.b	d3,(CON4-LO)(a6)
	else
	or.w	d1,(CON1-LO-4)(a6)
	or.b	d3,(CON4-LO-4)(a6)
	endc
	swap	d1
	move.l	(a4)+,d0
	ifne	\2
	move.b	d6,d0
	endc
	cmp.l	d6,d0
	bne.s	.bank\@
	move.l	(a4)+,d0
	add.w	d1,d0
	move.w	d0,8(a6)
	swap	d0
	add.w	d1,d0
	move.w	d0,(a6)
	move.l	(a4),d0
	ifeq	\2
	add.w	d1,d0
	move.w	d0,24(a6)
	endc
	swap	d0
	add.w	d1,d0
	move.w	d0,16(a6)
.next\@:
	addq.l	#CEN,a0
	lea	\3(a6),a6
	dbf	d7,.near\@
	move.l	d6,d0			; the banks of the last line
	movem.l	(sp)+,d2-d7/a2-a6
	rts

.bank\@:				; d0 banks wanted, d6 banks set, d1 offset, a4 row
	moveq	#0,d2			; plane, and bit 15: the slot is used
	move.l	a6,a5
.bl\@:	rol.l	#8,d0
	rol.l	#8,d6
	move.w	(a4),d3
	cmp.b	d0,d6
	beq.s	.put\@
	tst.w	d2
	bmi.s	.lag\@
	bsr	.slot\@
	bra.s	.put\@
.lag\@:	movem.l	d0/d2/d4/a0/a4,-(sp)
	and.w	#3,d2
	moveq	#12,d4
	move.w	#ZERO,d3
.lb\@:	subq.l	#CEN,a0
	move.w	(a0),d0
	add.w	d5,d0
	cmp.w	#FAR,d0
	bge.s	.le\@
	add.w	d0,d0
	lea	(a1,d0.w*8),a4
	cmp.b	4(a4,d2.w),d6
	beq.s	.lf\@
	subq.w	#1,d4
	bne.s	.lb\@
	bra.s	.le\@
.lf\@:	move.w	8(a4,d2.w*2),d3
.le\@:	movem.l	(sp)+,d0/d2/d4/a0/a4
.put\@:	add.w	d1,d3
	move.w	d3,(a5)
	addq.l	#8,a5
	addq.l	#2,a4
	addq.b	#1,d2
	cmp.b	#4-\2,d2
	bne	.bl\@
	ifne	\2
	rol.l	#8,d6
	endc
	lea	edges,a5
	bra	.next\@

.slot\@:				; the plane d2 changes from bank d6.b to d0.b. Read upwards (mirror), the line before changes it back
	movem.l	d0/d2-d3/a4-a5,-(sp)
	and.w	#3,d2
	lsl.w	#3,d2
	add.w	#$e0+\1*4,d2
	swap	d2
	clr.w	d2
	move.l	d2,d3
	move.b	d0,d2
	move.b	d6,d3
	lea	(SLOTU-LO)(a6),a4
	move.l	d2,(a4)
	move.l	used,a5
	move.l	(a5),d0
	addq.l	#1,d0
	move.l	a4,(a5,d0.l*4)
	move.l	rot_mirror,d2
	beq.s	.nm\@
	add.l	#\1*8,d2
	sub.l	a4,d2
	move.l	d2,a4
	move.l	d3,(a4)
	addq.l	#1,d0
	move.l	a4,(a5,d0.l*4)
.nm\@:	move.l	d0,(a5)
	movem.l	(sp)+,d0/d2-d3/a4-a5
	move.b	d0,d6
	or.w	#$8000,d2
	rts

; one edge in view at most, or two of bit 0; the edges are in every bank. edges[n + 64]: the row with n zeros before the ones
.again\@:
	move.l	\1*4(a0),d1
	move.l	d1,d0
	swap	d0
	add.w	d5,d0
	cmp.w	#FAR,d0
	blt	.near\@
.far\@:	add.w	d0,d0
	lea	(a1,d0.w*8),a4
	move.l	(a4),d2
	sub.w	d2,d1
	swap	d2			; a texel in units
	swap	d7			; the counter rests above
	move.w	d1,d3
	rol.w	#4,d3
	and.w	#15,d3			; the texel at the left edge
	and.w	#4095,d1
	move.w	d1,a2			; the part of it that is gone
	neg.w	d1
	add.w	#4096,d1
	mulu.w	d2,d1
	lsl.l	#4,d1
	swap	d1			; units to the first edge
	move.w	d3,d7
	addq.w	#1,d7
	eor.w	d3,d7			; the bits that change there: 1, 3, 7 or 15
	move.w	d3,d0
	swap	d3
	move.w	d0,d3			; the texel's number rests above
	move.b	(EDGES*2.w,a5,d3.w),d3
	ifne	\1
	add.b	d3,d3
	endc
	eor.b	d4,d3
	ifne	\2
	and.b	#$3f,d3
	clr.w	(2+\1*4)(a0)		; no delay
	endc
	ifeq	\1
	move.b	d3,(CON4-LO)(a6)
	else
	or.b	d3,(CON4-LO-4)(a6)
	endc
	cmp.w	#1280,d1
	bcc.w	.none\@
	add.w	d1,d2
	bcs.w	.one\@
	cmp.w	#1280,d2
	bcc.w	.one\@
	sub.w	d1,d2			; two edges: a texel again. The first of the usual rows is a wave, and its delay goes for all
	move.l	4(a4),d0
	rol.l	#8,d0
	rol.l	#8,d6
	cmp.b	d6,d0
	bne.w	.wb\@
.wc\@:	ror.l	#8,d6
	move.w	10(a4),d1		; where the wave has its third edge: this is the first in view
	subq.w	#1,d7			; only bit 0 changes there? then the others do at the second
	bne.s	.t2\@
	move.w	12(a4),d1
	swap	d3
	addq.w	#1,d3
	move.w	d3,d7
	addq.w	#1,d7
	eor.w	d3,d7
.t2\@:	move.w	a2,d0
	mulu.w	d2,d0
	lsl.l	#4,d0
	swap	d0
	add.w	d2,d0
	add.w	d2,d0			; a period on: a word lies before the picture
	move.w	d0,d2
	ifne	\2
	neg.w	d2
	and.w	#127,d2
	move.w	d2,(2+\1*4)(a0)
	neg.w	d2
	endc
	and.w	#127,d2
	move.w	(2,a3,d2.w*4),d2
	ifne	\1
	or.w	d2,(CON1-LO-4)(a6)
	endc
	subq.w	#1,d0
	lsr.w	#4,d0
	and.w	#$fff8,d0
	move.w	d0,d3
	lsl.w	#3,d3
	sub.w	d3,d1			; the others: the same place in their row
	neg.w	d1
	add.w	8(a4),d0
	move.w	d0,(a6)
	move.w	((640+64)*2.w,a5,d1.w*2),d1
.f3\@:	move.w	#ZERO,d3
	lsr.w	#2,d7
	bcs.s	.b1\@
	move.w	d3,d1
.b1\@:	move.w	d1,8(a6)
	lsr.w	#1,d7
	bcs.s	.b3\@
	move.w	d3,d1
.b3\@:	move.w	d1,16(a6)
	ifeq	\2
	lsr.w	#1,d7
	bcs.s	.b5\@
	move.w	d3,d1
.b5\@:	move.w	d1,24(a6)
	endc
	ifeq	\1
	move.w	d2,(CON1-LO)(a6)
	endc
	swap	d7
	addq.l	#CEN,a0
	lea	\3(a6),a6
	dbf	d7,.again\@
	move.l	d6,d0
	movem.l	(sp)+,d2-d7/a2-a6
	rts
.one\@:	lsr.w	#1,d1			; one edge
	neg.w	d1
	move.w	(640*2.w,a5,d1.w*2),d1
.f0\@:	moveq	#0,d2
	move.w	d1,(a6)
	bra.w	.f3\@
.none\@:
	clr.w	d7			; not the counter above
	move.w	#ZERO,d1
	bra.s	.f0\@
.wb\@:					; the wave's bank
	move.l	d2,-(sp)
	moveq	#0,d2
	bsr	.slot\@
	move.l	(sp)+,d2
	bra.w	.wc\@
	endm

rot_u:	ROT	0,0,LINE
rot_v:	ROT	1,0,LINE
rot_ul:	ROT	0,1,LINE
rot_vl:	ROT	1,1,LINE
rot_uf:	ROT	0,0,FLINE
rot_vf:	ROT	1,0,FLINE

; void rot_light(u16 *q, struct cen *c, s32 psi, s32 ly)   the lamp's rows: 2 lines share one; 8 copies, 16 units apart, 8 KB each
rot_light:
	movem.l	d2-d6,-(sp)
	movem.l	24(sp),a0/a1
	movem.l	32(sp),d2/d3
	neg.w	d3
	lea	LO+24(a0),a0
	move.w	#LINES-1,d6
.l:	move.w	d3,d0
	bpl.s	.pos
	not.w	d0
.pos:	lsr.w	#1,d0
	cmp.w	#50,d0
	bls.s	.in
	moveq	#50,d0
.in:	lsl.w	#7,d0
	move.w	2(a1),d1
	add.w	d2,d1
	lsr.w	#4,d1
	move.w	d1,d5
	and.w	#$fff8,d1
	ror.w	#3,d5
	and.w	#$e000,d5
	or.w	d5,d1
	or.w	d0,d1
	move.w	d1,(a0)
	move.w	6(a1),d1
	add.w	d2,d1
	lsr.w	#4,d1
	move.w	d1,d5
	and.w	#$fff8,d1
	ror.w	#3,d5
	and.w	#$e000,d5
	or.w	d5,d1
	or.w	d0,d1
	move.w	d1,4(a0)
	addq.l	#CEN,a1
	lea	LINE(a0),a0
	addq.w	#1,d3
	dbf	d6,.l
	movem.l	(sp)+,d2-d6
	rts

	section	.bss,bss
used:	ds.l	1
	xdef	edges,spread2,rot_lines,rot_mirror
rot_mirror:	ds.l	1	; both addresses of a slot together, for a list that is also read upwards; or 0
rot_lines:	ds.w	1
	ds.w	1
edges:	ds.w	EDGES
spread2:	ds.b	16
