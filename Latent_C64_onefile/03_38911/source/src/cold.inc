; ---- the end. With the original ROM: a real cold start, whose own words are the last line. Other ROMs have other words: then we write it
cold:   sei
        lda #$7f
        sta $dc0d
        lda #0
        sta $d01a
        sta $d015
        sta $d418
        lda #$37
        sta $01
        ldx #16
:       lda romtext,x
        cmp $e460,x
        bne own
        dex
        bpl :-
        jmp $fce2
romtext:.byte " BASIC BYTES FREE"
own:    lda #$0b
        sta $d011
        ldx #0
:       lda #32
        sta $0400,x
        sta $0500,x
        sta $0600,x
        sta $0700,x
        lda #14
        sta $d800,x
        sta $d900,x
        sta $da00,x
        sta $db00,x
        inx
        bne :-
        ldx #22
:       lda last,x
        sta $0400+3*40,x
        dex
        bpl :-
        ldx #5
:       lda last2,x
        sta $0400+5*40,x
        dex
        bpl :-
        lda #14
        sta $d020
        lda #6
        sta $d021
        lda #%11
        sta $dd00
        lda #$15
        sta $d018
        lda #$08
        sta $d016
        lda #$1b
        sta $d011
owait:  ldx #20
:       bit $d011
        bpl :-
:       bit $d011
        bmi :-
        dex
        bne :--
        lda $0400+6*40
        eor #$80
        sta $0400+6*40
        jmp owait
last:   .byte 32,"38911",32,2,1,19,9,3,32,2,25,20,5,19,32,6,18,5,5
last2:  .byte 18,5,1,4,25,46
