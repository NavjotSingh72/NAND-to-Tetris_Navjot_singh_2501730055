// Box.asm - Draw a black box while any key is pressed
// Nand to Tetris - Capstone Project
// Name: Navjot Singh | Roll No: 2501730055 | K = 55
// Box parameters for K = 55:
//   Start row   = K = 55  (base address = SCREEN + 32*55 = 16384 + 1760 = 18144)
//   Height      = 20 rows (rows 55 to 74)
//   Width       = 16 * ((55 mod 4) + 1) = 16 * 4 = 64 pixels (4 words per row from left edge)

(LOOP)
    // Check keyboard memory map (RAM[24576])
    @KBD
    D=M
    @SET_BLACK
    D;JNE

    // No key pressed -> white (0)
    @color
    M=0
    @DRAW
    0;JMP

(SET_BLACK)
    // Key pressed -> black (-1 = 0xFFFF)
    @color
    M=-1

(DRAW)
    // Start at row 55, left edge: 16384 + 32*55 = 18144
    @18144
    D=A
    @addr
    M=D

    // 20 rows tall
    @20
    D=A
    @rows
    M=D

(ROW_LOOP)
    // Load current color into D
    @color
    D=M

    // Draw 4 consecutive words (64 pixels) for this row
    @addr
    A=M
    M=D
    A=A+1
    M=D
    A=A+1
    M=D
    A=A+1
    M=D

    // Advance addr to the next row (+32 words)
    @32
    D=A
    @addr
    M=D+M

    // Decrement row counter and repeat if > 0
    @rows
    M=M-1
    D=M
    @ROW_LOOP
    D;JGT

    // Repeat forever
    @LOOP
    0;JMP
