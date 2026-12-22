; OFFSET stream kernels (mixer.c), the level-1 interrupt that runs the mixer and the audio interrupt that
; sets sample loops. Written for this production. C ABI: arguments are 32-bit stack slots (u16 in the
; low word), d0/d1/a0/a1 are scratch.
;
; Every layer is unsigned bytes (the sound plus an offset); the offsets of the layers that sum on a side
; total 128, so four bytes add at once as one long with no carries, and one eor $80 makes them signed.

RING	equ	16384

	xdef	fused_tab
	xdef	st_bass
	xdef	st_echo_add
	xdef	st_echo_set
	xdef	lev1
	xdef	lev4
	xref	mix_service
	xref	loop_lc
	xref	loop_len

	section	.text,code

; Fused kernels: one tick of n bytes (n even), n a word of the stack slot after the FArgs pointer.
; FArgs: dst (L; R = dst + RING), d0 d1 d2 (the active drum sources, kick/snare/aux, first ones first),
; pad, keysL, keysR, kl, kr (all long). The silent layers are folded into the constants kl, kr (mixer.c):
;   L = d0+d1+d2 + kl + pad[0] + keysL (+ ring L)     R = d0+d1+d2 + kr + pad[disp] + keysR (+ ring R)     then eor $80
; The pad's right side is the same loop read half a loop later: disp +2950 or -2952.
; ring L / ring R: what the bass and echo kernels have already written there (read when rd bit 0 / bit 1 is set).
; They run first and the eor comes last: the eor lifts a lane by up to 128, so a lane added to afterwards could carry
; into its neighbour. One kernel per (rd 0-2, active drums 0-3, keysL, keysR, disp); fused_tab index
; rd * 32 + drums * 8 + keys * 2 + disp (keys bit 0 = keysL, bit 1 = keysR; rd 0 none, 1 = both, 2 = right only).
fused	macro	; name, drums, keysL, keysR, disp, readL, readR
\1:
	movem.l	d2-d7/a2-a6,-(sp)
	move.l	48(sp),a6
	move.w	54(sp),d4
	movem.l	4(a6),a0-a5
	move.l	28(a6),d6
	move.l	32(a6),d7
	move.l	(a6),a6
	move.l	#$80808080,d3
	move.w	d4,d2
	lsr.w	#2,d2
	subq.w	#1,d2
	bmi	.w\@
.l\@:
	if (\2)==0
	move.l	d6,d0
	move.l	d7,d1
	endif
	if (\2)==1
	move.l	(a0)+,d0
	move.l	d0,d1
	add.l	d6,d0
	add.l	d7,d1
	endif
	if (\2)==2
	move.l	(a0)+,d0
	add.l	(a1)+,d0
	move.l	d0,d1
	add.l	d6,d0
	add.l	d7,d1
	endif
	if (\2)==3
	move.l	(a0)+,d0
	add.l	(a1)+,d0
	add.l	(a2)+,d0
	move.l	d0,d1
	add.l	d6,d0
	add.l	d7,d1
	endif
	add.l	(a3)+,d0
	add.l	\5-4(a3),d1
	if (\3)
	add.l	(a4)+,d0
	endif
	if (\4)
	add.l	(a5)+,d1
	endif
	if (\6)
	add.l	(a6),d0
	endif
	if (\7)
	add.l	RING(a6),d1
	endif
	eor.l	d3,d0
	eor.l	d3,d1
	move.l	d0,(a6)+
	move.l	d1,RING-4(a6)
	dbra	d2,.l\@
.w\@:	btst	#1,d4
	beq.s	.x\@
	if (\2)==0
	move.w	d6,d0
	move.w	d7,d1
	endif
	if (\2)==1
	move.w	(a0)+,d0
	move.w	d0,d1
	add.w	d6,d0
	add.w	d7,d1
	endif
	if (\2)==2
	move.w	(a0)+,d0
	add.w	(a1)+,d0
	move.w	d0,d1
	add.w	d6,d0
	add.w	d7,d1
	endif
	if (\2)==3
	move.w	(a0)+,d0
	add.w	(a1)+,d0
	add.w	(a2)+,d0
	move.w	d0,d1
	add.w	d6,d0
	add.w	d7,d1
	endif
	add.w	(a3)+,d0
	add.w	\5-2(a3),d1
	if (\3)
	add.w	(a4)+,d0
	endif
	if (\4)
	add.w	(a5)+,d1
	endif
	if (\6)
	add.w	(a6),d0
	endif
	if (\7)
	add.w	RING(a6),d1
	endif
	eor.w	d3,d0
	eor.w	d3,d1
	move.w	d0,(a6)+
	move.w	d1,RING-2(a6)
