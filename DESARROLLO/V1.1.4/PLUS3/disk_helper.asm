ORG $5D00
disk_load:
    di
    ld (dest),ix
    or a
    jp nz,data_block
    pop hl
    push hl
    ld a,l
    cp $da
    jp z,first
    cp $06
    jp z,title
    cp $63
    jp z,final
    jp invalid
first:
    ld a,1
    ld hl,head_first
    jp header
title:
    ld a,4
    ld hl,head_title
    jp header
final:
    ld a,14
    ld hl,head_final
header:
    ld (index),a
    ld de,(dest)
    ld bc,17
    ldir
    jp success
data_block:
    ld a,(index)
    cp 15
    jp nc,invalid
    add a,a
    add a,a
    add a,a
    ld e,a
    ld d,0
    ld hl,table
    add hl,de
    ld (entry),hl
    inc hl
    inc hl
    inc hl
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld (source),hl
    ld (savedsp),sp
    ld sp,$a200
    im 1
    ld iy,$5c3a
    ld a,($5b5c)
    and $c8
    or 7
    ld ($5b5c),a
    ld bc,$7ffd
    out (c),a
    ei
    ld a,(opened)
    or a
    jp nz,seek_if_needed
    xor a
    ld hl,0
    call 334
    ld hl,filename
    ld bc,$0701
    ld de,2
    call 262
    jp nc,restore
    ld a,1
    ld (opened),a
    ld a,255
    ld (next),a
seek_if_needed:
    ld a,(index)
    ld b,a
    ld a,(next)
    cp b
    jp z,read
    ld hl,(entry)
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    ld e,(hl)
    ld h,b
    ld l,c
    ld b,7
    call 310
    jp nc,failed
read:
    ld hl,(entry)
    ld de,5
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,(source)
    ld bc,$0700
    call 274
    jp nc,failed
    ld a,(index)
    inc a
    cp 3
    jp z,skip_header
    cp 13
    jp nz,save_next
skip_header:
    inc a
save_next:
    ld (next),a
    scf
    jp restore
failed:
    ld b,7
    call 268
    xor a
    ld (opened),a
restore:
    di
    push af
    ld a,($5b5c)
    and $c8
    or $10
    ld ($5b5c),a
    ld bc,$7ffd
    out (c),a
    pop af
    ld sp,(savedsp)
    jp nc,error
    ld hl,(entry)
    ld de,7
    add hl,de
    ld a,(hl)
    or a
    jp z,decoded
    ld hl,(source)
    ld de,(dest)
    call 35856
decoded:
    ld hl,index
    inc (hl)
success:
    scf
    jp finish
invalid:
    or a
    jp finish
error:
    or a
finish:
    push af
    ld iy,$5c3a
    ld a,$7f
    ld i,a
    im 2
    pop af
    ei
    ret
index:
    db 0
opened:
    db 0
next:
    db 0
savedsp:
    dw 0
dest:
    dw 0
entry:
    dw 0
source:
    dw 0
filename:
    db A:DATA.BIN,255
head_first:
    db header
head_title:
    db header
head_final:
    db header
table:
    db table
