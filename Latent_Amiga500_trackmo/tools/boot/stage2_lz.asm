; Latent trackmo stage 2, LZ variant (disk.json "main_pack": "lz"): file 0 is an LZ4-style stream (tools/lzmain.py), not Shrinkler.
; Latent trackmo stage 2 (written for this section). Position-independent: the boot block reads
; it to any address and jumps here with A0 = the start of the block it read (disk offset 1024)
; and A6 = ExecBase. The OS still runs.
;
; 1. a 16 KB stack of our own
; 2. LZ-decrunch file 0, the main program (a hunk executable), into a temporary buffer
; 3. allocate its hunks with exec, copy them, apply RELOC32, free the temporary buffer
; 4. copy the file table out, Forbid, free the block (this code), jump to the first hunk with
;    A0 = the file table and A6 = ExecBase. Under Forbid no other task can take the freed memory
;    before the jump; FreeMem only writes its 8-byte header over the start of this block.
; Any error turns the screen red and stops.
; File table (see build.mjs): "LTFT", u16 count, u16 0, u32 staging bytes, then 16 bytes per
; file: u32 disk offset, u32 packed size, u32 unpacked size, u16 flags, u16 0.

MAXHUNKS	=	32
STACK		=	16384

stage2:	bra.s	go
	dc.w	0
tableoff:
	dc.l	0			; offset 4: file table offset in this block, set by build.mjs
blocksize:
	dc.l	0			; offset 8: bytes the boot block allocated and read, set by build.mjs

go:	move.l	a0,a4			; a4 = block base (disk offset 1024)
	move.l	a4,a3
	add.l	tableoff(pc),a3		; a3 = file table
	cmp.l	#"LTFT",(a3)
	bne.w	fail

	move.l	#STACK,d0
	moveq	#0,d1
	jsr	-198(a6)		; AllocMem
	tst.l	d0
	beq.w	fail
	move.l	d0,sp
	add.l	#STACK,sp
	sub.w	#MAXHUNKS*4,sp
	move.l	sp,a5			; a5 = hunk bases [MAXHUNKS]

	; file 0: decrunch into a temporary buffer
	move.l	12+8(a3),d0		; unpacked size
	addq.l	#8,d0
	move.l	d0,d6			; d6 = temp size
	moveq	#0,d1
	jsr	-198(a6)
	tst.l	d0
	beq.w	fail
	move.l	d0,a2			; a2 = temp
	move.l	12+0(a3),a0		; disk offset
	sub.w	#1024,a0
	add.l	a4,a0
	move.l	a2,a1
	move.l	12+4(a3),d4		; packed length
	movem.l	a2-a6/d6,-(sp)
	bsr.w	lzdec
	movem.l	(sp)+,a2-a6/d6

	sub.l	a2,a1
	cmp.l	12+8(a3),a1		; decoded length must match the table
	bne.w	fail

	; hunk header
	move.l	a2,a0
	cmp.l	#$3f3,(a0)+
	bne.w	fail
.names:	move.l	(a0)+,d0		; resident library names: none expected, skip any
	beq.s	.named
	lsl.l	#2,d0
	add.l	d0,a0
	bra.s	.names
.named:	addq.l	#4,a0			; table size
	move.l	(a0)+,d0		; first
	move.l	(a0)+,d5		; last
	sub.l	d0,d5			; d5 = hunks - 1
	cmp.l	#MAXHUNKS-1,d5
	bhi.w	fail
	moveq	#0,d4			; hunk index
.alloc:	move.l	(a0)+,d0
	move.l	d0,d1
	and.l	#$3fffffff,d0
	lsl.l	#2,d0			; bytes
	bne.s	.nz
	moveq	#4,d0
.nz:	rol.l	#3,d1			; bit 31 -> bit 2 (MEMF_FAST), bit 30 -> bit 1 (MEMF_CHIP)
	and.l	#6,d1
	cmp.w	#6,d1
	bne.s	.flg
	move.l	(a0)+,d1		; both bits: extended flags follow
.flg:	or.l	#$10000,d1		; MEMF_CLEAR
	move.w	d4,d2
	lsl.w	#2,d2
	move.l	a0,-(sp)
	jsr	-198(a6)
	move.l	(sp)+,a0
	tst.l	d0
	beq.w	fail
	move.l	d0,(a5,d2.w)
	addq.w	#1,d4
	cmp.w	d5,d4
	bls.s	.alloc

	; hunk bodies
	moveq	#0,d4			; d4 = current hunk * 4
.hunk:	move.l	(a0)+,d0
	and.l	#$3fffffff,d0
	cmp.l	#$3e9,d0		; CODE
	beq.s	.copy
	cmp.l	#$3ea,d0		; DATA
	beq.s	.copy
	cmp.l	#$3eb,d0		; BSS: already cleared
	beq.s	.skip1
	cmp.l	#$3ec,d0		; RELOC32
	beq.s	.reloc
	cmp.l	#$3f0,d0		; SYMBOL
	beq.s	.sym
	cmp.l	#$3f1,d0		; DEBUG
	beq.s	.debug
	cmp.l	#$3f2,d0		; END
	bne.w	fail
	addq.w	#4,d4
	move.w	d5,d0
	lsl.w	#2,d0
	cmp.w	d0,d4
	bls.s	.hunk
	bra.s	.loaded

.copy:	move.l	(a0)+,d0
	move.l	(a5,d4.w),a1
	bra.s	.cpe
.cpl:	move.l	(a0)+,(a1)+
.cpe:	subq.l	#1,d0
	bpl.s	.cpl
	bra.s	.hunk
.skip1:	addq.l	#4,a0
	bra.s	.hunk
.debug:	move.l	(a0)+,d0
	lsl.l	#2,d0
	add.l	d0,a0
	bra.s	.hunk
.sym:	move.l	(a0)+,d0
	beq.s	.hunk
	addq.l	#1,d0			; name longs + value
	lsl.l	#2,d0
	add.l	d0,a0
	bra.s	.sym
.reloc:	move.l	(a0)+,d0		; count
	beq.s	.hunk
	move.l	(a0)+,d1		; target hunk
	lsl.w	#2,d1
	move.l	(a5,d1.w),d1		; target base
	move.l	(a5,d4.w),a1		; this hunk's base
.rl:	move.l	(a0)+,d2
	add.l	d1,(a1,d2.l)
	subq.l	#1,d0
	bne.s	.rl
	bra.s	.reloc

.loaded:
	move.l	a2,a1
	move.l	d6,d0
	jsr	-210(a6)		; FreeMem the temporary buffer
	; the file table: out of the chip block into any memory
	moveq	#0,d0
	move.w	4(a3),d0
	lsl.l	#4,d0
	add.l	#12,d0
	move.l	d0,d2
	moveq	#0,d1
	jsr	-198(a6)
	tst.l	d0
	beq.s	fail
	move.l	d0,a0
	move.l	a3,a1
	lsr.w	#1,d2
	subq.w	#1,d2
.ct:	move.w	(a1)+,(a0)+
	dbra	d2,.ct
	move.l	d0,a3
	cmp.w	#37,20(a6)		; LIB_VERSION: CacheClearU exists from V37
	blo.s	.nocc
	jsr	-636(a6)
.nocc:	jsr	-132(a6)		; Forbid: main's sys_take never permits again
	move.l	a4,a1
	move.l	blocksize(pc),d0
	move.l	(a5),a2
	jsr	-210(a6)		; FreeMem this block
	move.l	a3,a0
	jmp	(a2)

fail:	move.w	#$f00,$dff180
	bra.s	fail

lzdec:
        include "lzdec.i"
        rts