.x\@:	movem.l	(sp)+,d2-d7/a2-a6
	rts
	endm

	fused	stf_0000,0,0,0,2950,0,0
	fused	stf_0001,0,0,0,-2952,0,0
	fused	stf_0010,0,1,0,2950,0,0
	fused	stf_0011,0,1,0,-2952,0,0
	fused	stf_0020,0,0,1,2950,0,0
	fused	stf_0021,0,0,1,-2952,0,0
	fused	stf_0030,0,1,1,2950,0,0
	fused	stf_0031,0,1,1,-2952,0,0
	fused	stf_0100,1,0,0,2950,0,0
	fused	stf_0101,1,0,0,-2952,0,0
	fused	stf_0110,1,1,0,2950,0,0
	fused	stf_0111,1,1,0,-2952,0,0
	fused	stf_0120,1,0,1,2950,0,0
	fused	stf_0121,1,0,1,-2952,0,0
	fused	stf_0130,1,1,1,2950,0,0
	fused	stf_0131,1,1,1,-2952,0,0
	fused	stf_0200,2,0,0,2950,0,0
	fused	stf_0201,2,0,0,-2952,0,0
	fused	stf_0210,2,1,0,2950,0,0
	fused	stf_0211,2,1,0,-2952,0,0
	fused	stf_0220,2,0,1,2950,0,0
	fused	stf_0221,2,0,1,-2952,0,0
	fused	stf_0230,2,1,1,2950,0,0
	fused	stf_0231,2,1,1,-2952,0,0
	fused	stf_0300,3,0,0,2950,0,0
	fused	stf_0301,3,0,0,-2952,0,0
	fused	stf_0310,3,1,0,2950,0,0
	fused	stf_0311,3,1,0,-2952,0,0
	fused	stf_0320,3,0,1,2950,0,0
	fused	stf_0321,3,0,1,-2952,0,0
	fused	stf_0330,3,1,1,2950,0,0
	fused	stf_0331,3,1,1,-2952,0,0
	fused	stf_1000,0,0,0,2950,1,1
	fused	stf_1001,0,0,0,-2952,1,1
	fused	stf_1010,0,1,0,2950,1,1
	fused	stf_1011,0,1,0,-2952,1,1
	fused	stf_1020,0,0,1,2950,1,1
	fused	stf_1021,0,0,1,-2952,1,1
	fused	stf_1030,0,1,1,2950,1,1
	fused	stf_1031,0,1,1,-2952,1,1
	fused	stf_1100,1,0,0,2950,1,1
	fused	stf_1101,1,0,0,-2952,1,1
	fused	stf_1110,1,1,0,2950,1,1
	fused	stf_1111,1,1,0,-2952,1,1
	fused	stf_1120,1,0,1,2950,1,1
	fused	stf_1121,1,0,1,-2952,1,1
	fused	stf_1130,1,1,1,2950,1,1
	fused	stf_1131,1,1,1,-2952,1,1
	fused	stf_1200,2,0,0,2950,1,1
	fused	stf_1201,2,0,0,-2952,1,1
	fused	stf_1210,2,1,0,2950,1,1
	fused	stf_1211,2,1,0,-2952,1,1
	fused	stf_1220,2,0,1,2950,1,1
	fused	stf_1221,2,0,1,-2952,1,1
	fused	stf_1230,2,1,1,2950,1,1
	fused	stf_1231,2,1,1,-2952,1,1
	fused	stf_1300,3,0,0,2950,1,1
	fused	stf_1301,3,0,0,-2952,1,1
	fused	stf_1310,3,1,0,2950,1,1
	fused	stf_1311,3,1,0,-2952,1,1
	fused	stf_1320,3,0,1,2950,1,1
	fused	stf_1321,3,0,1,-2952,1,1
	fused	stf_1330,3,1,1,2950,1,1
	fused	stf_1331,3,1,1,-2952,1,1
	fused	stf_2000,0,0,0,2950,0,1
	fused	stf_2001,0,0,0,-2952,0,1
	fused	stf_2010,0,1,0,2950,0,1
	fused	stf_2011,0,1,0,-2952,0,1
	fused	stf_2020,0,0,1,2950,0,1
	fused	stf_2021,0,0,1,-2952,0,1
	fused	stf_2030,0,1,1,2950,0,1
	fused	stf_2031,0,1,1,-2952,0,1
	fused	stf_2100,1,0,0,2950,0,1
	fused	stf_2101,1,0,0,-2952,0,1
	fused	stf_2110,1,1,0,2950,0,1
	fused	stf_2111,1,1,0,-2952,0,1
	fused	stf_2120,1,0,1,2950,0,1
	fused	stf_2121,1,0,1,-2952,0,1
	fused	stf_2130,1,1,1,2950,0,1
	fused	stf_2131,1,1,1,-2952,0,1
	fused	stf_2200,2,0,0,2950,0,1
	fused	stf_2201,2,0,0,-2952,0,1
	fused	stf_2210,2,1,0,2950,0,1
	fused	stf_2211,2,1,0,-2952,0,1
	fused	stf_2220,2,0,1,2950,0,1
	fused	stf_2221,2,0,1,-2952,0,1
	fused	stf_2230,2,1,1,2950,0,1
	fused	stf_2231,2,1,1,-2952,0,1
	fused	stf_2300,3,0,0,2950,0,1
	fused	stf_2301,3,0,0,-2952,0,1
	fused	stf_2310,3,1,0,2950,0,1
	fused	stf_2311,3,1,0,-2952,0,1
	fused	stf_2320,3,0,1,2950,0,1
	fused	stf_2321,3,0,1,-2952,0,1
	fused	stf_2330,3,1,1,2950,0,1
	fused	stf_2331,3,1,1,-2952,0,1

	cnop	0,4
