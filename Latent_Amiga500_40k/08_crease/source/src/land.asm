; CREASE: the country below the darts, a stretch of its Copper list. C ABI: args on the stack, d0/d1/a0/a1 scratch.
; u16 *land_lines(const LandArgs *a): one record per step of one or two raster lines: WAIT, the low words of two
; plane pointers and the scroll register, so that every line is shifted by its own amount; where the next row
; of fields begins, four colours: first the row's dark edge, then its own. Returns the end of the list.
;  0 list   4 rows (per record: depth, offset of the colours, offset of the edge's colours)   8 colours, ready as moves
; 12 shift (long per pixel: byte offset, scroll value)   16 x, 20 its step (16.16)   24 WAIT, 28 its step
; 32 address of the line, 34 its step   36 from plane 1 to plane 2   38 camera   40 records

	xdef	land_lines
	section	.text,code

land_lines:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a0
	move.w	34(a0),d4
	move.w	40(a0),d5
	subq.l	#6,sp
	move.w	d4,(sp)			; step of the address
	move.w	#-1,2(sp)		; the row of the last record
	move.w	d5,4(sp)		; records left
	movem.w	32(a0),d3		; address
	move.w	36(a0),d6
	move.w	38(a0),d7
	move.l	16(a0),d0
	move.l	20(a0),d1
	move.l	24(a0),d2
	move.l	28(a0),a5
	move.l	4(a0),a1
	move.l	8(a0),a2
	move.l	12(a0),a3
	move.l	(a0),a0
	move.w	#$0e6,a4
	sub.l	a6,a6			; colours to put back after a row's edge
.line:	move.l	d2,(a0)+
	add.l	a5,d2
	move.l	d0,d4
	add.l	d1,d0
	swap	d4
	add.w	d4,d4
	add.w	d4,d4
	move.l	(a3,d4.w),d4
	move.w	d4,d5
	swap	d4
	add.w	d3,d4
	move.w	a4,(a0)+
	move.w	d4,(a0)+
	move.w	#$0ee,(a0)+
	add.w	d6,d4
	move.w	d4,(a0)+
	move.w	#$102,(a0)+
	move.w	d5,(a0)+
	add.w	(sp),d3
	move.w	(a1)+,d4
	add.w	d7,d4
	and.w	#$3f00,d4
	cmp.w	2(sp),d4
	bne.s	.row
	addq.l	#4,a1
	move.l	a6,d5
	beq.s	.next
	bra.s	.put
.row:	move.w	d4,2(sp)
	lsr.w	#4,d4
	move.w	d4,d5
	add.w	(a1)+,d5
	lea	(a2,d5.w),a6
	add.w	(a1)+,d4
	cmp.w	d4,d5
	beq.s	.put
	lea	(a2,d4.w),a4		; the edge
	move.l	(a4)+,(a0)+
	move.l	(a4)+,(a0)+
	move.l	(a4)+,(a0)+
	move.l	(a4),(a0)+
	move.w	#$0e6,a4
	bra.s	.next
.put:	move.l	(a6)+,(a0)+
	move.l	(a6)+,(a0)+
	move.l	(a6)+,(a0)+
	move.l	(a6),(a0)+
	sub.l	a6,a6
.next:	subq.w	#1,4(sp)
	bne.s	.line
	move.l	a0,d0
	addq.l	#6,sp
	movem.l	(sp)+,d2-d7/a2-a6
	rts
