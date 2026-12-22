; Glyph blitter (type engine, text.c). One call draws, erases or copies one glyph of 1 or 2 planes.
;
; void glyph_blit(const GlyphJob *j)        C ABI: arguments are 32-bit stack slots, d0/d1/a0/a1 are scratch.
;
; GlyphJob (all big endian, as the C struct in text.h):
;   0  u32 src      glyph bitmap, plane 0 first, rows * wpr words each (chip RAM)
;   4  u32 dst      first destination word of plane 0 (word aligned, chip RAM)
;   8  u16 rows
;   10 u16 wpr      words per source row
;   12 u16 shift    0..15, right shift of the bitmap
;   14 u16 mode     0 = OR (D = A|C), 1 = erase (D = C & ~A), 2 = copy (D = A)
;   16 u32 sstep    bytes from one source plane to the next (0: the same data again)
;   20 u32 dstep    bytes from one destination plane to the next
;   24 u16 planes   1 or 2
;   26 u16 stride   destination bytes per row
;
; The blit is wpr+1 words wide: the extra word catches the bits the shift pushes out of the last source
; word (its A mask is 0, A modulo -2 re-reads the next row's first word, which the mask cancels).
; The vertical-blank interrupt is masked while the registers are set up and the blitter runs (a glyph takes
; about 40 microseconds), so a call from the main thread cannot be torn by a blit of the interrupt handler.
; The routine returns with the blitter idle.
	xdef	glyph_blit
	section	.text,code

CUSTOM	equ	$dff000
DMACONR	equ	$002
INTENAR	equ	$01c
INTENA	equ	$09a
DMACON	equ	$096
BLTCON0	equ	$040
BLTCON1	equ	$042
BLTAFWM	equ	$044
BLTALWM	equ	$046
BLTCPT	equ	$048
BLTAPT	equ	$050
BLTDPT	equ	$054
BLTSIZE	equ	$058
BLTCMOD	equ	$060
BLTAMOD	equ	$064
BLTDMOD	equ	$066

glyph_blit:
	movem.l	d2-d5/a2,-(sp)
	move.l	24(sp),a2		; job
	lea	CUSTOM,a0
	move.w	INTENAR(a0),d5		; the vertical blank enable bit (bit 5) is restored at the end
	move.w	#$0020,INTENA(a0)
	move.w	#$8040,DMACON(a0)	; blitter DMA on
.w0:	btst	#6,DMACONR(a0)		; wait: the blitter may still run a blit of the handler
	bne.s	.w0
	; BLTCON0: use channels, shift, minterm
	move.w	14(a2),d0
	cmp.w	#1,d0
	beq.s	.erase
	bcc.s	.copy
	move.w	#$0bfa,d1		; OR: A|C
	bra.s	.m
.erase:	move.w	#$0b0a,d1		; erase: C & ~A
	bra.s	.m
.copy:	move.w	#$09f0,d1		; copy: A
.m:	move.w	12(a2),d0
	moveq	#12,d2
	lsl.w	d2,d0
	or.w	d0,d1
	move.w	d1,BLTCON0(a0)
	clr.w	BLTCON1(a0)
	move.w	#$ffff,BLTAFWM(a0)
	clr.w	BLTALWM(a0)
	move.w	#-2,BLTAMOD(a0)
	move.w	10(a2),d3		; wpr
	addq.w	#1,d3			; blit width in words
	move.w	26(a2),d0
	move.w	d3,d1
	add.w	d1,d1
	sub.w	d1,d0			; stride - width * 2
	move.w	d0,BLTCMOD(a0)
	move.w	d0,BLTDMOD(a0)
	move.w	8(a2),d0		; rows
	lsl.w	#6,d0
	or.w	d3,d0
	move.w	d0,d4			; BLTSIZE
	move.l	(a2),d0			; src
	move.l	4(a2),d1		; dst
	move.w	24(a2),d2		; planes
	subq.w	#1,d2
.pl:	move.l	d0,BLTAPT(a0)
	move.l	d1,BLTCPT(a0)
	move.l	d1,BLTDPT(a0)
	move.w	d4,BLTSIZE(a0)
	add.l	16(a2),d0
	add.l	20(a2),d1
.w1:	btst	#6,DMACONR(a0)
	bne.s	.w1
	dbra	d2,.pl
	btst	#5,d5
	beq.s	.out
	move.w	#$8020,INTENA(a0)
.out:	movem.l	(sp)+,d2-d5/a2
	rts

; void blit_clear(u8 *dst, u32 bytes): clears chip RAM with the blitter (bytes a multiple of 128, at most 131072); returns when done.
; The vertical blank is masked only while the registers are set (the blit itself runs on; callers in the VBL wait first).
	xdef	blit_clear
blit_clear:
	movem.l	d2-d3,-(sp)
	lea	CUSTOM,a0
	move.w	INTENAR(a0),d3
	move.w	#$0020,INTENA(a0)
	move.w	#$8040,DMACON(a0)
.b0:	btst	#6,DMACONR(a0)
	bne.s	.b0
	move.w	#$0100,BLTCON0(a0)
	clr.w	BLTCON1(a0)
	clr.w	BLTDMOD(a0)
	move.l	12(sp),BLTDPT(a0)
	move.l	16(sp),d0
	lsr.l	#7,d0			; rows of 64 words
	lsl.w	#6,d0
	or.w	#64,d0
	move.w	d0,BLTSIZE(a0)
.b1:	btst	#6,DMACONR(a0)
	bne.s	.b1
	btst	#5,d3
	beq.s	.bo
	move.w	#$8020,INTENA(a0)
.bo:	movem.l	(sp)+,d2-d3
	rts