fused_tab:
	dc.l	stf_0000
	dc.l	stf_0001
	dc.l	stf_0010
	dc.l	stf_0011
	dc.l	stf_0020
	dc.l	stf_0021
	dc.l	stf_0030
	dc.l	stf_0031
	dc.l	stf_0100
	dc.l	stf_0101
	dc.l	stf_0110
	dc.l	stf_0111
	dc.l	stf_0120
	dc.l	stf_0121
	dc.l	stf_0130
	dc.l	stf_0131
	dc.l	stf_0200
	dc.l	stf_0201
	dc.l	stf_0210
	dc.l	stf_0211
	dc.l	stf_0220
	dc.l	stf_0221
	dc.l	stf_0230
	dc.l	stf_0231
	dc.l	stf_0300
	dc.l	stf_0301
	dc.l	stf_0310
	dc.l	stf_0311
	dc.l	stf_0320
	dc.l	stf_0321
	dc.l	stf_0330
	dc.l	stf_0331
	dc.l	stf_1000
	dc.l	stf_1001
	dc.l	stf_1010
	dc.l	stf_1011
	dc.l	stf_1020
	dc.l	stf_1021
	dc.l	stf_1030
	dc.l	stf_1031
	dc.l	stf_1100
	dc.l	stf_1101
	dc.l	stf_1110
	dc.l	stf_1111
	dc.l	stf_1120
	dc.l	stf_1121
	dc.l	stf_1130
	dc.l	stf_1131
	dc.l	stf_1200
	dc.l	stf_1201
	dc.l	stf_1210
	dc.l	stf_1211
	dc.l	stf_1220
	dc.l	stf_1221
	dc.l	stf_1230
	dc.l	stf_1231
	dc.l	stf_1300
	dc.l	stf_1301
	dc.l	stf_1310
	dc.l	stf_1311
	dc.l	stf_1320
	dc.l	stf_1321
	dc.l	stf_1330
	dc.l	stf_1331
	dc.l	stf_2000
	dc.l	stf_2001
	dc.l	stf_2010
	dc.l	stf_2011
	dc.l	stf_2020
	dc.l	stf_2021
	dc.l	stf_2030
	dc.l	stf_2031
	dc.l	stf_2100
	dc.l	stf_2101
	dc.l	stf_2110
	dc.l	stf_2111
	dc.l	stf_2120
	dc.l	stf_2121
	dc.l	stf_2130
	dc.l	stf_2131
	dc.l	stf_2200
	dc.l	stf_2201
	dc.l	stf_2210
	dc.l	stf_2211
	dc.l	stf_2220
	dc.l	stf_2221
	dc.l	stf_2230
	dc.l	stf_2231
	dc.l	stf_2300
	dc.l	stf_2301
	dc.l	stf_2310
	dc.l	stf_2311
	dc.l	stf_2320
	dc.l	stf_2321
	dc.l	stf_2330
	dc.l	stf_2331

