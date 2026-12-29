; The starter: sends the drive program, shows the snow of an empty channel, then the script takes over.
        .include "res.inc"
        .include "disk.inc"
        .export start
        .segment "INIT"
start:  jsr ld_init                     ; interrupts are off from here on
        ldx #6                          ; everything of the resident part but the loader's
        lda #0
:       sta $00,x
        inx
        cpx #$40
        bne :-
        lda #$35
        sta $01
        lda #$7f
        sta $dc0d
        sta $dd0d
        lda $dc0d
        lda $dd0d
        lda #<nmi
        sta $fffa
        lda #>nmi
        sta $fffb
        lda #0
        sta $dc0e
        sta $dc0f
        sta $dd0e
        sta $dd0f
        sta $d015
        sta $d020
        sta $d021
        sta $d011
        lda #77
        sta ra
        lda #$34                        ; noise: characters at $D000, codes at $C800 and $CC00
        sta $01
        lda #$d0
        sta @p+2
        ldy #8
@page:  ldx #0
@n:     jsr rnd
        and #$aa
        sta tmpn
        jsr rnd
        ora tmpn
        sta tmpn
        jsr rnd
        and tmpn
@p:     sta $d000,x
        inx
        bne @n
        inc @p+2
        dey
        bne @page
        ldx #0
:       jsr rnd
        sta $c800,x
        sta $cf00,x
        jsr rnd
        sta $c900,x
        sta $ce00,x
        jsr rnd
        sta $ca00,x
        sta $cd00,x
        jsr rnd
        sta $cb00,x
        sta $cc00,x
        inx
        bne :-
        lda #$35
        sta $01
        ldx #0
:       lda #12
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne :-
        lda #0                          ; bank 3
        sta ld_bank
        sta $dd00
        lda #<snow
        sta $fffe
        lda #>snow
        sta $ffff
        lda #1
        sta $d01a
        sta $d019
        lda #251
        sta $d012
        lda #$34
        sta $01
        cli
        jmp resmain
tmpn:   .byte 0
hiss:   .byte 0
snow:   pha
        txa
        pha
        tya
        pha
        lda $01
        pha
        lda #$35
        sta $01
        lda #1
        sta $d019
        jsr rnd                         ; another part of the noise in every frame
        and #$10
        ora #$24
        sta $d018
        jsr rnd
        and #$0f
        ora #$c0
        sta $d016
        jsr rnd
        and #7
        ora #$18
        sta $d011
        lda #11
        sta $d021
        lda #0
        sta $d020
        ldx hiss                        ; the sound of an empty channel fades in
        cpx #5
        bcs :+
        inc hiss
:       txa
        sta $d418
        lda #$60
        sta $d40f
        lda #0
        sta $d413
        lda #$f0
        sta $d414
        lda #$81
        sta $d412
        jsr mplay
        jmp irqout
