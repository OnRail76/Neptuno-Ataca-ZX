ORG $8E91
tape_press:
    halt
    call 33121
    ld a,(fire)
    or a
    jp z,tape_press
tape_release_reset:
    ld d,8
tape_release:
    halt
    call 33121
    ld a,(fire)
    or a
    jp nz,tape_release_reset
    dec d
    jp nz,tape_release
    ret
ORG $8EAE
rom_load_safe:
    push af
    push bc
    ld bc,$7ffe
rom_wait_space:
    in a,(c)
    bit 0,a
    jp z,rom_wait_space
    pop bc
    pop af
    jp 32336
ORG $7E50
rom_error_trap:
    ld hl,($5c3d)
    push hl
    ld hl,rom_break_recover
    push hl
    ld ($5c3d),sp
    call 1366
    inc sp
    inc sp
    jp rom_error_restore
rom_break_recover:
    xor a
    ld a,255
    ld ($5c3a),a
rom_error_restore:
    pop hl
    ld ($5c3d),hl
    ret