; u32 st_bass(u8 *dst, u16 n, const u8 *src, u32 pos, u32 step, const u16 *vt)
; Adds src resampled at half rate (one source sample for every two bytes) to dst (left; the right side at
; dst + RING). pos and step are 16.16 per pair of bytes; vt: 256 words for one volume level, indexed by the
; sample as an unsigned byte, each word the lane value twice. Returns the new pos. n even.
; st_echo_add / st_echo_set: the same for the right side only, adding to what is there or setting it. st_bass sets both sides.
st_bass:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a1
	move.w	38(sp),d7
	move.l	40(sp),a0
	move.l	44(sp),d3
	move.l	48(sp),d4
	move.l	52(sp),a2
	move.l	d3,d0
	clr.w	d0
	swap	d0
	add.l	d0,a0
	moveq	#0,d1
	move.w	d3,d2
	move.l	d4,d5
	swap	d5
	move.w	d7,d6
	lsr.w	#2,d7
	subq.w	#1,d7
	bmi.s	.w
.l:	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	swap	d3
	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	move.l	d3,(a1)+
	move.l	d3,RING-4(a1)
	dbra	d7,.l
.w:	btst	#1,d6
	beq.s	.x
	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	move.w	d3,(a1)+
	move.w	d3,RING-2(a1)
.x:	move.l	44(sp),d0
	clr.w	d0
	swap	d0
	add.w	d1,d0
	swap	d0
	move.w	d2,d0
	movem.l	(sp)+,d2-d7/a2
	rts

echomac	macro	; name, op
\1:
	movem.l	d2-d7/a2,-(sp)
	move.l	32(sp),a1
	move.w	38(sp),d7
	move.l	40(sp),a0
	move.l	44(sp),d3
	move.l	48(sp),d4
	move.l	52(sp),a2
	move.l	d3,d0
	clr.w	d0
	swap	d0
	add.l	d0,a0
	moveq	#0,d1
	move.w	d3,d2
	move.l	d4,d5
	swap	d5
	move.w	d7,d6
	lsr.w	#2,d7
	subq.w	#1,d7
	bmi.s	.w\@
.l\@:	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	swap	d3
	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	\2.l	d3,(a1)+
	dbra	d7,.l\@
.w\@:	btst	#1,d6
	beq.s	.x\@
	moveq	#0,d0
	move.b	(a0,d1.w),d0
	add.w	d0,d0
	move.w	(a2,d0.w),d3
	add.w	d4,d2
	addx.w	d5,d1
	\2.w	d3,(a1)+
.x\@:	move.l	44(sp),d0
	clr.w	d0
	swap	d0
	add.w	d1,d0
	swap	d0
	move.w	d2,d0
	movem.l	(sp)+,d2-d7/a2
	rts

	endm

	echomac	st_echo_add,add
	echomac	st_echo_set,move

; level 1: the software interrupt the vertical blank requests every frame (and the mixer itself while it is
; behind). The VBL (level 3) and the audio interrupts interrupt it; it interrupts the main program (loads).
lev1:	movem.l	d0-d1/a0-a1,-(sp)
	move.w	#$0004,$dff09c		; ack SOFT only (the loader polls DSKBLK itself)
	move.w	#$0004,$dff09c
	jsr	mix_service
	movem.l	(sp)+,d0-d1/a0-a1
	rte

; level 4: a sample on Paula 2 or 3 has just started; set its loop (pointer and length) and mask the interrupt
lev4:	movem.l	d0/a0,-(sp)
	lea	$dff000,a0
	move.w	$1e(a0),d0
	btst	#10,d0
	beq.s	.c2
	move.w	#$0400,$9c(a0)
	move.w	#$0400,$9c(a0)
	move.w	#$0400,$9a(a0)
	move.l	loop_lc+12,$d0(a0)
	move.w	loop_len+6,$d4(a0)
.c2:	btst	#9,d0
	beq.s	.out
	move.w	#$0200,$9c(a0)
	move.w	#$0200,$9c(a0)
	move.w	#$0200,$9a(a0)
	move.l	loop_lc+8,$c0(a0)
	move.w	loop_len+4,$c4(a0)
.out:	movem.l	(sp)+,d0/a0
	rte
