; ---- the camera moves half a dot per frame, as the table says. A new column needs the picture that the main loop has prepared
camera: lda #0
        sta flip
        ldx cami
        lda camtlo,x
        cmp frame
        bne :+
        lda camthi,x
        cmp frame+1
        bne :+
        lda camd,x
        sta camdir
        lda caml,x
        sta look
        inc cami
:       lda frame
        and #1
        beq still
        lda camdir
        beq still
        bmi cleft
        lda cam
        and #7
        cmp #7
        beq newcol
        inc cam
        bne still
cleft:  lda cam
        and #7
        beq newcol
        dec cam
still:  lda ready               ; same column: a fresher picture
        beq cend
        lda rcol
        cmp fcol
        beq doflip
        lda look                ; prepared for a step that does not come: draw another one
        bne cend
        sta ready
        rts
newcol: lda ready
        beq miss
        lda rcol
        cmp fcol
        beq miss
        lda camdir
        bmi :+
        inc cam
        bne doflip
        inc cam+1
        bne doflip
:       lda cam
        bne :+
        dec cam+1
:       dec cam
