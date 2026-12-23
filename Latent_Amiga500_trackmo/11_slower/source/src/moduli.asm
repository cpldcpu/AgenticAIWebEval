; moduli(u16 *p, u32 at, u32 step, u32 mods): the modulo of 200 lines. at, step: fractions of a line * 2^32; a carry skips one more line
	xdef _moduli
	xdef moduli
	section .text,code
_moduli:
moduli:
	movem.l d2-d5,-(sp)
	move.l 20(sp),a0
	movem.l 24(sp),d0-d2
	move.w d2,d3
	swap d2
	move.w d2,d4
	moveq #49,d5
.l:
	rept 4
	add.l d1,d0
	bcs.s *+10
	move.w d3,(a0)
	move.w d3,4(a0)
	bra.s *+8
	move.w d4,(a0)
	move.w d4,4(a0)
	lea 148(a0),a0
	endr
	dbf d5,.l
	movem.l (sp)+,d2-d5
	rts

