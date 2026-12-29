;variables
LOADI R1, 0x77 ; ant coordinate
LOADI R2, 0 ; ant direction 0=up, 1=right, 2=down, 3=left

; constants
LOADI R12, 1
LOADI R13, 2
LOADI R14, 3
LOADI R15, 15

FILLBUF R15

.loop_start
PUSHBUF
; check if square is black jump if so
VRAMLOAD R3, R1
CMP R0, R3
JZ .black_square

; if square is white
INC R2
VRAMSTORE R1, R0
JMP .move_ant

; if square is black
.black_square
DEC R2
VRAMSTORE R1, R15

.move_ant
AND R2, R2, R14 ; ant direction bitmask

CMP R0, R2
JNZ .check_right
SUBI R1, 16
JMP .loop_start

.check_right
CMP R12, R2
JNZ .check_down

AND R3, R1, R15
CMP R15, R3
JNZ .no_right_wrap
SUBI R1, 15
JMP .loop_start

.no_right_wrap
INC R1
JMP .loop_start

.check_down
CMP R13, R2
JNZ .check_left
ADDI R1, 16
JMP .loop_start

.check_left
AND R3, R1, R15
CMP R0, R3
JNZ .no_left_wrap
ADDI R1, 15
JMP .loop_start

.no_left_wrap
DEC R1
JMP .loop_start
